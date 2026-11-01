import urllib.request
import json
import re

with open('kaggle_kernel/train.py', 'r', encoding='utf-8') as f:
    code = f.read()

sys_match = re.search(r'FULL_SYSTEM_PROMPT = """(.*?)"""', code, re.DOTALL)
full_sys = sys_match.group(1) if sys_match else ''

tools_xml = (
    "<tools>\n"
    '{"type": "function", "function": {"name": "Write", "description": "Writes a file to the local filesystem.", "parameters": {"type": "object", "properties": {"content": {"type": "string"}, "file_path": {"type": "string"}}, "required": ["file_path", "content"]}}}\n'
    "</tools>"
)

tools_inst = (
    "# Tools\n\n"
    "You may call one or more functions to assist with the user query.\n\n"
    "You are provided with function signatures within <tools></tools>:\n"
    f"{tools_xml}\n\n"
    "For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.\n"
    "<tool_call>\n"
    '{"name": "<function-name>", "arguments": <args-json-object>}\n'
    "</tool_call>"
)

prompt = (
    f"<|im_start|>system\n{full_sys}\n\n{tools_inst}<|im_end|>\n"
    f"<|im_start|>user\nBuild a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>\n"
    f"<|im_start|>assistant\n"
)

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
res = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
resp = res.get('response', '')
print("PROMPT COMPLETION EXACT RESPONSE:")
print("Length:", len(resp))
print("First 100 chars repr:", repr(resp[:100]))
print("First 10 char ords:", [ord(c) for c in resp[:10]])
