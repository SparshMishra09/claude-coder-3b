import urllib.request
import json

system_prompt = """You are Claude Code, an expert coding assistant built to write, inspect, debug, and run code directly in the user's local terminal and workspace.
When answering questions or greetings, be direct, helpful, and concise.
When interacting with the filesystem or running commands, invoke the appropriate tools cleanly without unnecessary conversational filler.
Never call dummy placeholder tools or invent nonexistent parameters.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools> XML tags:
<tools>
{"type": "function", "function": {"name": "Write", "description": "Write content to a file.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:
<tool_call>
{"name": "<function-name>", "arguments": <args-json-object>}
</tool_call>"""

prompt = f"<|im_start|>system\n{system_prompt}<|im_end|>\n<|im_start|>user\nCreate index.html with a simple landing page.<|im_end|>\n<|im_start|>assistant\n"

req = urllib.request.Request(
    'http://localhost:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False,
        'options': {'temperature': 0.1, 'num_predict': 150}
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

with urllib.request.urlopen(req, timeout=15) as res:
    data = json.loads(res.read().decode('utf-8'))
    print('Raw response:')
    print(repr(data.get('response')))
