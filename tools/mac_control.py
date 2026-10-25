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
            ["osascript", "-e", f'tell application id "{app_id}" to activate'],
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

    if result.returncode != 0 or result.stdout.strip() != "success" and result.stdout.strip() != "already_fullscreen":
        print(f"Ошибка: {result.stderr.strip()}")
        return FAIL_FULLSCREEN.format(app=app_name)

    return FULLSCREENED.format(app=app_name)

def open_window(app_name):
    app_id = resolve_app(app_name=app_name)

    result = subprocess.run(
        ["open", "-jgb", app_id],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"Ошибка: {result.stderr.strip()}")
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


# open_window("Safari")
# print(open_app("Safari"))