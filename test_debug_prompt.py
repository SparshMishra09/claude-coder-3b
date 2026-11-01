import urllib.request
import json

# Let's see what happens if we pass the exact prompt to test-json-parser via /api/generate
payload = {
    "model": "test-json-parser",
    "prompt": "Build a modern landing page for a coffee shop in Desktop/test/coffee",
    "raw": False,
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode("utf-8"))
print("Generated:")
print(repr(data.get("response")[:100]))
