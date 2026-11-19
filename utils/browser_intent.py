

def is_browser_intent(request: str):
    request = request.lower()
    browser_intent = (
        any(word in request for word in
            ("открой", "открыть", "откройте", "открывай"))
        and any(word in request for word in
            ("сайт", "страниц", "раздел", "вкладк", "в браузер", "ссылк"))
    )

    if "https://" in request or "http://" in request:
        return True

    return browser_intent