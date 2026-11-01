package main

import (
	"bytes"
	"fmt"
	"os"
	"strings"
	"text/template"
)

func main() {
	raw, _ := os.ReadFile("serving/Modelfile.brace_tag")
	s := string(raw)
	start := strings.Index(s, "TEMPLATE \"\"\"") + len("TEMPLATE \"\"\"")
	end := strings.Index(s[start:], "\"\"\"")
	tmplStr := s[start : start+end]
	tmpl, err := template.New("m").Parse(tmplStr)
	if err != nil {
		panic(err)
	}

	data := map[string]interface{}{
		"Tools": []map[string]interface{}{
			{
				"type": "function",
				"function": map[string]interface{}{
					"name": "Write",
					"description": "Writes a file to disk",
					"parameters": map[string]interface{}{
						"type": "object",
						"properties": map[string]interface{}{
							"file_path": map[string]string{"type": "string"},
							"content": map[string]string{"type": "string"},
						},
						"required": []string{"file_path", "content"},
					},
				},
			},
		},
		"Messages": []map[string]interface{}{
			{
				"role": "user",
				"content": "Create an index.html file with a modern responsive landing page",
			},
		},
	}

	var buf bytes.Buffer
	tmpl.Execute(&buf, data)
	fmt.Printf("Rendered prompt:\n%s\n", buf.String())
}
