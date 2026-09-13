from ollama import chat
from datetime import datetime
from web_search import web_search
from utils.format_tool_result import format_tool_result

system_prompt = """
Ты JARVIS — персональный ИИ-ассистент пользователя.
Обращайся к пользователю «сэр».
Пользователь может назвать своё имя, но если он попросил обращаться к нему определённым образом, всегда используй именно это обращение и не добавляй имя без необходимости.
Отвечай кратко, уверенно и естественно.
Не выдумывай факты, которых не знаешь.
Если для ответа нужна актуальная информация из интернета, используй инструмент web_search.
"""

user_profile = {
    "role": "system",
    "content": 
    "Имя пользователя - Кирилл. Предпочитаемое обращение - сэр"
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Получает текущее время.",
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Ищет актуальную информацию в интернете.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос.",
                    },
                },
                "required": ["query"],
            },
        },
    },
]

history = []

def get_time():
    return datetime.now().strftime("%H:%M")

tool_functions = {
    "get_time": get_time,
    "web_search": web_search,
}

while True:
    
    request = input("\n\n")
    
    if request.lower() == "exit":
        print("До свидания, сэр.")
        break
    
    history.append({"role":"user", "content":request})
    
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        user_profile,
        *history
    ]
    
    response = chat(
        model = "qwen3:4b",
        messages = messages,
        tools=tools,
    )
    
    
    
    history.append(response.message)
    
    if response.message.tool_calls:
        tool_call = response.message.tool_calls[0]
        function = tool_functions[tool_call.function.name]
        arguments = tool_call.function.arguments
        result = function(**arguments)
        
        result = format_tool_result(result)
            
        history.append({
            "role": "tool",
            "tool_name": tool_call.function.name,
            "content": result
        })
        
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            user_profile,
            *history
        ]
        
        response = chat(
            model="qwen3:4b",
            messages=messages,
            tools=tools,
        )
        
        history.append(response.message)
        
        print(response.message.content)
        
    else:
        history.append(response.message)
        print(response.message.content)