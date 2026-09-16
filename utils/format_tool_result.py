def format_tool_result(content):
    if content == []:
        return "по этому результатов не найдено"
    elif isinstance(content, list):
        parts = []
        for result in content:
            parts.append(
                f"""название: {result["title"]}
                    источник: {result["url"]}
                    результат: {result["snippet"]}"""
            )
        return "\n\n".join(parts)
    else:
        return content