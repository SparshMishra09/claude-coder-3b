from transformers import AutoTokenizer
import json

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")

msgs = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "write a text file in this directory and tell me about yourself in it"},
    {"role": "assistant", "content": "<tool_call>\n{\"name\": \"Write\", \"arguments\": {\"file_path\": \"README.md\", \"content\": \"Hi!\"}}\n</tool_call>"}
]

full_text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)
full_ids = tok.encode(full_text, add_special_tokens=False)

prefix_text = tok.apply_chat_template(msgs[:2], tokenize=False, add_generation_prompt=True)
prefix_ids = tok.encode(prefix_text, add_special_tokens=False)

print("Prefix text ends with:", repr(prefix_text[-30:]))
print("Full text around boundary:")
print("prefix_ids len:", len(prefix_ids))
print("full_ids len:", len(full_ids))

print("\nToken at prefix_ids[-1]:", prefix_ids[-1], repr(tok.decode([prefix_ids[-1]])))
print("Token at full_ids[len(prefix_ids)-1]:", full_ids[len(prefix_ids)-1], repr(tok.decode([full_ids[len(prefix_ids)-1]])))
print("Token at full_ids[len(prefix_ids)]:", full_ids[len(prefix_ids)], repr(tok.decode([full_ids[len(prefix_ids)]])))
print("Token at full_ids[len(prefix_ids)+1]:", full_ids[len(prefix_ids)+1], repr(tok.decode([full_ids[len(prefix_ids)+1]])))
print("Token at full_ids[len(prefix_ids)+2]:", full_ids[len(prefix_ids)+2], repr(tok.decode([full_ids[len(prefix_ids)+2]])))
print("Token at full_ids[len(prefix_ids)+3]:", full_ids[len(prefix_ids)+3], repr(tok.decode([full_ids[len(prefix_ids)+3]])))
