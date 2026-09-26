from ollama import chat
from tools.registry import system_prompt, user_profile, tool_functions, tools
from utils.create_summary import create_summary
from utils.format_tool_result import format_tool_result
import time
import datetime

short_term_history = []

while True:
    
    request = input("\n\n")
    
    current_datetime = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    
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
        "content": f"Текущая дата и время: {current_datetime}"
    },
    {
        "role": "system",
        "content": short_memory
    },
    *context
    ]
    
    print("Символов в messages:", sum(len(str(message)) for message in messages))
    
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
                "content": f"Текущая дата и время: {current_datetime}"
            },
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
                "content": f"Текущая дата и время: {current_datetime}"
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
    
    print("\n--- SUMMARY INPUT ---")
    print("USER:", repr(request))
    print("ASSISTANT:", repr(response.message.content))
    print("OLD MEMORY:", repr(short_memory))

    summary = create_summary(
        assistant_response=response.message.content,
        user_request=request,
    )
    
    print("--- SUMMARY OUTPUT ---")
    print("SUMMARY:", repr(summary))
    print("SUMMARY LENGTH:", len(summary))

    short_term_history.append(summary)
    
    print("--- SHORT TERM HISTORY ---")
    for i, item in enumerate(short_term_history):
        print(i, repr(item))
            
    if len(short_term_history) > 20:
        short_term_history.pop(0)
        
    