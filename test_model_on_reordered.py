import subprocess
import requests

# Get the rendered prompt from Go
proc = subprocess.run(["go", "run", "test_new_template_order.go"], capture_output=True, text=True, check=True)

# Let's write a small Go script that writes the rendered prompt to a file
cmd = """package main
import (
	"bytes"
	"encoding/json"
	"os"
	"strings"
	"text/template"
)
func main() {
	newTemplate := `{{- if or .System .Tools }}<|im_start|>system
{{- if .System }}
{{ .System }}
{{- end }}
{{- range .Messages }}
{{- if eq .Role "system" }}
{{ .Content }}
{{- end }}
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

For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text.
The 'name' field MUST be EXACTLY the tool name (e.g. 'Write', 'Edit', 'Bash', 'Read') with no extra words.
<tool_call>
{"name": <exact-tool-name>, "arguments": <args-json-object>}
</tool_call>
{{- end }}<|im_end|>
{{ end }}
{{- range $i, $_ := .Messages }}
{{- if ne .Role "system" }}
{{- $last := eq (len (slice $.Messages $i)) 1 -}}
{{- if eq .Role "user" }}<|im_start|>user
{{ .Content }}<|im_end|>
{{ else if eq .Role "assistant" }}<|im_start|>assistant
{{ if .Content }}{{ .Content }}
{{- else if .ToolCalls }}
{
{{ range .ToolCalls }}"name": "{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}
{{ end }}}
{{- end }}{{ if not $last }}<|im_end|>
{{ end }}
{{- else if eq .Role "tool" }}<|im_start|>user
<tool_response>
{{ .Content }}
</tool_response><|im_end|>
{{ end }}
{{- end }}
{{- end }}
{{- $lastMsg := index .Messages (sub (len .Messages) 1) -}}
{{- if ne $lastMsg.Role "assistant" }}<|im_start|>assistant
{{ end }}`
	funcMap := template.FuncMap{
		"sub": func(a, b int) int { return a - b },
	}
	tmpl, _ := template.New("test").Funcs(funcMap).Parse(newTemplate)
	msgsBytes, _ := os.ReadFile("scratch_msgs.json")
	var rawMsgs []map[string]interface{}
	json.Unmarshal(msgsBytes, &rawMsgs)
	var msgs []map[string]interface{}
	for _, rm := range rawMsgs {
		role := rm["role"].(string)
		var txt strings.Builder
		if blocks, ok := rm["content"].([]interface{}); ok {
			for _, b := range blocks {
				bMap := b.(map[string]interface{})
				if bMap["type"] == "text" {
					txt.WriteString(bMap["text"].(string))
				}
			}
		}
		msgs = append(msgs, map[string]interface{}{
			"Role":    role,
			"Content": txt.String(),
		})
	}
	data := map[string]interface{}{
		"System":   "You are Claude Code",
		"Tools":    []map[string]interface{}{{"Function": `{"name":"Write", "description":"Writes a file", "parameters":{"type":"object", "properties":{"file_path":{"type":"string"}, "content":{"type":"string"}}, "required":["file_path", "content"]}}`}},
		"Messages": msgs,
	}
	var buf bytes.Buffer
	tmpl.Execute(&buf, data)
	os.WriteFile("rendered_prompt.txt", buf.Bytes(), 0644)
}
"""
with open("render_to_file.go", "w") as f:
    f.write(cmd)

subprocess.run(["go", "run", "render_to_file.go"], check=True)

with open("rendered_prompt.txt", "r", encoding="utf-8") as f:
    prompt = f.read()

resp = requests.post("http://localhost:11434/api/generate", json={
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": prompt,
    "raw": True,
    "stream": False,
    "options": {
        "temperature": 0.0,
        "stop": ["<|im_start|>", "<|im_end|>"]
    }
})

data = resp.json()
print("Done reason:", data.get("done_reason"))
print("Eval count:", data.get("eval_count"))
out = data.get("response", "")
safe_out = out.encode('ascii', 'backslashreplace').decode('ascii')
print("Model output repr:")
print(repr(safe_out[:300]))
