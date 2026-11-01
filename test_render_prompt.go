package main

import (
	"bytes"
	"fmt"
	"os"
	"strings"
	"text/template"
)

func main() {
	raw, err := os.ReadFile("serving/Modelfile.clean_json_tag")
	if err != nil {
		panic(err)
	}
	s := string(raw)
	start := strings.Index(s, `TEMPLATE """`) + len(`TEMPLATE """`)
	end := strings.Index(s[start:], `"""`)
	tmplStr := s[start : start+end]
	tmplStr = strings.Replace(tmplStr, `{{ .Response }}{{ if .Response }}<|im_end|>{{ end }}`, `{{ if .Response }}{{ .Response }}<|im_end|>{{ end }}`, 1)

	tmpl, err := template.New("test").Parse(tmplStr)
	if err != nil {
		panic(err)
	}

	data := map[string]interface{}{
		"Suffix": "",
		"Prompt": "",
		"System": "You are Claude Code",
		"Tools": []map[string]interface{}{
			{"Function": `{"name":"Write"}`},
		},
		"Messages": []map[string]interface{}{
			{"Role": "user", "Content": "build me a basic website in tis directory"},
		},
		// "Response": omitted
	}

	var buf bytes.Buffer
	err = tmpl.Execute(&buf, data)
	if err != nil {
		panic(err)
	}

	rendered := buf.String()
	fmt.Printf("--- RENDERED (%d bytes) ---\n", len(rendered))
	fmt.Println(rendered)
	fmt.Println("--- END RENDERED ---")
}
