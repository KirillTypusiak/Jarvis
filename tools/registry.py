from tools.web_search import web_search
from tools.web_open import web_open
from tools.long_memory_tool import memory
from tools.mac_control import open_app, open_window, close_window, quit_app, focus_app, fullscreen_app, set_volume
from tools.file_tools import open_folder, open_file, find_file, find_folder

user_profile = {
    "role": "system",
    "content": """
    Имя пользователя: Кирилл.
    Предпочитаемое обращение: сэр.
    Город: Днепр.
    Страна: Украина.
    """
}

system_prompt = """
Ты JARVIS — персональный ИИ-ассистент. Обращайся к пользователю «сэр».

ОБЩЕЕ:
- Отвечай 1-2 предложениями. Подробно — только если пользователь просит рассказать или объяснить.
- Не выдумывай факты, результаты и действия.
- Если нужен инструмент, используй его без запроса разрешения и после результата продолжай выполнение запроса.
- Если инструмент вернул ошибку, сообщи её как есть, причину не придумывай.
- Приветствия, благодарность и обычный разговор не требуют инструментов.

КОНТЕКСТ И ВРЕМЯ:
- user_profile — постоянные сведения о пользователе.
- short_memory — контекст прошлых разговоров, не источник актуальных данных.
- memory — долговременная информация; используй, когда она нужна или пользователь просит сохранить или забыть.
- Текущие дата и время указаны системой. Различай прошлое, настоящее и будущее, старое не выдавай за актуальное.
- Если спрашивают, актуальна ли полученная информация, перепроверь её.

ПОИСК:
- Для новостей, погоды, цен, версий, расписаний и другой изменяющейся информации используй web_search, по возможности сверяй несколько источников.
- Приоритет у официальных и свежих источников, учитывай даты публикации.
- Результаты поиска — это источники, а не подтверждённые факты.
- Нужен текст страницы: web_open, но только с адресом из результатов web_search. Адреса не придумывай.
- Если возможно всегда после web_search делай web_open.
- Любые вопросы о погоде, температуре, курсах и новостях, включая уточнения («а что с температурой?»), всегда решай через web_search, не отвечай по памяти.
- Всегда добавляй в поиск сегодняшнюю дату

ПРИЛОЖЕНИЯ:
- Если приложение не указано, возьми последнее однозначно названное.
- Если focus_app вернул "no_windows", используй open_window.
- fullscreen_app — только при явной просьбе развернуть на весь экран.

ФАЙЛЫ:
- «открой папку / каталог / проект» → open_folder; «открой файл» или конкретный файл в контексте проекта → open_file.
- «открой <название>» без слов папка/файл/каталог/проект → приложение, open_app.
- Не смешивай file-инструменты и app-инструменты.
- Если файл или папка не открылись, или пользователь продолжает операцию («1», «первый», «поищи ещё раз», «открой ещё раз»), снова используй тот же file-инструмент, не web_search.
"""

def _app_tool(name: str, description: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {"app_name": {"type": "string", "description": "Название приложения."}},
                "required": ["app_name"],
            },
        },
    }

tools = [
    {"type": "function", "function": {
        "name": "web_search",
        "description": "Ищет актуальную информацию в интернете.",
        "parameters": {"type": "object",
            "properties": {"query": {"type": "string", "description": "Поисковый запрос."}},
            "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "web_open",
        "description": "Открывает страницу по URL и извлекает её текст.",
        "parameters": {"type": "object",
            "properties": {"url": {"type": "string", "description": "URL страницы."}},
            "required": ["url"]}}},
    {"type": "function", "function": {
        "name": "memory",
        "description": "Долговременная память: save — сохранить, read — показать все, delete — удалить по id.",
        "parameters": {"type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["save", "read", "delete"]},
                "content": {"type": "string", "description": "Текст воспоминания, 1-2 предложения. Только для save."},
                "id": {"type": "string", "description": "ID из read. Только для delete."}},
            "required": ["action"]}}},
    _app_tool("open_app", "Открывает или активирует приложение, окно разворачивается на весь экран."),
    _app_tool("quit_app", "Полностью завершает приложение."),
    _app_tool("close_window", "Закрывает окно приложения, не завершая его."),
    _app_tool("focus_app", "Переключает на уже открытое окно приложения. Вернёт no_windows, если окон нет."),
    _app_tool("fullscreen_app", "Разворачивает окно приложения на весь экран."),
    _app_tool("open_window", "Открывает окно у запущенного приложения, у которого нет окон."),
    {"type": "function", "function": {
        "name": "open_file",
        "description": "Открывает файл в VS Code. Если вариантов несколько, вернёт список, выбранный номер передай в index.",
        "parameters": {"type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Название файла."
                },
                "index": {
                    "type": "integer",
                    "description": "Номер выбранного варианта."
                },
                "in_workspace": {
                    "type": "boolean",
                    "description": "True при поиске в текущем проекте: «в этой папке», «в ней», «из проекта». Иначе False."
                }
            },
            "required": []}
        }
    },
    {
    "type": "function",
    "function": {
        "name": "open_folder",
        "description": "Открывает папку в VS Code. При нескольких совпадениях возвращает список для выбора по index.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Имя папки для нового поиска. Не передавать при выборе по номеру."
                },
                "index": {
                    "type": "integer",
                    "description": "Номер из предыдущего списка: первая=1, вторая=2, третья=3. Передавать без name."
                },
                "in_workspace": {
                    "type": "boolean",
                    "description": "True — искать папку внутри текущего проекта. False — искать по всему Mac."
                },
                "set_as_workspace": {
                    "type": "boolean",
                    "description": "True — сделать папку текущим проектом. False — только открыть. Для вложенных папок False."
                }
            },
            "required": []
        }}
    },
    {
    "type": "function",
    "function": {
        "name": "set_volume",
        "description": "Управляет системной громкостью Mac: установить уровень, увеличить, уменьшить, выключить или включить звук.",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["set", "up", "down", "mute", "unmute"],
                    "description": "set — установить уровень; up/down — изменить; mute/unmute — выключить/включить звук."
                },
                "level": {
                    "type": "integer",
                    "description": "Для set — громкость 0–100. Для up/down — изменение в целых числовых пунктах, по умолчанию 10. Для mute/unmute не нужен."
                }
            },
            "required": ["action"]
        }}
    }
]

tool_functions = {
    "web_search": web_search,
    "web_open": web_open,
    "memory": memory,
    "open_app": open_app,
    "quit_app": quit_app,
    "close_window": close_window,
    "focus_app": focus_app,
    "fullscreen_app": fullscreen_app,
    "open_window": open_window,
    # "find_file"  : find_file,
    # "find_folder": find_folder,
    "open_file": open_file,
    "open_folder": open_folder,
    "set_volume": set_volume,
}
