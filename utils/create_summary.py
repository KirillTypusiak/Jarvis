from ollama import chat

def create_summary(user_request, assistant_response, short_memory):
    
    system_prompt = """
    Ты НЕ отвечаешь пользователю.
    Ты НЕ продолжаешь диалог.
    Ты только создаёшь запись памяти.

    Используй ТОЛЬКО информацию из USER REQUEST и ASSISTANT RESPONSE.
    Не добавляй никаких новых фактов.
    Не делай предположений.
    Не отвечай на вопрос пользователя.
    Верни только краткое резюме, максимум 1–2 предложения.
    Если сохранять нечего, верни пустую строку.
    """
    
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": f"""
            Предидущая память: {short_memory}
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