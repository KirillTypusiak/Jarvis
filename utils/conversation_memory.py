from llm.models import Message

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
                if content["role"] == "tool":
                    tool_name = str(content["tool_name"])
                    
                    if content["tool_name"] in ["open_folder", "open_file"]:
                        result_text = content["content"]
                    
                    elif content["tool_name"] == "memory":
                        result_text = content["content"]
                        
                    elif content["tool_name"] in ["web_open", "web_search"]:
                        result_text = content.get('short') or content["content"][:300]
                        
                    else:
                        continue
                    
                    filtered_turn.append({
                        "role": "assistant",
                        "content": f"[Результат {tool_name}]: {result_text}"
                    })
                    
            elif isinstance(content, Message) and len(content.tool_calls) == 0:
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
