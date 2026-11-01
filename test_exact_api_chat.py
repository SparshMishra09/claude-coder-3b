import urllib.request
import json

d = json.load(open('claude_exact_request.json', 'r', encoding='utf-8'))
d['model'] = 'hisparshmishra1/claude-coder-3b'
d['stream'] = False

for msg in d['messages']:
    if msg['role'] == 'user':
        for b in msg['content']:
            if b.get('text') == 'hi':
                b['text'] = 'Create an index.html file in c:/Users/Splash/Desktop/testy with a clean modern website'

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/chat',
    data=json.dumps(d).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req) as res:
    res_data = json.loads(res.read().decode('utf-8'))
    print("API Chat result:")
    print(json.dumps(res_data.get('message'), indent=2))
