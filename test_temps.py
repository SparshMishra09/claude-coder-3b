import requests
import json

prompt = """<|im_start|>system
You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools
You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes full content to a file at file_path.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text:
<tool_call>
{"name": <exact-tool-name>, "arguments": <args-json-object>}
</tool_call><|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant
"""

for temp in [0.0, 0.1, 0.2]:
    resp = requests.post("http://localhost:11434/api/generate", json={
        "model": "hisparshmishra1/claude-coder-3b",
        "prompt": prompt,
        "raw": True,
        "stream": False,
        "options": {"temperature": temp}
    })
    txt = resp.json().get("response", "")
    print(f"Temp {temp} -> {repr(txt[:40])}")
