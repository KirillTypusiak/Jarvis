import sounddevice as sd
import soundfile as sf
import mlx_whisper
import webrtcvad as vad
import numpy
import os
# import time


def start_microphone():
    frames = []
    speech_started = False
    vadd = vad.Vad(3)
    silence_cout = 0

    # timer = time.perf_counter()

    with sd.InputStream(samplerate=16000, channels=1, device=1) as stream:
        
        while True:
            data, overflowed = stream.read(320)
            print("Максимум:", data.max(), "Минимум:", data.min())
            
            frame_bytes = (data * 32767).astype("int16").tobytes()

            sample_rate = 16000

            is_speech = vadd.is_speech(frame_bytes, sample_rate)
            print("Речь:", is_speech, "| Уровень:", abs(data).max())
            
            # if time.perf_counter() - timer >= 3.0 and speech_started == False:
            #     print("\n\n\nНичего не было сказано\n\n\n")
            #     break
            
            if is_speech == True:
                speech_started = True
                silence_cout = 0
            elif not is_speech and speech_started == True:
                silence_cout += 1
            if speech_started:
                
                frames.append(frame_bytes)
            
            if silence_cout >= 40:
                break
            
            
    if speech_started:
        audio_bytes = b"".join(frames)
        
        print(speech_started)
        print(is_speech)

        sound_wave = numpy.frombuffer(audio_bytes, dtype=numpy.int16)
        try:
            sf.write("audio.wav", sound_wave, samplerate=sample_rate)
            result = mlx_whisper.transcribe(
            "audio.wav",
            path_or_hf_repo="mlx-community/whisper-small-mlx",
            )
            # print(result["text"])
            return result["text"]
        except Exception as error:
            print(f"Ошибка микрофона {error}")
            
        finally:
            os.remove("audio.wav")
            
    return ""