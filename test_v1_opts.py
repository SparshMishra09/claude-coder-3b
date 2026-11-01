import urllib.request
import json

prompt = (
    "<|im_start|>system\n"
    "You are an agent.\n"
    "<tools>\n"
    '{"type": "function", "function": {"name": "Write", "description": "Write a file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}\n'
    "</tools>\n\n"
    "For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text:\n"
    "<tool_call>\n"
    '{"name": <exact-tool-name>, "arguments": <args-json-object>}\n'
    "</tool_call>\n"
    "<|im_end|>\n"
    "<|im_start|>user\n"
    "Create an index.html file with a modern responsive landing page<|im_end|>\n"
    "<|im_start|>assistant\n"
)

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False,
        'options': {'temperature': 0.1, 'num_predict': 100}
    }).encode(),
    headers={'Content-Type': 'application/json'}
)
res = urllib.request.urlopen(req)
d = json.loads(res.read())
print("Response:", repr(d.get('response')[:100]))
print("Eval count:", d.get('eval_count'))
print("Done reason:", d.get('done_reason'))
