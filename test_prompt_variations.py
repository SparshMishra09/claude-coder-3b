import urllib.request
import json
from test_clean_template_suite import TOOLS

def test_prompt(user_text):
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 2048,
        "messages": [{"role": "user", "content": user_text}],
        "tools": TOOLS,
        "stream": False
    }
    req = urllib.request.Request(
        "http://127.0.0.1:11434/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
    )
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode("utf-8"))
        print(f"Prompt: {user_text}")
        print("  Stop reason:", data.get("stop_reason"))
        print("  Usage:", data.get("usage"))
        content = data.get("content")
        if content:
            print("  Content preview:", repr(content[0].get("text", "")[:100]))
        else:
            print("  Content: None")

test_prompt("Build a modern landing page for a coffee shop in Desktop/testy")
test_prompt("Create a website in Desktop/testy with index.html")
test_prompt("Make a modern, responsive website in Desktop/testy")
