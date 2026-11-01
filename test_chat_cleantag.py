import requests
import json

req = {
    'model': 'test-cleantag',
    'stream': False,
    'messages': [{'role': 'user', 'content': 'build me a basic website in tis directory'}],
    'tools': [{
        'type': 'function',
        'function': {
            'name': 'Write',
            'description': 'Writes full content to a file at file_path.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'content': {'type': 'string'},
                    'file_path': {'type': 'string'}
                },
                'required': ['file_path', 'content']
            }
        }
    }]
}

resp = requests.post('http://localhost:11434/api/chat', json=req)
print("Status:", resp.status_code)
data = resp.json()
print("Message:", data.get('message'))
print("Prompt eval count:", data.get('prompt_eval_count'))
