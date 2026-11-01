import requests
import json

payload = {
    "model": "test-cleantag",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "build me a basic website in tis directory"}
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

resp = requests.post("http://localhost:11434/v1/messages", json=payload, headers={"Content-Type": "application/json"}, timeout=60)
print(f"Status: {resp.status_code}")
data = resp.json()
print("Stop reason:", data.get("stop_reason"))
print("Content:")
for c in data.get("content", []):
    print(" - Type:", c.get("type"))
    if c.get("type") == "tool_use":
        print("   Tool name:", c.get("name"))
        print("   Tool input:", c.get("input"))
    else:
        print("   Text:", repr(c.get("text")))
