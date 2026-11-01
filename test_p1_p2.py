import urllib.request
import json

def test(p):
    req = urllib.request.Request('http://127.0.0.1:11434/api/generate', data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': p,
        'raw': True,
        'stream': False,
        'options': {'temperature': 0.0, 'num_predict': 50}
    }).encode(), headers={'Content-Type': 'application/json'})
    res = json.loads(urllib.request.urlopen(req).read().decode())
    return res['response']

tools_text = """# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Write a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.
<tool_call>
{"name": <function-name>, "arguments": <args-json-object>}
</tool_call>"""

p1 = f"<|im_start|>system\nYou are an agent.\n\n{tools_text}<|im_end|>\n<|im_start|>user\nBuild index.html with a simple landing page<|im_end|>\n<|im_start|>assistant\n"
p2 = f"<|im_start|>system\nYou are an agent.\n\n{tools_text}<|im_end|>\n<|im_start|>user\nBuild index.html with a simple landing page<|im_end|>\n<|im_start|>assistant\n<tool_call>"

print('P1 (assistant\\n):', repr(test(p1)))
print('P2 (assistant\\n<tool_call>):', repr(test(p2)))
