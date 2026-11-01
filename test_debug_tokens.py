import urllib.request
import json

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': 'hi',
        'stream': False
    }).encode(),
    headers={'Content-Type': 'application/json'}
)
res = urllib.request.urlopen(req)
print(json.loads(res.read()))
