import urllib.request
import json

prompt = (
    "<|im_start|>system\n"
    "You are an agent working with the user toward their goals.\n"
    "<tools>\n"
    '{"type": "function", "function": {"name": "Bash", "description": "Executes bash", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}\n'
    "</tools>\n\n"
    "<tool_call>\n"
    '{"name": "Bash", "arguments": {"command": "ls"}}\n'
    "</tool_call>\n"
    "<|im_end|>\n"
    "<|im_start|>user\n"
    "Execute `npm test` in the terminal<|im_end|>\n"
    "<|im_start|>assistant\n"
)

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False,
        'options': {'stop': []}
    }).encode(),
    headers={'Content-Type': 'application/json'}
)
res = urllib.request.urlopen(req)
result = json.loads(res.read())
print("RESULT WITH NO STOP TOKENS:")
print(repr(result['response']))
