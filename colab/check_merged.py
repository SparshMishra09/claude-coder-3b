import json
import time

cmd_code = r'''
!ls -lh claude-code-3b-merged
!ls -lh llama.cpp/build/bin/ 2>/dev/null || echo "llama.cpp build not finished"
'''

print("Writing update_cell...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": cmd_code}}, f)

time.sleep(8)

print("Writing run_code_cell...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 30.0}, f)

time.sleep(10)
