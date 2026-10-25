from ollama import chat, Message
from tools.registry import system_prompt, user_profile, tool_functions, tools
from utils.conversation_memory import build_conversation_memory
from utils.create_summary import create_summary
from utils.format_tool_result import format_tool_result
import time
import datetime
from voice.microphone import start_microphone
from voice.speaker import speak, prewarm
from utils.fast_router import fast_router, APP_ALIASES
import threading
from tools.mac_control import PREWARM_TEMPLATES

conversation_history = []
short_term_history = []
# cout = 0

phrases = [tool.format(app=app) for tool in PREWARM_TEMPLATES for app in set(APP_ALIASES.values())]
threading.Thread(target=prewarm, args=(phrases,), daemon=True).start()
        


while True:
    
    # request = start_microphone()
    request = input("\n\n\nEnter the request:\n\n\n")
    
    print(request)
    
    if request == "":
        continue
    
    if request.lower() == "exit":
        print("До свидания, сэр.")
        break
    
    if not "jarvis" in request.lower() and not "джарвис" in request.lower() and not "джаруис" in request.lower():
        continue
    
    answer = fast_router(request)
    if answer:
        if isinstance(answer, str):
            print(f"Результат быстрой команды: {answer}")
            speak(answer)
            conversation_history.append([
            {"role": "system", "content": f"Текущая дата и время: {datetime.datetime.now():%d.%m.%Y %H:%M}"},
            {"role": "user", "content": request},
            Message(role="assistant", content=answer),
            ])
            continue
        
    
    
    current_datetime = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    
    
    context = [{
        "role": "system",
        "content": f"Текущая дата и время: {current_datetime}"
    },]
    
    conversation_memory = build_conversation_memory(conversation_history=conversation_history)
    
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
    *conversation_memory,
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
            "num_ctx": 8192
        },
        keep_alive = -1
    )
    
    print("\n--- OLLAMA STATS ---")
    print("prompt_eval_count:", response.prompt_eval_count)
    print("eval_count:", response.eval_count)
    print("done_reason:", response.done_reason)
    print(
        "prompt_eval_sec:",
        round(response.prompt_eval_duration / 1_000_000_000, 2)
    )
    print(
        "eval_sec:",
        round(response.eval_duration / 1_000_000_000, 2)
    )
    
    print(f"\n\nПервый Qwen: {time.perf_counter() - start:.2f} сек.\n\n")
    
    context.append(response.message)
    count = 0

    while response.message.tool_calls and count < 5:

        for tool_call in response.message.tool_calls:
            if count >= 5:
                break
            
            tool_result = None
            try:
                function = tool_functions[tool_call.function.name]
                arguments = tool_call.function.arguments
                result = function(**arguments)
                
                if tool_call.function.name == "web_search":
                    print("\n--- WEB SEARCH RESULT ---")
                    print(result)

                                
                result = format_tool_result(result)
                
                tool_result = {
                    "role": "tool",
                    "tool_name": tool_call.function.name,
                    "content": result
                }
                
                if tool_call.function.name == "web_open":
                    tool_result["summary"] = create_summary(
                        summarizer=True,
                        summarize_content=result
                    )
                    tool_result["url"] = tool_call.function.arguments["url"]
                    
    
            except Exception as err:
                tool_result = {
                    "role": "tool",
                    "tool_name": tool_call.function.name,
                    "content": f"Ошибка при выполнении инструмента {tool_call.function.name}: {err}"
                }
                print(err)

            context.append(tool_result)

            print(f"Tool: {tool_call.function.name}")
            count += 1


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
            *conversation_memory,
            *context
        ]

        start = time.perf_counter()

        response = chat(
            model="qwen3.5:4B",
            messages=messages,
            tools=tools,
            think=False,
            options={
                "num_predict": -1,
                "num_ctx": 8192
            },
            keep_alive = -1
        )
        
        print("\n--- OLLAMA STATS ---")
        print("prompt_eval_count:", response.prompt_eval_count)
        print("eval_count:", response.eval_count)
        print("done_reason:", response.done_reason)
        print(
            "prompt_eval_sec:",
            round(response.prompt_eval_duration / 1_000_000_000, 2)
        )
        print(
            "eval_sec:",
            round(response.eval_duration / 1_000_000_000, 2)
        )
        

        print(
            f"\n\nСледующий Qwen: "
            f"{time.perf_counter() - start:.2f} сек.\n\n"
        )

        context.append(response.message)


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
            *conversation_memory,
            *context
        ]

        start = time.perf_counter()

        response = chat(
            model="qwen3.5:4B",
            messages=messages,
            tools=[],
            think=False,
            options={
                "num_predict": -1,
                "num_ctx": 8192
            },
            keep_alive = -1
        )
        
        print("\n--- OLLAMA STATS ---")
        print("prompt_eval_count:", response.prompt_eval_count)
        print("eval_count:", response.eval_count)
        print("done_reason:", response.done_reason)
        print(
            "prompt_eval_sec:",
            round(response.prompt_eval_duration / 1_000_000_000, 2)
        )
        print(
            "eval_sec:",
            round(response.eval_duration / 1_000_000_000, 2)
        )
        
        
        context.append(response.message)
        

        print(
            f"\n\nФинальный Qwen после лимита: "
            f"{time.perf_counter() - start:.2f} сек.\n\n"
        )


    print(response.message.content)
    
    start = time.perf_counter()
    
    speak(response.message.content)
    
    print(
                f"\n\nОзвучка джарвиса: "
                f"{time.perf_counter() - start:.2f} сек.\n\n"
            )
    
    # print("\n--- MEMORY SIZE ---")
    
    # print("system_prompt:", len(system_prompt))
    # print("user_profile:", len(str(user_profile)))
    # print("short_memory:", len(short_memory))
    # print("conversation_memory:", len(str(conversation_memory)))
    # print("current_context:", len(str(context)))
    
    # print(
    # "TOTAL PROMPT CHARS:",
    # len(system_prompt)
    # + len(str(user_profile))
    # + len(str(short_memory))
    # + len(str(conversation_memory))
    # + len(str(context))
    # )

    for i, message in enumerate(conversation_memory):
        print(
            i,
            message.get("role"),
            message.get("tool_name"),
            len(str(message.get("content", "")))
        )
    
    # print("\n--- SUMMARY INPUT ---")
    # print("USER:", repr(request))
    # print("ASSISTANT:", repr(response.message.content))
    # print("OLD MEMORY:", repr(short_memory))
    
    conversation_history.append(context)
    
    # print("\n--- CONTEXT ---")
    # for item in context:
    #     print(type(item))
    #     print(item)
    #     print()
    
    
    if len(conversation_history) > 15:
        
        old_context = conversation_history[0]

        user_request = old_context[1]["content"]
        assistant_response = old_context[-1].content

        summary = create_summary(
            assistant_response=assistant_response,
            user_request=user_request,
        )

        conversation_history.pop(0)
        
        if summary:
            short_term_history.append(summary)

        if len(short_term_history) > 40:
            short_term_history.pop(0)
        
        
    # cout += 1