import requests
import json

payload = {
    "model": "test-brace",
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
    ],
    "stream": False
}

r = requests.post("http://localhost:11434/api/chat", json={
    "model": "test-brace",
    "messages": payload["messages"],
    "tools": [{
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Writes full content to a file at file_path.",
            "parameters": payload["tools"][0]["input_schema"]
        }
    }],
    "stream": False
})

print("API CHAT RESPONSE FOR TEST-BRACE:")
print(json.dumps(r.json(), indent=2))
