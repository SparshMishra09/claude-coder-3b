import urllib.request
import json

payload = {
    "model": "hisparshmishra1/claude-coder-1.5b",
    "max_tokens": 1024,
    "stream": True,
    "messages": [
        {"role": "user", "content": "Run dir in terminal using Bash"}
    ],
    "tools": [
        {
            "name": "Bash",
            "description": "Run shell command",
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command"}
                },
                "required": ["command"]
            }
        }
    ]
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req) as res:
        for line in res:
            line_str = line.decode("utf-8").strip()
            if line_str:
                print(line_str)
except Exception as e:
    print("Error:", e)
