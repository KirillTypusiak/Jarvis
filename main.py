from ollama import chat
from datetime import datetime
from web_search import web_search
from utils.format_tool_result import format_tool_result
from web_open import web_open
from utils.create_summary import create_summary
from long_memory_tool import memory
import time

system_prompt = """
Ты JARVIS — персональный ИИ-ассистент пользователя.
Пользователь может назвать своё имя, но если он попросил обращаться к нему определённым образом, всегда используй именно это обращение и не добавляй имя без необходимости.
Отвечай кратко, уверенно и естественно.
Не добавляй фразы, которые не относятся к сообщению пользователя.
Если пользователь благодарит, отвечай коротко и дружелюбно.
Всегда обращайся к пользователю точно как «сэр».
Не выдумывай факты, которых не знаешь.
Если для ответа нужна актуальная информация из интернета, используй web_search.
Если результатов поиска недостаточно для точного ответа, используй web_open, чтобы получить дополнительную информацию со страниц.
Если используешь несколько источников, сравнивай их данные и учитывай возможные расхождения.
Не утверждай, что прочитал или проанализировал информацию, если она не была получена через инструменты.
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
    {
        "type": "function",
        "function": {
            "name": "web_open",
            "description": "Открывает веб-страницу по URL и извлекает её основной текст.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL страницы, которую нужно открыть."
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "memory",
            "description": """Позволяет управлять долгосрочной памятью JARVIS.
                            Используй save для сохранения важной информации на будущее,
                            read для просмотра сохранённых воспоминаний, когда они нужны для ответа или пользователь спрашивает, что JARVIS помнит,
                            delete для удаления конкретного воспоминания.
                            При прямой просьбе пользователя что-либо запомнить обязательно используй save.""",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["save", "read", "delete"],
                        "description": """Определяет операцию с долгосрочной памятью.
                                        Используй "save" для сохранения нового воспоминания,
                                        "read" для получения всех сохранённых воспоминаний,
                                        "delete" для удаления конкретного воспоминания по его ID."""
                    },
                    "content": {
                        "type": "string",
                        "description": """Текст нового воспоминания для долгосрочной памяти.
                                        Используй только при action="save".
                                        Сохраняй только действительно важную информацию на будущее.
                                        Формулируй кратко, максимум 1-2 предложения.
                                        Если пользователь явно просит что-то запомнить, обязательно передай это сюда."""
                    },
                    "id": {
                        "type": "string",
                        "description": """ID воспоминания, которое нужно удалить.
                                        Используй только при action="delete".
                                        ID должен соответствовать ID существующего воспоминания, полученному через action="read".
                                        Не придумывай ID самостоятельно."""
                    }
                },
                "required": ["action"]
            }
        }
    },
]

short_term_history = []

def get_time():
    return datetime.now().strftime("%H:%M")

tool_functions = {
    "get_time": get_time,
    "web_search": web_search,
    "web_open": web_open,
    "memory": memory
}


while True:
    
    request = input("\n\n")
    
    if request.lower() == "exit":
        print("До свидания, сэр.")
        break
    
    context = []
    
    short_memory = ""
    for element in short_term_history:
        short_memory += f"{element}\n"
            
    context.append({"role":"user", "content":request})
    
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        user_profile,
        {
            "role": "system",
            "content": short_memory
        },
        *context
    ]
    
    start = time.perf_counter()
    
    response = chat(
        model="qwen3.5:4B",
        messages = messages,
        tools=tools,
        think=False,
        options={
            "num_predict": 1024,
        }
    )
    # print(response)
    
    print(f"\n\nПервый Qwen: {time.perf_counter() - start:.2f} сек.\n\n")
    
    context.append(response.message)
    count = 0

    while response.message.tool_calls and count < 5:

        for tool_call in response.message.tool_calls:
            if count >= 5:
                break

            try:
                function = tool_functions[tool_call.function.name]
                arguments = tool_call.function.arguments
                result = function(**arguments)
                result = format_tool_result(result)

            except Exception as e:
                result = f"Ошибка при выполнении инструмента {tool_call.function.name}: {e}"

            context.append({
                "role": "tool",
                "tool_name": tool_call.function.name,
                "content": result
            })

            print(f"Tool: {tool_call.function.name}")
            count += 1

        # Если лимит достигнут, больше tools не выполняем
        if count >= 5:
            break

        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            user_profile,
            {
                "role": "system",
                "content": short_memory
            },
            *context
        ]

        start = time.perf_counter()

        response = chat(
            model="qwen3.5:4B",
            messages=messages,
            tools=tools,
            think=False,
            options={
                "num_predict": 512,
            }
        )

        print(
            f"\n\nСледующий Qwen: "
            f"{time.perf_counter() - start:.2f} сек.\n\n"
        )

        context.append(response.message)


    # Если достигли лимита и Qwen всё ещё хочет вызвать tool
    if response.message.tool_calls and count >= 5:

        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            user_profile,
            {
                "role": "system",
                "content": short_memory
            },
            {
                "role": "system",
                "content": """
                Достигнут максимальный лимит вызовов инструментов.
                Больше не вызывай инструменты.
                Используй всю уже полученную информацию и сформируй окончательный ответ пользователю.
                """
            },
            *context
        ]

        start = time.perf_counter()

        response = chat(
            model="qwen3.5:4B",
            messages=messages,
            tools=[],
            think=False,
            options={
                "num_predict": 512,
            }
        )

        print(
            f"\n\nФинальный Qwen после лимита: "
            f"{time.perf_counter() - start:.2f} сек.\n\n"
        )


    print(response.message.content)

    summary = create_summary(
        assistant_response=response.message.content,
        user_request=request,
        short_memory=short_memory
    )

    short_term_history.append(summary)

    if len(short_term_history) > 20:
        short_term_history.pop(0)