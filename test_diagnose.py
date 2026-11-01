import urllib.request
import json

def test_p(prompt_text, desc):
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
        "model": "hisparshmishra1/claude-coder-1.5b",
        "prompt": prompt_text,
        "raw": True,
        "stream": False
    }).encode("utf-8"))
    res = urllib.request.urlopen(req)
    data = json.loads(res.read())
    print(f"--- {desc} ---")
    print("Response:", repr(data.get("response"))[:100])
    print("Eval count:", data.get("eval_count"))

# 1. No tool instructions, just system prompt + user
test_p("""<|im_start|>system
You are Claude Code, an expert coding assistant built to write, inspect, debug, and run code directly in the user's local terminal and workspace.<|im_end|>
<|im_start|>user
Find all typescript files in the workspace<|im_end|>
<|im_start|>assistant
""", "1. Simple system + user")

# 2. Add # Tools section without XML tags mention
test_p("""<|im_start|>system
You are Claude Code.
# Tools
You can call functions using <tool_call> tags.
{"name": "GlobTool", "description": "Find files"}<|im_end|>
<|im_start|>user
Find all typescript files in the workspace<|im_end|>
<|im_start|>assistant
""", "2. Tools section simple")

# 3. Exactly as train.jsonl sample 1
with open("dataset/train_1.5b.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()
    sample1 = json.loads(lines[1])
    # Reconstruct ChatML
    chatml = ""
    for msg in sample1["messages"][:-1]:
        chatml += f"<|im_start|>{msg['role']}\n{msg['content']}<|im_end|>\n"
    chatml += "<|im_start|>assistant\n"
    test_p(chatml, "3. Exact sample 1 prompt from train_1.5b.jsonl")
    print("Target assistant was:", repr(sample1["messages"][-1]["content"])[:100])
