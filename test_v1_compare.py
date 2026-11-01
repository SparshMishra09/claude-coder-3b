import urllib.request
import json
from test_clean_template_suite import TOOLS

# Let's test calling /v1/messages with system prompt vs without
def call_v1(system=None):
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}],
        "tools": TOOLS,
        "stream": False
    }
    if system:
        payload["system"] = system
    req = urllib.request.Request(
        "http://127.0.0.1:11434/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
    )
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode("utf-8"))

print("v1 without system:")
r_no_sys = call_v1()
print(json.dumps(r_no_sys, indent=2))

print("\nv1 with system:")
r_sys = call_v1("You are Claude Code.")
print(json.dumps(r_sys, indent=2))
