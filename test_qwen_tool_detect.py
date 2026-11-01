import urllib.request
import json

payload = {
    "model": "qwen2.5-coder:3b",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "Fetch the current weather in London using the get_weather tool."}
    ],
    "tools": [
        {
            "name": "get_weather",
            "description": "Get current weather for a city",
            "input_schema": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        }
    ],
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode("utf-8"))
        print("QWEN2.5-CODER /v1/messages RESPONSE:")
        print(json.dumps(data, indent=2))
except Exception as e:
    print("Error:", e)
