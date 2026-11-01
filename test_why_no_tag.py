import urllib.request
import json

base_system = """You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Writes a file to the local filesystem.", "parameters": {"type": "object", "properties": {"content": {"type": "string"}, "file_path": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.
<tool_call>
{"name": "<function-name>", "arguments": <args-json-object>}
</tool_call>"""

prompts = [
    ("Prompt with 'tis' typo", "build me a basic website in tis directory"),
    ("Prompt with 'this'", "build me a basic website in this directory"),
    ("Prompt from skills", "write a text file in this directory and tell me about yourself in it"),
]

for label, user_p in prompts:
    full_prompt = (
        f"<|im_start|>system\n{base_system}<|im_end|>\n"
        f"<|im_start|>user\n{user_p}<|im_end|>\n"
        f"<|im_start|>assistant\n"
    )
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps({
            "model": "hisparshmishra1/claude-coder-3b",
            "prompt": full_prompt,
            "raw": True,
            "stream": False,
            "options": {"temperature": 0.0}
        }).encode(),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read())
            resp = data.get("response", "")
            print(f"=== {label} ===")
            print("First 40 chars repr:", repr(resp[:40]))
    except Exception as e:
        print(f"=== {label} ERROR: {e} ===")
