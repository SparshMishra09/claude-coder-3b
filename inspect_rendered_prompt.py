import sys
sys.stdout.reconfigure(encoding='utf-8')
import requests
import json

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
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

r = requests.post("http://localhost:11434/api/chat", json={
    "model": "hisparshmishra1/claude-coder-3b",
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

print("API CHAT RAW RESPONSE:")
print(json.dumps(r.json(), indent=2, ensure_ascii=False))
