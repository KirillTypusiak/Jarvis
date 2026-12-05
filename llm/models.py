from dataclasses import dataclass
from dataclasses import field

@dataclass
class ToolFunction:
    name: str
    arguments: dict

@dataclass
class ToolCall:
    id: str
    function: ToolFunction

@dataclass
class Message:
    role: str
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    tool_call_id: str | None = None
    tool_name: str | None = None
    
@dataclass
class LLMResponse:
    message: Message
    provider: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    done_reason: str | None = None


