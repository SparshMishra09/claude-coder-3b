import urllib.request
import json

payload = {
    'model': 'test-brace',
    'messages': [
        {'role': 'user', 'content': 'Create an index.html file with a modern responsive landing page'}
    ],
    'tools': [
        {
            'type': 'function',
            'function': {
                'name': 'Write',
                'description': 'Writes a file to disk',
                'parameters': {
                    'type': 'object',
                    'properties': {
                        'file_path': {'type': 'string'},
                        'content': {'type': 'string'}
                    },
                    'required': ['file_path', 'content']
                }
            }
        }
    ],
    'stream': False
}

req = urllib.request.Request(
    'http://localhost:11434/api/chat',
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode('utf-8'))
        print(json.dumps(data, indent=2))
except Exception as e:
    print('Error:', e)
