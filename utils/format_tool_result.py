def format_tool_result(content):
    if isinstance(content, list):
        return f"""название: {content[0]["title"]}
                    источник: {content[0]["url"]}
                    результат: {content[0]["snippet"]}
                """
    elif content == []:
        return "по этому результатов не найдено"
    else:
        return content