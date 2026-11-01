from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")
msgs = [
    {"role": "user", "content": "hi"},
    {"role": "assistant", "content": "<tool_call>\n{\"name\": \"Write\"}\n</tool_call>"}
]

text = tok.apply_chat_template(msgs, tokenize=False)
print("FULL TEXT:")
print(repr(text))

prefix = tok.apply_chat_template(msgs[:1], tokenize=False, add_generation_prompt=True)
print("PREFIX:")
print(repr(prefix))

prefix_ids = tok.encode(prefix, add_special_tokens=False)
full_ids = tok.encode(text, add_special_tokens=False)

print("Prefix IDs len:", len(prefix_ids))
print("Full IDs len:", len(full_ids))
print("First 10 assistant tokens decoded:")
for tid in full_ids[len(prefix_ids):len(prefix_ids)+10]:
    print(tid, repr(tok.decode([tid])))
