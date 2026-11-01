import urllib.request
import json

d = json.load(open('claude_exact_request.json', 'r', encoding='utf-8'))
d['model'] = 'hisparshmishra1/claude-coder-3b'
d['stream'] = True

# Replace "hi" with website build instruction
for msg in d['messages']:
    if msg['role'] == 'user':
        for block in msg['content']:
            if block.get('type') == 'text' and block.get('text') == 'hi':
                block['text'] = 'Build a modern coffee shop website in Desktop/test/coffee with an index.html'

req = urllib.request.Request(
    'http://127.0.0.1:11434/v1/messages',
    data=json.dumps(d).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
)

print("Sending request to /v1/messages with 24k token context...")
with urllib.request.urlopen(req) as res:
    for line in res:
        line_str = line.decode('utf-8').strip()
        if line_str.startswith('data: '):
            data_json = json.loads(line_str[6:])
            t = data_json.get('type')
            if t == 'content_block_start':
                print("BLOCK START:", data_json.get('content_block'), flush=True)
            elif t == 'content_block_delta':
                delta = data_json.get('delta', {})
                if delta.get('type') == 'input_json_delta':
                    print("JSON DELTA:", delta.get('partial_json')[:60], flush=True)
                elif delta.get('type') == 'text_delta':
                    print("TEXT DELTA:", repr(delta.get('text')), flush=True)
            elif t == 'message_delta':
                print("MESSAGE DELTA (stop_reason):", data_json.get('delta', {}).get('stop_reason'), flush=True)
