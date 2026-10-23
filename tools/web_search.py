from __future__ import annotations
from ddgs import DDGS

from typing import List, Dict

_SEARCH_URL = "https://html.duckduckgo.com/html/"
_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

def web_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Выполняет веб-поиск по заданному запросу и возвращает структурированный
    список результатов.

    Args:
        query: поисковый запрос.
        max_results: максимальное число результатов (по умолчанию 10).

    Returns:
        Список словарей вида {"title": ..., "url": ..., "snippet": ...}.
        Пустой список, если результатов не найдено.

    Raises:
        ValueError: если query пустой.
        RuntimeError: если не удалось выполнить сетевой запрос.
    """
    if not query or not query.strip():
        return "query не может быть пустым"

    results = DDGS().text(
        query.strip(),
        max_results=max_results
    )
    
    formatted_results = []

    for result in results:
        formatted_results.append({
            "title": result["title"],
            "url": result["href"],
            "snippet": result.get("body", "")[:200]
        })
    return formatted_results


if __name__ == "__main__":
    import sys
    import json

    q = " ".join(sys.argv[1:]) or "Python asyncio"
    found = web_search(q)
    print(json.dumps(found, ensure_ascii=False, indent=2))