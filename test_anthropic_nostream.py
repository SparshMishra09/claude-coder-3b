import urllib.request
import json
from test_clean_template_suite import TOOLS

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}],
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
        print("ANTHROPIC /v1/messages NON-STREAMING RESPONSE:")
        print(json.dumps(data, indent=2))
except Exception as e:
    print("Error:", e)
