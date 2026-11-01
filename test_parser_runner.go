package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"strings"
)

type toolsState int

const (
	toolsState_LookingForTag toolsState = iota
	toolsState_ToolCalling
	toolsState_Done
)

type ToolFunctionParameters struct {
	Type       string
	Properties map[string]any
	Required   []string
}

type ToolFunction struct {
	Name        string
	Description string
	Parameters  ToolFunctionParameters
}

type Tool struct {
	Type     string
	Function ToolFunction
}

type ToolCallFunctionArguments map[string]any

func (t ToolCallFunctionArguments) Set(k string, v any) {
	t[k] = v
}

type ToolCallFunction struct {
	Index     int
	Name      string
	Arguments ToolCallFunctionArguments
}

type ToolCall struct {
	Function ToolCallFunction
}

type Parser struct {
	tag   string
	tools []Tool

	state  toolsState
	buffer []byte
	n      int
}

func NewParserWithTag(tools []Tool, tag string) *Parser {
	return &Parser{
		tag:   tag,
		tools: tools,
	}
}

func (p *Parser) Add(s string) (calls []ToolCall, content string) {
	if p.state == toolsState_Done {
		return nil, s
	}

	p.buffer = append(p.buffer, s...)

	if p.state == toolsState_LookingForTag {
		i, found := p.findTag()

		if i == -1 {
			content = string(p.buffer)
			p.buffer = []byte{}
		} else {
			content = string(p.buffer[:i])
			p.buffer = p.buffer[i:]
		}

		if p.tag == "{" || p.tag == "[" {
			if strings.TrimSpace(content) != "" {
				p.state = toolsState_Done
				return nil, content + string(p.buffer)
			}
		}

		if !found {
			return nil, content
		}

		p.state = toolsState_ToolCalling
	}

	for {
		call := p.parseToolCall()
		if call == nil {
			break
		}

		calls = append(calls, *call)
	}

	if p.done() {
		p.state = toolsState_Done
		content = string(p.buffer)
		p.buffer = []byte{}
	}

	return calls, content
}

func (p *Parser) findTag() (int, bool) {
	if i := bytes.Index(p.buffer, []byte(p.tag)); i > -1 {
		return i, true
	}
	max := min(len(p.buffer), len(p.tag))
	for i := max; i > 0; i-- {
		if bytes.HasSuffix(p.buffer, []byte(p.tag[:i])) {
			return len(p.buffer) - i, false
		}
	}
	return -1, false
}

func findTool(tools []Tool, buf []byte) (*Tool, int) {
	if len(buf) == 0 {
		return nil, 0
	}
	var longest string
	for _, t := range tools {
		if len(t.Function.Name) > len(longest) {
			longest = t.Function.Name
		}
	}
	for i := 1; i <= min(len(buf), len(longest)); i++ {
		tail := buf[len(buf)-i:]
		for _, t := range tools {
			name := []byte(t.Function.Name)
			if len(tail) < len(name) && bytes.HasPrefix(name, tail) {
				return nil, 0
			}
		}
	}
	var found *Tool
	start := -1
	end := -1
	for i := range tools {
		name := []byte(tools[i].Function.Name)
		pos := bytes.Index(buf, name)
		if pos == -1 {
			continue
		}
		if start != -1 {
			if pos > start {
				continue
			}
			if pos == start && len(name) <= len(found.Function.Name) {
				continue
			}
		}
		found = &tools[i]
		start = pos
		end = pos + len(name)
	}
	if found != nil {
		return found, end
	}
	return nil, 0
}

func findArguments(tool *Tool, buffer []byte) (map[string]any, int) {
	if len(buffer) == 0 {
		return nil, 0
	}
	start := -1
	var braces int
	var inString, escaped bool

	for i := range buffer {
		c := buffer[i]
		if escaped {
			escaped = false
			continue
		}
		if c == '\\' {
			escaped = true
			continue
		}
		if c == '"' {
			inString = !inString
			continue
		}
		if inString {
			continue
		}
		if c == '{' {
			if braces == 0 {
				start = i
			}
			braces++
		} else if c == '}' {
			braces--
			if braces == 0 && start != -1 {
				object := buffer[start : i+1]
				var data map[string]any
				if err := json.Unmarshal(object, &data); err != nil {
					start = -1
					continue
				}

				var findObject func(obj map[string]any) (map[string]any, bool)
				findObject = func(obj map[string]any) (map[string]any, bool) {
					findMap := func(name string, obj map[string]any) (map[string]any, bool) {
						if args, ok := obj[name].(map[string]any); ok {
							return args, true
						}
						if argsStr, ok := obj[name].(string); ok {
							var argsData map[string]interface{}
							if err := json.Unmarshal([]byte(argsStr), &argsData); err == nil {
								return argsData, ok
							}
						}
						return nil, false
					}
					if _, hasName := obj["name"]; hasName {
						if args, ok := findMap("arguments", obj); ok {
							return args, true
						}
						if args, ok := findMap("parameters", obj); ok {
							return args, true
						}
						return nil, true
					}
					if args, ok := findMap(tool.Function.Name, obj); ok {
						return args, true
					}
					for _, v := range obj {
						switch child := v.(type) {
						case map[string]any:
							if result, found := findObject(child); found {
								return result, true
							}
						case []any:
							for _, item := range child {
								if childObj, ok := item.(map[string]any); ok {
									if result, found := findObject(childObj); found {
										return result, true
									}
								}
							}
						}
					}
					return nil, false
				}
				if args, found := findObject(data); found {
					return args, i
				}
				return data, i
			}
			if braces < 0 {
				braces = 0
			}
		}
	}
	return nil, 0
}

func (p *Parser) parseToolCall() *ToolCall {
	tool, end := findTool(p.tools, p.buffer)
	if tool == nil {
		return nil
	}
	var argsMap map[string]any
	if found, i := findArguments(tool, p.buffer); found == nil {
		return nil
	} else {
		argsMap = found
		if i > end {
			end = i
		}
	}
	args := make(ToolCallFunctionArguments)
	for k, v := range argsMap {
		args.Set(k, v)
	}
	tc := &ToolCall{
		Function: ToolCallFunction{
			Name:      tool.Function.Name,
			Arguments: args,
			Index:     p.n,
		},
	}
	p.n++
	p.buffer = p.buffer[end:]
	return tc
}

func (p *Parser) done() bool {
	var open, close rune
	switch p.tag {
	case "{":
		open, close = '{', '}'
	case "[":
		open, close = '[', ']'
	default:
		return false
	}
	var count int
	var inString, escaped bool
	for _, c := range p.buffer {
		if escaped {
			escaped = false
			continue
		}
		if c == '\\' {
			escaped = true
			continue
		}
		if c == '"' {
			inString = !inString
			continue
		}
		if inString {
			continue
		}
		if c == byte(open) {
			count++
		} else if c == byte(close) {
			count--
			if count == 0 {
				return true
			}
		}
	}
	return false
}

func main() {
	toolsList := []Tool{
		{
			Type: "function",
			Function: ToolFunction{
				Name:        "Write",
				Description: "Writes a file",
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
