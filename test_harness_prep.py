import json
import re

with open('claude_extracted_harness.json', 'r', encoding='utf-8') as f:
    harness = json.load(f)
sys_blocks = harness.get('system', [])
full_sys = "\n\n".join(sys_blocks)
print(f"Loaded full system harness: {len(full_sys)} chars")

with open('claude_real_tools.json', 'r', encoding='utf-8') as f:
    tools = json.load(f)
print(f"Loaded real tools: {len(tools)} tools")

# Let's filter to the primary tools Claude Code uses most
core_tool_names = {"Write", "Edit", "Read", "Bash", "Glob", "Grep", "NotebookEdit", "AskUserQuestion", "ListAgents", "TaskStop", "SendMessage", "Skill"}
filtered_tools = []
for t in tools:
    name = t.get('name') or t.get('function', {}).get('name')
    if name in core_tool_names:
        # Normalize to standard Ollama / OpenAI function format
        if "function" in t:
            filtered_tools.append(t)
        else:
            filtered_tools.append({
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "parameters": t.get("input_schema") or t.get("parameters") or {"type": "object", "properties": {}}
                }
            })

print(f"Filtered to {len(filtered_tools)} core tools:")
for t in filtered_tools:
    print(" -", t["function"]["name"])
