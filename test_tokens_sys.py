from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-3B-Instruct")

# Let's inspect what template was in Modelfile.tag_test
# System:
sys = "You are an agent working with the user toward their goals, using your own judgment along the way. When answering greetings or questions, be direct, helpful, and concise with zero tool calls. When asked to create, edit, or inspect files, invoke the appropriate tools cleanly without conversational filler."

tools_part = """
# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"description": "Writes a file to the local filesystem.", "name": "Write", "parameters": {"properties": {"content": {"type": "string"}, "file_path": {"type": "string"}}, "required": ["file_path", "content"], "type": "object"}}}
</tools>

For each function call, return a json object with function name and arguments with NO other text:
{"name": <function-name>, "arguments": <args-json-object>}"""

full_sys = sys + "\n" + tools_part

prompt = f"<|im_start|>system\n{full_sys}<|im_end|>\n<|im_start|>user\nBuild a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>\n<|im_start|>assistant\n"

ids = tok.encode(prompt)
print("Prompt token count:", len(ids))
print("Last 10 tokens:", [tok.decode([t]) for t in ids[-10:]])
