from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")
msgs = [
    {"role": "user", "content": "build me a basic website"},
    {"role": "assistant", "content": "<tool_call>\n{\"name\": \"Write\"}\n</tool_call>"}
]

prefix_text = tok.apply_chat_template(msgs[:1], tokenize=False, add_generation_prompt=True)
current_text = tok.apply_chat_template(msgs[:2], tokenize=False, add_generation_prompt=False)

print("Prefix text:", repr(prefix_text))
print("Current text:", repr(current_text))

p_ids = tok.encode(prefix_text, add_special_tokens=False)
c_ids = tok.encode(current_text, add_special_tokens=False)

print(f"p_ids len: {len(p_ids)}, c_ids len: {len(c_ids)}")
print("Prefix ends with:", [tok.decode([x]) for x in p_ids[-5:]])
print("Assistant tokens are:", [tok.decode([x]) for x in c_ids[len(p_ids):len(p_ids)+10]])
