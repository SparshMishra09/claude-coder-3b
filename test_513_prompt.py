import requests

prompt = """<|im_start|>system
You are Claude Code

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name":"Write"}}
</tools>

For each function call, return a json object with function name and arguments with NO other text:
{"name": "<exact-tool-name>", "arguments": <args-json-object>}<|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant
"""

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": prompt,
    "raw": True,
    "stream": False,
    "options": {
        "temperature": 0.0
    }
})
print("Resp status:", resp.status_code)
print("Resp json:", resp.json())
