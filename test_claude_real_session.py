import requests
import json

data = json.load(open("claude_exact_request.json"))
# Add the failing user prompt:
data["messages"].append({
    "role": "user",
    "content": "build me a basic website in tis directory"
})
data["model"] = "hisparshmishra1/claude-coder-3b"
data["stream"] = False

resp = requests.post("http://localhost:11434/v1/messages", json=data, headers={"Content-Type": "application/json"}, timeout=120)
print(f"Status: {resp.status_code}")
res_json = resp.json()
print("Stop Reason:", res_json.get("stop_reason"))
print("Content:")
for c in res_json.get("content", []):
    print("  Type:", c.get("type"))
    if c.get("type") == "tool_use":
        print("    Tool:", c.get("name"))
        print("    Input keys:", list(c.get("input", {}).keys()))
    else:
        print("    Text:", repr(c.get("text", "")[:150]))
