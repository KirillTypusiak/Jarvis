from ddgs import DDGS

def web_search(query: str, max_results: int = 5):
    if not query or not query.strip():
        return "query не может быть пустым"
    
    for attempt in range(4):
        try:

            results = DDGS().text(
                query.strip(),
                # region = "ua-uk",
                max_results=max_results,
                backend="auto"
            )
            
            formatted_results = []

            for result in results:
                formatted_results.append({
                    "title": (result.get("title") or "")[:100],
                    "url": result.get("href"),
                    "snippet": (result.get("body") or "")[:200]
                })
            
            filtered_results = []
            for element in formatted_results:
                if element["url"]:
                    filtered_results.append(element)
            
            if len(filtered_results) == 0:
                continue
                    
            return filtered_results
        except Exception as err:
            print(f"Попытка {attempt + 1}:{type(err).__name__, repr(err)}: {err!r}")
            
    return "Ошибка поиска: не удалось получить результаты после четырех попыток."

# print(web_search("бензопила купить"))