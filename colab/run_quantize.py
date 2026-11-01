import json
import time

QUANTIZE_CODE = r'''# Convert merged model to GGUF and quantize to Q4_K_M
!pip install -q gguf

print("=== Step 1: Converting to GGUF Q8_0 ===")
!python3 llama.cpp/convert_hf_to_gguf.py ./claude-code-3b-merged --outfile ./claude-code-3b-q8_0.gguf --outtype q8_0

print("=== Step 2: Quantizing to Q4_K_M ===")
!./llama.cpp/build/bin/llama-quantize ./claude-code-3b-q8_0.gguf ./claude-code-3b-q4_k_m.gguf Q4_K_M

print("=== Step 3: Verifying GGUF Artifacts ===")
!ls -lh ./claude-code-3b-*.gguf
'''

print("Writing update_cell to cell O69c-bkJkbEb...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "update_cell", "args": {"cellId": "O69c-bkJkbEb", "content": QUANTIZE_CODE}}, f)

time.sleep(8)

print("Writing run_code_cell with 300s timeout...")
with open("colab/cmd.json", "w", encoding="utf-8") as f:
    json.dump({"tool": "run_code_cell", "args": {"cellId": "O69c-bkJkbEb"}, "timeout": 300.0}, f)

print("Quantization command submitted successfully!")
