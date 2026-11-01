import json

with open(r'C:\Users\Splash\.claude\projects\C--Users-Splash-Desktop-testy\a32ea75c-84c5-412d-9e25-61a9858e70c6.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        t = d.get('type')
        if t == 'api-request':
            req = d.get('request', {})
            print("API REQUEST:")
            print("Model:", req.get('model'))
            print("Messages count:", len(req.get('messages', [])))
            print("Tools count:", len(req.get('tools', [])))
            for i, m in enumerate(req.get('messages', [])):
                print(f"Msg {i}: role={m.get('role')}")
                content = m.get('content')
                if isinstance(content, list):
                    for b in content:
                        print(f"  block type={b.get('type')}, text={repr(str(b.get('text'))[:100])}")
                else:
                    print(f"  content={repr(str(content)[:100])}")
        elif t == 'assistant':
            msg = d.get('message', {})
            print("\nASSISTANT MESSAGE:")
            print("Stop reason:", msg.get('stop_reason'))
            content = msg.get('content', [])
            for b in content:
                print("Block type:", b.get('type'))
                if b.get('type') == 'text':
                    t_str = b.get('text', '').encode('ascii', 'backslashreplace').decode('ascii')
                    print("  Text:", repr(t_str[:200]))
                elif b.get('type') == 'tool_use':
                    print("  TOOL USE:", b.get('name'))
                    print("  INPUT:", repr(b.get('input'))[:200])
