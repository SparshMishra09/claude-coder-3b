import subprocess
import time
import sys
import os

kernel = "splashdude/claude-coder-1-5b-training"

print(f"Monitoring Kaggle kernel: {kernel}", flush=True)

env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"

last_log_len = 0

for i in range(1000):  # up to 8+ hours
    # Check status
    res = subprocess.run(["kaggle", "kernels", "status", kernel], capture_output=True, env=env)
    status_line = res.stdout.decode("utf-8", errors="replace").strip()
    status_clean = [line for line in status_line.splitlines() if "status" in line.lower()]
    disp_status = status_clean[-1] if status_clean else status_line
    print(f"[{time.strftime('%X')}] {disp_status}", flush=True)

    # Check logs
    log_res = subprocess.run(["kaggle", "kernels", "logs", kernel], capture_output=True, env=env)
    logs = log_res.stdout.decode("utf-8", errors="replace")
    if len(logs) > last_log_len:
        new_lines = logs[last_log_len:]
        print("--- NEW LOGS ---", flush=True)
        # Filter and print safely to stdout
        safe_output = new_lines[-2000:].encode(sys.stdout.encoding or "utf-8", errors="replace").decode(sys.stdout.encoding or "utf-8")
        print(safe_output, flush=True)
        print("----------------", flush=True)
        last_log_len = len(logs)

    if "COMPLETE" in disp_status.upper():
        print("\n=== KERNEL RUN COMPLETED SUCCESSFULLY! ===", flush=True)
        sys.exit(0)
    elif "ERROR" in disp_status.upper() or "CANCELLED" in disp_status.upper():
        print(f"\n=== KERNEL FAILED OR CANCELLED: {disp_status} ===", flush=True)
        sys.exit(1)

    time.sleep(30)
