import test_claude_coder_3b as t
from dataset.generate_dataset_v3_claudecode import FULL_SYSTEM_PROMPT
import urllib.request
import urllib.error
import json

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "max_tokens": 1024,
    "system": FULL_SYSTEM_PROMPT,
    "messages": [{"role": "user", "content": "Execute `npm test` in the terminal"}],
    "tools": t.TOOLS
}

req = urllib.request.Request(
    t.OLLAMA_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-api-key": "dummy",
        "anthropic-version": "2023-06-01"
    }
)

try:
    res = urllib.request.urlopen(req)
    data = json.loads(res.read())
    print("SUCCESS:")
    print(json.dumps(data, indent=2))
except urllib.error.HTTPError as e:
    print("HTTP ERROR:", e.code)
    print(e.read().decode("utf-8"))
