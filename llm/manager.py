from llm.deepseek_chat import deepseek_chat
from llm.ollama_chat import ollama_chat
from llm.models import LLMResponse

from openai import APIError
from ollama import ResponseError
import time

PROVIDERS = {
    "deepseek": deepseek_chat,
    "ollama": ollama_chat
}

def safe_chat(messages, tools, num_predict, preferred_provider="deepseek") -> LLMResponse | None:
    
    if preferred_provider not in PROVIDERS:
        raise ValueError(f"Неизвестный провайдер: {preferred_provider}")
    
    providers = [preferred_provider]

    for name in PROVIDERS:
        if name != preferred_provider:
            providers.append(name)
    
    for provider in providers:
        try:
            response = PROVIDERS[provider](messages, tools, num_predict)
            return response
        except (APIError, ResponseError, ConnectionError, TimeoutError) as err:
            print(f"Ошибка {provider}: {err}")
            continue
    return None