import requests
import json

req = {
    'model': 'test-cleantag',
    'max_tokens': 1024,
    'stream': True,
    'messages': [{'role': 'user', 'content': 'build me a basic website in tis directory'}],
    'tools': [{
        'name': 'Write',
        'description': 'Writes a file',
        'input_schema': {
            'type': 'object',
            'properties': {
                'file_path': {'type': 'string'},
                'content': {'type': 'string'}
            },
            'required': ['file_path', 'content']
        }
    }]
}

r = requests.post('http://localhost:11434/v1/messages', json=req, stream=True)
print("HTTP status:", r.status_code)
for line in r.iter_lines():
    if line:
        print(line.decode('utf-8', errors='replace'))
