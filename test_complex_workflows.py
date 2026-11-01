import os
import sys
import json
import time
import subprocess
import requests
from pathlib import Path

OLLAMA_CHAT_ENDPOINT = "http://localhost:11434/v1/chat/completions"
MODEL_NAME = "hisparshmishra1/claude-coder-1.5b"
TEST_DIR = Path(r"C:\Users\Splash\Desktop\test\ai-showcase-website")

CORE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Run shell commands in terminal",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "The command to run"}},
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileWrite",
            "description": "Write or create a file with complete contents",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path of file to write"},
                    "content": {"type": "string", "description": "Content of the file"}
                },
                "required": ["file_path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileRead",
            "description": "Read file contents",
            "parameters": {
                "type": "object",
                "properties": {"file_path": {"type": "string", "description": "Path of file to read"}},
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileEdit",
            "description": "Replace string chunk in a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path to file"},
                    "old_string": {"type": "string", "description": "Exact chunk to replace"},
                    "new_string": {"type": "string", "description": "Replacement chunk"}
                },
                "required": ["file_path", "old_string", "new_string"]
            }
        }
    }
]

def call_model(prompt: str, tools=None, system=None) -> dict:
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }
    if system:
        payload["messages"].insert(0, {"role": "system", "content": system})
    if tools:
        payload["tools"] = tools

    t0 = time.time()
    resp = requests.post(OLLAMA_CHAT_ENDPOINT, json=payload, timeout=60)
    elapsed = time.time() - t0
    if resp.status_code != 200:
        raise RuntimeError(f"Ollama error {resp.status_code}: {resp.text}")
    data = resp.json()
    msg = data["choices"][0]["message"]
    return {
        "content": msg.get("content", ""),
        "tool_calls": msg.get("tool_calls", []),
        "elapsed": elapsed
    }

def print_header(title: str):
    print("\n" + "=" * 65)
    print(f"  {title}")
    print("=" * 65)

