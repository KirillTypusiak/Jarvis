from ollama import chat
import requests
from tools.registry import system_prompt, user_profile, tools


messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    user_profile,
    {
        "role": "system",
        "content": ""
    },
    {
        "role": "user",
        "content": "привет"
    }
]

response = requests.post(
    "http://localhost:11434/api/chat",
    json={
        "model": "qwen3.5:4B",
        "messages": messages,
        "think": False,
        "stream": False,
        "tools": tools,
        "options": {
            "num_predict": 1024
        }
    }
)

data = response.json()

cached = data.get("prompt_eval_cached_count", 0)
total = data["prompt_eval_count"]

print("Всего prompt токенов:", total)
print("Из кэша:", cached)
print("Без кэша:", total - cached)

print("Общее время:", data["total_duration"] / 1_000_000_000)
print("Загрузка модели:", data["load_duration"] / 1_000_000_000)
print("Обработка prompt:", data["prompt_eval_duration"] / 1_000_000_000)
print("Генерация:", data["eval_duration"] / 1_000_000_000)

response = requests.post(
    "http://localhost:11434/api/chat",
    json={
        "model": "qwen3.5:4B",
        "messages": messages,
        "think": False,
        "stream": False,
        "tools": tools,
        "options": {
            "num_predict": 1024
        }
    }
)

data = response.json()

cached = data.get("prompt_eval_cached_count", 0)
total = data["prompt_eval_count"]

print("Всего prompt токенов:", total)
print("Из кэша:", cached)
print("Без кэша:", total - cached)

print("Общее время:", data["total_duration"] / 1_000_000_000)
print("Загрузка модели:", data["load_duration"] / 1_000_000_000)
print("Обработка prompt:", data["prompt_eval_duration"] / 1_000_000_000)
print("Генерация:", data["eval_duration"] / 1_000_000_000)