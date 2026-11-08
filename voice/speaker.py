import edge_tts
import os
import asyncio
import time
import pygame
import hashlib
import uuid
import queue
import threading
import re

VOICE = "en-US-BrianMultilingualNeural"
RATE = "+20%"
# VOICE = "ru-RU-DmitryNeural"

pygame.mixer.init()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE_DIR, "voice_cache")
MIN_LEN = 60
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
    
    if os.path.exists(final_path) and os.path.getsize(final_path) < 500:
        os.remove(final_path)

    if os.path.exists(final_path):
        os.utime(final_path)
        return final_path
        
    else:
        
        temporary_path = f"{final_path}.{uuid.uuid4().hex}.part"
        
        communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
        
        try:
            asyncio.run(communicate.save(temporary_path))
            
            if os.path.getsize(temporary_path) < 500:
                raise ValueError("файл слишком мал")
            
            os.replace(temporary_path, final_path)
            
        except Exception:
            try:
                os.remove(temporary_path)
            except FileNotFoundError:
                pass
            raise
        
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
    
def prepare_text(parts, out):
    try:
        for part in parts:
            try:
                result = _synthesize(part)
                out.put(result)
            except Exception as err:
                print(f"Ошибка при добавлении в очередь {part}, ошибка: {err}")
    finally:
        out.put(None)
    
def split_text(text: str):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    string_flash = ""
    parts_list = []
    
    for part in parts:
        string_flash = f"{string_flash} {part}".strip()
        if len(string_flash.strip()) > MIN_LEN:
            parts_list.append(string_flash)
            string_flash = ""
    if string_flash.strip() != "":
        parts_list.append(string_flash)
        
    return parts_list

def speak(text: str):
    
    if text.strip() == "":
        print("В speak передана пустая строка")
        return
    
    chunks = split_text(text)
    
    t0 = time.perf_counter()
    
    out = queue.Queue()
    threading.Thread(target=prepare_text, args=(chunks, out), daemon=True).start()
    
    count = 0
    first = True
    
    while True:
        
        wait_started = time.perf_counter()
        item = out.get()
        
        if item is None:
            break
        
        try:
            final_path = item
            
            t1 = time.perf_counter()
            
            sound = pygame.mixer.Sound(f"{final_path}")
            
            length = sound.get_length()
            channel = sound.play()
            
            if first is True:
                print(f"до первого звука: {t1-t0:.2f}")
                first = False
            
            while channel.get_busy():
                time.sleep(0.02)
            
            t2 = time.perf_counter()
            
            print(f"ожидание куска: {t1-wait_started:.2f} c, воспроизведение: {t2-t1:.2f} c PYGAME")
            print(f"длина аудио: {length:.2f} c, накладные: {t2-t1-length:.2f} c PYGAME")
            
            count += 1
            
        except Exception as err:
            try:
                os.remove(final_path)
                
            except FileNotFoundError:
                pass
            print(f"Ошибка при запуске голоса ассистента: {err}")
            time.sleep(0.5)
    
    if count == 0:
        print("не удалось озвучить")
        
print(split_text(""))
# print(len(split_text("Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.")))
# print(len("Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю.Да. Хорошо. Ладно. Понял вас. Сделаю."))
