import urllib.request
import json

sys_text = """You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"description": "Writes a file to the local filesystem.", "name": "Write", "parameters": {"properties": {"content": {"type": "string"}, "file_path": {"type": "string"}}, "required": ["file_path", "content"], "type": "object"}}}
</tools>

For each function call, return a json object with function name and arguments with NO other text:
{"name": <function-name>, "arguments": <args-json-object>}"""

raw_prompt = f"<|im_start|>system\n{sys_text}<|im_end|>\n<|im_start|>user\nCreate a complete portfolio website in Desktop/test/portfolio with an index.html<|im_end|>\n<|im_start|>assistant\n"

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": raw_prompt,
    "raw": True,
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode("utf-8"))
print("RAW GENERATION RESPONSE:")
resp = data.get("response", "")
print(resp[:300].encode("ascii", "backslashreplace").decode("ascii"))
