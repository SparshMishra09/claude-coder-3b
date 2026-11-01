import urllib.request
import json

# 1. From test_tool_name_write.py (WHICH WORKED AND GENERATED CODE!)
tools_instruction = """# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{"type": "function", "function": {"name": "Write", "description": "write files to disk", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}}
{"type": "function", "function": {"name": "Bash", "description": "execute shell commands", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text.
The 'name' field MUST be EXACTLY the tool name ('Write' or 'Bash') with no extra words.
<tool_call>
{"name": <exact-tool-name>, "arguments": <args-json-object>}
</tool_call>"""

working_prompt = f"<|im_start|>system\nYou are Claude Code, an autonomous AI software engineer.\n\n{tools_instruction}<|im_end|>\n<|im_start|>user\nCreate an index.html file with a modern responsive landing page<|im_end|>\n<|im_start|>assistant\n"

# Let's test working_prompt directly with /api/generate
req1 = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({
        "model": "hisparshmishra1/claude-coder-3b",
        "prompt": working_prompt,
        "raw": True,
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 100}
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req1) as res:
    d1 = json.loads(res.read().decode("utf-8"))
    print("WORKING PROMPT RESULT:")
    print("eval_count:", d1.get("eval_count"))
    print("response:", repr(d1.get("response")[:100]))

# Now let's test what Ollama's TEMPLATE renders when we pass messages to /api/chat!
