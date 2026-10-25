import edge_tts
import os
import asyncio
import time
import pygame
import hashlib
import uuid

VOICE = "en-US-BrianMultilingualNeural"
RATE = "+20%"
# VOICE = "ru-RU-DmitryNeural"

pygame.mixer.init()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE_DIR, "voice_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

def prewarm(phrases):
    for phrase in phrases:
        try:
            _synthesize(phrase)
        except Exception as err:
            print(f"Ошибка при прогреве фраз: {err}")

def _synthesize(text):
    sound_file = hashlib.md5(f"{text}|{VOICE}|{RATE}".encode()).hexdigest() + ".mp3"
                
    final_path = os.path.join(CACHE_DIR, sound_file)
    
    if os.path.exists(final_path):
        os.utime(final_path)

    else:
        
        temporary_path = f"{final_path}.{uuid.uuid4().hex}.part"
        
        communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
        
        try:
            asyncio.run(communicate.save(temporary_path))
        except FileNotFoundError:
            pass
        
        os.replace(temporary_path, final_path)
        
        _trim_cache()
        
    return final_path
        

def _trim_cache(limit = 200):
    voice_files_paths = [file.path for file in os.scandir(CACHE_DIR) if file.name.endswith(".mp3")]
    
    voice_files_paths = sorted(voice_files_paths, key=os.path.getmtime)
    
    too_many = max(0, len(voice_files_paths) - limit)
    for element in voice_files_paths[:too_many]:
        try:
            os.remove(element)
        except FileNotFoundError:
            pass
    
    

def speak(text: str):
    for attempt in range(2):
        try:
            t0 = time.perf_counter()
            
            final_path = _synthesize(text)
            
            t1 = time.perf_counter()
            
            sound = pygame.mixer.Sound(f"{final_path}")
            
            length = sound.get_length()
            channel = sound.play()
            while channel.get_busy():
                time.sleep(0.02)
            
            
            t2 = time.perf_counter()
                
            print(f"синтез: {t1-t0:.2f} c, воспроизведение: {t2-t1:.2f} c PYGAME")
            print(f"длина аудио: {length:.2f} c, накладные: {t2-t1-length:.2f} c PYGAME")
            
            break
            
        except Exception as err:
            print(f"Ошибка при запуске голоса ассистента: {err}")
            time.sleep(0.5)
        
    else:
        print("не удалось озвучить")
    
    