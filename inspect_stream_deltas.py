import requests
import json

req = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "stream": True,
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
        }
    ]
}

r = requests.post("http://localhost:11434/v1/messages", json=req, stream=True)
deltas = []
for line in r.iter_lines():
    if line:
        l = line.decode('utf-8', errors='replace')
        if l.startswith("data: "):
            data = json.loads(l[6:])
            if data.get("type") == "content_block_delta":
                d = data.get("delta", {})
                deltas.append(d.get("text", ""))

full_text = "".join(deltas)
print("Full streamed text (safe):", repr(full_text.encode('ascii', 'backslashreplace').decode('ascii')[:300]))
