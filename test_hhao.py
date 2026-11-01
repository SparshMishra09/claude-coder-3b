import urllib.request
import json

payload = {
    "model": "hhao/qwen2.5-coder-tools:3b",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "build me a basic website in this directory"}],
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
    with urllib.request.urlopen(req, timeout=60) as res:
        data = json.loads(res.read())
        print("HHAO QWEN RESPONSE:")
        print("Stop reason:", data.get("stop_reason"))
        print("Content:", json.dumps(data.get("content"), indent=2))
except Exception as e:
    print("Error:", e)
