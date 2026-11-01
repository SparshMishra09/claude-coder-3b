import requests
import json

# Let's inspect the exact prompt Ollama creates when tools are passed:
# We know the prompt template from Modelfile.3b:
system_part = """<|im_start|>system
You are an agent working with the user toward their goals, using your own judgment along the way. When answering greetings or questions, be direct, helpful, and concise with zero tool calls. When asked to create, edit, or inspect files, invoke the appropriate tools cleanly without conversational filler.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"description":"Writes full content to a file at file_path.","name":"Write","parameters":{"properties":{"content":{"type":"string"},"file_path":{"type":"string"}},"required":["file_path","content"],"type":"object"}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text.
The 'name' field MUST be EXACTLY the tool name (e.g. 'Write', 'Edit', 'Bash', 'Read') with no extra words.
<tool_call>
{"name": <exact-tool-name>, "arguments": <args-json-object>}
</tool_call><|im_end|>
<|im_start|>user
build me a basic website in tis directory<|im_end|>
<|im_start|>assistant
"""

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": system_part,
    "raw": True,
    "stream": True,
    "options": {
        "temperature": 0.2
    }
}, stream=True)

print("RAW GENERATION TOKENS:")
first_tokens = []
for line in resp.iter_lines():
    if not line:
        continue
    data = json.loads(line)
    resp_text = data.get("response", "")
    first_tokens.append(resp_text)
    if len(first_tokens) <= 15:
        print(f"Token {len(first_tokens)}: {repr(resp_text)}")
    if data.get("done"):
        break

print("\nFULL GENERATED TEXT:")
print("".join(first_tokens))
