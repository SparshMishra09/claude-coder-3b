import test_claude_coder_3b as t
d, _ = t.query_model("Execute `npm test` in the terminal", tools=t.TOOLS)
print("BASH TEST RESULT:")
print(d)
