package main

import (
	"fmt"
	"strings"
	"text/template"
	"text/template/parse"
)

func findToolCallNode(nodes []parse.Node) *parse.IfNode {
	for _, node := range nodes {
		switch node := node.(type) {
		case *parse.IfNode:
			for _, cmd := range node.Pipe.Cmds {
				for _, arg := range cmd.Args {
					if field, ok := arg.(*parse.FieldNode); ok {
						if len(field.Ident) > 0 && field.Ident[0] == "ToolCalls" {
							return node
						}
					}
				}
			}
			if ifNode := findToolCallNode(node.List.Nodes); ifNode != nil {
				return ifNode
			}
			if node.ElseList != nil {
				if ifNode := findToolCallNode(node.ElseList.Nodes); ifNode != nil {
					return ifNode
				}
			}
		case *parse.ListNode:
			if ifNode := findToolCallNode(node.Nodes); ifNode != nil {
				return ifNode
			}
		case *parse.RangeNode:
			if ifNode := findToolCallNode(node.List.Nodes); ifNode != nil {
				return ifNode
			}
		}
	}
	return nil
}

func findTextNode(nodes []parse.Node) *parse.TextNode {
	for _, node := range nodes {
		switch node := node.(type) {
		case *parse.TextNode:
			if len(strings.TrimSpace(string(node.Text))) > 0 {
				return node
			}
		case *parse.ListNode:
			if textNode := findTextNode(node.Nodes); textNode != nil {
				return textNode
			}
		case *parse.RangeNode:
			if textNode := findTextNode(node.List.Nodes); textNode != nil {
				return textNode
			}
		case *parse.IfNode:
			if textNode := findTextNode(node.List.Nodes); textNode != nil {
				return textNode
			}
		}
	}
	return nil
}

func parseTag(tmplStr string) (raw string, trimmed string) {
	tmpl, _ := template.New("m").Parse(tmplStr)
	node := findToolCallNode(tmpl.Tree.Root.Nodes)
	if node == nil {
		return "", ""
	}
	tn := findTextNode(node.List.Nodes)
	if tn == nil {
		return "", ""
	}
	return string(tn.Text), strings.TrimSpace(string(tn.Text))
}

func main() {
	cases := []string{
		`{{ if .ToolCalls }}<tool_call>
{{ range .ToolCalls }}{"name": "{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}
{{ end }}</tool_call>{{ end }}`,

		`{{ if .ToolCalls }}
{"name": "{{ range .ToolCalls }}{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}
{{ end }}{{ end }}`,

		`{{ if .ToolCalls }}{"name": "{{ range .ToolCalls }}{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}
{{ end }}{{ end }}`,
	}

	for i, c := range cases {
		raw, trimmed := parseTag(c)
		fmt.Printf("Case %d: raw=%q, trimmed=%q\n", i+1, raw, trimmed)
	}
}
