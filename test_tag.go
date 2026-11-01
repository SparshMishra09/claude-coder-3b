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
			return node
		case *parse.ListNode:
			if textNode := findTextNode(node.Nodes); textNode != nil {
				return textNode
			}
		case *parse.RangeNode:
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

	tag := parseTag(tmpl)
	fmt.Printf("Tag in serving/Modelfile: %q\n", tag)

	rawBare, err := os.ReadFile("serving/Modelfile.bare_json")
	if err == nil {
		s = string(rawBare)
		start = strings.Index(s, "TEMPLATE \"\"\"") + len("TEMPLATE \"\"\"")
		end = strings.Index(s[start:], "\"\"\"")
		tmplStr = s[start : start+end]
		tmplBare, _ := template.New("model").Parse(tmplStr)
		tagBare := parseTag(tmplBare)
		fmt.Printf("Tag in serving/Modelfile.bare_json: %q\n", tagBare)
	}
}
