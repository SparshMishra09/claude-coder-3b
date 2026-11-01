import urllib.request
import json
import re

with open('kaggle_kernel/train.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Extract FULL_SYSTEM_PROMPT
sys_match = re.search(r'FULL_SYSTEM_PROMPT = """(.*?)"""', code, re.DOTALL)
full_sys = sys_match.group(1) if sys_match else ''

# Extract CLAUDE_CODE_TOOLS from train.py
tools_match = re.search(r'CLAUDE_CODE_TOOLS = \[(.*?)\]\n\ndef build_system_message', code, re.DOTALL)
claude_tools = json.loads("[" + tools_match.group(1) + "]")

tools_xml = "<tools>\n"
for t in claude_tools:
    tools_xml += json.dumps(t, ensure_ascii=False) + "\n"
tools_xml += "</tools>"

tools_inst = (
    "# Tools\n\n"
    "You may call one or more functions to assist with the user query.\n\n"
    "You are provided with function signatures within <tools></tools>:\n"
    f"{tools_xml}\n\n"
    "For each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.\n"
    "<tool_call>\n"
    '{"name": "<function-name>", "arguments": <args-json-object>}\n'
    "</tool_call>"
)

exact_sys = f"{full_sys}\n\n{tools_inst}"

prompt = (
    f"<|im_start|>system\n{exact_sys}<|im_end|>\n"
    f"<|im_start|>user\nBuild a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>\n"
    f"<|im_start|>assistant\n"
)

req = urllib.request.Request(
    'http://127.0.0.1:11434/api/generate',
    data=json.dumps({
        'model': 'hisparshmishra1/claude-coder-3b',
        'prompt': prompt,
        'raw': True,
        'stream': False,
        'options': {'temperature': 0.0, 'num_predict': 100}
    }).encode(),
    headers={'Content-Type': 'application/json'}
)
res = json.loads(urllib.request.urlopen(req).read())
print("OUTPUT ON EXACT 8-TOOL PROMPT:")
print(repr(res['response']))
print("DONE REASON:", res.get('done_reason'))
print("EVAL COUNT:", res.get('eval_count'))
