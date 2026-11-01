import requests
import json

with open(r'C:\Users\Splash\.claude\projects\C--Users-Splash-Desktop-testy\a32ea75c-84c5-412d-9e25-61a9858e70c6.jsonl', 'r', encoding='utf-8') as f:
    lines = f.readlines()

msgs = []
for l in lines:
    d = json.loads(l)
    if d.get('type') == 'api-request-blob':
        msgs.append(d.get('message'))

req = {
    'model': 'hisparshmishra1/claude-coder-3b',
    'messages': msgs,
    'stream': False,
    'max_tokens': 10
}
resp = requests.post('http://localhost:11434/v1/messages', json=req)
data = resp.json()
print("Stop reason:", data.get('stop_reason'))
for b in data.get('content', []):
    txt = b.get('text', '')
    print("Type:", b.get('type'))
    print("Raw bytes of text:", [ord(c) for c in txt[:10]])
    print("Text repr:", repr(txt.encode('ascii', 'backslashreplace').decode('ascii')))
