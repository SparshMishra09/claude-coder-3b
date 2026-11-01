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

func parseTag(tmpl *template.Template) string {
	if tmpl == nil || tmpl.Tree == nil {
		return ""
	}
	node := findToolCallNode(tmpl.Tree.Root.Nodes)
	if node == nil {
		return ""
	}
	textNode := findTextNode(node.List.Nodes)
	if textNode == nil {
		return ""
	}
	return strings.TrimSpace(string(textNode.Text))
}

func main() {
	tmpl1 := `{{ if .ToolCalls }}<tool_call>{{ range .ToolCalls }}{{ end }}{{ end }}`
	t1, _ := template.New("t1").Parse(tmpl1)
	fmt.Printf("t1 tag: %q\n", parseTag(t1))

	tmpl2 := `{{ if .ToolCalls }}{"name":{{ range .ToolCalls }}{{ end }}{{ end }}`
	t2, _ := template.New("t2").Parse(tmpl2)
	fmt.Printf("t2 tag: %q\n", parseTag(t2))

	tmpl3 := `{{ if .ToolCalls }}
{"name":{{ range .ToolCalls }}{{ end }}{{ end }}`
	t3, _ := template.New("t3").Parse(tmpl3)
	fmt.Printf("t3 tag: %q\n", parseTag(t3))
}
