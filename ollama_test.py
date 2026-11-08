from pathlib import Path
import sherpa_onnx
import soundfile as sf
import time

MODEL_DIR = Path("models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8")


start = time.perf_counter()

print("\n========== PARAKEET V3 ==========")

recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=str(MODEL_DIR / "encoder.int8.onnx"),
    decoder=str(MODEL_DIR / "decoder.int8.onnx"),
    joiner=str(MODEL_DIR / "joiner.int8.onnx"),
    tokens=str(MODEL_DIR / "tokens.txt"),
    num_threads=2,
    provider="cpu",
    model_type="nemo_transducer",
)

print(f"Загрузка модели: {time.perf_counter() - start:.2f} сек")

audio, sample_rate = sf.read(str(MODEL_DIR / "test_wavs" / "de.wav"), dtype="float32")

duration = len(audio) / sample_rate

stream = recognizer.create_stream()
stream.accept_waveform(sample_rate, audio)

start = time.perf_counter()
recognizer.decode_stream(stream)

elapsed = time.perf_counter() - start

print("Распознано:", stream.result.text)
print(f"Время STT: {elapsed:.3f} сек")
print(f"RTF: {elapsed / duration:.3f}x")

del stream
del recognizer

MODEL_DIR = Path("models/sherpa-onnx-nemotron-3.5-asr-streaming-0.6b-560ms-int8-2026-06-11")

start = time.perf_counter()

print("\n========== NEMOTRON 3.5 ==========")

recognizer = sherpa_onnx.OnlineRecognizer.from_transducer(
    encoder=str(MODEL_DIR / "encoder.int8.onnx"),
    decoder=str(MODEL_DIR / "decoder.int8.onnx"),
    joiner=str(MODEL_DIR / "joiner.int8.onnx"),
    tokens=str(MODEL_DIR / "tokens.txt"),
    num_threads=2,
    provider="cpu",
)

print(f"Загрузка модели: {time.perf_counter() - start:.2f} сек")

audio, sample_rate = sf.read(str(MODEL_DIR / "test_wavs" / "de.wav"), dtype="float32")

duration = len(audio) / sample_rate

print(f"Длительность аудио: {duration:.2f} сек")
print(f"Частота: {sample_rate} Гц")

stream = recognizer.create_stream()
stream.set_option("language", "auto")

stream.accept_waveform(sample_rate, audio)
stream.input_finished()

start = time.perf_counter()

chunks = 0

while recognizer.is_ready(stream):
    recognizer.decode_stream(stream)
    chunks += 1
    elapsed = time.perf_counter() - start
    
result = recognizer.get_result(stream)
print("Распознано:", result)
print(f"Время STT: {elapsed:.3f} сек")
print(f"Обработано фрагментов: {chunks}")
print(f"RTF: {elapsed / duration:.3f}x")