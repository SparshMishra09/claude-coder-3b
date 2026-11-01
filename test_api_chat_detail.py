import urllib.request
import json
from test_check_rendered import tools_from_clean

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "messages": [
        {"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}
    ],
    "tools": [
        {
            "type": "function",
            "function": t
        }
        for t in tools_from_clean
    ],
    "stream": False,
    "options": {
        "temperature": 0.1
    }
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/chat",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode("utf-8"))
        print("API CHAT RESPONSE:")
        print("done_reason:", data.get("done_reason"))
        print("prompt_eval_count:", data.get("prompt_eval_count"))
        print("eval_count:", data.get("eval_count"))
        print("message:", data.get("message"))
except Exception as e:
    print("Error:", e)
