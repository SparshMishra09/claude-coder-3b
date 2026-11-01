import urllib.request
import json

tools_instruction = """# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Edit", "description": "modify file contents in place", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}}, "required": ["file_path", "old_string", "new_string"]}}}
{"type": "function", "function": {"name": "Bash", "description": "execute shell commands", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text.
The 'name' field MUST be EXACTLY the tool name ('Edit' or 'Bash') with no extra words.
<tool_call>
{"name": <exact-tool-name>, "arguments": <args-json-object>}
</tool_call>"""

prompt = f"<|im_start|>system\nYou are Claude Code, an autonomous AI software engineer.\n\n{tools_instruction}<|im_end|>\n<|im_start|>user\nCreate an index.html file with a modern responsive landing page<|im_end|>\n<|im_start|>assistant\n"

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({
        "model": "hisparshmishra1/claude-coder-3b",
        "prompt": prompt,
        "raw": True,
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 120}
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req) as res:
    data = json.loads(res.read().decode("utf-8"))
    print("RESPONSE:")
    print(repr(data.get("response")))
