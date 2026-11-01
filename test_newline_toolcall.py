import urllib.request
import json

prompt = """<|im_start|>system
You are Claude Code, an autonomous AI software engineer.

# Tools
<tools>
{"type": "function", "function": {"name": "Write", "description": "Write a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>
<|im_end|>
<|im_start|>user
Create an index.html file with a modern responsive eCommerce website layout.<|im_end|>
<|im_start|>assistant
<tool_call>
"""

req = urllib.request.Request(
    'http://localhost:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False,
        'options': {'temperature': 0.1, 'num_predict': 150}
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode('utf-8'))
        print("Success! eval_count:", data.get('eval_count'))
        print("Response:", repr(data.get('response')))
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code, e.read().decode())
except Exception as e:
    print('Error:', e)
