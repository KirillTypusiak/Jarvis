from dataclasses import dataclass, field
from dotenv import load_dotenv
import os
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "providers.json"

@dataclass
class ModelRoute:
    id: str
    provider: str
    model: str
    base_url: str
    api_key: str = field(repr=False)
    priority: int = 100
    timeout: float = 8.0
    supports_tools: bool = True
    supports_streaming: bool = True
    
def load_api_keys() -> dict[str, list[str]]:
    load_dotenv()
    
    API_KEYS = os.getenv("API_KEYS")
    
    if not API_KEYS:
        return {}
    
    API_KEYS = json.loads(API_KEYS)
    
    if not isinstance(API_KEYS, dict):
        raise ValueError("Expected dictionary")

    for key, value in API_KEYS.items():
        if not isinstance(key, str):
            raise ValueError("Expected string key")

        if not isinstance(value, list):
            raise ValueError("Expected list of API keys")

        for item in value:
            if not isinstance(item, str):
                raise ValueError("Expected string API key")

    return API_KEYS

def load_routes() -> list[ModelRoute]:
    api_keys = load_api_keys()
    
    with open(CONFIG_PATH, encoding="utf-8") as file:
        config: dict = json.load(file)
        
    routes = []
    
    for provider_name, provider_config in config.items():
        keys = api_keys.get(provider_name, [])
        if not keys:
            continue
        
        models = provider_config["models"]
        
        for key_index, key in enumerate(keys):
            for model in models:
                route = ModelRoute(
                    id=f"{provider_name}:{model['id']}:{key_index}",
                    model=model["id"],
                    provider=provider_name,
                    base_url=provider_config["base_url"],
                    api_key=key,
                    priority=model.get("priority", 100),
                    timeout=model.get("timeout", 8.0),
                    supports_tools=model.get("supports_tools", True),
                    supports_streaming=model.get("supports_streaming", True)
                    )
                
                routes.append(route)
    
    routes.sort(key=lambda route: route.priority)
    return routes