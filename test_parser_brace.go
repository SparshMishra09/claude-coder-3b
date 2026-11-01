package main

import (
	"fmt"

	"github.com/ollama/ollama/api"
)

func main() {
	toolsList := []api.Tool{
		{
			Type: "function",
			Function: api.ToolFunction{
				Name:        "Write",
				Description: "Writes a file",
				Parameters: api.ToolFunctionParameters{
					Type: "object",
					Properties: map[string]api.ToolFunctionProperty{
						"file_path": {Type: "string"},
						"content":   {Type: "string"},
					},
					Required: []string{"file_path", "content"},
				},
			},
		},
	}

	p := NewParserWithTag(toolsList, "{")

	input := "\n{\"name\": \"Write\", \"arguments\": {\"file_path\": \"index.html\", \"content\": \"<!DOCTYPE html><html></html>\"}}"

	calls, content := p.Add(input)
	fmt.Printf("Parsed calls count: %d\n", len(calls))
	if len(calls) > 0 {
		fmt.Printf("Call 0 name: %s\n", calls[0].Function.Name)
		fmt.Printf("Call 0 args: %+v\n", calls[0].Function.Arguments)
	}
	fmt.Printf("Content: %q\n", content)
	fmt.Printf("Parser state: %d (0=Looking, 1=Calling, 2=Done)\n", p.state)
}
