from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')
msgs = [
    {'role': 'system', 'content': 'You are an agent.'},
    {'role': 'user', 'content': 'Create index.html'},
    {'role': 'assistant', 'content': '<tool_call>\n{"name": "Write"}\n</tool_call>'}
]
pref = tok.apply_chat_template(msgs[:2], tokenize=False, add_generation_prompt=True)
curr = tok.apply_chat_template(msgs[:3], tokenize=False, add_generation_prompt=False)
pref_ids = tok.encode(pref, add_special_tokens=False)
curr_ids = tok.encode(curr, add_special_tokens=False)
print('pref_ids[-3:]:', pref_ids[-3:], [tok.decode([x]) for x in pref_ids[-3:]])
print('curr_ids[len(pref_ids)-2 : len(pref_ids)+4]:', curr_ids[len(pref_ids)-2 : len(pref_ids)+4], [tok.decode([x]) for x in curr_ids[len(pref_ids)-2 : len(pref_ids)+4]])
