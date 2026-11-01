import urllib.request
import json
from test_clean_template_suite import TOOLS

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 4096,
    "messages": [
        {
            "role": "user",
            "content": "Write an index.html file with a modern responsive eCommerce website in this directory"
        }
    ],
    "tools": TOOLS,
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

try:
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode("utf-8"))
        print("Response stop reason:", data.get("stop_reason"))
        content = data.get("content", [])
        print("Content blocks count:", len(content))
        for b in content:
            print("Type:", b.get("type"))
            text = b.get("text", "")
            print("Text preview:", repr(text[:200]))
except Exception as e:
    print("Error:", e)
