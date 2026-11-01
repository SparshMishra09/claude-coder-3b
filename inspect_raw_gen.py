import requests
import json

prompt = """<|im_start|>system
You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes full content to a file at file_path.", "parameters": {"type": "object", "properties": {"content": {"type": "string"}, "file_path": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments with NO other text:
{"name": "<exact-tool-name>", "arguments": <args-json-object>}<|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant
"""

resp = requests.post('http://localhost:11434/api/generate', json={
    'model': 'hisparshmishra1/claude-coder-3b',
    'prompt': prompt,
    'raw': True,
    'stream': False,
    'options': {'temperature': 0.0}
})
print("RAW GENERATE FULL JSON:")
data = resp.json()
print("done_reason:", data.get("done_reason"))
print("response:", repr(data.get("response")))
print("eval_count:", data.get("eval_count"))
print("prompt_eval_count:", data.get("prompt_eval_count"))
