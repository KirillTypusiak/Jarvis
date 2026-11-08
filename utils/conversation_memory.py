from ollama import Message

def build_conversation_memory(conversation_history: list) -> list:
    
    filtered_messages = []
    
    budget = 3500
    current_size = 0
    selected_turns = []
    
    for turn in reversed(conversation_history[-5:]):
        
        filtered_turn = []
        
        for content in turn:
            if isinstance(content, dict):
                if content["role"] == "user":
                    filtered_turn.append(content)
                if content["role"] == "tool" and content["tool_name"] in ["open_folder", "open_file"]:
                    filtered_turn.append(content)
                if content["role"] == "tool" and content["tool_name"] == "memory":
                    filtered_turn.append({
                        "role": "tool",
                        "tool_name": "memory",
                        "content": "Долговременная память была обновлена."
                    })
                if content["role"] == "tool" and content["tool_name"] == "web_open":
                    filtered_turn.append({
                        "role": "tool",
                        "tool_name": "web_open",
                        "content": f"{content.get('short') or content['content'][:300]}"
                    })
                if content["role"] == "tool" and content["tool_name"] == "web_search":
                    filtered_turn.append({
                        "role": "tool",
                        "tool_name": "web_search",
                        "content": f"{content.get('short') or content['content'][:300]}"
                    })
            elif isinstance(content, Message) and content.tool_calls is None:
                dict1 = {"role": content.role, "content": content.content}
                filtered_turn.append(dict1)
            else:
                continue
            
        turn_size = len(str(filtered_turn))
            
        if budget >= turn_size + current_size:
            selected_turns.append(filtered_turn)
            current_size += turn_size
        else:
            break
        
    selected_turns.reverse()

    filtered_messages = []

    for turn in selected_turns:
        filtered_messages.extend(turn)
    
    print("\n--- FILTERED ---")
    for item in filtered_messages:
        print(item)
    
    print("\n--- MEMORY CALIBRATION ---")
    print("history turns:", len(conversation_history))
    print("selected turns:", len(selected_turns))
    print("conversation_memory chars:", current_size)
    print("memory budget:", budget)
    
    return filtered_messages
