import json

with open("dataset/train_v4.jsonl", "r", encoding="utf-8") as f:
    for i in range(10):
        line = f.readline()
        if not line: break
        obj = json.loads(line)
        msgs = obj["messages"]
        print(f"=== SAMPLE {i+1} ===")
        for m in msgs:
            role = m["role"]
            content = m["content"]
            if role == "system":
                print(f"  system len: {len(content)}")
            elif role == "user":
                print(f"  user: {content[:80]}")
            elif role == "assistant":
                print(f"  assistant: {content[:100]}")
