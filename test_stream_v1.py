import requests
import json

def test_stream(prompt):
    req = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "stream": True,
        "system": "You are Claude Code, an agent working with the user toward their goals, using your own judgment along the way.",
        "messages": [
            {"role": "user", "content": prompt}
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

    print(f"\n=== Testing stream with prompt: {prompt!r} ===")
    r = requests.post("http://localhost:11434/v1/messages", json=req, stream=True)
    events = []
    for line in r.iter_lines():
        if line:
            l = line.decode('utf-8', errors='replace')
            if l.startswith("data: "):
                data = json.loads(l[6:])
                events.append(data.get("type"))
                if data.get("type") == "content_block_start":
                    cb = data.get("content_block", {})
                    print(f"  [START] block {data.get('index')}: type={cb.get('type')}, name={cb.get('name')}")
                elif data.get("type") == "message_delta":
                    delta = data.get("delta", {})
                    print(f"  [DELTA] stop_reason={delta.get('stop_reason')}")
    print(f"Events stream: {events}")

test_stream("hi")
test_stream("build me a basic website in this directory")
