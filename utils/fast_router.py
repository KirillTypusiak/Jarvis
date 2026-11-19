import datetime
import re
from rapidfuzz.fuzz import ratio
from tools.mac_control import quit_app, open_window, open_app, close_window, fullscreen_app, focus_app, set_volume
from tools.open_url import open_url

APP_ALIASES = {
    "сафари" : "Safari",
    "safari" : "Safari",
    "зум" : "Zoom",
    "zoom" : "Zoom",
    "хром" : "Google Chrome",
    "chrome" : "Google Chrome",
    "стим" : "Steam",
    "steam" : "Steam",
    "чат" : "ChatGPT",
    "chatgpt" : "ChatGPT",
    "вайбер" : "Viber",
    "viber" : "Viber",
    "роблокс" : "Roblox",
    "roblox" : "Roblox",
    "телеграм" : "Telegram",
    "telegram" : "Telegram",
    "вс код" : "Visual Studio Code",
    "vs code" : "Visual Studio Code",
    "стор" : "App Store",
    "app store" : "App Store",
    "дискорд" : "Discord",
    "discord" : "Discord",
}

COMMANDS = {
    "закрой полностью" : quit_app,
    "открой окно" : open_window,
    "открой" : open_app,
    "запусти" : open_app,
    "закрой окно" : close_window,
    "заверши" : quit_app,
    "перекинь меня в" : focus_app,
    "перебрось меня в" : focus_app,
    "раскрой" : fullscreen_app,
    "разверни" : fullscreen_app,
}

VOLUME_COMMANDS = {
    "выключи звук": "mute",
    "включи звук": "unmute",
    "увеличь громкость": "up",
    "сделай громче": "up",
    "сделай тише": "down",
    "уменьши громкость": "down",
    "поставь громкость на": "set",
    "сделай звук на": "set",
    "поставь звук на": "set",
}

URL_ALIASES = {
    "youtube": "https://www.youtube.com/",
    "ютуб": "https://www.youtube.com/",
    "quizlet": "https://quizlet.com/latest",
    "квизлет": "https://quizlet.com/latest",
    "github": "https://github.com/",
    "гитхаб": "https://github.com/",
    "youtube music": "https://music.youtube.com/",
    "ютуб музыка": "https://music.youtube.com/",
    "музыка": "https://music.youtube.com/",
    "translater": "https://www.deepl.com/en?tab=translate-text",
    "переводчик": "https://www.deepl.com/en?tab=translate-text",
    "classroom": "https://classroom.google.com/u/0/h/st?hl=ru",
    "класрум": "https://classroom.google.com/u/0/h/st?hl=ru",
    "claude": "https://claude.ai/new",
    "клод": "https://claude.ai/new",
}

TIME_PHRASES = {"сколько времени", "который час"}

FORBIDDEN = {"папку", "файл", "каталог", "проект", "и", "потом", "затем", "после", "его", "ее", "это"}

URL_COMMANDS = {"открой сайт", "зайди на", "открой", "запусти сайт"}

def handle_url(phrase: str):
    command_found = False
    best_ratio = 0
    url = None
    phrase = phrase.strip(",.!?").lower()
    for command in sorted(URL_COMMANDS, key=len, reverse=True):
        if phrase.startswith(command + " "):
            phrase = phrase[len(command):].strip()
            command_found = True
            break
    if not command_found:
        return None
    for url_key, url_value in URL_ALIASES.items():
        chance = ratio(phrase, url_key)
        if chance > best_ratio:
            best_ratio = chance
            url = url_value
    if best_ratio < 85:
        return None
    try:
        return open_url(url)
    except Exception as err:
        print(f"Ошибка в быстрйо команде при открытии сайта: {err}")
        return f"Ошибка в быстрйо команде при открытии сайта: {err}"
    

def handle_volume(phrase):
    mode = None
    clean_phrase = re.sub(r"\s+\d+%?", "", phrase).strip()
    best_ratio = 0
    for volume_key, volume_value in VOLUME_COMMANDS.items():
        chance = ratio(clean_phrase ,volume_key)
        if chance > best_ratio:
            best_ratio = chance
            mode = volume_value
    print(f"VOLUME DEBUG: phrase={phrase!r}, clean={clean_phrase!r}, mode={mode}, ratio={best_ratio}")
    if best_ratio < 85:
        return None
    match = re.search(r"\d+", phrase)
    level = int(match.group()) if match else None
    if mode == "set" and level is None:
        return None
    try:
        if level is not None:
            return set_volume(action=mode, level=level)
        else:
            return set_volume(action=mode)
    except Exception as err:
        print(f"Ошибка при смене звука: {err}")
        return f"Ошибка при смене звука: {err}"

def fast_router(text: str) -> str|None:
    phrase = ""
    try:
        words = []
        for word in text.lower().replace("ё", "е").split():
            word = word.strip(" ,.!?")
            if word and word not in ("джарвис", "jarvis"):
                words.append(word)
        
        if set(words) & FORBIDDEN:
            return None

        phrase = " ".join(words)
        
        if any(ratio(phrase, key) >= 85 for key in TIME_PHRASES):
            return f"Сейчас {datetime.datetime.now():%H:%M}, сэр."
        
        volume_result = handle_volume(phrase)
        if volume_result is not None:
            return volume_result
        
        url_result = handle_url(phrase)
        if url_result is not None:
            return url_result
        
        for command in sorted(COMMANDS, key=len, reverse=True):
            if phrase.startswith(command + " "):
                rest = phrase[len(command):].strip()
                app = APP_ALIASES.get(rest)
                if app is None:
                    best_ratio = 0
                    best_key = None
                    for key in APP_ALIASES.keys():
                        chance = ratio(key, rest)
                        if chance > best_ratio:
                            best_ratio = chance
                            best_key = key
                    if best_ratio >= 85:
                        app = APP_ALIASES[best_key]
                    else:
                        continue
                try:
                    return COMMANDS[command](app)
                except Exception as err:
                    print(f"Ошибка выполнения команды {command}: {err}")
                    return f"Сэр, не удалось выполнить команду для {app}."
    except Exception as err:
        print(f"В fast_router произошла ошибка: {err}")
        return None
    