import json
import time

code = r'''!ls -lh claude-code-3b-q4_k_m.gguf
!ps aux | grep -E "http\.server|cloudflared"
print("--- cf.log ---")
!cat cf.log 2>/dev/null || echo "No cf.log"
'''

with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": code}}, f)

time.sleep(7)

with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 20.0}, f)
