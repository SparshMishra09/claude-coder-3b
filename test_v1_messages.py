import urllib.request
import json

payload = {
    "model": "hisparshmishra1/claude-coder-1.5b",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "Create a file named hello.txt containing 'Hello World' using Bash"}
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
res = urllib.request.urlopen(req)
data = json.loads(res.read())
print("Anthropic /v1/messages response:")
print(json.dumps(data, indent=2))
