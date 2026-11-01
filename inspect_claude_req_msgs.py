import requests
import json

with open('claude_exact_request.json', 'r') as f:
    req = json.load(f)

# Let's inspect req['messages']
print("MESSAGES in claude_exact_request:")
for m in req.get('messages', []):
    print("Role:", m.get('role'))
    content = m.get('content')
    if isinstance(content, list):
        for block in content:
            print("  Block type:", block.get('type'))
            if block.get('type') == 'text':
                print("  Text preview:", repr(block.get('text')[:200]))
    else:
        print("  Content preview:", repr(str(content)[:200]))
