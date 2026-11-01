import urllib.request
import json

def test_call(prompt, tools=None):
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    }
    if tools:
        payload["tools"] = tools
    
    req = urllib.request.Request(
        "http://127.0.0.1:11434/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
    )
    try:
        with urllib.request.urlopen(req) as res:
            return res.status, json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")

tools = [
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
]

status, data = test_call("Create a file at Desktop/test/coffee/index.html with a simple html header", tools)
print(f"Status: {status}")
print("Response JSON:")
print(json.dumps(data, indent=2))
