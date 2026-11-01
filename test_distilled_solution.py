import urllib.request
import json
import subprocess

# Let's test a Modelfile that trims the massive system prompt
modelfile_distilled = """FROM ./claude-coder-3b-q4_k_m.gguf

TEMPLATE \"\"\"{{- if .Suffix }}<|fim_prefix|>{{ .Prompt }}<|fim_suffix|>{{ .Suffix }}<|fim_middle|>
{{- else if .Messages }}
{{- if or .System .Tools }}<|im_start|>system
You are Claude Code, an autonomous AI software engineer. You have full capability and permission to create, inspect, and modify files in this workspace. When asked to create, edit, or build files or websites, invoke the appropriate tools cleanly without conversational filler.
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
{{- if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
{{ end }}{{ .Response }}{{ if .Response }}<|im_end|>{{ end }}\"\"\"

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

with open("serving/Modelfile.distilled", "w", encoding="utf-8") as f:
    f.write(modelfile_distilled)

print("Creating model hisparshmishra1/claude-coder-3b with distilled template...")
subprocess.run(["ollama", "create", "hisparshmishra1/claude-coder-3b", "-f", "serving/Modelfile.distilled"], check=True)
print("Model recreated!")

# Now test with claude_exact_request.json!
print("\n--- Testing with claude_exact_request.json (Full Claude Code Harness) ---")
d = json.load(open('claude_exact_request.json', 'r', encoding='utf-8'))
d['model'] = 'hisparshmishra1/claude-coder-3b'
d['stream'] = False

# Turn 1: Greeting 'hi'
print("Sending Turn 1 ('hi')...")
req = urllib.request.Request(
    'http://127.0.0.1:11434/v1/messages',
    data=json.dumps(d).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
)
with urllib.request.urlopen(req) as res:
    res_data = json.loads(res.read().decode('utf-8'))
    print("Turn 1 Stop Reason:", res_data.get('stop_reason'))
    print("Turn 1 Content:", json.dumps(res_data.get('content'), indent=2))

# Turn 2: Create website
print("\nSending Turn 2 ('Create an index.html file in Desktop/testy with a modern website')...")
for msg in d['messages']:
    if msg['role'] == 'user':
        for b in msg['content']:
            if b.get('text') == 'hi':
                b['text'] = 'Create an index.html file in Desktop/testy with a modern website'

req2 = urllib.request.Request(
    'http://127.0.0.1:11434/v1/messages',
    data=json.dumps(d).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
)
with urllib.request.urlopen(req2) as res:
    res_data2 = json.loads(res.read().decode('utf-8'))
    print("Turn 2 Stop Reason:", res_data2.get('stop_reason'))
    print("Turn 2 Content:", json.dumps(res_data2.get('content'), indent=2))
