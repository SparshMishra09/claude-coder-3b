import urllib.request
import json

# Test 1: Send via /api/generate with template (not raw)
print("--- Test 1: /api/generate with system and prompt ---")
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
    "model": "hisparshmishra1/claude-coder-1.5b",
    "prompt": "Create a directory called test_site using Bash",
    "system": "You are Claude Code.",
    "stream": False
}).encode("utf-8"))
res = urllib.request.urlopen(req)
data = json.loads(res.read())
print("Response:", repr(data.get("response")))
print("Eval count:", data.get("eval_count"))

# Test 2: Send via /api/chat WITHOUT tools
print("\n--- Test 2: /api/chat WITHOUT tools ---")
req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps({
    "model": "hisparshmishra1/claude-coder-1.5b",
    "messages": [
        {"role": "user", "content": "Create a directory called test_site using Bash"}
    ],
    "stream": False
}).encode("utf-8"))
res = urllib.request.urlopen(req)
data = json.loads(res.read())
print("Message:", data.get("message"))
print("Done reason:", data.get("done_reason"))
print("Eval count:", data.get("eval_count"))

# Test 3: Send via /api/chat WITH tools
print("\n--- Test 3: /api/chat WITH tools ---")
req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps({
    "model": "hisparshmishra1/claude-coder-1.5b",
    "messages": [
        {"role": "user", "content": "Create a directory called test_site using Bash"}
    ],
    "tools": [{
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Run command",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"]
            }
        }
    }],
    "stream": False
}).encode("utf-8"))
res = urllib.request.urlopen(req)
data = json.loads(res.read())
print("Message:", data.get("message"))
print("Done reason:", data.get("done_reason"))
print("Eval count:", data.get("eval_count"))
