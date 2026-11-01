package main

import (
	"bytes"
	"fmt"
	"os"
	"strings"
	"text/template"
)

func main() {
	raw, err := os.ReadFile("serving/Modelfile.3b")
	if err != nil {
		panic(err)
	}
	s := string(raw)
	start := strings.Index(s, "TEMPLATE \"\"\"") + len("TEMPLATE \"\"\"")
	end := strings.Index(s[start:], "\"\"\"")
	tmplStr := s[start : start+end]

	tmpl, err := template.New("model").Parse(tmplStr)
	if err != nil {
		panic(err)
	}

	data := map[string]interface{}{
		"Messages": []map[string]interface{}{
			{"Role": "user", "Content": "build me a basic website in tis directory"},
		},
		"Tools": []map[string]interface{}{
			{"type": "function", "function": map[string]interface{}{"name": "Write"}},
		},
	}

	var buf bytes.Buffer
	tmpl.Execute(&buf, data)
	res := buf.String()
	fmt.Printf("Length: %d\n", len(res))
	fmt.Printf("Last 40 chars of prompt:\n%q\n", res[len(res)-40:])
}
