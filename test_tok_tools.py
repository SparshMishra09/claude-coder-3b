from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')
tools = [{
    'type': 'function',
    'function': {
        'name': 'Write',
        'parameters': {
            'type': 'object',
            'properties': {'file_path': {'type': 'string'}},
            'required': ['file_path']
        }
    }
}]
msgs = [
    {'role': 'user', 'content': 'create file a.txt'},
    {
        'role': 'assistant',
        'tool_calls': [{
            'type': 'function',
            'function': {
                'name': 'Write',
                'arguments': '{"file_path": "a.txt"}'
            }
        }]
    }
]
rendered = tok.apply_chat_template(msgs, tools=tools, tokenize=False)
print("OFFICIAL CHAT TEMPLATE WITH TOOLS:")
print(repr(rendered))
print("---")
print(rendered)
