import urllib.request
import json

with open("dataset/train_1.5b.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx in [1, 2, 3, 5, 7, 8, 9, 12]:
    sample = json.loads(lines[idx])
    chatml = f"<|im_start|>system\n{sample['messages'][0]['content']}<|im_end|>\n<|im_start|>user\n{sample['messages'][1]['content']}<|im_end|>\n<|im_start|>assistant\n"
    
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
        "model": "hisparshmishra1/claude-coder-1.5b",
        "prompt": chatml,
        "raw": True,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "repeat_penalty": 1.0
        },
        "stream": False
    }).encode("utf-8"))
    res = urllib.request.urlopen(req)
    data = json.loads(res.read())
    resp = data.get("response", "").strip()
    print(f"Sample {idx:2d} | User: {sample['messages'][1]['content'][:30]:30s} | Eval: {data.get('eval_count'):3d} | Resp: {repr(resp)[:50]}")
