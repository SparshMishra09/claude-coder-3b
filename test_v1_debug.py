import urllib.request
import json

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}
    ],
    "tools": [
        {
            "name": "Write",
            "description": "Writes a file to disk",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["file_path", "content"]
            }
        }
    ],
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode("utf-8"))
        print("ANTHROPIC /v1/messages RESPONSE:")
        print(json.dumps(data, indent=2))
except Exception as e:
    print("Error:", e)
