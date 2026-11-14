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
    elif isinstance(content, dict) and content.get("status") == "selection_required":
        return content["message"]
    else:
        return content