from ollama import chat, ResponseError
import time

def safe_chat(messages, tools, num_predict):
    for attempt in range(2):
        try:
            response = chat(
                model="qwen3.5:4B",
                messages=messages,
                tools=tools,
                think=False,
                options={
                    "num_predict": num_predict,
                    "num_ctx": 4096,
                    "temperature": 0.1 if attempt > 0 else 0.3
                },
                keep_alive = "10m"
            )
            return response
        
        except ResponseError as err:
            if attempt == 0:
                print(f"Ошибка Ollama: {err}")
                time.sleep(0.4)
            
    return None