import subprocess
from utils.app_id_resolver import resolve_app
import time

OPENED = "{app} открыт."
QUIT = "{app} завершён."
FOCUSED = "Теперь вы в {app}."
FULLSCREENED = "Приложение {app} раскрыто."
WINDOW_OPENED = "Окно {app} открыто."
WINDOW_CLOSED = "Окно {app} закрыто."

FAIL_OPEN = "Не удалось открыть {app}."
FAIL_QUIT = "Не удалось завершить {app}."
FAIL_FOCUS = "Не удалось перевести вас в {app}."
FAIL_FULLSCREEN = "Не удалось раскрыть {app}."
FAIL_WINDOW_OPEN = "Не удалось открыть окно {app}."
FAIL_WINDOW_CLOSE = "Не удалось закрыть окно {app}."

PREWARM_TEMPLATES = [OPENED, QUIT, FOCUSED, FULLSCREENED, WINDOW_OPENED, WINDOW_CLOSED]

def open_app(app_name):
    app_id = resolve_app(app_name=app_name)
    
    subprocess.run(
            ["open", "-b", app_id],
            check=True
        )
        
    script = '''
        delay 0.5

        tell application "System Events"
            set p to first application process whose frontmost is true

            if (count of windows of p) = 0 then
                return "no_windows"
            end if
            try
                if value of attribute "AXMinimized" of window 1 of p then
                    set value of attribute "AXMinimized" of window 1 of p to false
                end if
            end try

            return "success"
        end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )
    
    if result.returncode != 0:
        print(f"Ошибка открытия приложения: {result.stderr.strip()}")
        return FAIL_OPEN.format(app=app_name)
    elif result.stdout.strip() == "no_windows":
        open_window(app_name)
        return OPENED.format(app=app_name)
    elif result.stdout.strip() == "success":
        fullscreen_app(app_name)
        return OPENED.format(app=app_name)

    return FAIL_OPEN.format(app=app_name)
    
def quit_app(app_name):
    app_id = resolve_app(app_name=app_name)
    result = subprocess.run(
            ["osascript", "-e", f'tell application id "{app_id}" to quit'],
            capture_output=True,
            text=True
        )
    if result.returncode == 0:
        return QUIT.format(app=app_name)
    else:
        print(f"Ошибка при завершении приложения: {result.stderr.strip()}")
        return FAIL_QUIT.format(app=app_name)


def focus_app(app_name):
    app_id = resolve_app(app_name=app_name)

    script = f'''
        tell application id "{app_id}" to activate

        delay 0.5

        tell application "System Events"
            set p to first application process whose frontmost is true

            if (count of windows of p) = 0 then
                return "no_windows"
            end if

            if value of attribute "AXMinimized" of window 1 of p then
                set value of attribute "AXMinimized" of window 1 of p to false
            end if

            return "success"
        end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"Ошибка: {result.stderr.strip()}")
        print(
            f"[focus_app] "
            f"returncode={result.returncode}, "
            f"stdout={result.stdout!r}, "
            f"stderr={result.stderr!r}"
        )
        return FAIL_FOCUS.format(app=app_name)

    return FOCUSED.format(app=app_name)


def fullscreen_app(app_name):
    app_id = resolve_app(app_name=app_name)

    script = f'''
        tell application id "{app_id}" to activate

        delay 0.5

        tell application "System Events"
            set p to first application process whose frontmost is true

            if (count of windows of p) = 0 then
                return "no_windows"
            end if

            try
                if value of attribute "AXFullScreen" of window 1 of p then
                    return "already_fullscreen"
                end if
            on error errMsg
                return "fullscreen_check_error: " & errMsg
            end try

            set elementsList to entire contents of window 1 of p

            repeat with currentElement in elementsList
                try
                    if subrole of currentElement is "AXFullScreenButton" then
                        click currentElement
                        return "success"
                    end if
                end try
            end repeat

            return "fullscreen_button_not_found"
        end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
    )

    status = result.stdout.strip()

    if result.returncode != 0:
        print(f"Ошибка AppleScript: {result.stderr.strip()}")
        return FAIL_FULLSCREEN.format(app=app_name)

    if status == "fullscreen_button_not_found":
        return FAIL_FULLSCREEN.format(app=app_name)

    if status == "no_windows":
        return "no_windows"

    if status in ("success", "already_fullscreen"):
        return FULLSCREENED.format(app=app_name)

    print(f"Неизвестный статус fullscreen: {status!r}")
    return FAIL_FULLSCREEN.format(app=app_name)

def open_window(app_name):
    app_id = resolve_app(app_name=app_name)

    result = subprocess.run(
        ["open", "-jgb", app_id],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"Ошибка: {result.stderr.strip()}")
        print(
            f"[open_window] "
            f"returncode={result.returncode}, "
            f"stdout={result.stdout!r}, "
            f"stderr={result.stderr!r}"
        )
        return FAIL_WINDOW_OPEN.format(app=app_name)

    time.sleep(0.8)
    
    fullscreen_app(app_name)
    return WINDOW_OPENED.format(app=app_name)


def close_window(app_name):
    app_id = resolve_app(app_name=app_name)

    script = f'''
        tell application id "{app_id}" to activate

        delay 0.5

        tell application "System Events"
            set p to first application process whose frontmost is true

            if (count of windows of p) = 0 then
                return "no_windows"
            end if

            set elementsList to entire contents of window 1 of p

            repeat with currentElement in elementsList
                try
                    if subrole of currentElement is "AXCloseButton" then
                        click currentElement
                        return "success"
                    end if
                end try
            end repeat

            return "close_button_not_found"
        end tell
    '''

    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode == 0 and result.stdout.strip() == "success":
        return WINDOW_CLOSED.format(app=app_name)
    else:
        print(f"Ошибка при закрытии окна: {result.stderr.strip()}")
        return FAIL_WINDOW_CLOSE.format(app=app_name)
    
def set_volume(action: str, level:int | None=10):
    try:
        if action.lower() == "set":
            volume_requested = max(0, min(100, level))
            subprocess.run(["osascript", "-e", f"set volume output volume {volume_requested}"], check=True)
        
        elif action.lower() == "up":
            current_volume = subprocess.run(
                ["osascript", "-e", "get output volume of (get volume settings)"],
                check=True,
                capture_output=True,
                text=True)
            volume_requested = int(current_volume.stdout.strip()) + level
            volume_requested = max(0, min(100, volume_requested))
            subprocess.run(["osascript", "-e", f"set volume output volume {volume_requested}"], check=True)
            
        elif action.lower() == "down":
            current_volume = subprocess.run(
                ["osascript", "-e", "get output volume of (get volume settings)"],
                check=True,
                capture_output=True,
                text=True)
            volume_requested = int(current_volume.stdout.strip()) - level
            volume_requested = max(0, min(100, volume_requested))
            subprocess.run(["osascript", "-e", f"set volume output volume {volume_requested}"], check=True)
            
        elif action.lower() == "mute":
            subprocess.run(["osascript", "-e", "set volume output muted true"], check=True)
            
        elif action.lower() == "unmute":
            subprocess.run(["osascript", "-e", "set volume output muted false"], check=True)
            
        else:
            print(f"Команда {action} не валидная")
            return f"Команда {action} не валидная"
    
    except Exception as err:
        print(f"Ошибка при изменении звука: {err}")
        return f"Ошибка при изменении звука: {err}"

    print("Звук успешно изменен")
    return "Звук успешно изменен"

