from utils.format_tool_result import format_tool_result
from tools.registry import tool_functions

def execute_tool_call(tool_call):
    try:
        function = tool_functions[tool_call.function.name]
        arguments = tool_call.function.arguments
        print(f"Вызван инструмент: {tool_call.function.name} С аргументами: {tool_call.function.arguments}")
        result = function(**arguments)
        selection_required = (
            isinstance(result, dict)
            and result.get("status") == "selection_required"
        )
        
        if tool_call.function.name == "web_search":
            print("\n--- WEB SEARCH RESULT ---")
            print(result)

        web_search_titles = ""
        if isinstance(result, list):
            if tool_call.function.name == "web_search":
                results = [f"{item.get('title', '')} ({item.get('url', '')})" for item in result[:3]]
                web_search_titles = "; ".join(results)
                print(f"НОВЫЕ РЕЗУЛЬТАТЫ ПОИСКА: {web_search_titles}")
        
        result = format_tool_result(result)
        
        tool_result = {
            "role": "tool",
            "tool_name": tool_call.function.name,
            "content": result,
        }
        
        if tool_call.function.name == "web_open" and len(result) > 1500:
            tool_result["content"] = result[:1500].rsplit(".", 1)[0] + "."
        
        if tool_call.function.name == "web_search":
            tool_result["short"] = f"поиск {arguments.get('query', '')}: {web_search_titles}"
        
        if tool_call.function.name == "web_open":
            url = arguments.get("url", "")
            text = tool_result["content"]
            tool_result["short"] = f"{url}: {text[:250]}"
            
        if selection_required:
            tool_result["selection_required"] = True
        
        return tool_result
            

    except Exception as err:
        tool_result = {
            "role": "tool",
            "tool_name": tool_call.function.name,
            "content": f"Ошибка при выполнении инструмента {tool_call.function.name}: {err}"
        }
        print(err)
        return tool_result