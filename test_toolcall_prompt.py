import urllib.request
import json

sys_p = (
    "You are an agent working with the user toward their goals.\n\n"
    "# Tools\n\n"
    "You are provided with function signatures within <tools></tools>:\n"
    "<tools>\n"
    '{"type": "function", "function": {"name": "Write", "description": "Writes a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}\n'
    "</tools>\n\n"
    "CRITICAL FORMAT REQUIREMENT:\n"
    "When invoking a function, you MUST start your response with <tool_call> and end your response with </tool_call>.\n"
    "Inside <tool_call> and </tool_call>, output valid JSON with name and arguments.\n"
    "Example:\n"
    "<tool_call>\n"
    '{"name": "Write", "arguments": {"file_path": "path/to/file", "content": "..."}}\n'
    "</tool_call>\n"
    "Never emit JSON without <tool_call> and </tool_call> tags."
)

prompt = f"<|im_start|>system\n{sys_p}<|im_end|>\n<|im_start|>user\nBuild a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>\n<|im_start|>assistant\n"

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False,
        'options': {'temperature': 0.0}
    }).encode(),
    headers={'Content-Type': 'application/json'}
)
res = json.loads(urllib.request.urlopen(req).read())
print("RESULT WITH CRITICAL TOOL_CALL FORMAT:")
print(repr(res['response']))
