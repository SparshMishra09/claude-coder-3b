import urllib.request
import json

def test_raw(model, prompt):
    data = {
        "model": model,
        "prompt": prompt,
        "raw": True,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 100
        }
    }
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

prompt1 = "<|im_start|>user\nMake a modern, responsive website in this directory with index.html, styles.css, and app.js<|im_end|>\n<|im_start|>assistant\n"

print("Testing hisparshmishra1/claude-coder-3b raw:")
r1 = test_raw("hisparshmishra1/claude-coder-3b", prompt1)
print("Response:", repr(r1.get("response")))
print("Done reason:", r1.get("done_reason"), "eval_count:", r1.get("eval_count"))

print("\nTesting qwen2.5-coder:3b raw:")
r2 = test_raw("qwen2.5-coder:3b", prompt1)
print("Response:", repr(r2.get("response")[:100]))
print("Done reason:", r2.get("done_reason"), "eval_count:", r2.get("eval_count"))
