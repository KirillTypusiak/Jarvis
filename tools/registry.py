from tools.web_search import web_search
from tools.web_open import web_open
from tools.long_memory_tool import memory
from tools.mac_control import open_app, open_window, close_window, quit_app, focus_app, fullscreen_app, set_volume
from tools.file_tools import open_folder, open_file
from tools.open_url import open_url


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

ПРАВИЛА ВЕБ-ИНСТРУМЕНТОВ:
- web_search — найти информацию или URL.
- web_open — прочитать содержимое страницы для анализа.
- open_url — открыть страницу в браузере пользователя.

ОПРЕДЕЛЕНИЕ ЦЕЛИ:
- Если пользователь просит «открой сайт», «зайди на сайт», «покажи страницу», «перейди на сайт» — конечная цель ОБЯЗАТЕЛЬНО open_url, даже если пользователь не уточнил «в моём браузере».
- Если нужная ссылка неизвестна, сначала используй web_search, затем open_url.
- При открытии сайта НИКОГДА не используй web_open вместо open_url.
- Если пользователь просит конкретный раздел сайта, открывай URL именно этого раздела, а не главную страницу или общий каталог.
- Если пользователь просит рассказать, объяснить, исследовать или сравнить информацию — используй web_search, затем web_open для проверки источников.
- Если пользователь просит только найти ссылку — используй web_search и сообщи URL без web_open и open_url.

ПРОВЕРКА ВЫПОЛНЕНИЯ:
- Не говори «я открыл сайт», пока open_url не вернул успешный результат.
- Не завершай запрос на открытие сайта после одного web_search. Продолжай до вызова open_url или сообщения о невозможности выполнить действие.
- Используй найденные ранее ссылки из контекста, если они точно соответствуют запросу.

ПРИЛОЖЕНИЯ:
- Если приложение не указано, возьми последнее однозначно названное.
- Если focus_app вернул "no_windows", используй open_window.
- fullscreen_app — только при явной просьбе развернуть на весь экран.

ФАЙЛЫ:
- «открой папку / каталог / проект» → open_folder; «открой файл» или конкретный файл в контексте проекта → open_file.
- Если пользователь явно просит открыть сайт, страницу или ссылку — open_url.
- Если пользователь просит открыть установленное приложение — open_app.
- Если название может обозначать и сайт, и приложение, используй контекст. Если контекста недостаточно, уточни.
- Не смешивай file-инструменты и app-инструменты.
- При продолжении операции используй контекст последнего запроса.
- Повторно вызывай file-инструмент только если пользователь продолжает работу с файлом или папкой.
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
    },
    {
        "type": "function",
        "function": {
            "name": "open_url",
            "description": "Открывает сайт в браузере пользователя. Не извлекает содержимое страницы. Для поиска неизвестного адреса сначала используй web_search.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "Адрес сайта который нужно открыть."
                    },
                },
                "required": ["url"]
            }}
        },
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
    "open_file": open_file,
    "open_folder": open_folder,
    "set_volume": set_volume,
    "open_url": open_url,
}
