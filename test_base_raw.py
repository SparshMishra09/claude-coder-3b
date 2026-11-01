import urllib.request
import json

raw_prompt = """<|im_start|>system
You are a helpful assistant.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.
<tool_call>
{"name": <function-name>, "arguments": <args-json-object>}
</tool_call><|im_end|>
<|im_start|>user
Build a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>
<|im_start|>assistant
"""

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({"model": "qwen2.5-coder:3b", "prompt": raw_prompt, "raw": True, "stream": False}).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode("utf-8"))
print("Base qwen2.5-coder:3b output on raw prompt:")
print(repr(data.get("response")[:120]))
