package main

import (
	"fmt"
	"os"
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
	node := findToolCallNode(tmpl.Tree.Root.Nodes)
	textNode := findTextNode(node.List.Nodes)
	fmt.Printf("Clean extracted tag: %q\n", strings.TrimSpace(string(textNode.Text)))
}
