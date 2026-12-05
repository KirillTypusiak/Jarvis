from ollama import chat
from llm.models import LLMResponse, Message, ToolCall, ToolFunction
from uuid import uuid4

def normalize_response(response) -> LLMResponse:
    
    tool_calls = []
    
    if response.message.tool_calls:
        for tool_call in response.message.tool_calls:
            call_id = getattr(tool_call, "id", None) or f"call_{uuid4().hex}"
            
            function = ToolFunction(
                name=tool_call.function.name,
                arguments = tool_call.function.arguments
            )
            
            call = ToolCall(
                id=call_id,
                function=function
            )
            
            tool_calls.append(call)
            
    normalized_message = Message(
        role = response.message.role,
        content = response.message.content or "",
        tool_calls=tool_calls
    )
    
    normalized_response = LLMResponse(
        message=normalized_message,
        provider="ollama",
        model=response.model,
        prompt_tokens = response.prompt_eval_count,
        completion_tokens= response.eval_count,
        done_reason=response.done_reason
    )
    
    return normalized_response

def serialize_messages(messages: list) -> list:
    serialized_messages = []
    
    for message in messages:
        if isinstance(message, dict):
            if message.get('role') == "tool":
                serialized_messages.append({
                    "role": message["role"],
                    "tool_name": message["tool_name"],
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
                    tool_call_name = tool_call.function.name
                    tool_call_arguments = tool_call.function.arguments

                    tool_calls.append({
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

def ollama_chat(messages, tools, num_predict) -> LLMResponse:
    response = chat(
        model="qwen3.5:4B",
        messages=serialize_messages(messages),
        tools=tools,
        think=False,
        options={
            "num_predict": num_predict,
            "num_ctx": 4096,
            "temperature": 0.3
        },
        keep_alive = "10m"
    )
    
    return normalize_response(response)
    