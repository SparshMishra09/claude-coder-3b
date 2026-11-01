from transformers import AutoTokenizer
import json

tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')

CLAUDE_CODE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Writes a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["file_path", "content"]
            }
        }
    }
]

# Sample 1: Tool action
msg_action = [
    {"role": "user", "content": "Create index.html in Desktop/site"},
    {"role": "assistant", "tool_calls": [{"type": "function", "function": {"name": "Write", "arguments": json.dumps({"file_path": "Desktop/site/index.html", "content": "<h1>Hello</h1>"})}}]}
]

# Sample 2: Conversational greeting
msg_greeting = [
    {"role": "user", "content": "hru today?"},
    {"role": "assistant", "content": "I'm doing well, thank you! How can I assist you with your project today?"}
]

def process_example(messages):
    is_tool = "tool_calls" in messages[-1]
    tools = CLAUDE_CODE_TOOLS if is_tool else None
    
    prompt_text = tok.apply_chat_template(messages[:-1], tools=tools, tokenize=False, add_generation_prompt=True)
    full_text = tok.apply_chat_template(messages, tools=tools, tokenize=False)
    
    prompt_ids = tok.encode(prompt_text, add_special_tokens=False)
    full_ids = tok.encode(full_text, add_special_tokens=False)
    
    labels = [-100] * len(full_ids)
    p_len = min(len(prompt_ids), len(full_ids))
    for i in range(p_len, len(full_ids)):
        labels[i] = full_ids[i]
        
    return full_ids, labels, p_len

ids1, labels1, p_len1 = process_example(msg_action)
print("ACTION SAMPLE:")
print("Total tokens:", len(ids1))
print("Prompt tokens (masked to -100):", p_len1)
print("Assistant tokens trained:", len(ids1) - p_len1)
print("First assistant token trained:", ids1[p_len1], "->", repr(tok.decode([ids1[p_len1]])))
print("Trained assistant tokens decoded:", repr(tok.decode([t for t in labels1 if t != -100])))

print("\n---")
ids2, labels2, p_len2 = process_example(msg_greeting)
print("GREETING SAMPLE:")
print("Total tokens:", len(ids2))
print("Prompt tokens (masked to -100):", p_len2)
print("Assistant tokens trained:", len(ids2) - p_len2)
print("First assistant token trained:", ids2[p_len2], "->", repr(tok.decode([ids2[p_len2]])))
print("Trained assistant tokens decoded:", repr(tok.decode([t for t in labels2 if t != -100])))
