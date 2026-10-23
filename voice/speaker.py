import edge_tts
import subprocess
import os
import asyncio
import time

VOICE = "en-US-BrianMultilingualNeural"
# VOICE = "ru-RU-DmitryNeural"

count = 0

def speak(text: str):
    global count
    try:
        t0 = time.perf_counter()
        
        communicate = edge_tts.Communicate(text, VOICE, rate="+20%")
        
        asyncio.run(communicate.save("file_name"))
        
        t1 = time.perf_counter()
        
        result = subprocess.run(["afplay", "file_name"])
        
        t2 = time.perf_counter()
        
        print(f"синтез: {t1-t0:.2f} c, воспроизведение: {t2-t1:.2f} c")
        
        os.remove("file_name")
        
    except Exception as e:
        print(f"Ошибка при запуске голоса ассистента: {e}")
    if result.returncode != 0:
        time.sleep(0.5)
        count += 1
        speak(text)
    else:
        print(count)
        print("SUCCESS")
    print(result.returncode)
# speak("Здравствуйте, чем могу помочь?")