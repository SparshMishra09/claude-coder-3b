"""
Integration Test for Anthropic-to-Ollama Bridge
Simulates Claude Code making tool calls and streaming responses via /v1/messages.
"""

import sys
import json
import httpx

BRIDGE_URL = "http://127.0.0.1:8000"

def test_bridge():
    print(f"Testing connection to bridge at {BRIDGE_URL}...")
    try:
        r = httpx.get(f"{BRIDGE_URL}/health", timeout=3.0)
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        print(" Health check passed:", r.json())
    except Exception as e:
        print(f"❌ Failed to reach bridge: {e}")
        print("Make sure `start_bridge.ps1` or uvicorn is running.")
        return False

    print("\nSending simulated Claude Code request with tools...")
    payload = {
        "model": "hisparshmishra1/claude-coder-1.5b",
        "system": "You are Claude Code, Anthropic's official CLI. Inspect and run code.",
        "messages": [
            {"role": "user", "content": "Can you check the current directory contents using Bash?"}
        ],
        "tools": [
            {
                "name": "Bash",
                "description": "Run a shell command in the terminal.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string", "description": "The command line string"}
                    },
                    "required": ["command"]
                }
            }
        ],
        "stream": True
    }

    try:
        with httpx.Client(timeout=120.0) as client:
            with client.stream("POST", f"{BRIDGE_URL}/v1/messages", json=payload) as response:
                assert response.status_code == 200, f"Error: status code {response.status_code}"
                print(" Connected to /v1/messages stream successfully. Receiving SSE events:\n")
                
                event_count = 0
                for line in response.iter_lines():
                    line = line.strip()
                    if line.startswith("event:") or line.startswith("data:"):
                        event_count += 1
                        if event_count <= 15:
                            print(f"  {line}")
                        elif event_count == 16:
                            print("  ... [streaming output continues] ...")
                            
                print(f"\n Verified: Received {event_count} SSE protocol lines.")
                return True
    except Exception as e:
        print(f"[FAIL] Streaming test encountered an issue: {e}")
        return False

if __name__ == "__main__":
    success = test_bridge()
    sys.exit(0 if success else 1)
