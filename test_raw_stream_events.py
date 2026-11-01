import urllib.request
import json
from test_clean_template_suite import TOOLS

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}],
    "tools": TOOLS,
    "stream": True
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/v1/messages",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

with urllib.request.urlopen(req) as res:
    for line in res:
        print(line.decode("utf-8").strip())