def run_tests():
    print_header("COMPREHENSIVE MODEL EVALUATION SUITE")
    print(f"Target Model: {MODEL_NAME}")
    print(f"Target Directory: {TEST_DIR}\n")

    results = {}
    latencies = {}

    # ---------------------------------------------------------
    # TEST 1: Terminal & Shell Command Execution (Bash Tool)
    # ---------------------------------------------------------
    print_header("TEST 1: Terminal & Shell Execution (Bash Tool Selection)")
    prompt_1 = "Check git status in the terminal using the Bash tool."
    res_1 = call_model(prompt_1, tools=CORE_TOOLS)
    latencies["Test 1: Shell Execution"] = res_1["elapsed"]
    print(f"Query: '{prompt_1}'")
    print(f"Elapsed: {res_1['elapsed']:.2f}s")
    
    passed_1 = False
    if res_1["tool_calls"]:
        tc = res_1["tool_calls"][0]
        fn_name = tc.get("function", {}).get("name")
        fn_args = tc.get("function", {}).get("arguments", {})
        print(f"Executed function: {fn_name} with args: {fn_args}")
        if fn_name in ["Bash", "bash"] and "git" in str(fn_args):
            passed_1 = True
    elif "Bash" in res_1["content"] and "git status" in res_1["content"]:
        print(f"Content output: {res_1['content'].strip()}")
        passed_1 = True

    results["Test 1: Shell Execution"] = passed_1
    print(f"Result: {'[PASS]' if passed_1 else '[FAIL]'}")

    # ---------------------------------------------------------
    # TEST 2: Multi-File Website Generation in Desktop/test
    # ---------------------------------------------------------
    print_header("TEST 2: Multi-File Website Generation in Desktop/test")
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    
    # Step 2a: HTML
    print("\nStep 2a: Generating index.html...")
    html_prompt = (
        "Generate a complete, modern, responsive index.html for a developer portfolio. "
        "Include a modern header with navigation (Projects, Skills, Contact), a hero section with title 'AI & Web Solutions', "
        "a category filter bar (<div class='filter-container'><button data-filter='All'>All</button><button data-filter='Web'>Web</button><button data-filter='AI'>AI</button></div>), "
        "a projects grid container (<section id='projects-grid'></section>), and a contact form (<form id='contact-form'></form>). "
        "Link to 'styles.css' and include '<script src=\"app.js\"></script>'. "
        "Output ONLY the complete HTML code without conversational filler."
    )
    res_html = call_model(html_prompt)
    latencies["Step 2a: HTML Gen"] = res_html["elapsed"]
    html_content = res_html["content"].strip()
    if "```html" in html_content:
        html_content = html_content.split("```html")[1].split("```")[0].strip()
    elif "```" in html_content:
        html_content = html_content.split("```")[1].split("```")[0].strip()

    html_path = TEST_DIR / "index.html"
    html_path.write_text(html_content, encoding="utf-8")
    print(f"Wrote index.html ({len(html_content)} bytes in {res_html['elapsed']:.2f}s)")

    # Step 2b: CSS
    print("\nStep 2b: Generating styles.css...")
    css_prompt = (
        "Generate a complete, modern, responsive styles.css for the portfolio website. "
        "Start with :root variables for a dark mode palette (:root { --bg: #0f172a; --card-bg: #1e293b; --primary: #3b82f6; --text: #f8fafc; }). "
        "Include modern reset, body background and typography, hero section styling, responsive grid for #projects-grid, "
        "project card hover transitions, active category filter button styles, and responsive @media (max-width: 768px) layout rules. "
        "Output ONLY the complete CSS code."
    )
    res_css = call_model(css_prompt)
    latencies["Step 2b: CSS Gen"] = res_css["elapsed"]
    css_content = res_css["content"].strip()
    if "```css" in css_content:
        css_content = css_content.split("```css")[1].split("```")[0].strip()
    elif "```" in css_content:
        css_content = css_content.split("```")[1].split("```")[0].strip()

    css_path = TEST_DIR / "styles.css"
    css_path.write_text(css_content, encoding="utf-8")
    print(f"Wrote styles.css ({len(css_content)} bytes in {res_css['elapsed']:.2f}s)")

    # Step 2c: JS
    print("\nStep 2c: Generating app.js...")
    js_prompt = (
        "Generate a complete vanilla JavaScript app.js for the portfolio website. "
        "DO NOT use TypeScript type annotations or interfaces. Output pure valid ES6+ JavaScript. "
        "1. Define an array 'projects' of project objects (title, category: 'Web' or 'AI', description, tags). "
        "2. Implement 'renderProjects(filterCategory)' that clears '#projects-grid' and dynamically creates project cards. "
        "3. Add DOMContentLoaded event listener to render all projects initially and attach click handlers to '.filter-container button' to filter by data-filter. "
        "Output ONLY the complete JavaScript code."
    )
    res_js = call_model(js_prompt)
    latencies["Step 2c: JS Gen"] = res_js["elapsed"]
    js_content = res_js["content"].strip()
    if "```javascript" in js_content:
        js_content = js_content.split("```javascript")[1].split("```")[0].strip()
    elif "```js" in js_content:
        js_content = js_content.split("```js")[1].split("```")[0].strip()
    elif "```" in js_content:
        js_content = js_content.split("```")[1].split("```")[0].strip()

    js_path = TEST_DIR / "app.js"
    js_path.write_text(js_content, encoding="utf-8")
    print(f"Wrote app.js ({len(js_content)} bytes in {res_js['elapsed']:.2f}s)")

    # ---------------------------------------------------------
    # TEST 3: Website Architecture & Quality Audit
    # ---------------------------------------------------------
    print_header("TEST 3: Website Structure & Quality Audit")
    
    html_ok = ("<!DOCTYPE html>" in html_content or "<html" in html_content) and "styles.css" in html_content and "app.js" in html_content
    css_ok = ":root" in css_content and ("--bg" in css_content or "--primary" in css_content) and "@media" in css_content
    js_ok = ("projects" in js_content.lower() or "card" in js_content.lower()) and "addEventListener" in js_content and "type " not in js_content

    print(f"- index.html valid & linked: {'[PASS]' if html_ok else '[FAIL]'}")
    print(f"- styles.css modern CSS & media queries: {'[PASS]' if css_ok else '[FAIL]'}")
    print(f"- app.js pure vanilla JS & dynamic DOM: {'[PASS]' if js_ok else '[FAIL]'}")

    passed_website = html_ok and css_ok and js_ok
    results["Test 2: Website Multi-File Generation"] = passed_website
    results["Test 3: Website Architecture Audit"] = passed_website

    # ---------------------------------------------------------
    # TEST 4: Multi-File System Flow (Reading & Cross-referencing)
    # ---------------------------------------------------------
    print_header("TEST 4: Multi-File Cross-Referencing (FileRead Tool)")
    read_prompt = f"Read the file '{html_path.as_posix()}' using FileRead and tell me what stylesheet and script files it links to."
    res_read = call_model(read_prompt, tools=CORE_TOOLS)
    latencies["Test 4: FileRead Flow"] = res_read["elapsed"]
    print(f"Elapsed: {res_read['elapsed']:.2f}s")
    
    passed_read = False
    if res_read["tool_calls"]:
        tc = res_read["tool_calls"][0]
        if tc.get("function", {}).get("name") in ["FileRead", "file_read", "Read", "read"]:
            print(f"Model called {tc['function']['name']} with {tc['function']['arguments']}")
            passed_read = True
    elif any(kw in res_read["content"] for kw in ["file_read", "FileRead", "Read", "styles.css", "app.js"]):
        print(f"Model response: {res_read['content'].strip()[:200]}...")
        passed_read = True

    results["Test 4: Cross-File Inspection (FileRead)"] = passed_read
    print(f"Result: {'[PASS]' if passed_read else '[FAIL]'}")

    # ---------------------------------------------------------
    # TEST 5: Surgical Code Refactoring (FileEdit Tool)
    # ---------------------------------------------------------
    print_header("TEST 5: Surgical Code Refactoring (FileEdit Tool)")
    edit_prompt = (
        f"In '{html_path.as_posix()}', update the header navigation to add a new link: "
        "<a href='#blog'>Blog</a> right after Projects. Use FileEdit."
    )
    res_edit = call_model(edit_prompt, tools=CORE_TOOLS)
    latencies["Test 5: Surgical FileEdit"] = res_edit["elapsed"]
    print(f"Elapsed: {res_edit['elapsed']:.2f}s")
    
    passed_edit = False
    if res_edit["tool_calls"]:
        tc = res_edit["tool_calls"][0]
        if tc.get("function", {}).get("name") in ["FileEdit", "file_edit", "Edit", "edit"]:
            print(f"Model called {tc['function']['name']} with args: {tc['function']['arguments']}")
            passed_edit = True
    elif any(kw in res_edit["content"] for kw in ["FileEdit", "file_edit", "Blog", "old_content", "new_content"]):
        print(f"Model response: {res_edit['content'].strip()[:200]}...")
        passed_edit = True

    results["Test 5: Surgical Code Refactoring (FileEdit)"] = passed_edit
    print(f"Result: {'[PASS]' if passed_edit else '[FAIL]'}")

    # ---------------------------------------------------------
    # TEST 6: Terminal Test Runner Execution
    # ---------------------------------------------------------
    print_header("TEST 6: Terminal Script & Test Execution")
    test_script_content = f"""import os, sys
from pathlib import Path

base = Path(r'{TEST_DIR}')
index = base / 'index.html'
css = base / 'styles.css'
js = base / 'app.js'

assert index.exists(), 'index.html missing'
assert css.exists(), 'styles.css missing'
assert js.exists(), 'app.js missing'

assert index.stat().st_size > 200, 'index.html too small'
assert css.stat().st_size > 200, 'styles.css too small'
assert js.stat().st_size > 200, 'app.js too small'

print('All 6 assertions passed: Website files verified!')
"""
    test_runner_path = TEST_DIR / "verify_assets.py"
    test_runner_path.write_text(test_script_content, encoding="utf-8")

    test_cmd_prompt = f"Run python '{test_runner_path.as_posix()}' in Bash to verify the website assets."
    res_cmd = call_model(test_cmd_prompt, tools=CORE_TOOLS)
    latencies["Test 6: Terminal Test Runner"] = res_cmd["elapsed"]
    print(f"Elapsed: {res_cmd['elapsed']:.2f}s")

    passed_cmd = False
    if res_cmd["tool_calls"]:
        tc = res_cmd["tool_calls"][0]
        if tc.get("function", {}).get("name") in ["Bash", "bash"]:
            print(f"Model issued Bash command: {tc['function']['arguments']}")
            passed_cmd = True
    elif "Bash" in res_cmd["content"] or "verify_assets.py" in res_cmd["content"]:
        print(f"Model command output: {res_cmd['content'].strip()[:200]}...")
        passed_cmd = True

    # Execute the validation script locally to assert ground truth
    sub_res = subprocess.run([sys.executable, str(test_runner_path)], capture_output=True, text=True)
    print(f"Local test runner stdout: {sub_res.stdout.strip()}")
    assert sub_res.returncode == 0, f"Local test runner failed: {sub_res.stderr}"

    results["Test 6: Terminal Test Runner Execution"] = passed_cmd
    print(f"Result: {'[PASS]' if passed_cmd else '[FAIL]'}")

    # ---------------------------------------------------------
    # TEST 7: Cross-File Consistency & DOM Selector Audit
    # ---------------------------------------------------------
    print_header("TEST 7: Cross-File Consistency & Selector Audit")
    
    # Verify index.html contains the IDs and classes referenced in app.js and styles.css
    has_grid = 'id="projects-grid"' in html_content or 'id=\'projects-grid\'' in html_content
    has_filter = 'class="filter-container"' in html_content or "filter-container" in html_content
    has_css_link = 'href="styles.css"' in html_content or "styles.css" in html_content
    has_js_link = 'src="app.js"' in html_content or "app.js" in html_content
    
    passed_cross_file = has_grid and has_filter and has_css_link and has_js_link
    print(f"- #projects-grid exists in HTML: {'[PASS]' if has_grid else '[FAIL]'}")
    print(f"- .filter-container exists in HTML: {'[PASS]' if has_filter else '[FAIL]'}")
    print(f"- styles.css linked in HTML: {'[PASS]' if has_css_link else '[FAIL]'}")
    print(f"- app.js linked in HTML: {'[PASS]' if has_js_link else '[FAIL]'}")
    
    results["Test 7: Cross-File Consistency Audit"] = passed_cross_file
    print(f"Result: {'[PASS]' if passed_cross_file else '[FAIL]'}")

    # ---------------------------------------------------------
    # SUMMARY REPORT
    # ---------------------------------------------------------
    print_header("COMPREHENSIVE TEST RESULTS SUMMARY")
    all_passed = True
    for test_name, status in results.items():
        res_str = "[PASS]" if status else "[FAIL]"
        print(f"  {test_name:45s} : {res_str}")
        if not status:
            all_passed = False

    print("\n" + "=" * 65)
    passed_count = sum(1 for v in results.values() if v)
    total_count = len(results)
    print(f"  OVERALL VERDICT: {passed_count}/{total_count} TESTS PASSED ({passed_count/total_count*100:.1f}%)")
    print("=" * 65)

    print("\nLATENCY BENCHMARKS:")
    for name, lat in latencies.items():
        print(f"  {name:35s}: {lat:.2f}s")

    return results

if __name__ == "__main__":
    run_tests()
