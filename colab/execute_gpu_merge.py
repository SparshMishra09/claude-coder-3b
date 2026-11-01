"""
Executes GPU-accelerated Merge & GGUF Quantization on Colab
Loads the base model in 15GB VRAM (device_map="cuda:0") to eliminate CPU RAM OOM,
merges LoRA adapter, converts to GGUF Q8_0, quantizes to Q4_K_M, and serves the file.
"""

import json
import time

GPU_MERGE_CODE = r'''# =====================================================================
# Claude Code 3B: GPU Merge & GGUF Quantization Pipeline
# =====================================================================

# Step 0: Remove incompatible torchao
!pip uninstall -y torchao

import os
import sys
import gc
import time
import subprocess
import re
import torch

import peft.import_utils
peft.import_utils.is_torchao_available = lambda: False
try:
    import peft.tuners.lora.torchao
    peft.tuners.lora.torchao.is_torchao_available = lambda: False
except Exception:
    pass

from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

model_id = "Qwen/Qwen2.5-Coder-3B-Instruct"
adapter_path = "./claude-code-3b-adapter-final"
merged_dir = "./claude-code-3b-merged"

print("Step 1: Verifying fine-tuned LoRA adapter...")
assert os.path.exists(adapter_path), f"Adapter path {adapter_path} not found!"
print("Adapter verified successfully at:", adapter_path)

print("Step 2: Loading base model in FP16 on Tesla T4 GPU (device_map='cuda:0')...")
tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
base_model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cuda:0",
    trust_remote_code=True,
)
print("Base model loaded on GPU. Allocated VRAM:", round(torch.cuda.memory_allocated() / 1e9, 2), "GB")

print("Step 3: Merging LoRA adapter into base model on GPU...")
peft_model = PeftModel.from_pretrained(base_model, adapter_path)
merged_model = peft_model.merge_and_unload()
print("LoRA weights merged successfully!")

print(f"Step 4: Saving merged model to {merged_dir}...")
merged_model.save_pretrained(merged_dir)
tokenizer.save_pretrained(merged_dir)
print("Merged model successfully saved to disk!")

# Free GPU VRAM completely
del base_model
del peft_model
del merged_model
torch.cuda.empty_cache()
gc.collect()
print("GPU VRAM cleared.")

# Step 5: Convert to GGUF using llama.cpp
print("Step 5: Converting merged model to GGUF Q8_0...")
!pip install -q gguf -r llama.cpp/requirements.txt
!python llama.cpp/convert_hf_to_gguf.py ./claude-code-3b-merged --outfile ./claude-code-3b-q8_0.gguf --outtype q8_0

# Step 6: Quantize to Q4_K_M
print("Step 6: Building llama-quantize tool...")
!cmake -B llama.cpp/build llama.cpp -DGGML_CUDA=OFF && cmake --build llama.cpp/build --config Release -j$(nproc) -t llama-quantize
print("Quantizing GGUF to Q4_K_M...")
!./llama.cpp/build/bin/llama-quantize ./claude-code-3b-q8_0.gguf ./claude-code-3b-q4_k_m.gguf Q4_K_M

# Step 7: Expose file for download via Cloudflare Tunnel & files.download
print("Step 7: Setting up direct high-speed transfer...")
target_gguf = "./claude-code-3b-q4_k_m.gguf" if os.path.exists("./claude-code-3b-q4_k_m.gguf") else "./claude-code-3b-q8_0.gguf"
file_size_gb = round(os.path.getsize(target_gguf) / 1e9, 2)
print(f"Target GGUF file: {target_gguf} ({file_size_gb} GB)")

# Start HTTP server on port 8080
subprocess.Popen(["python3", "-m", "http.server", "8080"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Download cloudflared if not already present
if not os.path.exists("./cloudflared"):
    !wget -q -O cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64
    !chmod +x cloudflared

# Start cloudflared tunnel
cf_proc = subprocess.Popen(["./cloudflared", "tunnel", "--url", "http://localhost:8080"], stderr=subprocess.PIPE, text=True)
tunnel_url = None
start_t = time.time()
while time.time() - start_t < 30:
    line = cf_proc.stderr.readline()
    if not line:
        time.sleep(0.5)
        continue
    match = re.search(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', line)
    if match:
        tunnel_url = match.group(0)
        break

if tunnel_url:
    print(f"CLOUDFLARE_TUNNEL_URL: {tunnel_url}/{os.path.basename(target_gguf)}")
else:
    print("Could not obtain Cloudflare tunnel URL within 30s")

# Trigger browser download as well
try:
    from google.colab import files
    print("Triggering browser files.download...")
    files.download(target_gguf)
except Exception as e:
    print(f"Browser download notice: {e}")
'''

def main():
    target_cell_id = "O69c-bkJkbEb"
    print(f"Step 1: Writing update_cell command for {target_cell_id}...")
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "update_cell", "args": {"cellId": target_cell_id, "content": GPU_MERGE_CODE}}, f)
        
    print("Waiting 10 seconds for Colab MCP monitor to apply update...")
    time.sleep(10)
    
    print(f"Step 2: Writing run_code_cell command for {target_cell_id}...")
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "run_code_cell", "args": {"cellId": target_cell_id}}, f)
        
    print("GPU Merge & Export execution submitted!")

if __name__ == "__main__":
    main()
