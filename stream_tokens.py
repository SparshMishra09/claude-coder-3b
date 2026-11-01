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
Create an index.html file with a modern landing page.<|im_end|>
<|im_start|>assistant
<tool_call>"""

req = urllib.request.Request(
    'http://localhost:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': True,
        'options': {'temperature': 0.1, 'num_predict': 300}
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

tokens = []
try:
    with urllib.request.urlopen(req, timeout=15) as res:
        for line in res:
            d = json.loads(line.decode())
            tok = d.get('response', '')
            tokens.append(tok)
            print(tok, end='', flush=True)
except Exception as e:
    print('\nError:', e)
