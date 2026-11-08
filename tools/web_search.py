from ddgs import DDGS

def web_search(query: str, max_results: int = 5):
    if not query or not query.strip():
        return "query не может быть пустым"

    results = DDGS().text(
        query.strip(),
        # region = "ua-uk",
        max_results=max_results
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
        return "Результатов не найдено"
            
    return filtered_results


#     import sys
#     import json

#     q = " ".join(sys.argv[1:]) or "Python asyncio"
#     found = web_search(q)
#     print(json.dumps(found, ensure_ascii=False, indent=2))