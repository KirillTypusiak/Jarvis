from llm.models import LLMResponse, Message, ToolCall, ToolFunction
import json
from openai import OpenAI
from llm.config import ModelRoute


def create_client(route: ModelRoute) -> OpenAI:
    return OpenAI(
        base_url=route.base_url,
        api_key=route.api_key,
        timeout=route.timeout,
        max_retries=0
    )

def normalize_response(response, route: ModelRoute) -> LLMResponse:
    choice = response.choices[0]
    message = choice.message
    
    tool_calls = []
    
    if message.tool_calls:
        for tool_call in message.tool_calls:
            function = ToolFunction(
                name=tool_call.function.name,
                arguments=json.loads(tool_call.function.arguments)
            )
            
            call = ToolCall(
                id=tool_call.id,
                function=function
            )
            
            tool_calls.append(call)
            
    normalized_message = Message(
        role = message.role,
        content = message.content or "",
        tool_calls=tool_calls
    )
    
    normalized_response = LLMResponse(
        message=normalized_message,
        provider=route.provider,
        model=response.model,
        prompt_tokens = response.usage.prompt_tokens if response.usage else None,
        completion_tokens= response.usage.completion_tokens if response.usage else None,
        done_reason=choice.finish_reason
    )
    
    return normalized_response

def serialize_messages(messages: list) -> list:
    serialized_messages = []

    for message in messages:
        if isinstance(message, dict):
            serialized = {
                "role": message["role"],
                "content": message.get("content") or ""
            }

            if message.get("tool_calls"):
                serialized["tool_calls"] = message["tool_calls"]

            if message["role"] == "tool":
                serialized["tool_call_id"] = message["tool_call_id"]

        elif isinstance(message, Message):
            serialized = {
                "role": message.role,
                "content": message.content
            }

            if message.tool_calls:
                serialized["tool_calls"] = [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": json.dumps(
                                call.function.arguments,
                                ensure_ascii=False
                            )
                        }
                    }
                    for call in message.tool_calls
                ]

            if message.role == "tool":
                if not message.tool_call_id:
                    raise ValueError("Missing tool_call_id")

                serialized["tool_call_id"] = message.tool_call_id

        else:
            raise TypeError(
                f"Unsupported message type: {type(message)}"
            )
        serialized_messages.append(serialized)
    return serialized_messages

def cloud_chat(client: OpenAI, route: ModelRoute, messages: list, tools: list, num_predict: int) -> LLMResponse:

    params = {
        "model": route.model,
        "messages": serialize_messages(messages),
        "temperature": 0.3,
        "stream": False
    }

    if tools and route.supports_tools:
        params["tools"] = tools

    if num_predict > 0:
        params["max_tokens"] = num_predict

    response = client.chat.completions.create(**params)

    return normalize_response(response, route)
    