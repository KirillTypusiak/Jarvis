import datetime
from tools.mac_control import quit_app, open_window, open_app, close_window, fullscreen_app, focus_app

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

TIME_PHRASES = {"сколько времени", "который час"}

FORBIDDEN = {"папку", "файл", "каталог", "проект", "и", "потом", "затем", "после", "его", "ее", "это"}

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
        
        if phrase in TIME_PHRASES:
            return f"Сейчас {datetime.datetime.now():%H:%M}, сэр."
        
        for command in sorted(COMMANDS, key=len, reverse=True):
            if phrase.startswith(command + " "):
                rest = phrase[len(command):].strip()
                app = APP_ALIASES.get(rest)
                if app is None:
                    return None
                return COMMANDS[command](app)
    
        return None
    except Exception as err:
        print(f"В fast_router произошла ошибка: {err}")
        return None
    