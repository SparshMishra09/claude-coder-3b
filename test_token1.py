import urllib.request
import json

prompt = """<|im_start|>system
You are Claude Code, an expert coding assistant built to write, inspect, debug, and run code directly in the user's local terminal and workspace.
When answering questions or greetings, be direct, helpful, and concise.
When interacting with the filesystem or running commands, invoke the appropriate tools cleanly without unnecessary conversational filler.
Never call dummy placeholder tools or invent nonexistent parameters.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools> XML tags:
<tools>
{"type": "function", "function": {"name": "GlobTool", "description": "Search for files matching a glob pattern across directories.", "parameters": {"type": "object", "properties": {"pattern": {"type": "string", "description": "Glob pattern (e.g. '**/*.py', 'src/**/*.ts')."}, "path": {"type": "string", "description": "Directory to search in."}}, "required": ["pattern"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:
<tool_call>
{"name": "<function-name>", "arguments": <args-json-object>}
</tool_call><|im_end|>
<|im_start|>user
Find all typescript files in the workspace<|im_end|>
<|im_start|>assistant
"""

req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({
    "model": "hisparshmishra1/claude-coder-1.5b",
    "prompt": prompt,
    "raw": True,
    "stream": True
}).encode("utf-8"))
res = urllib.request.urlopen(req)
for line in res:
    if line.strip():
        data = json.loads(line)
        print("Token:", repr(data.get("response")), "Done:", data.get("done"), "Done Reason:", data.get("done_reason"))
