import requests
import trafilatura

headers = {
    "User-Agent": "Mozilla/5.0"
}

def web_open(url):
    try:
        content = requests.get(
            url=url,
            headers=headers,
            timeout=10
        )
        content.raise_for_status()
        
    except requests.Timeout:
        return f"Страница не отвечает"
    except requests.ConnectionError:
        return f"Страница не отвечает"
    except requests.HTTPError as err:
        return f"Страница не отвечает (код: {err.response.status_code})"
    except requests.RequestException:
        return f"Страница не отвечает"
    
    if "text/html" not in content.headers.get("Content-Type", "").lower():
        return "Это не текстовая страница"

    text = trafilatura.extract(
        content.text,
        include_comments=False,
        include_tables=True,
        include_links=False,
        include_images=False,
        favor_precision=True,
        favor_recall=False,
        deduplicate=True
    )

    if not text:
        return "Не удалось извлечь текст со страницы."
    
    response = text.replace("¶", "")
    
    response = "\n".join(
        line.strip()
        for line in response.split("\n")
        if line.strip()
    )
    return response

# print(web_open("https://i-ua.tv/news"))
# print(web_open("https://sinoptik.ua/ru/pohoda/dnipro"))