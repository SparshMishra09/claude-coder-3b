import urllib.request
import json

with open("dataset/train_1.5b.jsonl", "r", encoding="utf-8") as f:
    sample = json.loads(f.readlines()[1])

# Test with <tool_call>\n pre-fill:
chatml = f"<|im_start|>system\n{sample['messages'][0]['content']}<|im_end|>\n<|im_start|>user\n{sample['messages'][1]['content']}<|im_end|>\n<|im_start|>assistant\n<tool_call>\n"

req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
    "model": "hisparshmishra1/claude-coder-1.5b",
    "prompt": chatml,
    "raw": True,
    "options": {
        "temperature": 0.2,
        "repeat_penalty": 1.0
    },
    "stream": False
}).encode("utf-8"))
res = urllib.request.urlopen(req)
data = json.loads(res.read())
print("Response with <tool_call> prefill:")
print(repr(data.get("response")))
print("Eval count:", data.get("eval_count"))
