import requests
import trafilatura
from bs4 import BeautifulSoup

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

    except requests.RequestException as error:
        return f"Не удалось открыть страницу: {error}"

    text = trafilatura.extract(
        content.text,
        include_comments=False,
        include_tables=False,
        include_links=False,
        include_images=False,
        favor_precision=True,
        favor_recall=False,
        deduplicate=True
    )

    if not text:
        return "Не удалось извлечь текст со страницы."

    clean_soup = BeautifulSoup(text, "html.parser")

    response = clean_soup.get_text(separator="\n")
    response = response.replace("¶", "")
    
    response = "\n".join(
        line.strip()
        for line in response.split("\n")
        if line.strip()
    )
    
    print(len(response))
    return response