import json
import time

code = r'''!find /root /tmp /var -name "*claude*" 2>/dev/null
!find /root /tmp /var -name "*adapter*" 2>/dev/null
!ls -lh /root/.cache/huggingface/hub 2>/dev/null || echo "No HF cache"
'''

with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": code}}, f)

time.sleep(7)

with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 20.0}, f)
