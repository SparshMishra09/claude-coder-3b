import json
import time
import os

print("Writing update_cell to run !ls -lh...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": "!ls -lh"}}, f)

time.sleep(8)

print("Writing run_code_cell...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 30.0}, f)

time.sleep(10)
print("Done triggering check.")
