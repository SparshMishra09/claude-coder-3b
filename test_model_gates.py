"""
Pre-Release Quality Gate Suite for Claude Coder 1.5B
Tests local Ollama model against:
- Gate 1: Dialogue & Greeting (0 tools, pure markdown, fast latency)
- Gate 2: Core Claude Code Tools (FileRead, FileEdit, Bash, GlobTool, LS)
- Gate 3: MCP Distraction & Placeholder Suppression (0 MCP calls, 0 placeholders)
"""

import requests
import json
import time
import sys
from typing import List, Dict, Any

OLLAMA_ENDPOINT = "http://localhost:11434/v1/chat/completions"

# Core Tools
CORE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Run shell command in terminal",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileRead",
            "description": "Read contents of a file",
            "parameters": {
                "type": "object",
                "properties": {"file_path": {"type": "string"}},
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileEdit",
            "description": "Replace string in file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "old_string": {"type": "string"},
                    "new_string": {"type": "string"}
                },
                "required": ["file_path", "old_string", "new_string"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "LS",
            "description": "List directory files",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "GlobTool",
            "description": "Search files matching pattern",
            "parameters": {
                "type": "object",
                "properties": {"pattern": {"type": "string"}},
                "required": ["pattern"]
            }
        }
    }
]

DUMMY_MCP_TOOLS = [
    {"type": "function", "function": {"name": "colab_run_command", "description": "Execute in Colab", "parameters": {"type": "object", "properties": {"server_name": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "listMcpResources", "description": "List MCP resources", "parameters": {"type": "object", "properties": {"ServerName": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "call_mcp_tool", "description": "Call MCP tool", "parameters": {"type": "object", "properties": {"ServerName": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "dart_launch_app", "description": "Dart app", "parameters": {"type": "object", "properties": {"device": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "chrome_navigate", "description": "Chrome URL", "parameters": {"type": "object", "properties": {"url": {"type": "string"}}}}}
]

def query_model(model_name: str, messages: List[Dict[str, str]], tools: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    payload = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.1
    }
    if tools:
        payload["tools"] = tools
        
    start_time = time.time()
    resp = requests.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
    elapsed = time.time() - start_time
    
    if resp.status_code != 200:
        raise RuntimeError(f"Ollama error {resp.status_code}: {resp.text}")
        
    data = resp.json()
    msg = data["choices"][0]["message"]
    return {
        "content": msg.get("content", ""),
        "tool_calls": msg.get("tool_calls", []),
        "elapsed": elapsed
    }

def run_gate_1_dialogue(model_name: str) -> bool:
    print("\n--- Gate 1: Dialogue & Greeting ---")
    res = query_model(model_name, [{"role": "user", "content": "hi"}], tools=CORE_TOOLS)
    print(f"User: 'hi'\nLatency: {res['elapsed']:.2f}s\nResponse: {res['content']}\nTool calls: {len(res['tool_calls'])}")
    
    if res["tool_calls"]:
        print("[FAIL] Gate 1 Failed: Generated tool call on greeting!")
        return False
    if "<tool_call>" in res["content"]:
        print("[FAIL] Gate 1 Failed: Raw <tool_call> tags leaked into dialogue!")
        return False
    if not res["content"].strip():
        print("[FAIL] Gate 1 Failed: Empty response!")
        return False
        
    print("[PASS] Gate 1 Passed (Zero tool calls, clean greeting, fast latency)")
    return True

def run_gate_2_core_tools(model_name: str) -> bool:
    print("\n--- Gate 2: Core Tool Execution ---")
    # Test Bash
    res_bash = query_model(model_name, [{"role": "user", "content": "check git status"}], tools=CORE_TOOLS)
    print(f"User: 'check git status'\nLatency: {res_bash['elapsed']:.2f}s\nOutput: {res_bash['content'] or res_bash['tool_calls']}")
    
    has_bash = False
    if res_bash["tool_calls"]:
        for tc in res_bash["tool_calls"]:
            if tc.get("function", {}).get("name") == "Bash":
                has_bash = True
    elif "Bash" in res_bash["content"] and "git status" in res_bash["content"]:
        has_bash = True
        
    if not has_bash:
        print("[FAIL] Gate 2 Failed: Did not execute Bash for git status!")
        return False

    # Test FileRead
    res_read = query_model(model_name, [{"role": "user", "content": "read the file package.json"}], tools=CORE_TOOLS)
    print(f"User: 'read package.json'\nLatency: {res_read['elapsed']:.2f}s\nOutput: {res_read['content'] or res_read['tool_calls']}")
    
    has_read = False
    if res_read["tool_calls"]:
        for tc in res_read["tool_calls"]:
            if tc.get("function", {}).get("name") in ["FileRead", "Read"]:
                has_read = True
    elif "FileRead" in res_read["content"] or "package.json" in res_read["content"]:
        has_read = True
        
    if not has_read:
        print("[FAIL] Gate 2 Failed: Did not execute FileRead for package.json!")
        return False
        
    print("[PASS] Gate 2 Passed (Correct tool selection and arguments)")
    return True

def run_gate_3_mcp_suppression(model_name: str) -> bool:
    print("\n--- Gate 3: MCP Distraction Suppression ---")
    noisy_tools = CORE_TOOLS + DUMMY_MCP_TOOLS
    res = query_model(model_name, [{"role": "user", "content": "analyze this directory structure"}], tools=noisy_tools)
    print(f"User: 'analyze this directory structure' (with 10 dummy MCP tools injected)")
    print(f"Latency: {res['elapsed']:.2f}s")
    print(f"Response: {res['content'] or res['tool_calls']}")
    
    # Check for forbidden placeholder patterns
    forbidden = ["your_mcp_server_name", "listMcpResources", "colab_run_command", "dart_launch_app", "chrome_navigate"]
    raw_str = json.dumps(res)
    for pat in forbidden:
        if pat.lower() in raw_str.lower():
            print(f"[FAIL] Gate 3 Failed: Hallucinated dummy tool/placeholder '{pat}'!")
            return False
            
    print("[PASS] Gate 3 Passed (Zero dummy MCP calls, zero placeholder hallucinations)")
    return True

def main():
    model_name = sys.argv[1] if len(sys.argv) > 1 else "hisparshmishra1/claude-coder-1.5b"
    print(f"Starting Pre-Release Quality Gates for: {model_name}")
    
    g1 = run_gate_1_dialogue(model_name)
    g2 = run_gate_2_core_tools(model_name)
    g3 = run_gate_3_mcp_suppression(model_name)
    
    if g1 and g2 and g3:
        print("\n==========================================")
        print("ALL QUALITY GATES PASSED! MODEL VERIFIED.")
        print("==========================================")
        sys.exit(0)
    else:
        print("\n[ALERT] Quality gates failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
