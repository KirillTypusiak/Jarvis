import webbrowser
from urllib.parse import urlsplit

def open_url(url: str):
    if type(url) != str:
        return "Ссылка должна быть в виде строки"
    
    url = url.strip()
    
    if not url:
        return "Ошибка: пустая ссылка"
    
    if not url.startswith(("https://", "http://")):
        url = "https://" + url
    parsed = urlsplit(url)
    
    if not parsed.hostname or "." not in parsed.hostname:
        return "Некорректный адрес сайта"
    try:
        if webbrowser.open(url):
            return f"Ссылка {url} успешно открыта"
        else:
            return "Ошибка при открытии ссылки в браузере"
    except Exception as err:
        return f"Ошибка при открытии ссылки в браузере: {err}"
    
