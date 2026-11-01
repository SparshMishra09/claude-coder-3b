import urllib.request
import json
import time

def call_v1(prompt, tools=None):
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}]
    }
    if tools:
        payload["tools"] = tools
    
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
    return json.loads(res.read().decode("utf-8"))

tools = [
    {
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Writes a file to the local filesystem.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["file_path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Runs a command in bash.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"}
                },
                "required": ["command"]
            }
        }
    }
]

print("=== TEST 1: Conversational Gating ('hi') ===")
res1 = call_v1("hi", tools=tools)
print("Stop reason:", res1.get("stop_reason"))
print("Content:", res1.get("content"))

print("\n=== TEST 2: Tech Explanation ('Explain TCP vs UDP') ===")
res2 = call_v1("Explain TCP vs UDP in 2 bullet points", tools=tools)
print("Stop reason:", res2.get("stop_reason"))
print("Content:", res2.get("content"))

print("\n=== TEST 3: Tool Execution ('Build coffee shop site') ===")
res3 = call_v1("Build a modern landing page for a coffee shop in Desktop/test/coffee", tools=tools)
print("Stop reason:", res3.get("stop_reason"))
print("Content:", res3.get("content"))
