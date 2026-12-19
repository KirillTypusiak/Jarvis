from time import monotonic
from openai import OpenAI, RateLimitError, APIConnectionError, InternalServerError, AuthenticationError, PermissionDeniedError
from llm.config import ModelRoute, load_routes
from llm.cloud_chat import create_client, cloud_chat
from llm.models import LLMResponse
from tools.registry import system_prompt_ollama, system_prompt_cloud

class ModelManager:
    def __init__(self):
        self.routes: list[ModelRoute] = load_routes()
        self.clients: dict[str, OpenAI] = {}
        self.cooldowns:	dict[str, float] = {}
        self.disabled_routes: set[str] = set()
        
    def get_client(self, route: ModelRoute) -> OpenAI:
        if route.id not in self.clients:
            self.clients[route.id] = create_client(route)
            
        return self.clients[route.id]
    
    def is_available(self, route: ModelRoute) -> bool:
        cooldown_ends = self.cooldowns.get(route.id, 0)
        return cooldown_ends <= monotonic()
    
    def set_cooldown(self, route: ModelRoute, seconds: float) -> None:
        self.cooldowns[route.id] = monotonic() + seconds
        
    def chat(self, messages: list, tools: list, num_predict: int) -> LLMResponse | None:
        for route in self.routes:
            if route.id in self.disabled_routes:
                continue
            
            if not self.is_available(route):
                continue
            
            if tools and not route.supports_tools:
                continue
            
            client = self.get_client(route)
            
            messages = messages.copy()
            messages[0] = {
                "role": "system",
                "content": system_prompt_ollama if route.provider == "ollama" else system_prompt_cloud
            }
            
            try:
                print("PROMPT PROVIDER:", route.provider)
                print("SYSTEM PROMPT:", messages[0]["content"][:100])
                
                return cloud_chat(
                    client=client,
                    route=route,
                    messages=messages,
                    tools=tools,
                    num_predict=num_predict
                )
            except RateLimitError:
                self.set_cooldown(route, 60)
                continue
            except (APIConnectionError, InternalServerError):
                self.set_cooldown(route, 10)
                continue
            except (AuthenticationError, PermissionDeniedError):
                self.disabled_routes.add(route.id)
                continue
        return None





# PROVIDERS = {
#     "deepseek": deepseek_chat,
#     "ollama": ollama_chat
# }

# def safe_chat(messages, tools, num_predict, preferred_provider="deepseek") -> LLMResponse | None:
    
#     if preferred_provider not in PROVIDERS:
#         raise ValueError(f"Неизвестный провайдер: {preferred_provider}")
    
#     providers = [preferred_provider]

#     for name in PROVIDERS:
#         if name != preferred_provider:
#             providers.append(name)
    
#     for provider in providers:
#         try:
#             response = PROVIDERS[provider](messages, tools, num_predict)
#             return response
#         except (APIError, ResponseError, ConnectionError, TimeoutError) as err:
#             print(f"Ошибка {provider}: {err}")
#             continue
#     return None
