from llm.models import LLMResponse, Message, ToolCall, ToolFunction
import json
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:9655/v1",
    api_key="local",
    timeout=30.0,
    max_retries=0
)

def normalize_response(response) -> LLMResponse:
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
        provider="deepseek",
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
            if message.get('role') == "tool":
                serialized_messages.append({
                    "role": message["role"],
                    "tool_call_id": message["tool_call_id"],
                    "content": message["content"],
                })
            else:
                serialized_messages.append({
                    "role": message["role"],
                    "content": message["content"]
                })
        elif isinstance(message, Message):
            tool_calls = []
            
            if not message.tool_calls:
                serialized_messages.append({
                    "role": message.role,
                    "content": message.content
                })
            
            else:
                for tool_call in message.tool_calls:
                    tool_call_id = tool_call.id
                    tool_call_name = tool_call.function.name
                    tool_call_arguments = json.dumps(tool_call.function.arguments)

                    tool_calls.append({
                        "id": tool_call_id,
                        "type": "function",
                        "function": {
                            "name": tool_call_name,
                            "arguments": tool_call_arguments
                        }
                    })
                serialized_messages.append({
                    "role": message.role,
                    "content": message.content,
                    "tool_calls": tool_calls
                })
        else:
            raise TypeError(f"Unsupported message type: {type(message)}")
    return serialized_messages

def deepseek_chat(messages, tools, num_predict) -> LLMResponse:
    excluded_tools = {"web_search", "web_open"}
    filtered_tools = []
    for tool in tools:
        if tool["function"]["name"] not in excluded_tools:
            filtered_tools.append(tool)
    params = {
        "model": "deepseek-v4-flash",
        "messages": serialize_messages(messages),
        "tools": filtered_tools,
        "temperature": 0.3,
        "stream": False
    }
    
    if num_predict > 0:
        params["max_tokens"] = num_predict
        
    response = client.chat.completions.create(**params)
    
    return normalize_response(response)
    