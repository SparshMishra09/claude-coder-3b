import urllib.request
import json

def test_query(prompt, tools=None):
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True
    }
    if tools:
        payload["tools"] = tools

    req = urllib.request.Request(
        "http://127.0.0.1:11434/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
    )
    
    events = []
    with urllib.request.urlopen(req) as res:
        for line in res:
            line_str = line.decode("utf-8").strip()
            if line_str.startswith("data: "):
                try:
                    events.append(json.loads(line_str[6:]))
                except Exception:
                    pass
                    
    # Parse events
    tool_uses = []
    text_chunks = []
    stop_reason = None
    
    for ev in events:
        if ev.get("type") == "content_block_start":
            cb = ev.get("content_block", {})
            if cb.get("type") == "tool_use":
                tool_uses.append({"name": cb.get("name"), "id": cb.get("id"), "json_chunks": []})
        elif ev.get("type") == "content_block_delta":
            delta = ev.get("delta", {})
            if delta.get("type") == "text_delta":
                text_chunks.append(delta.get("text", ""))
            elif delta.get("type") == "input_json_delta" and tool_uses:
                tool_uses[-1]["json_chunks"].append(delta.get("partial_json", ""))
        elif ev.get("type") == "message_delta":
            stop_reason = ev.get("delta", {}).get("stop_reason")
            
    full_text = "".join(text_chunks).strip()
    full_tools = []
    for tu in tool_uses:
        raw_json = "".join(tu["json_chunks"])
        try:
            parsed_args = json.loads(raw_json)
        except Exception:
            parsed_args = raw_json
        full_tools.append({"name": tu["name"], "args": parsed_args})
        
    return {
        "text": full_text,
        "tools": full_tools,
        "stop_reason": stop_reason
    }

TOOLS = [
    {
        "name": "Write",
        "description": "Writes a file to the local filesystem.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["file_path", "content"]
        }
    },
    {
        "name": "Edit",
        "description": "Performs exact string replacements in an existing file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "old_string": {"type": "string"},
                "new_string": {"type": "string"}
            },
            "required": ["file_path", "old_string", "new_string"]
        }
    },
    {
        "name": "Bash",
        "description": "Runs a command in the bash shell.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string"},
                "description": {"type": "string"}
            },
            "required": ["command"]
        }
    }
]

print("--- Test 1: Greeting 'hi' ---")
r1 = test_query("hi", TOOLS)
print("Stop Reason:", r1["stop_reason"])
print("Tool Count:", len(r1["tools"]))
print("Text:", repr(r1["text"][:120]))

print("\n--- Test 2: Greeting 'how are you doing today?' ---")
r2 = test_query("how are you doing today?", TOOLS)
print("Stop Reason:", r2["stop_reason"])
print("Tool Count:", len(r2["tools"]))
print("Text:", repr(r2["text"][:120]))

print("\n--- Test 3: Technical 'Explain TCP vs UDP' ---")
r3 = test_query("Explain the difference between TCP and UDP", TOOLS)
print("Stop Reason:", r3["stop_reason"])
print("Tool Count:", len(r3["tools"]))
print("Text preview:", repr(r3["text"][:120]))

print("\n--- Test 4: File Creation 'Build a modern dark-mode calculator in Desktop/test/calculator' ---")
r4 = test_query("Build a modern dark-mode calculator in Desktop/test/calculator", TOOLS)
print("Stop Reason:", r4["stop_reason"])
print("Tool Count:", len(r4["tools"]))
if r4["tools"]:
    print("Tool Name:", r4["tools"][0]["name"])
    print("File Path:", r4["tools"][0]["args"].get("file_path"))
    print("Content preview:", repr(r4["tools"][0]["args"].get("content", "")[:80]))

print("\n--- Test 5: Bash Execution 'Run pytest in the terminal' ---")
r5 = test_query("Run `pytest` in the terminal", TOOLS)
print("Stop Reason:", r5["stop_reason"])
print("Tool Count:", len(r5["tools"]))
if r5["tools"]:
    print("Tool Name:", r5["tools"][0]["name"])
    print("Command:", r5["tools"][0]["args"].get("command"))

print("\n--- Test 6: Edit File 'Change TIMEOUT from 10 to 60 in src/config.ts' ---")
r6 = test_query("Change TIMEOUT from 10 to 60 in src/config.ts", TOOLS)
print("Stop Reason:", r6["stop_reason"])
print("Tool Count:", len(r6["tools"]))
if r6["tools"]:
    print("Tool Name:", r6["tools"][0]["name"])
    print("Args:", r6["tools"][0]["args"])
