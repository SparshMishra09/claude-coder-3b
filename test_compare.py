import urllib.request
import json

# Let's inspect what Ollama generates if we call /api/generate with non-raw prompt vs raw prompt
# In /api/generate with non-raw, Ollama uses the TEMPLATE.
# Let's send system and prompt to /api/generate
payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": "Create a file at Desktop/test/coffee/index.html with a simple html header",
    "system": "You are a helpful assistant.",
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
print("Non-raw /api/generate (eval_count):", data.get("eval_count"))
print("Response:", repr(data.get("response")))
