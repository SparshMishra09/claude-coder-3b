import urllib.request
import json

prompt_with_tool_call = "<|im_start|>system\nYou are a helpful assistant.\n\n# Tools\n\nYou may call one or more functions to assist with the user query.\n\nYou are provided with function signatures within <tools></tools>:\n<tools>\n{\"type\": \"function\", \"function\": {\"name\": \"Write\", \"description\": \"Writes a file\", \"parameters\": {\"type\": \"object\", \"properties\": {\"file_path\": {\"type\": \"string\"}, \"content\": {\"type\": \"string\"}}, \"required\": [\"file_path\", \"content\"]}}}\n</tools>\n\nFor each function call, return a json object with function name and arguments within <tool_call></tool_call> with NO other text. Do not include any backticks or ```json.\n<tool_call>\n{\"name\": <function-name>, \"arguments\": <args-json-object>}\n</tool_call><|im_end|>\n<|im_start|>user\nBuild a modern landing page for a coffee shop in Desktop/test/coffee<|im_end|>\n<|im_start|>assistant\n<tool_call>"

payload = {
    "model": "hisparshmishra1/claude-coder-3b",
    "prompt": prompt_with_tool_call,
    "raw": True,
    "stream": False
}

req = urllib.request.Request(
    "http://127.0.0.1:11434/api/generate",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode("utf-8"))
print("Output when prompted with <tool_call>:")
print(repr(data.get("response")[:120]))
