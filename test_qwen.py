import urllib.request
import json

print("\n--- Testing qwen2.5-coder:3b /api/chat with tool ---")
req_data = {
    "model": "qwen2.5-coder:3b",
    "messages": [
        {"role": "user", "content": "Make a modern, responsive website in this directory with index.html, styles.css, and app.js"}
    ],
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "Write",
                "description": "Write a file to disk",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string"},
                        "content": {"type": "string"}
                    },
                    "required": ["file_path", "content"]
                }
            }
        }
    ],
    "stream": False
}

req = urllib.request.Request(
    "http://localhost:11434/api/chat",
    data=json.dumps(req_data).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=30) as response:
        resp = json.loads(response.read().decode("utf-8"))
        print("API Chat Response:")
        print(json.dumps(resp, indent=2))
except Exception as e:
    print("API Chat Error:", e)

print("\n--- Testing qwen2.5-coder:3b /v1/messages ---")
anthropic_data = {
    "model": "qwen2.5-coder:3b",
    "messages": [
        {"role": "user", "content": "Make a modern, responsive website in this directory with index.html, styles.css, and app.js"}
    ],
    "tools": [
        {
            "name": "Write",
            "description": "Write a file to disk",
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
    "max_tokens": 4096
}

req2 = urllib.request.Request(
    "http://localhost:11434/v1/messages",
    data=json.dumps(anthropic_data).encode("utf-8"),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

try:
    with urllib.request.urlopen(req2, timeout=30) as response:
        resp2 = json.loads(response.read().decode("utf-8"))
        print("Anthropic /v1/messages Response:")
        print(json.dumps(resp2, indent=2))
except Exception as e:
    print("Anthropic Error:", e)
