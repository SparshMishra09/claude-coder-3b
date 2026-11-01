package main

import (
	"bytes"
	"encoding/json"
	"fmt"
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

	// Custom template functions
	funcMap := template.FuncMap{
		"sub": func(a, b int) int { return a - b },
	}

	tmpl, err := template.New("test").Funcs(funcMap).Parse(newTemplate)
	if err != nil {
		panic(err)
	}

	msgsBytes, err := os.ReadFile("scratch_msgs.json")
	if err != nil {
		panic(err)
	}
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
		"Tools":    []map[string]interface{}{{"Function": `{"name":"Write"}`}},
		"Messages": msgs,
	}

	var buf bytes.Buffer
	err = tmpl.Execute(&buf, data)
	if err != nil {
		panic(err)
	}

	rendered := buf.String()
	fmt.Printf("Rendered bytes: %d\n", len(rendered))
	fmt.Printf("Last 300 characters of rendered:\n%s\n", rendered[len(rendered)-300:])
}
