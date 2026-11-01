import os
import sys
import time
import re
import subprocess
import glob

print("Master pipeline watcher started...", flush=True)

LOG_PATH = "colab/live_execution.log"
TARGET_FILE = os.path.abspath(r"serving\claude-code-3b-q4_k_m.gguf")
USER_DOWNLOADS = os.path.expanduser(r"~\Downloads")

seen_lines = set()
download_started = False

for tick in range(120): # up to ~30 minutes
    # 1. Check if browser downloaded to Downloads folder
    dl_pattern = os.path.join(USER_DOWNLOADS, "*claude-code-3b*q4*.gguf")
    found_downloads = glob.glob(dl_pattern)
    for dl_file in found_downloads:
        if not dl_file.endswith(".crdownload") and os.path.getsize(dl_file) > 1.5 * 1024 * 1024 * 1024:
            print(f"\n[FOUND_BROWSER_DOWNLOAD] Detected {dl_file}", flush=True)
            os.makedirs("serving", exist_ok=True)
            import shutil
            shutil.copyfile(dl_file, TARGET_FILE)
            print(f"[COPIED] Successfully copied to {TARGET_FILE}", flush=True)
            sys.exit(0)

    # 2. Check live execution log from Colab
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            content = ""

        # Print progress lines
        for line in content.split("\n"):
            clean = line.strip()
            if clean and clean not in seen_lines:
                seen_lines.add(clean)
                if any(k in clean for k in ["[1/7]", "[2/7]", "[3/7]", "[4/7]", "[5/7]", "[6/7]", "[7/7]", "loss", "Step", "built successfully", "SUCCESS", "READY_FOR_LOCAL_PULL", "Traceback", "Error"]):
                    print("  colab> " + clean[:140], flush=True)

        # Check for tunnel pull URL
        if "[READY_FOR_LOCAL_PULL]" in content and not download_started:
            m = re.search(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com/claude-code-3b-q4_k_m\.gguf", content)
            if m:
                url = m.group(0)
                download_started = True
                print(f"\n[FOUND_PULL_URL] {url}", flush=True)
                print(f"[DOWNLOADING] Streaming GGUF to {TARGET_FILE} ...", flush=True)
                os.makedirs("serving", exist_ok=True)
                res = subprocess.run(["curl.exe", "-L", "-#", "-o", TARGET_FILE, url], check=False)
                if res.returncode == 0 and os.path.exists(TARGET_FILE):
                    size_gb = os.path.getsize(TARGET_FILE) / (1024*1024*1024)
                    if size_gb > 1.5:
                        print(f"[SUCCESS] Download completed! Model size: {size_gb:.2f} GB", flush=True)
                        sys.exit(0)
                    else:
                        print(f"[WARNING] Downloaded file size {size_gb:.2f} GB is unexpectedly small.", flush=True)
                        download_started = False
                else:
                    print("[RETRY] curl download failed, waiting next tick...", flush=True)
                    download_started = False

    time.sleep(15)

print("Watcher timeout reached.")
sys.exit(1)
