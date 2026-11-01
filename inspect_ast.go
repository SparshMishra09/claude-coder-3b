package main

import (
	"fmt"
	"os"
	"strings"
	"text/template"
	"text/template/parse"
)

func inspectNodes(nodes []parse.Node, indent string) {
	for _, n := range nodes {
		switch n := n.(type) {
		case *parse.IfNode:
			fmt.Printf("%sIfNode: %s\n", indent, n.Pipe.String())
			if n.List != nil {
				inspectNodes(n.List.Nodes, indent+"  ")
			}
			if n.ElseList != nil {
				fmt.Printf("%sElseList:\n", indent)
				inspectNodes(n.ElseList.Nodes, indent+"  ")
			}
		case *parse.RangeNode:
			fmt.Printf("%sRangeNode: %s\n", indent, n.Pipe.String())
			if n.List != nil {
				inspectNodes(n.List.Nodes, indent+"  ")
			}
		case *parse.TextNode:
			fmt.Printf("%sTextNode: %q\n", indent, string(n.Text))
		default:
			fmt.Printf("%s%T: %s\n", indent, n, n.String())
		}
	}
}

func main() {
	raw, err := os.ReadFile("serving/Modelfile")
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

	inspectNodes(tmpl.Tree.Root.Nodes, "")
}
