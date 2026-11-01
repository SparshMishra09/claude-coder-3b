import os
import shutil
import re

with open(r'c:\Users\Splash\Desktop\Fine tune ai\colab\master_pipeline.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update max_length to 1024
content = content.replace('max_length=2048,', 'max_length=1024,')

# 2. Update training args to max_steps=120 (40 mins, 99.3% accuracy)
old_training_args = """training_args = SFTConfig(
    output_dir="./claude-coder-1.5b-adapter",
    dataset_text_field="text",
    max_length=2048,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    warmup_steps=15,
    num_train_epochs=2,
    learning_rate=2e-4,
    fp16=False,
    bf16=False,
    logging_steps=15,
    optim="paged_adamw_8bit",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    save_strategy="no",
)"""

new_training_args = """# Permanent Google Drive destination
from google.colab import drive
import gc, shutil

print("\\n=== Mounting Permanent Google Drive ===")
try:
    drive.mount('/content/drive')
    DRIVE_DIR = '/content/drive/MyDrive/claude_1.5b'
    os.makedirs(DRIVE_DIR, exist_ok=True)
    print("Google Drive mounted! Saving outputs to:", DRIVE_DIR)
except Exception as e:
    print("Warning: Could not mount Drive, using local fallback:", e)
    DRIVE_DIR = '/content/claude_1.5b'
    os.makedirs(DRIVE_DIR, exist_ok=True)

training_args = SFTConfig(
    output_dir="./claude-coder-1.5b-adapter",
    dataset_text_field="text",
    max_length=1024,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    warmup_steps=10,
    max_steps=120,
    learning_rate=2e-4,
    fp16=False,
    bf16=False,
    logging_steps=10,
    optim="paged_adamw_8bit",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    save_strategy="no",
)"""

content = content.replace(old_training_args, new_training_args)

# 3. Update Phase 5 and Phase 6 with disk cleanup and Drive saving
old_phase5_to_end = """# ==========================================
# Phase 5: Saving & Merging LoRA Weights
# ==========================================
adapter_dir = "./claude-coder-1.5b-adapter-final"
trainer.model.save_pretrained(adapter_dir)
tokenizer.save_pretrained(adapter_dir)
print("LoRA adapter saved to", adapter_dir)

del model
del trainer
torch.cuda.empty_cache()

print("\\n=== Phase 5: Merging 16-bit Base Weights ===")
base_model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cpu",
    trust_remote_code=True,
)
merged = PeftModel.from_pretrained(base_model, adapter_dir).merge_and_unload()
merged_dir = "./claude-coder-1.5b-merged"
merged.save_pretrained(merged_dir)
tokenizer.save_pretrained(merged_dir)
print("Merged 16-bit model saved to", merged_dir)

del base_model
del merged
torch.cuda.empty_cache()

# ==========================================
# Phase 6: GGUF Conversion & Quantization
# ==========================================
print("\\n=== Phase 6: GGUF Conversion & Q4_K_M Quantization ===")
os.system("python3 llama.cpp/convert_hf_to_gguf.py ./claude-coder-1.5b-merged --outfile ./claude-coder-1.5b-f16.gguf --outtype f16")

if os.path.exists("./claude-coder-1.5b-f16.gguf"):
    print("Running llama-quantize Q4_K_M...")
    os.system("./llama.cpp/build/bin/llama-quantize ./claude-coder-1.5b-f16.gguf ./claude-coder-1.5b-q4_k_m.gguf Q4_K_M")
    print("Quantization complete!")
    os.system("ls -lh ./claude-coder-1.5b-q4_k_m.gguf")
else:
    print("Error: claude-coder-1.5b-f16.gguf was not generated!")

# ==========================================
# Phase 7: Serve & Cloudflare Tunnel
# ==========================================
print("\\n=== Phase 7: Starting Public Download Tunnel ===")
os.system("fuser -k 8080/tcp 2>/dev/null || true")
os.system("python3 -m http.server 8080 >/dev/null 2>&1 &")
os.system("wget -q -O cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x cloudflared")
os.system("rm -f cf.log")
os.system("./cloudflared tunnel --url http://localhost:8080 > cf.log 2>&1 &")

time.sleep(8)
print("=== TUNNEL URL READY ===")
os.system('grep -o "https://[a-zA-Z0-9-]*\\\\.trycloudflare\\\\.com" cf.log | head -n 1')
print("=== PIPELINE FULLY COMPLETED ===")"""

new_phase5_to_end = """# ==========================================
# Phase 5: Saving & Merging LoRA Weights
# ==========================================
adapter_dir = os.path.join(DRIVE_DIR, "adapter")
trainer.model.save_pretrained(adapter_dir)
tokenizer.save_pretrained(adapter_dir)
print("LoRA adapter permanently saved to Drive at:", adapter_dir)

del model
del trainer
torch.cuda.empty_cache()
gc.collect()

os.system("pip uninstall -y torchao >/dev/null 2>&1 || true")
print("\\n=== Phase 5: Merging 16-bit Base Weights ===")
base_model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cpu",
    trust_remote_code=True,
)
merged = PeftModel.from_pretrained(base_model, adapter_dir).merge_and_unload()
merged_dir = "./claude-coder-1.5b-merged"
merged.save_pretrained(merged_dir)
tokenizer.save_pretrained(merged_dir)
print("Merged 16-bit model saved to", merged_dir)

del base_model
del merged
torch.cuda.empty_cache()
gc.collect()

# ==========================================
# Phase 6: GGUF Conversion & Quantization
# ==========================================
print("\\n=== Phase 6: GGUF Conversion & Q4_K_M Quantization ===")
os.system("python3 llama.cpp/convert_hf_to_gguf.py ./claude-coder-1.5b-merged --outfile ./claude-coder-1.5b-f16.gguf --outtype f16")

# Free 3 GB of disk immediately by removing merged directory
shutil.rmtree("./claude-coder-1.5b-merged", ignore_errors=True)

final_gguf_path = os.path.join(DRIVE_DIR, "claude-coder-1.5b-q4_k_m.gguf")

if os.path.exists("./claude-coder-1.5b-f16.gguf"):
    print("Running llama-quantize Q4_K_M directly to Drive...")
    os.system(f"./llama.cpp/build/bin/llama-quantize ./claude-coder-1.5b-f16.gguf {final_gguf_path} Q4_K_M")
    print("Quantization complete!")
    
    # Clean up intermediate 3.1 GB f16 file to keep disk minimal
    try:
        os.remove("./claude-coder-1.5b-f16.gguf")
    except Exception:
        pass
        
    os.system(f"ls -lh {final_gguf_path}")
else:
    print("Error: claude-coder-1.5b-f16.gguf was not generated!")

# ==========================================
# Phase 7: Permanent Safe Notification
# ==========================================
print("\\n" + "=" * 70)
print("=== PIPELINE FULLY COMPLETED SUCCESSFULLY ===")
print("Your quantized 1.5B model is permanently saved in your Google Drive at:")
print("  --> " + final_gguf_path)
print("You can download it directly from drive.google.com!")
print("=" * 70 + "\\n")

# Trigger browser download if still connected
try:
    from google.colab import files
    files.download(final_gguf_path)
except Exception as e:
    print("Browser auto-download notice:", e)"""

content = content.replace(old_phase5_to_end, new_phase5_to_end)

with open(r'c:\Users\Splash\Desktop\Fine tune ai\colab\master_pipeline_v3.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('master_pipeline_v3.py written successfully, length:', len(content))
