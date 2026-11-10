import sherpa_onnx
from pathlib import Path
import soundfile as sf
from scipy.signal import resample_poly
import numpy as np

def load_speaker_model():
    
    ROOT = Path(__file__).resolve().parent.parent
    
    MODEL = ROOT / "models" / "speaker_campplus" / "3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx"
    
    config = sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(MODEL), num_threads=2, provider="cpu")
    
    extractor = sherpa_onnx.SpeakerEmbeddingExtractor(config)
    
    return extractor

def get_embedding(audio, extractor):
    stream = extractor.create_stream()
    stream.accept_waveform(16000, audio)
    if not extractor.is_ready(stream):
        print("CAM++: недостаточно аудиоданных")
        return None
    vector = extractor.compute(stream)
    return vector

def compare_voices(vector1, vector2):
    dot = np.dot(vector1, vector2)
    len1 = np.linalg.norm(vector1)
    len2 = np.linalg.norm(vector2)
    
    if len1 == 0 or len2 == 0:
        return 0.0
    
    result = dot/(len1 * len2)
    return float(result)

def create_voice_profile(vectors: list):
    if len(vectors) > 0:
        middle_vector = np.mean(vectors, axis=0)
        if np.linalg.norm(middle_vector) == 0:
            return "Division error"
        normalised = middle_vector / np.linalg.norm(middle_vector)
        return normalised
    else:
        return "Vectors is empty"

def save_voice_profile(profile, path="voice/author_data/voice_profile.npy"):
    np.save(file=path, arr=profile,)

def load_voice_profile(path="voice/author_data/voice_profile.npy"):
    return np.load(path, allow_pickle=False)

def verify_speaker(audio, extractor, profile, threshold=0.61):
    audio_duration = len(audio)/16000
    
    if audio_duration < 1.5:
        return False
    
    vector = get_embedding(audio, extractor)
    if vector is None or len(vector) != len(profile):
        print("CAM++: не удалось получить эмбеддинг")
        return False
    result = compare_voices(vector, profile)
    print(f"CAM++: similarity={result:.4f}, threshold={threshold}")
    return result >= threshold

