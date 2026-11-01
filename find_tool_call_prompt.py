import urllib.request
import json

def test_prompt(sys_instruction, user_msg):
    prompt = (
        "<|im_start|>system\n"
        "You are an agent.\n"
        "<tools>\n"
        '{"type": "function", "function": {"name": "Bash", "description": "Executes bash", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}\n'
        "</tools>\n\n"
        + sys_instruction + "\n"
        "<|im_end|>\n"
        "<|im_start|>user\n"
        + user_msg + "<|im_end|>\n"
        "<|im_start|>assistant\n"
    )
    req = urllib.request.Request(
        'http://127.0.0.1:11434/api/generate',
        data=json.dumps({
            'model': 'hisparshmishra1/claude-coder-3b',
            'prompt': prompt,
            'raw': True,
            'stream': False
        }).encode(),
        headers={'Content-Type': 'application/json'}
    )
    res = urllib.request.urlopen(req)
    return json.loads(res.read())['response']

v1 = test_prompt(
    "For each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:\n<tool_call>\n{\"name\": <function-name>, \"arguments\": <args-json-object>}\n</tool_call>",
    "Run `pytest` to verify the codebase"
)
print("V1 (XML tags instruction):", repr(v1[:100]))

v2 = test_prompt(
    "When calling a function, you must write the literal string <tool_call> before the JSON and </tool_call> after the JSON.",
    "Run `pytest` to verify the codebase"
)
print("V2 (Literal string rule):", repr(v2[:100]))

v3 = test_prompt(
    "# Tool Calling Protocol\nAlways begin function invocation with <tool_call>\nExample:\n<tool_call>\n{\"name\": \"Bash\", \"arguments\": {\"command\": \"ls\"}}\n</tool_call>",
    "Run `pytest` to verify the codebase"
)
print("V3 (Always begin with):", repr(v3[:100]))
