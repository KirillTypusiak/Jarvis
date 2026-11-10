
# import soundfile as sf
# from scipy.signal import resample_poly
# from math import gcd
# import sounddevice as sd

# # audio = sd.rec(int(3 * 16000), samplerate=16000, channels=1, dtype="float32")
# # sd.wait()
# # sf.write("audio15.wav", audio, 16000)

# vectors = []

# for i in range(4, 16):
#     audio, sr = sf.read(f"voice/author_data/audio{i}.wav")

#     if audio.ndim > 1:
#         audio = audio.mean(axis=1)

#     if sr != 16000:
#         divisor = gcd(16000, sr)
#         audio = resample_poly(audio, 16000 // divisor, sr // divisor)

#     vector = get_embedding(audio.astype("float32"), EXTRACTOR)
#     vectors.append(vector)
#     print(f"Загрузка audio{i}.wav, sr={sr}, shape={audio.shape}, dtype={audio.dtype}")
    
# profile = create_voice_profile(vectors)
# save_voice_profile(profile)

# # for i in range(13, 16):
# #     audio, sr = sf.read(f"voice/author_data/audio{i}.wav")
    
#     if sr != 16000:
#         divisor = gcd(16000, sr)
#         audio = resample_poly(audio, 16000 // divisor, sr // divisor)
        
#     audio2, sr2 = sf.read("voice/author_data/audio12.wav")
    
#     if sr != 16000:
#         divisor = gcd(16000, sr2)
#         audio2 = resample_poly(audio2, 16000 // divisor, sr2 // divisor)
        
#     audio = audio.astype("float32")
    
#     audio2 = audio2.astype("float32")

#     vector = get_embedding(audio, EXTRACTOR)

#     vector2 = get_embedding(audio2, EXTRACTOR)
#     # profile = load_voice_profile()

#     print(f"Проверка audio{i}.wav и profile: {compare_voices(vector, vector2)}, sr={sr}, shape={audio.shape}, dtype={audio.dtype}\nBторые показатели: sr={sr2}, shape={audio2.shape}, dtype={audio2.dtype}")