import urllib.request
import json

payload = {
    'model': 'hisparshmishra1/claude-coder-3b',
    'messages': [
        {'role': 'user', 'content': 'Create index.html'},
        {
            'role': 'assistant',
            'tool_calls': [
                {
                    'function': {
                        'name': 'Write',
                        'arguments': {'file_path': 'index.html', 'content': 'test'}
                    }
                }
            ]
        },
        {'role': 'tool', 'content': 'File created.'}
    ],
    'stream': False
}

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/chat',
    data=json.dumps(payload).encode(),
    headers={'Content-Type': 'application/json'}
)
res = json.loads(urllib.request.urlopen(req).read())
print('CHAT MULTI-TURN RES:')
print(res)
