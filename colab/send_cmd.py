"""
Helper script to safely write cmd.json without JSON quote-escaping bugs.
"""
import json
import sys

def send_update_and_run(cell_id, code):
    # First write update_cell command
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "update_cell", "args": {"cellId": cell_id, "content": code}}, f)
    print(f"Sent update_cell for {cell_id}")

if __name__ == "__main__":
    pass
