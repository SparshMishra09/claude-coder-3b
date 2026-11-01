import urllib.request
import json
import time

def run_test():
    d = json.load(open('claude_exact_request.json', 'r', encoding='utf-8'))
    d['model'] = 'hisparshmishra1/claude-coder-3b'
    d['stream'] = False

    print("=== TEST 1: Claude Code Unmodified Turn 1 (Greeting 'hi' + # Environment) ===", flush=True)
    t0 = time.time()
    req = urllib.request.Request(
        'http://127.0.0.1:11434/v1/messages',
        data=json.dumps(d).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
    )
    with urllib.request.urlopen(req) as res:
        res_data = json.loads(res.read().decode('utf-8'))
        t1 = time.time()
        print(f"Elapsed: {t1-t0:.2f}s", flush=True)
        print("Stop Reason:", res_data.get('stop_reason'), flush=True)
        print("Content:", json.dumps(res_data.get('content'), indent=2), flush=True)

    print("\n=== TEST 2: Claude Code Turn 2 (File Creation Instruction) ===", flush=True)
    for msg in d['messages']:
        if msg['role'] == 'user':
            for b in msg['content']:
                if b.get('text') == 'hi':
                    b['text'] = 'Create an index.html file in c:/Users/Splash/Desktop/test/cafe with a clean modern cafe landing page'

    t0 = time.time()
    req2 = urllib.request.Request(
        'http://127.0.0.1:11434/v1/messages',
        data=json.dumps(d).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'anthropic-version': '2023-06-01'}
    )
    with urllib.request.urlopen(req2) as res:
        res_data2 = json.loads(res.read().decode('utf-8'))
        t1 = time.time()
        print(f"Elapsed: {t1-t0:.2f}s", flush=True)
        print("Stop Reason:", res_data2.get('stop_reason'), flush=True)
        print("Content:", json.dumps(res_data2.get('content'), indent=2), flush=True)

if __name__ == '__main__':
    run_test()
