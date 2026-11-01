package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"text/template"
)

func main() {
	raw, err := os.ReadFile("test_req.json")
	if err != nil {
		panic(err)
	}

	var req map[string]interface{}
	if err := json.Unmarshal(raw, &req); err != nil {
		panic(err)
	}

	tmplBytes, err := os.ReadFile("serving/Modelfile")
	if err != nil {
		panic(err)
	}

	s := string(tmplBytes)
	start := bytes.Index([]byte(s), []byte("TEMPLATE \"\"\"")) + len("TEMPLATE \"\"\"")
	end := bytes.Index([]byte(s[start:]), []byte("\"\"\""))
	tmplStr := s[start : start+end]

	tmpl, err := template.New("model").Parse(tmplStr)
	if err != nil {
		panic(err)
	}

	data := map[string]interface{}{
		"System":   req["system"],
		"Tools":    req["tools"],
		"Messages": req["messages"],
	}

	var buf bytes.Buffer
	if err := tmpl.Execute(&buf, data); err != nil {
		fmt.Println("Template error:", err)
		return
	}

	os.WriteFile("rendered_prompt.txt", buf.Bytes(), 0644)
	fmt.Printf("Wrote %d bytes to rendered_prompt.txt\n", buf.Len())
}
