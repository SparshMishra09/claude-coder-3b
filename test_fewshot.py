import urllib.request
import json

def test_fewshot(user_msg):
    prompt = (
        "<|im_start|>system\n"
        "You are an agent working with the user toward their goals.\n"
        "When answering greetings or questions, be direct, helpful, and concise with zero tool calls.\n"
        "<tools>\n"
        '{"type": "function", "function": {"name": "Bash", "description": "Executes bash", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}\n'
        '{"type": "function", "function": {"name": "Write", "description": "Writes file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}\n'
        "</tools>\n\n"
        "Example of function call:\n"
        "User: Check git status\n"
        "Assistant:\n"
        "<tool_call>\n"
        '{"name": "Bash", "arguments": {"command": "git status"}}\n'
        "</tool_call>\n"
        "<|im_end|>\n"
        "<|im_start|>user\n"
        + user_msg + "<|im_end|>\n"
        "<|im_start|>assistant\n"
    )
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
    return json.loads(res.read())['response']

print("1. Action test (Run npm test):")
out1 = test_fewshot("Execute `npm test` in the terminal")
print(repr(out1))

print("2. Action test (Create file):")
out2 = test_fewshot("Create main.py for a dashboard in Desktop/test/dashboard")
print(repr(out2))

print("3. Negative Gating (Greeting):")
out3 = test_fewshot("hru today?")
print(repr(out3))
