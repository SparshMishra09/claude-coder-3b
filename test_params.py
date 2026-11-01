import requests
import json

resp = requests.post("http://localhost:11434/api/chat", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "messages": [
        {"role": "user", "content": "write a text file in this directory and tell me about yourself in it"}
    ],
    "options": {
        "repeat_penalty": 1.1,
        "repeat_last_n": 64,
        "temperature": 0.2
    },
    "stream": False
})

print(resp.json())
