import json
import time

code = r'''import os

print("=== Step 1: Converting to GGUF BF16 ===")
!rm -f ./claude-code-3b-*.gguf
!python3 llama.cpp/convert_hf_to_gguf.py ./claude-code-3b-merged --outfile ./claude-code-3b-bf16.gguf --outtype bf16

print("=== Step 2: Quantizing to Q4_K_M ===")
!./llama.cpp/build/bin/llama-quantize ./claude-code-3b-bf16.gguf ./claude-code-3b-q4_k_m.gguf Q4_K_M

print("=== Step 3: Verifying Artifacts ===")
!ls -lh ./claude-code-3b-q4_k_m.gguf

print("=== Step 4: Starting File Server & Cloudflare Tunnel ===")
!fuser -k 8080/tcp 2>/dev/null || true
!python3 -m http.server 8080 >/dev/null 2>&1 &
!wget -q -O cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x cloudflared
!rm -f cf.log
!./cloudflared tunnel --url http://localhost:8080 > cf.log 2>&1 &

import time
time.sleep(8)
print("=== Step 5: Public Download Tunnel URL ===")
!grep -o "https://[a-zA-Z0-9-]*\.trycloudflare\.com" cf.log | head -n 1
'''

print("Submitting update_cell for full quantization & tunnel pipeline...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": code}}, f)

time.sleep(8)

print("Submitting run_code_cell with 360s timeout...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 360.0}, f)

print("Quantization & Tunnel execution queued successfully!")
