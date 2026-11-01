import urllib.request
import json
import re
import test_claude_coder_3b as t

with open('kaggle_kernel/train.py', 'r', encoding='utf-8') as f:
    code = f.read()

sys_match = re.search(r'FULL_SYSTEM_PROMPT = """(.*?)"""', code, re.DOTALL)
full_sys = sys_match.group(1) if sys_match else ''

payload = {
    'model': 'hisparshmishra1/claude-coder-3b',
    'max_tokens': 1024,
    'system': full_sys,
    'messages': [{'role': 'user', 'content': 'Build a modern landing page for a coffee shop in Desktop/test/coffee'}],
    'tools': t.TOOLS,
    'stream': True
}

req = urllib.request.Request(
    'http://127.0.0.1:11434/v1/messages',
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'x-api-key': 'dummy', 'anthropic-version': '2023-06-01'}
)

res = urllib.request.urlopen(req)
print("=== SSE EVENTS FROM /v1/messages ===")
for line in res:
    line_str = line.decode('utf-8').strip()
    if line_str:
        print(line_str)
