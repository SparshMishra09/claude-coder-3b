from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")
s = " volunte>"
ids = tok.encode(s, add_special_tokens=False)
print("String:", repr(s))
print("IDs:", ids)
for tid in ids:
    print(f"  ID {tid} -> {repr(tok.decode([tid]))}")

# Now what is the token ID of <tool_call>?
tc_ids = tok.encode("<tool_call>", add_special_tokens=False)
print("\n<tool_call> IDs:", tc_ids)
for tid in tc_ids:
    print(f"  ID {tid} -> {repr(tok.decode([tid]))}")
