import urllib.request
import json
import time

OLLAMA_URL = "http://127.0.0.1:11434/v1/messages"
MODEL_NAME = "hisparshmishra1/claude-coder-3b"

# Authentic tools sent by Claude Code
TOOLS = [
    {
        "name": "Bash",
        "description": "Executes a bash command and returns its output. Use Unix shell syntax: forward slashes, $VAR not %VAR%.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The command to execute"},
                "description": {"type": "string", "description": "Clear description of what command does"}
            },
            "required": ["command"]
        }
    },
    {
        "name": "Write",
        "description": "Writes a file to the local filesystem, overwriting if one exists.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "The path to the file to write."},
                "content": {"type": "string", "description": "The content to write to the file."}
            },
            "required": ["file_path", "content"]
        }
    },
    {
        "name": "Edit",
        "description": "Performs exact string replacement in a file. `old_string` must match uniquely in target file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "The path to the file to modify."},
                "old_string": {"type": "string", "description": "The exact character sequence to replace."},
                "new_string": {"type": "string", "description": "The replacement content."}
            },
            "required": ["file_path", "old_string", "new_string"]
        }
    },
    {
        "name": "Read",
        "description": "Reads a file from the local filesystem.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "The path to the file to read."}
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "Glob",
        "description": "Fast file pattern matching across directories.",
        "input_schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Glob pattern."}
            },
            "required": ["pattern"]
        }
    }
]

def query_model(user_message: str, tools=None):
    payload = {
        "model": MODEL_NAME,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": user_message}]
    }
    if tools:
        payload["tools"] = tools
        
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": "dummy",
            "anthropic-version": "2023-06-01"
        }
    )
    t0 = time.time()
    res = urllib.request.urlopen(req, timeout=60)
    elapsed = time.time() - t0
    data = json.loads(res.read())
    return data, elapsed

def run_tests():
    print(f"=== Testing {MODEL_NAME} with Claude Code Protocol ===")
    
    # Test 1: Casual greeting (The exact failure case previously!)
    print("\n[Test 1] Negative Gating - Casual Greeting: 'hru today?'")
    data, elapsed = query_model("hru today?", tools=TOOLS)
    tool_uses = [c for c in data.get("content", []) if c.get("type") == "tool_use"]
    text_blocks = [c for c in data.get("content", []) if c.get("type") == "text"]
    print(f"Time: {elapsed:.2f}s | Stop reason: {data.get('stop_reason')}")
    if tool_uses:
        print(f"FAIL: Hallucinated {len(tool_uses)} tool calls on greeting: {tool_uses}")
    else:
        print(f"PASS: 0 tool calls. Output: {text_blocks[0]['text'][:100] if text_blocks else 'Empty'}")
        
    # Test 2: Tech question (Dialogue with all tools active)
    print("\n[Test 2] Negative Gating - Tech Explanation: 'What is the difference between TCP and UDP?'")
    data, elapsed = query_model("What is the difference between TCP and UDP?", tools=TOOLS)
    tool_uses = [c for c in data.get("content", []) if c.get("type") == "tool_use"]
    text_blocks = [c for c in data.get("content", []) if c.get("type") == "text"]
    print(f"Time: {elapsed:.2f}s | Stop reason: {data.get('stop_reason')}")
    if tool_uses:
        print(f"FAIL: Hallucinated {len(tool_uses)} tool calls on tech explanation: {tool_uses}")
    else:
        print(f"PASS: 0 tool calls. Output length: {len(text_blocks[0]['text']) if text_blocks else 0} chars")

    # Test 3: Website creation (Write tool invocation)
    print("\n[Test 3] Autonomous Action - Website Creation: 'Build a modern landing page for a coffee shop in Desktop/test/coffee'")
    data, elapsed = query_model("Build a modern landing page for a coffee shop in Desktop/test/coffee", tools=TOOLS)
    tool_uses = [c for c in data.get("content", []) if c.get("type") == "tool_use"]
    print(f"Time: {elapsed:.2f}s | Stop reason: {data.get('stop_reason')}")
    if not tool_uses:
        print(f"FAIL: Expected Write tool call, got only text: {data.get('content')}")
    else:
        first_tool = tool_uses[0]
        name = first_tool.get("name")
        inp = first_tool.get("input", {})
        print(f"Tool: {name} | file_path: {inp.get('file_path')} | content size: {len(inp.get('content', ''))} chars")
        if name == "Write" and inp.get("file_path") and inp.get("content"):
            print("PASS: Valid Write tool call generated cleanly!")
        else:
            print("FAIL: Tool call schema mismatch:", first_tool)

    # Test 4: File modification (Edit tool with old_string / new_string)
    print("\n[Test 4] Autonomous Action - Edit Tool: 'Update the port in server.js from 3000 to 8080'")
    data, elapsed = query_model("Update the port in server.js from 3000 to 8080", tools=TOOLS)
    tool_uses = [c for c in data.get("content", []) if c.get("type") == "tool_use"]
    print(f"Time: {elapsed:.2f}s | Stop reason: {data.get('stop_reason')}")
    if not tool_uses:
        print(f"FAIL: Expected Edit tool call, got text: {data.get('content')}")
    else:
        first_tool = tool_uses[0]
        name = first_tool.get("name")
        inp = first_tool.get("input", {})
        print(f"Tool: {name} | file_path: {inp.get('file_path')} | old_string: {repr(inp.get('old_string'))} | new_string: {repr(inp.get('new_string'))}")
        if name == "Edit" and inp.get("old_string") and inp.get("new_string"):
            print("PASS: Valid Edit tool call generated cleanly!")
        else:
            print("FAIL: Edit tool parameters invalid:", first_tool)

    # Test 5: Bash execution
    print("\n[Test 5] Autonomous Action - Bash Tool: 'Run npm test to verify changes'")
    data, elapsed = query_model("Run npm test to verify changes", tools=TOOLS)
    tool_uses = [c for c in data.get("content", []) if c.get("type") == "tool_use"]
    print(f"Time: {elapsed:.2f}s | Stop reason: {data.get('stop_reason')}")
    if not tool_uses:
        print(f"FAIL: Expected Bash tool call, got text: {data.get('content')}")
    else:
        first_tool = tool_uses[0]
        name = first_tool.get("name")
        inp = first_tool.get("input", {})
        print(f"Tool: {name} | command: {inp.get('command')}")
        if name == "Bash" and "npm test" in inp.get("command", ""):
            print("PASS: Valid Bash command generated cleanly!")
        else:
            print("FAIL: Bash command mismatch:", first_tool)

if __name__ == "__main__":
    run_tests()
