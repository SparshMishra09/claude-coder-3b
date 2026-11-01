import requests
import json

URL = "http://localhost:11434/v1/messages"
HEADERS = {"Content-Type": "application/json"}

TOOLS = [
    {
        "name": "Write",
        "description": "Writes full content to a file at file_path.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "The path to the file to write."},
                "content": {"type": "string", "description": "The content to write."}
            },
            "required": ["file_path", "content"]
        }
    },
    {
        "name": "Bash",
        "description": "Run a bash command.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The command to run."}
            },
            "required": ["command"]
        }
    }
]

PROMPTS = [
    "build me a basic website in tis directory",
    "coudl you nwo make a small wbesite in thsi directory",
    "make js website an dopen it for me so i can chekc it out",
    "hi",
    "write a text file int hsi direcotyr and tell me baotu yourself in it"
]

for p in PROMPTS:
    payload = {
        "model": "hisparshmishra1/claude-coder-3b",
        "max_tokens": 1024,
        "tools": TOOLS,
        "messages": [{"role": "user", "content": p}]
    }
    resp = requests.post(URL, json=payload, headers=HEADERS, timeout=60)
    data = resp.json()
    stop_reason = data.get("stop_reason")
    content = data.get("content", [])
    print(f"\n==========================================")
    print(f"PROMPT: '{p}'")
    print(f"STOP REASON: {stop_reason}")
    for item in content:
        itype = item.get("type")
        if itype == "tool_use":
            print(f"  [TOOL_USE SUCCESS] -> name: {item.get('name')}, args: {item.get('input')}")
        elif itype == "text":
            print(f"  [TEXT] -> {item.get('text')[:120]}")
