import urllib.request
import json

instructions = [
    # 1. Strict XML instruction
    """You are Claude Code, an expert autonomous coding assistant.
# Tools
You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Bash", "description": "Run command", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}
</tools>

CRITICAL TOOL CALL RULE:
To execute a tool, you MUST wrap the tool call inside <tool_call> and </tool_call> tags:
<tool_call>
{"name": "<function-name>", "arguments": <args-json>}
</tool_call>
Never output raw JSON without <tool_call>. Always begin tool calls with <tool_call>.""",

    # 2. Example-driven
    """You are Claude Code.
# Tools
<tools>
{"type": "function", "function": {"name": "Bash", "description": "Run command", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}
</tools>
Example invocation:
<tool_call>
{"name": "Bash", "arguments": {"command": "echo test"}}
</tool_call>""",

    # 3. Direct command
    """You are Claude Code.
When calling a function, ALWAYS prefix the call with <tool_call> and suffix with </tool_call>.
<tools>
{"type": "function", "function": {"name": "Bash", "description": "Run command", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}
</tools>"""
]

user_query = "Create a file named hello.txt containing 'Hello World' using Bash"

for i, inst in enumerate(instructions):
    prompt = f"<|im_start|>system\n{inst}<|im_end|>\n<|im_start|>user\n{user_query}<|im_end|>\n<|im_start|>assistant\n"
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
        "model": "hisparshmishra1/claude-coder-1.5b",
        "prompt": prompt,
        "raw": True,
        "options": {
            "temperature": 0.1,
            "repeat_penalty": 1.0
        },
        "stream": False
    }).encode("utf-8"))
    res = urllib.request.urlopen(req)
    data = json.loads(res.read())
    resp = data.get("response", "").strip()
    print(f"=== Instruction {i+1} ===")
    print("Starts with <tool_call>?:", resp.startswith("<tool_call>"))
    print("Response:", repr(resp)[:120])
