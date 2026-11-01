import urllib.request
import json
from test_clean_template_suite import TOOLS

# Let's see what /api/chat produces for the exact same message and tools!
payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "messages": [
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
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/chat",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode("utf-8"))
        print("API CHAT RESPONSE:")
        print("Message:", repr(data.get("message")))
        print("Done reason:", data.get("done_reason"))
        print("Eval count:", data.get("eval_count"))
except Exception as e:
    print("Error:", e)
