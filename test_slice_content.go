package main

import (
	"bytes"
	"fmt"
	"text/template"
)

func main() {
	tmplStr := `{{- range .Messages }}
{{- if eq .Role "system" }}<|im_start|>system
{{ .Content }}<|im_end|>
{{- end }}
{{- end }}`

	tmpl, err := template.New("test").Parse(tmplStr)
	if err != nil {
		panic(err)
	}

	data := map[string]interface{}{
		"Messages": []map[string]interface{}{
			{
				"Role": "system",
				"Content": []map[string]interface{}{
					{"type": "text", "text": "Hello world"},
				},
			},
		},
	}

	var buf bytes.Buffer
	err = tmpl.Execute(&buf, data)
	if err != nil {
		panic(err)
	}
	fmt.Printf("Rendered: %q\n", buf.String())
}
