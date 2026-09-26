from ollama import chat

def create_summary(user_request, assistant_response):
    
    system_prompt = """
    Ты создаёшь краткую запись для долгосрочной памяти.

    Используй только USER REQUEST и ASSISTANT RESPONSE.
    Сохраняй только информацию, которая может быть полезна в будущих разговорах.
    Не сохраняй приветствия, благодарности, прощания, обычный разговор, вопросы о состоянии JARVIS и временные факты.
    Не добавляй новые факты и не делай предположений.
    Не пересказывай разговор и не описывай действия пользователя или JARVIS.

    Верни только:
    - краткую запись памяти максимум в 1–2 предложениях;
    - или пустую строку "", если сохранять нечего.

    Если сохранять нечего, верни только "" без объяснений.
    """
    
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": f"""
            Запрос пользователя: {user_request}
            Ответ Джарвиса: {assistant_response}
            Сформируй краткое summery учитывая ВСЕ правила из данного текста"""
        }
    ]
    
    summary = chat(
        model="qwen3.5:4B",
        messages = messages,
        think=False,
        options={
            "num_predict": 80,
        }
    )
    
    # print(f"CREATE SUMMARY RAW: {summary}")
    # print(f"CREATE SUMMARY CONTENT: {summary.message.content}")
    return summary.message.content