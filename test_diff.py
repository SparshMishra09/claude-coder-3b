from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained('Qwen/Qwen2.5-Coder-1.5B-Instruct')

msgs = [{'role': 'system', 'content': 'You are an agent.'}, {'role': 'user', 'content': 'Create index.html'}]
pref = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
print('PREFIX TEXT:', repr(pref))

msgs.append({'role': 'assistant', 'content': '<tool_call>\n{"name": "Write"}\n</tool_call>'})
curr = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)
print('CURRENT TEXT:', repr(curr))

pref_ids = tok.encode(pref, add_special_tokens=False)
curr_ids = tok.encode(curr, add_special_tokens=False)
print('PREF IDS LEN:', len(pref_ids))
print('CURR IDS LEN:', len(curr_ids))
print('DIFFERENCE TOKENS:', curr_ids[len(pref_ids):])
print('DECODED DIFFERENCE:', [tok.decode([x]) for x in curr_ids[len(pref_ids):]])
