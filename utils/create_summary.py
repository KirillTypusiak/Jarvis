from ollama import chat

def create_summary(user_request=None, assistant_response=None, summarizer=None, summarize_content=None):
    print("CREATE SUMMARY CALLED")
    if summarizer:
        if summarizer and not summarize_content:
            return
        system_prompt = """
        Ты сжимаешь страницу из интернета в очень краткое содержание.
        
        Используй только SUMMARIZE_CONTENT.
        Сохраняй только наиболее важную информацию, максимально сжимая текст без потери существенного смысла.
        Не добавляй новые факты и не делай предположений.
        Верни только:
            - краткую запись памяти максимум в 3 предложениях;
        """
        
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"""
                Контент страницы: {summarize_content}.
                Сформируй краткое summery учитывая ВСЕ правила из данного текста"""
            }
        ]
        
        summary = chat(
            model="qwen3.5:4B",
            messages = messages,
            think=False,
            options={
                "num_predict": 250,
            }
        )
        
        return summary.message.content
    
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

