import requests
import json

payload = {
    "model": "test-nametag",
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

# 1. Test Anthropic /v1/messages
r1 = requests.post("http://localhost:11434/v1/messages", json=payload, headers={"Content-Type": "application/json"})
d1 = r1.json()
print("=== /v1/messages RESPONSE ===")
print("Stop reason:", d1.get("stop_reason"))
print("Content:", json.dumps(d1.get("content"), indent=2))

# 2. Test Ollama /api/chat
r2 = requests.post("http://localhost:11434/api/chat", json={
    "model": "test-nametag",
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
d2 = r2.json()
print("\n=== /api/chat RESPONSE ===")
msg = d2.get("message", {})
print("Content:", repr(msg.get("content")))
print("Tool calls:", json.dumps(msg.get("tool_calls"), indent=2))
