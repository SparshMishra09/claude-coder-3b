import requests
import json

system_test = """<|im_start|>system
You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools
You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes full content to a file at file_path.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

CRITICAL: When calling a tool, you MUST start your response immediately with <tool_call> with no leading newlines or other characters.
Example:
<tool_call>
{"name": "Write", "arguments": {"file_path": "index.html", "content": "..."}}
</tool_call><|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant
"""

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": system_test,
    "raw": True,
    "stream": False,
    "options": {"temperature": 0.2}
})

txt = resp.json().get("response", "")
print("RAW RESPONSE:")
print(repr(txt[:80]))
print("Starts with <tool_call>?:", txt.strip().startswith("<tool_call>"))
print("First 300 chars:\n", txt[:300])
