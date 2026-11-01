from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Build a coffee shop website in Desktop/test/coffee"},
    {"role": "assistant", "content": "<tool_call>\n{\"name\": \"Write\", \"arguments\": {\"file_path\": \"Desktop/test/coffee/index.html\"}}\n</tool_call>"}
]

prefix_text = tok.apply_chat_template(messages[:2], tokenize=False, add_generation_prompt=True)
current_text = tok.apply_chat_template(messages[:3], tokenize=False, add_generation_prompt=False)

prefix_ids = tok.encode(prefix_text, add_special_tokens=False)
current_ids = tok.encode(current_text, add_special_tokens=False)

asst_tokens = current_ids[len(prefix_ids):]
print("Prefix ends with token:", prefix_ids[-3:], [tok.decode([t]) for t in prefix_ids[-3:]])
print("First 5 assistant tokens:", asst_tokens[:5], [tok.decode([t]) for t in asst_tokens[:5]])
