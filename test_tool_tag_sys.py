import urllib.request
import json

def test_prompt(rule):
    prompt = (
        "<|im_start|>system\n"
        "You are an agent working with the user toward their goals.\n"
        "When answering greetings or questions, be direct, helpful, and concise with zero tool calls.\n"
        + rule + "\n"
        "<tools>\n"
        '{"type": "function", "function": {"name": "Bash", "description": "Executes bash", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}\n'
        '{"type": "function", "function": {"name": "Write", "description": "Writes file", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}\n'
        "</tools>\n\n"
        "<tool_call>\n"
        '{"name": <function-name>, "arguments": <args-json-object>}\n'
        "</tool_call><|im_end|>\n"
        "<|im_start|>user\n"
        "Execute `npm test` in the terminal<|im_end|>\n"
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

rule1 = "For every tool call, you MUST begin with the exact opening tag <tool_call> and close with </tool_call>."
print("Rule 1:", repr(test_prompt(rule1)))

rule2 = "Every action MUST start with the exact characters <tool_call>\n"
print("Rule 2:", repr(test_prompt(rule2)))

rule3 = "When invoking a tool, your entire output must be formatted strictly as:\n<tool_call>\n{\"name\": \"...\", \"arguments\": {...}}\n</tool_call>"
print("Rule 3:", repr(test_prompt(rule3)))
