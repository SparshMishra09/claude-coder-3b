import difflib

with open('test_513_prompt.py', 'r') as f:
    c1 = f.read()
    p1 = c1[c1.find('"""') + 3 : c1.rfind('"""')]

with open('test_clean_prompt_direct.py', 'r') as f:
    c2 = f.read()
    p2 = c2[c2.find('"""') + 3 : c2.rfind('"""')]

print("DIFF:")
for line in difflib.unified_diff(p1.splitlines(keepends=True), p2.splitlines(keepends=True), fromfile='513_prompt', tofile='clean_direct'):
    print(line, end='')
