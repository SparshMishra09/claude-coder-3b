import requests
import json

# Check with Ollama /api/chat with stream: False
r = requests.post("http://localhost:11434/api/chat", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "messages": [
        {"role": "user", "content": "write a text file in this directory and tell me about yourself in it"}
    ],
    "stream": False
})

print("API CHAT RESPONSE:")
print(r.json())
