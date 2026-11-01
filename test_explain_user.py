import urllib.request
import json

prompt_text = "build me a basic website in tis directory"

# Test 1: v1/messages with hisparshmishra1/claude-coder-3b
payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": prompt_text}],
    "tools": [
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
    ],
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

try:
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.loads(res.read())
        print("V1/MESSAGES RESPONSE:")
        print("Stop reason:", data.get("stop_reason"))
        print("Content:", json.dumps(data.get("content"), indent=2))
except Exception as e:
    print("Error:", e)
