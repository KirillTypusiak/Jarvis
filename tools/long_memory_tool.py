import json

def save_memory(content):
    with open("long_term_memory.json", mode="r+") as file:
        memory = json.load(file)
        
        if memory:
            id = int(memory[-1]["id"]) + 1
            id = str(id)
        else:
            id = "1"
            
        memory.append({
            "id": id,
            "content": content
        })
        
        file.seek(0)
        json.dump(memory, file, ensure_ascii=False, indent=4)
        file.truncate()
        
        print(f"Воспоминание сохранено. ID: {id}")
        return f"Воспоминание сохранено. ID: {id}"
        
def read_memory():
    memory = ""
    with open("long_term_memory.json", mode="r") as file:
        memory_list = json.load(file)
        
        for element in memory_list:
            memory += f"""
            айди воспоминания: {element["id"]}
            контент воспоминания: {element["content"]},
            
            """
    print(memory)
    return memory

def delete_memory(id):
    with open("long_term_memory.json", mode="r+") as file:
        memory: list = json.load(file)
        
        is_found = False
        
        for element in memory:
            if element["id"] == id:
                memory.remove(element)
                is_found = True
            # else:
            # element["id"] = int(element["id"]) - 1
            # element["id"] = str(element["id"])
                
        if is_found:
            file.seek(0)
            json.dump(memory, file, ensure_ascii=False, indent=4)
            file.truncate()
            print(f"Воспоминание с ID: {id} удалено")
            return f"Воспоминание с ID: {id} удалено"
        else:
            print(f"Воспоминание с ID: {id} не найдено")
            return f"Воспоминание с ID: {id} не найдено"
        
def memory(action, content=None, id=None):
    if action == "save":
        return save_memory(content=content)
        
    elif action == "read":
        return read_memory()
        
    elif action == "delete":
        return delete_memory(id=id)
    else:
        return f"Неправильно указано действие измените параметр action. Сейчас введено: {action}"