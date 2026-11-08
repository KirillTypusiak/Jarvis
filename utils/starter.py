import sherpa_onnx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models" / "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"

def load_model():
    recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=str(MODEL_DIR / "encoder.int8.onnx"),
    decoder=str(MODEL_DIR / "decoder.int8.onnx"),
    joiner=str(MODEL_DIR / "joiner.int8.onnx"),
    tokens=str(MODEL_DIR / "tokens.txt"),
    num_threads=2,
    provider="cpu",
    model_type="nemo_transducer",
    )
    return recognizer

def transcribe(audio, recognizer):
    sample_rate = 16000
    
    stream = recognizer.create_stream()
    stream.accept_waveform(sample_rate, audio)

    recognizer.decode_stream(stream)
    return stream.result.text