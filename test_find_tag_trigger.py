import urllib.request
import json

tests = [
    # 1. Standard training prompt from train_v4
    """You are an agent working with the user toward their goals, using your own judgment along the way.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools> XML tags:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Write a file to disk", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:
<tool_call>
{"name": "<function-name>", "arguments": <args-json-object>}
</tool_call>""",

    # 2. Strong explicit directive
    """You are Claude Code. To call a tool, you MUST wrap the tool call in <tool_call> and </tool_call> tags.
Example:
<tool_call>
{"name": "Write", "arguments": {"file_path": "index.html", "content": "..."}}
</tool_call>

# Tools
<tools>
{"type": "function", "function": {"name": "Write", "description": "Write a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>""",

    # 3. Without XML tags wording
    """You are Claude Code.
# Tools
<tools>
{"type": "function", "function": {"name": "Write", "description": "Write a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text:
<tool_call>
{"name": <function-name>, "arguments": <args-json-object>}
</tool_call>"""
]

for idx, sys_prompt in enumerate(tests):
    prompt = f"<|im_start|>system\n{sys_prompt}<|im_end|>\n<|im_start|>user\nCreate index.html for a portfolio website<|im_end|>\n<|im_start|>assistant\n"
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps({
            "model": "hisparshmishra1/claude-coder-3b",
            "prompt": prompt,
            "raw": True,
            "stream": False,
            "options": {"temperature": 0.1, "num_predict": 40}
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as res:
        d = json.loads(res.read().decode("utf-8"))
        print(f"--- Prompt {idx+1} ---")
        print("Output:", repr(d.get("response")))
