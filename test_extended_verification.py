import urllib.request
import json

def test_messages(messages, tools=None):
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "messages": messages,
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
    {"name": "Write", "description": "Writes a file.", "input_schema": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}},
    {"name": "Edit", "description": "Edits a file.", "input_schema": {"type": "object", "properties": {"file_path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}}, "required": ["file_path", "old_string", "new_string"]}},
    {"name": "Read", "description": "Reads a file.", "input_schema": {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}},
    {"name": "Bash", "description": "Runs a command.", "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}},
    {"name": "Glob", "description": "Finds files by glob pattern.", "input_schema": {"type": "object", "properties": {"pattern": {"type": "string"}}, "required": ["pattern"]}},
    {"name": "Grep", "description": "Searches for a regex pattern.", "input_schema": {"type": "object", "properties": {"pattern": {"type": "string"}}, "required": ["pattern"]}}
]

print("=== Scenario A: Distraction Query (Contains word 'write') ===")
rA = test_messages([{"role": "user", "content": "Write down your thoughts on microservices vs monoliths."}], TOOLS)
print("Stop Reason:", rA["stop_reason"])
print("Tool Count:", len(rA["tools"]))
print("Text length:", len(rA["text"]))
print("Text preview:", repr(rA["text"][:100]))

print("\n=== Scenario B: Search Code with Grep ===")
rB = test_messages([{"role": "user", "content": "Search for all occurrences of 'API_KEY' in the codebase"}], TOOLS)
print("Stop Reason:", rB["stop_reason"])
print("Tool Count:", len(rB["tools"]))
if rB["tools"]:
    print("Tool Name:", rB["tools"][0]["name"])
    print("Args:", rB["tools"][0]["args"])

print("\n=== Scenario C: Multi-Turn Conversation ===")
# Turn 1: User asks to create website
print("Turn 1: Create coffee website")
rC1 = test_messages([{"role": "user", "content": "Create a landing page for our cafe at Desktop/test/cafe"}], TOOLS)
print(" Turn 1 Stop Reason:", rC1["stop_reason"])
if rC1["tools"]:
    tool_call_1 = rC1["tools"][0]
    print(" Turn 1 Tool:", tool_call_1["name"], tool_call_1["args"].get("file_path"))
    
    # Turn 2: User returns tool result and asks for style.css
    print("Turn 2: Provide tool result and ask for stylesheet")
    messages_turn2 = [
        {"role": "user", "content": "Create a landing page for our cafe at Desktop/test/cafe"},
        {"role": "assistant", "content": None, "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": tool_call_1["name"], "arguments": json.dumps(tool_call_1["args"])}}]},
        {"role": "user", "content": "File Desktop/test/cafe/index.html created successfully. Now please create Desktop/test/cafe/style.css with beautiful styling."}
    ]
    rC2 = test_messages(messages_turn2, TOOLS)
    print(" Turn 2 Stop Reason:", rC2["stop_reason"])
    if rC2["tools"]:
        tool_call_2 = rC2["tools"][0]
        print(" Turn 2 Tool:", tool_call_2["name"], tool_call_2["args"].get("file_path"))
        
        # Turn 3: User says thank you and asks technical question
        print("Turn 3: Thank you and general tech question")
        messages_turn3 = messages_turn2 + [
            {"role": "assistant", "content": None, "tool_calls": [{"id": "call_2", "type": "function", "function": {"name": tool_call_2["name"], "arguments": json.dumps(tool_call_2["args"])}}]},
            {"role": "user", "content": "The stylesheet looks great, thank you! What is the difference between flexbox and grid in CSS?"}
        ]
        rC3 = test_messages(messages_turn3, TOOLS)
        print(" Turn 3 Stop Reason:", rC3["stop_reason"])
        print(" Turn 3 Tool Count:", len(rC3["tools"]))
        print(" Turn 3 Text Preview:", repr(rC3["text"][:120]))
