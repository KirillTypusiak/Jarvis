from openai import OpenAI
from tools.registry import tools, system_prompt
import time

messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    
    {
        "role": "user",
        "content": "Уменьши громкость на 15 процентов"
    }
]

client = OpenAI(base_url="http://127.0.0.1:9655/v1", api_key="local")

timer = time.perf_counter()

response = client.chat.completions.create(model="deepseek-v4-flash-nosearch", messages=messages, tools=tools, temperature=0.3, max_tokens=1024, stream=False)

timer1 = time.perf_counter()

print(f"Ответ: {response.choices[0].message}\nВремя: {timer1 - timer:.3f}")