import json
import time

code = r'''!fuser -k 8080/tcp 2>/dev/null || true
!python3 -m http.server 8080 >/dev/null 2>&1 &
!test -f cloudflared || (wget -q -O cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x cloudflared)
!rm -f cf.log
!./cloudflared tunnel --url http://localhost:8080 > cf.log 2>&1 &

import time
time.sleep(8)
print("=== TUNNEL URL ===")
!cat cf.log | grep -o "https://[a-zA-Z0-9-]*\.trycloudflare\.com" | head -n 1
'''

print("Submitting cell update...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": code}}, f)

time.sleep(7)

print("Submitting cell execution...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 45.0}, f)

print("Tunnel script queued!")
