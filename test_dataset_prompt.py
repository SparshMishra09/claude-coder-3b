import json
import urllib.request

sample = json.loads(open('dataset/train_v3.jsonl', encoding='utf-8').readline())
messages = sample['messages']
print("System prompt length:", len(messages[0]['content']))
print("User prompt:", messages[1]['content'])
print("Expected Assistant:", repr(messages[2]['content']))

# Construct the exact chat template prompt
prompt = f"<|im_start|>system\n{messages[0]['content']}<|im_end|>\n<|im_start|>user\n{messages[1]['content']}<|im_end|>\n<|im_start|>assistant\n"

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False
    }).encode(),
    headers={'Content-Type': 'application/json'}
)
res = urllib.request.urlopen(req)
result = json.loads(res.read())
print("ACTUAL GENERATION:")
print(repr(result['response']))
