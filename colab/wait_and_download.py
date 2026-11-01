import os
import sys
import time
import json
import re
import subprocess

print("Starting export monitor & auto-downloader...", flush=True)

CMD_PATH = "colab/cmd.json"
LOG_PATH = "colab/live_execution.log"
TARGET_FILE = r"serving\claude-code-3b-q4_k_m.gguf"

last_seen = set()

for i in range(80): # up to ~25 minutes
    cmd = {
        "tool": "run_code_cell",
        "args": {"cellId": "7Yhq6SlTcu9B"},
        "timeout": 25.0
    }
    with open(CMD_PATH, "w", encoding="utf-8") as f:
        json.dump(cmd, f)
        
    for _ in range(15):
        if not os.path.exists(CMD_PATH):
            break
        time.sleep(1)
        
    time.sleep(3)
    
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        for line in content.split("\n"):
            clean = line.strip()
            if clean and clean not in last_seen:
                last_seen.add(clean)
                if any(k in clean for k in ["Step", "Loading", "Merging", "Converting", "Quantizing", "SUCCESS", "EXPORT_COMPLETE", "URL", "Traceback", "Error"]):
                    print("  > " + clean[:120], flush=True)
                    
        if "[EXPORT_COMPLETE]" in content:
            m = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com/claude-code-3b-q4_k_m\.gguf", content)
            if m:
                url = m.group(0)
                print(f"\n[FOUND_URL] {url}", flush=True)
                print(f"[DOWNLOADING] Streaming GGUF to {TARGET_FILE} ...", flush=True)
                os.makedirs("serving", exist_ok=True)
                res = subprocess.run(["curl.exe", "-L", "-#", "-o", TARGET_FILE, url], check=False)
                if res.returncode == 0 and os.path.exists(TARGET_FILE):
                    size_gb = os.path.getsize(TARGET_FILE) / (1024*1024*1024)
                    print(f"[SUCCESS] Download completed! Model size: {size_gb:.2f} GB", flush=True)
                    sys.exit(0)
                else:
                    print("[ERROR] curl download failed or file missing.", flush=True)
                    sys.exit(1)
                    
    time.sleep(12)

print("Timeout waiting for export.")
sys.exit(1)
