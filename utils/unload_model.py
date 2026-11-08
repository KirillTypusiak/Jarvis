from ollama import chat

def unload_model():
    try:
        chat(model="qwen3.5:4B", messages=[], think=False, keep_alive=0)
    except Exception as err:
        print(f"Ошибка в разгрузке джарвиса: {err}")