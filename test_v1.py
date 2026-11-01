import urllib.request
import json
import test_claude_coder_3b as t

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Build a modern landing page for a coffee shop in Desktop/test/coffee"}],
    "tools": t.TOOLS
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-api-key": "dummy",
        "anthropic-version": "2023-06-01"
    }
)

res = urllib.request.urlopen(req)
raw_body = res.read().decode('utf-8')
print("RAW BODY FROM /v1/messages:")
print(raw_body)
