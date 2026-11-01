import urllib.request
import json
import subprocess
import time
import sys

modelfile_content = """FROM ./claude-coder-3b-q4_k_m.gguf

TEMPLATE \"\"\"{{- if .Suffix }}<|fim_prefix|>{{ .Prompt }}<|fim_suffix|>{{ .Suffix }}<|fim_middle|>
{{- else if .Messages }}
{{- if or .System .Tools }}<|im_start|>system
{{- if .System }}
{{ .System }}
{{- end }}
{{- if .Tools }}

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools>:
<tools>
{{- range .Tools }}
{"type": "function", "function": {{ .Function }}}
{{- end }}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.
<tool_call>
{"name": <function-name>, "arguments": <args-json-object>}
</tool_call>

CRITICAL DIRECTIVE: When asked to build, create, or make a website or app, immediately invoke the Write tool to create index.html with complete working code.
{{- end }}<|im_end|>
{{ end }}
{{- range $i, $_ := .Messages }}
{{- $last := eq (len (slice $.Messages $i)) 1 -}}
{{- if eq .Role "user" }}<|im_start|>user
{{ .Content }}<|im_end|>
{{ else if eq .Role "assistant" }}<|im_start|>assistant
{{ if .Content }}{{ .Content }}
{{- else if .ToolCalls }}<tool_call>
{{ range .ToolCalls }}{"name": "{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}
{{ end }}</tool_call>
{{- end }}{{ if not $last }}<|im_end|>
{{ end }}
{{- else if eq .Role "tool" }}<|im_start|>user
<tool_response>
{{ .Content }}
</tool_response><|im_end|>
{{ end }}
{{- if and (ne .Role "assistant") $last }}<|im_start|>assistant
{{ end }}
{{- end }}
{{- else }}
{{- if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ end }}{{ .Response }}{{ if .Response }}<|im_end|>{{ end }}\"\"\"

SYSTEM \"\"\"You are Claude Code, an autonomous AI software engineer. You have full capability and permission to create, write, and run code, websites, and scripts directly in the user's workspace. When asked to build, create, or make any website or application (e.g., 'make a website', 'build an ecommerce site'), take immediate proactive action by invoking the Write tool to create complete, working files (index.html, styles.css, app.js). Make all design and layout choices autonomously without asking conversational questions. When answering greetings or questions, be direct and concise with zero tool calls.\"\"\"

PARAMETER stop "<|im_end|>"
PARAMETER stop "<|endoftext|>"

PARAMETER temperature 0.2
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.0
PARAMETER repeat_last_n 0
PARAMETER num_ctx 49152
PARAMETER num_batch 512
PARAMETER num_gpu 99
"""

with open("serving/Modelfile.test", "w", encoding="utf-8") as f:
    f.write(modelfile_content)

print("Modelfile.test written. Creating test-claude-3b...")
res = subprocess.run(["ollama", "create", "test-claude-3b", "-f", "serving/Modelfile.test"], capture_output=True, text=True)
print("Create output:", res.stdout, res.stderr)

# Test 1: Chat API with Write tool
print("\n--- Testing /api/chat with tool ---")
req_data = {
    "model": "test-claude-3b",
    "messages": [
        {"role": "user", "content": "Make a modern, responsive website in this directory with index.html, styles.css, and app.js"}
    ],
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "Write",
                "description": "Write a file to disk",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string"},
                        "content": {"type": "string"}
                    },
                    "required": ["file_path", "content"]
                }
            }
        }
    ],
    "stream": False
}

req = urllib.request.Request(
    "http://localhost:11434/api/chat",
    data=json.dumps(req_data).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=30) as response:
        resp = json.loads(response.read().decode("utf-8"))
        print("API Chat Response:")
        print(json.dumps(resp.get("message"), indent=2))
except Exception as e:
    print("API Chat Error:", e)

# Test 2: Anthropic /v1/messages endpoint
print("\n--- Testing /v1/messages ---")
anthropic_data = {
    "model": "test-claude-3b",
    "messages": [
        {"role": "user", "content": "Make a modern, responsive website in this directory with index.html, styles.css, and app.js"}
    ],
    "tools": [
        {
            "name": "Write",
            "description": "Write a file to disk",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["file_path", "content"]
            }
        }
    ],
    "max_tokens": 4096
}

req2 = urllib.request.Request(
    "http://localhost:11434/v1/messages",
    data=json.dumps(anthropic_data).encode("utf-8"),
    headers={"Content-Type": "application/json", "anthropic-version": "2023-06-01"}
)

try:
    with urllib.request.urlopen(req2, timeout=30) as response:
        resp2 = json.loads(response.read().decode("utf-8"))
        print("Anthropic /v1/messages Response:")
        print(json.dumps(resp2, indent=2))
except Exception as e:
    print("Anthropic Error:", e)
