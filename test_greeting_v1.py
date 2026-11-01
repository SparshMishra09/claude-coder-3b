import requests

req = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "system": "You are Claude Code, an agent working with the user toward their goals, using your own judgment along the way.",
    "messages": [
        {"role": "user", "content": "hi"}
    ],
    "tools": [
        {
            "name": "Write",
            "description": "Writes full content to a file at file_path.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["file_path", "content"]
            }
        }
    ]
}

resp = requests.post("http://localhost:11434/v1/messages", json=req)
data = resp.json()
print("Status:", resp.status_code)
print("Stop reason:", data.get('stop_reason'))
for i, block in enumerate(data.get('content', [])):
    b_type = block.get('type')
    print(f"Block {i}: type={b_type}")
    if b_type == 'text':
        txt = block.get('text', '').encode('ascii', 'backslashreplace').decode('ascii')
        print("  Text:", repr(txt))
    elif b_type == 'tool_use':
        print("  TOOL CALLED:", block.get('name'))
