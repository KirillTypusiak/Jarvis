from llm.models import Message
from llm.manager import ModelManager
import re
from tools.registry import tools
from tools.mac_control import PREWARM_TEMPLATES
from tools.executor import execute_tool_call
from utils.conversation_memory import build_conversation_memory
from utils.create_summary import create_summary
from utils.stats import print_stats
from utils.unload_model import unload_model
from utils.browser_intent import is_browser_intent
import time
import datetime
from voice.microphone import start_microphone
from voice.speaker import speak, prewarm
from utils.fast_router import fast_router, APP_ALIASES
import threading
from utils.build_message import build_messages
from rapidfuzz.fuzz import ratio
from utils.starter import load_model
from voice.user_verification import load_speaker_model, load_voice_profile

model_manager = ModelManager()

conversation_history = []
short_term_history = []
LIMIT_MESSAGE = 'Достигнут максимальный лимит вызовов инструментов.\nБольше не вызывай инструменты.\nИспользуй всю уже полученную информацию и сформируй окончательный ответ пользователю.'
MAX_TOOL_CALLS = 5
is_name_correct = False
RECOGNIZER = load_model()
EXTRACTOR = load_speaker_model()
VOICE_PROFILE = load_voice_profile()

trusted_urls = set()
phrases = [tool.format(app=app) for tool in PREWARM_TEMPLATES for app in set(APP_ALIASES.values())]
threading.Thread(target=prewarm, args=(phrases,), daemon=True).start()

try:
    while True:
        # request = start_microphone(recognizer=RECOGNIZER, extractor=EXTRACTOR, voice_profile=VOICE_PROFILE)
        request = input("\n\n\nEnter the request:\n\n\n")
        
        print(request)
        
        if not request.strip():
            continue
        
        if request.lower() == "Помолчи":
            print("До свидания, сэр.")
            break
        
        name_check = request.lower().split()
        is_name_correct = False
        index = None
        for index_name, element in enumerate(name_check):
            element = element.strip(".,!?")
            if ratio("джарвис", element) >= 70 or ratio("jarvis", element) >= 70:
                is_name_correct = True
                index = index_name
                break
        
        if not is_name_correct:
            continue
        
        request = " ".join(name_check[:index] + name_check[index + 1:])
        if not request.strip():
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
        
        messages = build_messages(short_memory, conversation_memory, context)
        
        
        print("Символов в messages:", sum(len(str(message)) for message in messages))
        
        available_tools = tools.copy()
        if is_browser_intent(request):
            for tool in tools:
                if tool["function"]["name"] == "web_open":
                    available_tools.remove(tool)
                    
        trusted_urls.update(re.findall(r'https?://[^\s<>"\']+', request))
        
        print(f"ПЕРВЫЙ ЧАТ: {[m["role"] if isinstance(m, dict) else m.role for m in messages]}")
        
        start = time.perf_counter()
        
        response = model_manager.chat(messages, available_tools, num_predict=512)
        if response is None:
            speak("Не удалось обработать ваш запрос, сэр.")
            continue
        
        print_stats(response, "Первый Qwen", started=start)
        
        context.append(response.message)
        count = 0
        
        waiting_for_selection = False
        selection_message = ""

        while response.message.tool_calls and count < MAX_TOOL_CALLS:

            for tool_call in response.message.tool_calls:
                if count >= MAX_TOOL_CALLS:
                    tool_result = {
                        "role": "tool",
                        "tool_name": tool_call.function.name,
                        "tool_call_id": tool_call.id,
                        "content": "Инструмент не выполнен: достигнут лимит вызовов."
                    }
                    
                elif waiting_for_selection:
                    tool_result = {
                        "role": "tool",
                        "tool_name": tool_call.function.name,
                        "tool_call_id": tool_call.id,
                        "content": "Инструмент не выполнен: ожидается выбор пользователя."
                    }
                
                else:
                    tool_result = execute_tool_call(tool_call, request, trusted_urls)
                    print(f"Tool: {tool_call.function.name}")
                    count += 1
                    if tool_result.get("selection_required"):
                        waiting_for_selection = True
                        selection_message = tool_result["content"]
                
                tool_result_copy = {
                    key: value
                    for key, value in tool_result.items()
                    if key != "selection_required"
                } 

                context.append(tool_result_copy)
                
                
            if waiting_for_selection:
                break
                
            if count >= MAX_TOOL_CALLS:
                break

            messages = build_messages(short_memory, conversation_memory, context,)
            
            print(f"ВТОРОЙ ЧАТ: {[m["role"] if isinstance(m, dict) else m.role for m in messages]}")

            start = time.perf_counter()

            response = model_manager.chat(messages, available_tools, num_predict = 1024)
            if response is None:
                break
            
            print_stats(response, "Следующий Qwen", started=start)

            context.append(response.message)
            
        if waiting_for_selection:
            print(selection_message)
            speak(f"Сэр, найдено несколько файлов. Выберите нужный номер.")
            context.append(Message(role="assistant", content=selection_message))
            conversation_history.append(context)
            if len(conversation_history) > 15:
                conversation_history.pop(0)
            continue
        
        if response is None:
            speak("Не удалось обработать ваш запрос, сэр.")
            continue

        if response.message.tool_calls and count >= MAX_TOOL_CALLS:

            messages = build_messages(
                    short_memory, 
                    conversation_memory, 
                    context, 
                    extra_system=LIMIT_MESSAGE)
            print(f"ТРЕТИЙ ЧАТ: {[m["role"] if isinstance(m, dict) else m.role for m in messages]}")
                
            start = time.perf_counter()
            
            response = model_manager.chat(messages, tools=[], num_predict=1024)
            
            if response is None:
                speak("Не удалось обработать ваш запрос, сэр.")
                continue

            print_stats(response, "Финальный Qwen после вызова", started = start)
            
            context.append(response.message)
        
        print(response.message.content)
        
        start = time.perf_counter()
        
        speak(response.message.content.strip() or "Не удалось получить ответ, сэр.")
        
        
        print(
            f"\n\nОзвучка джарвиса: "
            f"{time.perf_counter() - start:.2f} сек.\n\n"
        )
        
        time.sleep(0.4)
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
finally:
    unload_model()