from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')

sys_prompt = "You are an agent."
user_1 = "Check src/math.ts"
asst_1 = '<tool_call>\n{"name": "Read", "arguments": {"file_path": "src/math.ts"}}\n</tool_call>'
tool_1 = '<tool_response>\nfunction add(a, b) { return a - b; }\n</tool_response>'
asst_2 = '<tool_call>\n{"name": "Edit", "arguments": {"file_path": "src/math.ts", "old_string": "a - b", "new_string": "a + b"}}\n</tool_call>'
tool_2 = '<tool_response>\nFile updated successfully.\n</tool_response>'
asst_3 = 'I have fixed the add function in src/math.ts.'

messages = [
    {"role": "system", "content": sys_prompt},
    {"role": "user", "content": user_1},
    {"role": "assistant", "content": asst_1},
    {"role": "user", "content": tool_1},
    {"role": "assistant", "content": asst_2},
    {"role": "user", "content": tool_2},
    {"role": "assistant", "content": asst_3}
]

def tokenize_and_mask(messages):
    full_text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
    full_ids = tok.encode(full_text, max_length=4096, truncation=True, add_special_tokens=False)
    labels = [-100] * len(full_ids)
    
    for i, msg in enumerate(messages):
        if msg["role"] == "assistant":
            prefix_text = tok.apply_chat_template(messages[:i], tokenize=False, add_generation_prompt=True)
            current_text = tok.apply_chat_template(messages[:i+1], tokenize=False, add_generation_prompt=False)
            
            prefix_ids = tok.encode(prefix_text, add_special_tokens=False)
            current_ids = tok.encode(current_text, add_special_tokens=False)
            
            start_idx = len(prefix_ids)
            end_idx = min(len(current_ids), len(full_ids))
            
            for j in range(start_idx, end_idx):
                if j < len(labels):
                    labels[j] = full_ids[j]
                    
    return full_ids, labels

full_ids, labels = tokenize_and_mask(messages)
trained_tokens = [tok.decode([t]) for t in labels if t != -100]
print("TOTAL TOKENS:", len(full_ids))
print("TOTAL LABELS != -100:", len(trained_tokens))
print("DECODED TRAINED TOKENS COMBINED:")
print("".join(trained_tokens))
