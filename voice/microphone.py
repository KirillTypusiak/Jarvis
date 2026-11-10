import sounddevice as sd
from silero_vad import load_silero_vad
import numpy
import time
import sys
from collections import deque
import torch
from utils.starter import transcribe
from voice.user_verification import verify_speaker

silero_model = load_silero_vad(onnx=True)
BLOCK_SEC = 512 / 16000
SILENCE_SEC = 0.7
SILENCE_BLOCKS = round(SILENCE_SEC / BLOCK_SEC)

def open_microphone(device):
    for attempt in range(3):
        stream = None
        try:
            stream = sd.InputStream(samplerate=16000, channels=1, device=device, blocksize=512)
            stream.start()
            return stream
        except sd.PortAudioError:
            print(f"Попытка №{attempt+1}")
            if stream is not None:
                try:
                    stream.close()
                except sd.PortAudioError:
                    pass
            if attempt < 2:
                time.sleep(2)
    sys.exit(1)

def find_input():
    for index, device in enumerate(sd.query_devices()):
        if "macbook pro microphone" in device["name"].lower() and device["max_input_channels"] > 0:
            return index
    print(f"устройство macbook pro microphone не найдено")
    return sd.default.device[0]


def start_microphone(recognizer,  extractor, voice_profile):
    device = find_input()
    print("слушаю")
    frames = []
    speech_started = False
    silence_cout = 0
    
    silero_model.reset_states()

    stream = open_microphone(device)
    try:
        tick = 0
        started = time.perf_counter()
        recording_started = None
        speech_frames = 0
        
        pre_buffer = deque(maxlen=10)
        
        last_rms_print = time.perf_counter()
        last_speech = None
        longest_pause = 0
        
        while True:
            data, overflowed = stream.read(512)
            
            tick += 1
            
            audio = data.flatten()
            audio_tensor = torch.from_numpy(audio)
            probability = silero_model(audio_tensor, 16000).item()
            is_speech = probability >= 0.8
            
            rms = numpy.sqrt(numpy.mean(data ** 2))
            
            if tick <= 15:
                continue
            
            if time.perf_counter() - last_rms_print >= 0.5:
                print(f"RMS: {rms:.5f}")
                last_rms_print = time.perf_counter()
            
            frame_bytes = (data * 32767).astype("int16").tobytes()

            sample_rate = 16000
            
            if is_speech and not speech_started:
                print(f"Начало записи: RMS={rms:.5f}, VAD={is_speech}")
                print("речь началась")
                recording_started = time.perf_counter()
                speech_started = True
                frames.extend(pre_buffer)
                pre_buffer.clear()
                
            if not speech_started:
                pre_buffer.append(frame_bytes)
                
            if is_speech and speech_started:
                speech_frames += 1
                longest_pause = max(longest_pause, silence_cout)
                silence_cout = 0
                last_speech = time.perf_counter()
                
            elif not is_speech and speech_started == True:
                silence_cout += 1
                
            if speech_started:
                frames.append(frame_bytes)
                if time.perf_counter() - recording_started > 15:
                    print(f"прошло 15 секунд с начала записи: сброс, speech_frames: {speech_frames}")
                    break
                
            if not speech_started and time.perf_counter() - started > 12:
                return ""
            
            if silence_cout >= SILENCE_BLOCKS:
                print(f'Тишина: {silence_cout} блоков, speech_frames: {speech_frames}')
                break
            
            t_break = time.perf_counter()
    finally:
        stream.close()
    
    print(f"самая длинная пауза внутри фразы: {longest_pause * 512 / 16000:.2f} с")
    
    if speech_started:
        audio_bytes = b"".join(frames)
        
        # print("записано кадров:", len(frames))
        
        sound_wave = numpy.frombuffer(audio_bytes, dtype=numpy.int16)
        
        audio = sound_wave.astype("float32") / 32768.0
        # print("Речевых блоков:", speech_frames)
        # print("Всего блоков:", len(frames))
        
        if speech_frames < 15:
            return ""
        
        onnx_start = None
        onnx_end = None
        
        try:
            print(f"Длительность аудио: {len(audio) / 16000:.2f} сек")
            print(f"Размер аудио: {audio.shape}, dtype: {audio.dtype}")
            if not verify_speaker(audio, extractor, voice_profile):
                print("CAM++: чужой голос, команда отклонена")
                return ""
            onnx_start = time.perf_counter()
            result = transcribe(audio=audio, recognizer=recognizer)
            # onnx_end = time.perf_counter()
            
            print("распознано:", result)
            return result
        except Exception as error:
            print(f"Ошибка распознавания {error}")
        finally:
            if last_speech is not None:
                print(f"oжидание тишины: {t_break - last_speech}")
            print(f"Parakeet: {time.perf_counter() - onnx_start:.3f}")
            if last_speech is not None:
                print(f"всего от последнего слова: {time.perf_counter() - last_speech}")
            
    return ""

