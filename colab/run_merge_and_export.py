"""
Autonomous Merge & GGUF Exporter for Colab
Uses the successfully saved adapter at ./claude-code-3b-adapter-final,
patches the torchao version check, merges into FP16 base model,
converts to GGUF, quantizes to Q4_K_M, and triggers browser download.
"""

import json
import time

MERGE_AND_EXPORT_CODE = r'''# =====================================================================
# Claude Code 3B: Merge & GGUF Export Stage
# =====================================================================

import os
import sys
import gc
import torch
import peft.import_utils

# Patch torchao check so peft safely uses standard PyTorch linear dispatch
peft.import_utils.is_torchao_available = lambda: False

from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

model_id = "Qwen/Qwen2.5-Coder-3B-Instruct"
adapter_path = "./claude-code-3b-adapter-final"
merged_dir = "./claude-code-3b-merged"

print("Step 1: Verifying fine-tuned LoRA adapter...")
assert os.path.exists(adapter_path), f"Adapter path {adapter_path} not found!"
print("Adapter verified at:", adapter_path)

print("Step 2: Loading base model in FP16 on CPU for merge...")
tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
base_model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cpu",
    trust_remote_code=True,
)

print("Step 3: Merging LoRA adapter into base model...")
peft_model = PeftModel.from_pretrained(base_model, adapter_path)
merged_model = peft_model.merge_and_unload()

print(f"Step 4: Saving merged model to {merged_dir}...")
merged_model.save_pretrained(merged_dir)
tokenizer.save_pretrained(merged_dir)
print("Merged model successfully saved to disk!")

# Free CPU RAM
del base_model
del peft_model
del merged_model
gc.collect()

# Step 5: Convert to GGUF using llama.cpp
print("Step 5: Converting merged model to GGUF Q8_0...")
!git clone --depth 1 https://github.com/ggerganov/llama.cpp.git || true
!pip install -q -r llama.cpp/requirements.txt
!python llama.cpp/convert_hf_to_gguf.py ./claude-code-3b-merged --outfile ./claude-code-3b-q8_0.gguf --outtype q8_0

# Step 6: Quantize to Q4_K_M
print("Step 6: Building llama-quantize tool...")
!cmake -B llama.cpp/build llama.cpp && cmake --build llama.cpp/build --config Release -j2 -t llama-quantize
print("Quantizing GGUF to Q4_K_M...")
!./llama.cpp/build/bin/llama-quantize ./claude-code-3b-q8_0.gguf ./claude-code-3b-q4_k_m.gguf Q4_K_M

# Step 7: Trigger Download to PC
from google.colab import files
if os.path.exists("./claude-code-3b-q4_k_m.gguf"):
    print("SUCCESS: claude-code-3b-q4_k_m.gguf generated! Triggering browser download...")
    files.download("./claude-code-3b-q4_k_m.gguf")
elif os.path.exists("./claude-code-3b-q8_0.gguf"):
    print("SUCCESS: claude-code-3b-q8_0.gguf generated! Triggering browser download...")
    files.download("./claude-code-3b-q8_0.gguf")
else:
    print("Fallback: Zipping adapter for direct download...")
    !zip -r claude-code-3b-adapter.zip ./claude-code-3b-adapter-final
    files.download("claude-code-3b-adapter.zip")
'''

def main():
    target_cell_id = "7Yhq6SlTcu9B"
    print(f"Step 1: Writing update_cell command for {target_cell_id}...")
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "update_cell", "args": {"cellId": target_cell_id, "content": MERGE_AND_EXPORT_CODE}}, f)
        
    print("Waiting 10 seconds for Colab MCP monitor to process update...")
    time.sleep(10)
    
    print(f"Step 2: Writing run_code_cell command for {target_cell_id}...")
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "run_code_cell", "args": {"cellId": target_cell_id}}, f)
        
    print("Trigger command submitted! Monitor is executing merge and export pipeline.")

if __name__ == "__main__":
    main()
