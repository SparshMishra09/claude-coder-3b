package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"text/template"
)

type Message struct {
	Role    string
	Content string
}

func main() {
	raw, err := os.ReadFile("serving/Modelfile.3b")
	if err != nil {
		panic(err)
	}
	s := string(raw)
	start := strings.Index(s, `TEMPLATE """`) + len(`TEMPLATE """`)
	end := strings.Index(s[start:], `"""`)
	tmplStr := s[start : start+end]

	tmpl, err := template.New("test").Parse(tmplStr)
	if err != nil {
		panic(err)
	}

	// Read msgs from test_reproduce_exact_call.py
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
		"Messages": msgs,
	}

	var buf bytes.Buffer
	err = tmpl.Execute(&buf, data)
	if err != nil {
		panic(err)
	}

	rendered := buf.String()
	fmt.Printf("Rendered bytes: %d\n", len(rendered))
	fmt.Printf("Last 500 characters of rendered:\n%s\n", rendered[len(rendered)-500:])
}
