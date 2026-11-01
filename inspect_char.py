import sys
sys.stdout.reconfigure(encoding='utf-8')
import requests
import json

data = json.load(open("claude_exact_request.json"))
data["messages"].append({
    "role": "user",
    "content": "build me a basic website in tis directory"
})
data["model"] = "hisparshmishra1/claude-coder-3b"
data["stream"] = False

resp = requests.post("http://localhost:11434/v1/messages", json=data, headers={"Content-Type": "application/json"}, timeout=120)
res_json = resp.json()
print("STOP REASON:", res_json.get("stop_reason"))
for c in res_json.get("content", []):
    print("TYPE:", c.get("type"))
    txt = c.get("text", "")
    print("LEN:", len(txt))
    print("RAW BYTES of first 50 chars:", [hex(ord(ch)) for ch in txt[:50]])
    print("TEXT EXCERPT:")
    print(txt[:300])
