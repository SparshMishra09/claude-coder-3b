import json

with open("dataset/train_1.5b.jsonl", "r", encoding="utf-8") as f:
    sample1 = json.loads(f.readlines()[1])
    for msg in sample1["messages"]:
        print(f"=== {msg['role']} ===")
        print(msg['content'])
