import urllib.request
import json
from test_clean_template_suite import TOOLS

# Let's inspect what Ollama's /api/chat does when .System is "You are Claude Code."
payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "messages": [
        {"role": "system", "content": "You are Claude Code."},
        {"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}
    ],
    "tools": [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["input_schema"]
            }
        }
        for t in TOOLS
    ],
    "stream": False,
    "options": {
        "stop": []  # remove all stop tokens to see what token it generates!
    }
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/chat",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode("utf-8"))
        print("API CHAT WITH SYSTEM MESSAGE (no stop tokens):")
        print("Content:", repr(data.get("message", {}).get("content")[:100]))
        print("Done reason:", data.get("done_reason"))
        print("Eval count:", data.get("eval_count"))
except Exception as e:
    print("Error:", e)
