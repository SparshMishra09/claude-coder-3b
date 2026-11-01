import urllib.request
import json

# Let's see what Ollama's template currently looks like
req = urllib.request.Request(
    "http://127.0.0.1:11434/api/show",
    data=json.dumps({"name": "hisparshmishra1/claude-coder-1.5b"}).encode("utf-8")
)
res = urllib.request.urlopen(req)
data = json.loads(res.read())
template = data.get("template", "")

print("=== Modelfile Template Tool Calls section ===")
for line in template.split("\n"):
    if "Tool" in line or "tool" in line:
        print(line)
