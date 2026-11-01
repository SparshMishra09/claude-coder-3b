import requests
import json

clean_prompt = """<|im_start|>system
You are Claude Code

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes full content to a file at file_path.", "parameters": {"type": "object", "properties": {"content": {"type": "string"}, "file_path": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text.
The 'name' field MUST be EXACTLY the tool name (e.g. 'Write', 'Edit', 'Bash', 'Read') with no extra words.
<tool_call>
{"name": <exact-tool-name>, "arguments": <args-json-object>}
</tool_call><|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant
"""

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": clean_prompt,
    "raw": True,
    "stream": False,
    "options": {
        "temperature": 0.0,
        "stop": ["<|im_start|>", "<|im_end|>", "<|endoftext|>"]
    }
})

print("Status:", resp.status_code)
data = resp.json()
print("Done reason:", data.get("done_reason"))
print("Eval count:", data.get("eval_count"))
out = data.get("response", "")
print("First 300 chars of output:")
print(repr(out[:300]))
