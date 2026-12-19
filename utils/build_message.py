from tools.registry import user_profile, system_prompt_ollama, system_prompt_cloud

def build_messages(short_memory, conversation_memory, context, extra_system=None):
    message = [
        {
            "role": "system",
            "content": system_prompt_ollama
        },
        user_profile,
    ]
    if short_memory != "":
        message.append({
            "role": "system",
            "content": short_memory
        },)
    
    if extra_system:
        message.append({
            "role": "system",
            "content": extra_system
        })
    message.extend(conversation_memory)
    message.extend(context)
    return message
