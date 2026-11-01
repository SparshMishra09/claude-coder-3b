import urllib.request
import json

with open("dataset/train_1.5b.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx in [0, 1, 2, 3, 4, 10, 50, 100, 500, 1000, 2000]:
    if idx >= len(lines):
        continue
    sample = json.loads(lines[idx])
    chatml = ""
    for msg in sample["messages"][:-1]:
        chatml += f"<|im_start|>{msg['role']}\n{msg['content']}<|im_end|>\n"
    chatml += "<|im_start|>assistant\n"
    
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
        "model": "hisparshmishra1/claude-coder-1.5b",
        "prompt": chatml,
        "raw": True,
        "stream": False
    }).encode("utf-8"))
    res = urllib.request.urlopen(req)
    data = json.loads(res.read())
    resp = data.get("response", "").strip()
    target = sample["messages"][-1]["content"].strip()
    print(f"Sample {idx:4d} | User: {sample['messages'][-2]['content'][:30]:30s} | Eval: {data.get('eval_count'):3d} | Resp: {repr(resp)[:40]}")
