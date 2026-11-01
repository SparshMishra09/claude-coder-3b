import urllib.request
import json

with open("dataset/train_1.5b.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

count = 0
for idx, line in enumerate(lines):
    sample = json.loads(line)
    # Check if assistant in messages[2] or messages[1] has <tool_call>
    if len(sample["messages"]) >= 3 and "<tool_call>" in sample["messages"][2]["content"]:
        count += 1
        chatml = f"<|im_start|>system\n{sample['messages'][0]['content']}<|im_end|>\n<|im_start|>user\n{sample['messages'][1]['content']}<|im_end|>\n<|im_start|>assistant\n"
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
            "model": "hisparshmishra1/claude-coder-1.5b",
            "prompt": chatml,
            "raw": True,
            "stream": False
        }).encode("utf-8"))
        res = urllib.request.urlopen(req)
        data = json.loads(res.read())
        resp = data.get("response", "").strip()
        print(f"Sample {idx:4d} | User: {sample['messages'][1]['content'][:30]:30s} | Eval: {data.get('eval_count'):3d} | Resp: {repr(resp)[:40]}")
        if count >= 8:
            break
