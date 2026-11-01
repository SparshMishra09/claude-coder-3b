import urllib.request
import json

# Let's inspect what Ollama's template renders!
# In serving/Modelfile:
# TEMPLATE """{{- if .Suffix }}...
# {{- else if .Messages }}
# {{- if or .System .Tools }}<|im_start|>system
# You are Claude Code, an autonomous AI software engineer. You have full capability and permission to create, inspect, and modify files in this workspace. When asked to create, edit, or build files or websites, invoke the appropriate tools cleanly without conversational filler.
# {{- if .Tools }}
#
# # Tools
# ...

# Notice: In serving/Modelfile:
# Line 5: {{- if or .System .Tools }}<|im_start|>system
# Line 6: You are Claude Code, an autonomous AI software engineer...
# Line 26: {{- end }}<|im_end|>
# Line 27: {{ end }}
# Line 30: {{- if eq .Role "user" }}<|im_start|>user
# Line 31: {{ .Content }}<|im_end|>
# Line 44: {{- if and (ne .Role "assistant") $last }}<|im_start|>assistant
# Line 45: {{ end }}

# Wait! Look at lines 26-27:
# Line 26 is {{- end }} for {{- if .Tools }}
# Line 27 is {{ end }} for {{- if or .System .Tools }}!
# But what is between <|im_end|> and {{ end }}?
# A NEWLINE!
# And what is between line 27 and line 28?
# A NEWLINE!
# And what is at line 44:
# {{- if and (ne .Role "assistant") $last }}<|im_start|>assistant
# {{ end }}
# Notice: there is a NEWLINE after <|im_start|>assistant!
# So it renders: "<|im_start|>assistant\n\n" or "<|im_start|>assistant\n"!

# Let's write a python function to simulate the exact Go template rendering of serving/Modelfile:
def render_template(system, tools, messages):
    out = ""
    # System block
    if system or tools:
        out += "<|im_start|>system\n"
        out += "You are Claude Code, an autonomous AI software engineer. You have full capability and permission to create, inspect, and modify files in this workspace. When asked to create, edit, or build files or websites, invoke the appropriate tools cleanly without conversational filler."
        if tools:
            out += "\n\n# Tools\n\nYou may call one or more functions to assist with the user query.\n\nYou are provided with function signatures within <tools></tools>:\n<tools>\n"
            for t in tools:
                fn = t.get("function", t)
                out += json.dumps({"type": "function", "function": fn}) + "\n"
            out += "</tools>\n\n"
            out += "For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text.\n"
            out += "The 'name' field MUST be EXACTLY the tool name (e.g. 'Write', 'Edit', 'Bash', 'Read') with no extra words.\n"
            out += "<tool_call>\n{\"name\": <exact-tool-name>, \"arguments\": <args-json-object>}\n</tool_call>"
        out += "<|im_end|>\n"
    
    for i, m in enumerate(messages):
        last = (i == len(messages) - 1)
        role = m["role"]
        content = m.get("content", "")
        if role == "user":
            out += f"<|im_start|>user\n{content}<|im_end|>\n"
        elif role == "assistant":
            out += f"<|im_start|>assistant\n{content}"
            if not last:
                out += "<|im_end|>\n"
        if role != "assistant" and last:
            out += "<|im_start|>assistant\n"
    return out

tools_from_clean = [
    {
        "name": "Write",
        "description": "Writes a file to the local filesystem.",
        "parameters": {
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
        "parameters": {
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
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string"},
                "description": {"type": "string"}
            },
            "required": ["command"]
        }
    }
]

msgs = [{"role": "user", "content": "Build a modern dark-mode calculator in Desktop/test/calculator"}]
rendered = render_template("You are Claude Code.", tools_from_clean, msgs)

print("RENDERED PROMPT LENGTH:", len(rendered))

# Now let's send this rendered prompt directly to /api/generate (raw=True) to see what happens!
req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps({
        "model": "hisparshmishra1/claude-coder-3b",
        "prompt": rendered,
        "raw": True,
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": 100}
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req) as res:
    d = json.loads(res.read().decode("utf-8"))
    print("API GENERATE RAW WITH RENDERED:")
    print("eval_count:", d.get("eval_count"))
    print("response:", repr(d.get("response")[:100]))
