import os
import sys
import time
import json
import re

print("Starting pipeline tracker...", flush=True)

CMD_PATH = "colab/cmd.json"
LOG_PATH = "colab/live_execution.log"

last_seen = set()

for i in range(150): # up to ~45 minutes
    # Command to run cell 0
    cmd = {
        "tool": "run_code_cell",
        "args": {"cellId": "7Yhq6SlTcu9B"},
        "timeout": 25.0
    }
    with open(CMD_PATH, "w", encoding="utf-8") as f:
        json.dump(cmd, f)
    
    # Wait for cmd to be consumed
    for _ in range(15):
        if not os.path.exists(CMD_PATH):
            break
        time.sleep(1)
        
    time.sleep(3)
    
    # Read live execution log
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        
        # Check for completion
        if "[PIPELINE_COMPLETE]" in content:
            print("\n================ PIPELINE FINISHED ================", flush=True)
            m = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com/claude-code-3b-q4_k_m\.gguf", content)
            if m:
                url = m.group(0)
                print(f"[FOUND_URL] {url}", flush=True)
                with open("colab/tunnel_url.txt", "w", encoding="utf-8") as f_url:
                    f_url.write(url)
            sys.exit(0)
            
        # Check for any new lines in cell 0
        new_lines = []
        for line in content.split("\n"):
            clean = line.strip()
            if clean and clean not in last_seen:
                last_seen.add(clean)
                if any(k in clean for k in ["Phase", "step", "loss", "PID", "GGUF", "quantiz", "Traceback", "Error", "complete", "Saved", "URL"]):
                    new_lines.append(clean[:130])
        
        if new_lines:
            print(f"--- [Check {i+1}] Updates ---", flush=True)
            for nl in new_lines[-8:]:
                print("  " + nl, flush=True)
                
    time.sleep(15)

print("Polling timed out.")
sys.exit(1)
