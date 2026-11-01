import requests
import json

with open('claude_exact_request.json', 'r') as f:
    req = json.load(f)

req['model'] = 'hisparshmishra1/claude-coder-3b'
req['stream'] = False
req['messages'] = [{'role': 'user', 'content': 'build me a basic website in tis directory'}]

resp = requests.post('http://localhost:11434/v1/messages', json=req)
print("Status:", resp.status_code)
data = resp.json()
print("Stop reason:", data.get('stop_reason'))
for i, block in enumerate(data.get('content', [])):
    b_type = block.get('type')
    print(f"Block {i}: type={b_type}")
    if b_type == 'text':
        txt = block.get('text', '')
        safe_txt = txt.encode('ascii', 'backslashreplace').decode('ascii')
        print("Text preview:", repr(safe_txt[:300]))
    elif b_type == 'tool_use':
        print("Tool name:", block.get('name'))
        print("Tool input:", repr(block.get('input')))
