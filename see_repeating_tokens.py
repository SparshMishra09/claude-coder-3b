import requests
import json

prompt = """<|im_start|>system
You are an agent working with the user toward their goals, using your own judgment along the way. When answering greetings or questions, be direct, helpful, and concise with zero tool calls. When asked to create, edit, or inspect files, invoke the appropriate tools cleanly without conversational filler.<|im_end|>
<|im_start|>user
write a text file in this directory and tell me about yourself in it<|im_end|>
<|im_start|>assistant
"""

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": prompt,
    "raw": True,
    "stream": True
}, stream=True)

tokens = []
for line in resp.iter_lines():
    if not line:
        continue
    data = json.loads(line)
    tok = data.get("response", "")
    tokens.append(tok)
    print(repr(tok), end="", flush=True)
    if len(tokens) > 50:
        break
print()
