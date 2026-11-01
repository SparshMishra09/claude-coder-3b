import json
import time

code = r'''!pwd
!find /content -name "*.gguf" 2>/dev/null
!ls -la /content
'''

with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": code}}, f)

time.sleep(7)

with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 20.0}, f)
