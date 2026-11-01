import json

with open('claude_exact_request.json', 'r') as f:
    req = json.load(f)

# Ollama puts req['system'] into .System
# Ollama puts req['tools'] into .Tools
# Ollama puts req['messages'] into .Messages

print("Number of tools:", len(req.get('tools', [])))
print("System type:", type(req.get('system')))
# If system is a list of blocks, what does Ollama do?
sys_blocks = req.get('system')
if isinstance(sys_blocks, list):
    sys_str = "".join([b.get('text', '') for b in sys_blocks if b.get('type') == 'text'])
else:
    sys_str = str(sys_blocks)

print("System string length:", len(sys_str))
print("First 200 chars of System:")
print(sys_str[:200])
print("\nLast 200 chars of System:")
print(sys_str[-200:])
