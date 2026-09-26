from __future__ import annotations
from ddgs import DDGS

from typing import List, Dict

_SEARCH_URL = "https://html.duckduckgo.com/html/"
_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
_TIMEOUT = 10  # секунд
_MAX_RETRIES = 2


# def _clean_url(raw_href: str) -> str:
#     """DuckDuckGo оборачивает ссылки в редирект вида /l/?uddg=<encoded_url>."""
#     if raw_href.startswith("//duckduckgo.com/l/") or raw_href.startswith("/l/"):
#         parsed = urllib.parse.urlparse(raw_href)
#         qs = urllib.parse.parse_qs(parsed.query)
#         if "uddg" in qs:
#             return urllib.parse.unquote(qs["uddg"][0])
#     return raw_href


# def _fetch_html(query: str) -> str:
#     params = {"q": query}
#     headers = {"User-Agent": _USER_AGENT}

#     last_error: Exception | None = None
#     for attempt in range(_MAX_RETRIES + 1):
#         try:
#             response = requests.get(
#                 _SEARCH_URL, params=params, headers=headers, timeout=_TIMEOUT
#             )
#             response.raise_for_status()
            
#             print("STATUS:", response.status_code)
#             print("URL:", response.url)
#             print("HTML LENGTH:", len(response.text))
#             print(response.text[:500])
            
#             return response.text
#         except requests.RequestException as exc:
#             last_error = exc
#             time.sleep(0.5 * (attempt + 1))

#     raise RuntimeError(f"Не удалось получить результаты поиска: {last_error}")


# def _parse_results(html: str, max_results: int) -> List[Dict[str, str]]:
#     soup = BeautifulSoup(html, "html.parser")
    
#     print("RESULT BLOCKS:", len(soup.select("div.result")))
    
#     results: List[Dict[str, str]] = []

#     for block in soup.select("div.result"):
#         title_tag = block.select_one("a.result__a")
#         snippet_tag = block.select_one("a.result__snippet") or block.select_one(
#             "div.result__snippet"
#         )

#         if not title_tag:
#             continue

#         title = title_tag.get_text(strip=True)
#         url = _clean_url(title_tag.get("href", ""))
#         snippet = snippet_tag.get_text(strip=True) if snippet_tag else ""

#         if not url:
#             continue

#         results.append({"title": title, "url": url, "snippet": snippet})

#         if len(results) >= max_results:
#             break
    
#     print("PARSED RESULTS:", results)

#     return results


def web_search(query: str, max_results: int = 10) -> List[Dict[str, str]]:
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
        raise ValueError("query не может быть пустым")

    results = DDGS().text(
        query.strip(),
        max_results=max_results
    )
    
    formatted_results = []

    for result in results:
        formatted_results.append({
            "title": result["title"],
            "url": result["href"],
            "snippet": result["body"]
        })
    return formatted_results


if __name__ == "__main__":
    import sys
    import json

    q = " ".join(sys.argv[1:]) or "Python asyncio"
    found = web_search(q)
    print(json.dumps(found, ensure_ascii=False, indent=2))