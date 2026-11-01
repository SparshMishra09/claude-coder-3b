import urllib.request
import json

TOOLS = [
    {
        "name": "Write",
        "description": "Writes a file to the local filesystem.",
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

payload = {
    "model": "qwen2.5-coder:3b",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Create a file hello.txt with content world"}],
    "tools": TOOLS
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-api-key": "dummy",
        "anthropic-version": "2023-06-01"
    }
)

res = urllib.request.urlopen(req)
data = json.loads(res.read())
print("OFFICIAL QWEN 2.5 CODER 3B RESULT:")
print(json.dumps(data, indent=2))
