import requests

payload = {
    "model": "test-nametag",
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

r1 = requests.post("http://localhost:11434/v1/messages", json=payload, headers={"Content-Type": "application/json"})
print("Status code:", r1.status_code)
print("Raw text:", repr(r1.text))
