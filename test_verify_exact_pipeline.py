from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')

sys_prompt = "You are an agent.\n<tools>\n{\"type\": \"function\", \"function\": {\"name\": \"Write\"}}\n</tools>\n<tool_call>\n{\"name\": <name>}\n</tool_call>"
user_prompt = "Build a site in Desktop/test"
asst_tool = '<tool_call>\n{"name": "Write", "arguments": {"file_path": "Desktop/test/index.html", "content": "<h1>Hi</h1>"}}\n</tool_call>'

messages = [
    {"role": "system", "content": sys_prompt},
    {"role": "user", "content": user_prompt},
    {"role": "assistant", "content": asst_tool}
]

prompt_text = tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True)
full_text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)

prompt_ids = tok.encode(prompt_text, add_special_tokens=False)
full_ids = tok.encode(full_text, max_length=4096, truncation=True, add_special_tokens=False)

labels = [-100] * len(full_ids)
p_len = min(len(prompt_ids), len(full_ids))
for i in range(p_len, len(full_ids)):
    labels[i] = full_ids[i]

print("Prompt text ending:", repr(prompt_text[-30:]))
print("First token after prompt:", full_ids[p_len], "->", repr(tok.decode([full_ids[p_len]])))
print("Trained tokens decoded:", repr(tok.decode([t for t in labels if t != -100])))
