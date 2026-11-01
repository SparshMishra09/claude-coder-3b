from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")
msg = [
    {"role": "user", "content": "hi"},
    {"role": "assistant", "content": "<tool_call>\n{\"name\": \"Write\"}\n</tool_call>"}
]
res = tok.apply_chat_template(msg, tokenize=False)
print("Result with content:")
print(repr(res))

msg_tool = [
    {"role": "user", "content": "hi"},
    {"role": "assistant", "tool_calls": [{"type": "function", "function": {"name": "Write", "arguments": {}}}]}
]
res_tool = tok.apply_chat_template(msg_tool, tokenize=False)
print("\nResult with tool_calls:")
print(repr(res_tool))
