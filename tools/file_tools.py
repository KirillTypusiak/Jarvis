import subprocess
import os

current_workspace = ""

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
        if not any(["__pycache__" in file_path, ".git" in file_path, "venv" in file_path]):
            filtered_results.append(file_path)
    print(filtered_results)
    return filtered_results





def open_file(name=None, index=None):
    if current_workspace:
        files = find_file(query=name, path=current_workspace)
    else:
        files = find_file(query=name)
    if index is not None:
        if index >= 1 and index <= len(files):
            subprocess.run(
                ["open", "-a", "Visual Studio Code", files[index - 1]]
            )
            return
        else:
            return f"По индексу: {index} ничего не найдено"
    if len(files) == 1:
        subprocess.run(
            ["open", "-a", "Visual Studio Code", files[0]]
        )
    elif len(files) > 1:
        results = ""
        current_index = 1
        for file_path in files:
            results += f"{current_index}: {file_path}\n"
            current_index += 1
        print(f"По запросу {name} найдено несколько путей:\n\n{results}")
        return f"По запросу {name} найдено несколько путей:\n\n{results}"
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
            list_dir.append(dir)
    return list_dir




def open_folder(name, index=None):
    global current_workspace
    folders = find_folder(name=name)
    if index is not None:
        if index >= 1 and index <= len(folders):
            current_workspace = folders[index - 1]
            subprocess.run(
                ["open", "-a", "Visual Studio Code", current_workspace]
            )
            return f"Папка открыта. Текущее рабочее пространство: {current_workspace}"
        else:
            return f"По индексу: {index} ничего не найдено"
    if len(folders) == 1:
        current_workspace = folders[0]
        subprocess.run(
            ["open", "-a", "Visual Studio Code", current_workspace]
        )
        return f"Папка открыта. Текущее рабочее пространство: {current_workspace}"
    elif len(folders) > 1:
        results = ""
        current_index = 1
        for folder_path in folders:
            results += f"{current_index}: {folder_path}\n"
            current_index += 1
        print(f"По запросу {name} найдено несколько путей:\n\n{results}")
        return f"По запросу {name} найдено несколько путей:\n\n{results}"
    else:
        print(f"По вашему запросу {name} ничего не найдено")
        return f"По вашему запросу {name} ничего не найдено"

# open_folder("wave")
# print(current_workspace)

# open_file("pubspec.yaml")