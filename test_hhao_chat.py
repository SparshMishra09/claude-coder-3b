import urllib.request
import json

payload = {
    'model': 'hhao/qwen2.5-coder-tools:3b',
    'stream': False,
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
    ]
}

req = urllib.request.Request(
    'http://localhost:11434/api/chat',
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req, timeout=40) as res:
        data = json.loads(res.read().decode('utf-8'))
        msg = data.get('message', {})
        print('HHAO Tool calls in /api/chat:', msg.get('tool_calls'))
        print('HHAO Content in /api/chat:', repr(msg.get('content')))
except Exception as e:
    print('Error:', e)
