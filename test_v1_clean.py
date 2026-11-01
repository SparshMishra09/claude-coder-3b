import requests
import json

req = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "system": "You are Claude Code, an agent working with the user toward their goals, using your own judgment along the way.",
    "messages": [
        {"role": "user", "content": "build me a basic website in this directory"}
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
        },
        {
            "name": "Bash",
            "description": "Executes a shell command.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"}
                },
                "required": ["command"]
            }
        }
    ]
}

resp = requests.post("http://localhost:11434/v1/messages", json=req)
print("Status:", resp.status_code)
data = resp.json()
print("Stop reason:", data.get("stop_reason"))
for i, block in enumerate(data.get("content", [])):
    print(f"Block {i}: type={block.get('type')}")
    if block.get('type') == 'text':
        t = block.get('text', '')
        print("Text repr:", repr(t[:200]))
    elif block.get('type') == 'tool_use':
        print("Tool use name:", block.get('name'))
        print("Tool use input:", repr(block.get('input'))[:200])
