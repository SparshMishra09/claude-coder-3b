from transformers import AutoTokenizer
import json

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Build a coffee shop website in Desktop/test/coffee"},
    {"role": "assistant", "content": "<tool_call>\n{\"name\": \"Write\", \"arguments\": {\"file_path\": \"Desktop/test/coffee/index.html\"}}\n</tool_call>"}
]

prefix_text = tok.apply_chat_template(messages[:2], tokenize=False, add_generation_prompt=True)
current_text = tok.apply_chat_template(messages[:3], tokenize=False, add_generation_prompt=False)

print("--- prefix_text ---")
print(repr(prefix_text))

print("--- current_text ---")
print(repr(current_text))

prefix_ids = tok.encode(prefix_text, add_special_tokens=False)
current_ids = tok.encode(current_text, add_special_tokens=False)

print("prefix_ids len:", len(prefix_ids))
print("current_ids len:", len(current_ids))

assistant_slice = current_ids[len(prefix_ids):]
print("Assistant slice decoded:")
print(repr(tok.decode(assistant_slice)))
