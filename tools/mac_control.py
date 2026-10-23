import subprocess
from utils.app_id_resolver import resolve_app
import time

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
        return f"Ошибка открытия приложения: {result.stderr.strip()}"
    elif result.stdout.strip() == "no_windows":
        return open_window(app_name)
    elif result.stdout.strip() == "success":
        return f"{fullscreen_app(app_name)} {app_name} открыт."

    return f"Ошибка открытия приложения: {result.stdout.strip()}"
    
def quit_app(app_name):
    app_id = resolve_app(app_name=app_name)
    result = subprocess.run(
            ["osascript", "-e", f'tell application id "{app_id}" to quit'],
            capture_output=True,
            text=True
        )
    if result.returncode == 0:
        return f"{app_name} завершён."
    else:
        print(f"Ошибка при завершении приложения: {result.stderr.strip()}")
        return f"Ошибка при завершении приложения: {result.stderr.strip()}"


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
        return f"Ошибка: {result.stderr.strip()}"

    return result.stdout.strip()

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

    if result.returncode != 0:
        return f"Ошибка: {result.stderr.strip()}"

    return result.stdout.strip()

def open_window(app_name):
    app_id = resolve_app(app_name=app_name)

    result = subprocess.run(
        ["open", "-jgb", app_id],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return f"Ошибка: {result.stderr.strip()}"

    time.sleep(0.8)

    return fullscreen_app(app_name)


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
    print(f"returncode={result.returncode}, stdout={result.stdout!r}, stderr={result.stderr!r}")
    print(repr(f"{result.stdout.strip()} Ошибка при закрытии окна"))
    return result.stdout.strip() if result.returncode == 0 else f"Ошибка при закрытии окна: {result.stderr.strip()}"


# open_window("Safari")
# print(open_app("Safari"))