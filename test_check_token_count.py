import urllib.request
import json

# Let's inspect tokenization in Ollama
# We can use /api/chat or /api/generate to see how many tokens "<tool_call>" takes
req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({
        "model": "hisparshmishra1/claude-coder-3b",
        "prompt": "<tool_call>",
        "raw": True,
        "stream": False
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req) as res:
    d = json.loads(res.read().decode("utf-8"))
    print("prompt_eval_count for '<tool_call>':", d.get("prompt_eval_count"))

req2 = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({
        "model": "hisparshmishra1/claude-coder-3b",
        "prompt": "<|im_start|>",
        "raw": True,
        "stream": False
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req2) as res:
    d2 = json.loads(res.read().decode("utf-8"))
    print("prompt_eval_count for '<|im_start|>':", d2.get("prompt_eval_count"))
