import urllib.request
import json

from kaggle_kernel.train import build_system_message, CLAUDE_CODE_TOOLS

sys_content = build_system_message(CLAUDE_CODE_TOOLS)
raw_prompt = f"<|im_start|>system\n{sys_content}<|im_end|>\n<|im_start|>user\nBuild a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>\n<|im_start|>assistant\n"

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({"model": "hisparshmishra1/claude-coder-3b", "prompt": raw_prompt, "raw": True, "stream": False}).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode("utf-8"))
print("Response text:")
print(repr(data.get("response")))
