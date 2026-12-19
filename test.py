from time import perf_counter
from llm.manager import ModelManager

manager = ModelManager()

messages = [
    {"role": "user", "content": "Ответь одним словом: готов"}
]

start = perf_counter()

response = manager.chat(
    messages=messages,
    tools=[],
    num_predict=256
)

print(f"Response time: {perf_counter() - start:.3f} s")
print(response)