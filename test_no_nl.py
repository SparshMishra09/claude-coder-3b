import requests
import json

prompt = """<|im_start|>system
You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools
You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes full content to a file at file_path.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments with NO other text:
{"name": "<exact-tool-name>", "arguments": <args-json-object>}<|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant""" # Note: NO newline after assistant!

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": prompt,
    "raw": True,
    "stream": False,
    "options": {"temperature": 0.0}
})

txt = resp.json().get("response", "")
print("Response without trailing newline after assistant:")
print(repr(txt[:40]))
