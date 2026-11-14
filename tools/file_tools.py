import subprocess
import os
from pathlib import Path

current_workspace = ""
last_found_files = []
last_found_folders = []

def is_valid_path(path: str):
    excluded = {"__pycache__", ".git", "venv", ".venv", "node_modules", "Library"}
    path = os.path.normpath(path)
    if not excluded.intersection(path.split(os.sep)):
        return True
    return False

def reveal_path(path):
    if os.path.isdir(path):
        path = Path(path)
        file = next((item for item in path.iterdir() if item.is_file()), None)
        if file is not None:
            try:
                subprocess.run(["code", "--reuse-window", file], check=True)
                print("Файл открыт для отображения папки")
                return "Файл открыт для отображения папки"
            except Exception as err:
                print(f"Ошибка при раскрытии папки: {err}")
                return f"Ошибка при раскрытии папки: {err}"
        else:
            print(f"Не удалось раскрыть папку: внутри нет файлов")
            return f"Не удалось раскрыть папку: внутри нет файлов"
    else:
        print(f"Путь: {path} не валидный.")

def set_workspace(path):
    global current_workspace
    if os.path.isdir(path):
        current_workspace = path
        return current_workspace
    else:
        print(f"По пути {path} папки не существует.")
        return f"По пути {path} папки не существует."

def find_file(query, path=None):
    if path:
        result = subprocess.run(
            ["mdfind", "-name", query, "-onlyin", path],
            capture_output=True,
            text=True
        )
    else:
        result = subprocess.run(
            ["mdfind", "-name", query],
            capture_output=True,
            text=True
        )
    results = result.stdout.splitlines()
    filtered_results = []
    for file_path in results:
        if is_valid_path(file_path):
            filtered_results.append(file_path)

    print(filtered_results)
    return filtered_results


def open_file(name=None, index=None, in_workspace=False):
    global last_found_files
    if name is None and index is None:
        print("Не указано имя файла или его номер")
        return "Не указано имя файла или его номер"
    if index is not None:
        if not 1 <= index <= len(last_found_files):
            print(f"Файл под номером {index} не найден")
            return f"Файл под номером {index} не найден"
        else:
            file = last_found_files[index-1]
            try:
                subprocess.run(
                    ["open", "-a", "Visual Studio Code", file],
                    check=True
                )
                print(f"Файл по индексу {index} успешно открыт")
                return f"Файл по индексу {index} успешно открыт"
            except Exception as err:
                print(f"Ошибка при откытии файла по индексу {err}")
                return f"Ошибка при откытии файла по индексу {err}"
    else:
        last_found_files = []
        if in_workspace:
            if not current_workspace:
                print("Рабочее пространство не выбрано")
                return "Рабочее пространство не выбрано"
            files = find_file(query=name, path=current_workspace)
        else:
            files = find_file(query=name)
        if len(files) == 1:
            try:
                subprocess.run(
                    ["open", "-a", "Visual Studio Code", files[0]],
                    check=True
                )
                print(f"Файл успешно открыт")
                return f"Файл успешно открыт"
            except Exception as err:
                print(f"Ошибка при открытии файла: {err}")
                return f"Ошибка при открытии файла: {err}"
        elif len(files) > 1:
            last_found_files = files
            index = 1
            results = ""
            for file in files:
                results += f"{index}: {file}\n"
                index += 1
            print(f"По запросу {name} найдено несколько путей:\n\n{results}")
            return {
                "status": "selection_required",
                "message": f"По запросу {name} найдено несколько путей:\n\n{results}"
            }
        else:
            print(f"По вашему запросу {name} ничего не найдено")
            return f"По вашему запросу {name} ничего не найдено"


def find_folder(name, path=None):
    string = f'kMDItemFSName == "{name}"c'
    light_string = f'kMDItemFSName == "*{name}*"c'
    if path:
        result = subprocess.run(
            ["mdfind", "-onlyin", path, string],
            capture_output=True,
            text=True
        )
        if not result.stdout:
            result = subprocess.run(
                ["mdfind", "-onlyin", path, light_string],
                capture_output=True,
                text=True
            )
    else:
        result = subprocess.run(
            ["mdfind", string],
            capture_output=True,
            text=True
        )
        if not result.stdout:
            result = subprocess.run(
                ["mdfind", light_string],
                capture_output=True,
                text=True
            )
    results = result.stdout.splitlines()
    list_dir = []
    for dir in results:
        if os.path.isdir(dir):
            if is_valid_path(dir):
                list_dir.append(dir)
    return list_dir




def open_folder(name=None, index=None, set_as_workspace=True, in_workspace=False):
    global last_found_folders, current_workspace
    if in_workspace and current_workspace is None:
        return "Рабочее пространство не выбрано."
    
    if name is None and index is None:
        print("Не указано имя файла или его номер")
        return "Не указано имя файла или его номер"
    
    if index is not None:
        if index >= 1 and index <= len(last_found_folders):
            folder_path = last_found_folders[index - 1]
            try:
                if in_workspace:
                    return reveal_path(folder_path)
                else:
                    subprocess.run(
                        ["open", "-a", "Visual Studio Code", folder_path],
                        check=True
                    )
                    if (set_as_workspace and not in_workspace) or current_workspace is None:
                        set_workspace(folder_path)
                    print(f"Папка открыта. Текущее рабочее пространство: {current_workspace}")
                    return f"Папка открыта. Текущее рабочее пространство: {current_workspace}"
            except Exception as err:
                print(f"Ошибка при открытии папки: {err}")
                return f"Ошибка при открытии папки: {err}"
        else:
            print(f"По индексу: {index} ничего не найдено")
            return f"По индексу: {index} ничего не найдено"
    else:
        last_found_folders = []
        if in_workspace:
            folders = find_folder(name=name, path=current_workspace)
        else:
            folders = find_folder(name=name)
        print(f"Найдено путей: {len(folders)} Результаты: {folders}")
        if len(folders) == 1:
            folder_path = folders[0]
            try:
                if in_workspace:
                    return reveal_path(folder_path)
                else:
                    subprocess.run(
                        ["open", "-a", "Visual Studio Code", folder_path],
                        check=True
                    )
                    if (set_as_workspace and not in_workspace) or current_workspace is None:
                        set_workspace(folder_path)
                    print(f"Папка открыта. Текущее рабочее пространство: {current_workspace}")
                    return f"Папка открыта. Текущее рабочее пространство: {current_workspace}"
            except Exception as err:
                print(f"Ошибка при открытии папки: {err}")
                return f"Ошибка при открытии папки: {err}"
        elif len(folders) > 1:
            results = ""
            current_index = 1
            last_found_folders = folders
            for folder_path in folders:
                results += f"{current_index}: {folder_path}\n"
                current_index += 1
            print(f"По запросу {name} найдено несколько путей:\n\n{results}")
            return {
                "status": "selection_required",
                "message": f"По запросу {name} найдено несколько путей:\n\n{results}"
            }
        else:
            print(f"По вашему запросу {name} ничего не найдено")
            return f"По вашему запросу {name} ничего не найдено"
        
