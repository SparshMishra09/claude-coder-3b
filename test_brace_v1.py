import requests
import json

URL = "http://localhost:11434/v1/messages"
payload = {
    "model": "test-brace",
    "max_tokens": 1024,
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
    ],
    "messages": [
        {"role": "user", "content": "build me a basic website in tis directory"}
    ]
}

resp = requests.post(URL, json=payload, headers={"Content-Type": "application/json"}, timeout=60)
print(f"Status Code: {resp.status_code}")
data = resp.json()
print("STOP REASON:", data.get("stop_reason"))
print("CONTENT:")
for c in data.get("content", []):
    print(" - Type:", c.get("type"))
    if c.get("type") == "tool_use":
        print("   Tool name:", c.get("name"))
        print("   Tool input:", c.get("input"))
    else:
        print("   Text:", repr(c.get("text")))
