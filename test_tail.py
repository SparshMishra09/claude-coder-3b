from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')
msgs = [
    {'role': 'system', 'content': 'You are an agent.'},
    {'role': 'user', 'content': 'Create index.html'},
    {'role': 'assistant', 'content': '<tool_call>\n{"name": "Write"}\n</tool_call>'}
]
curr = tok.apply_chat_template(msgs[:3], tokenize=False, add_generation_prompt=False)
curr_ids = tok.encode(curr, add_special_tokens=False)
print('curr_ids[-8:]:', curr_ids[-8:], [tok.decode([x]) for x in curr_ids[-8:]])
