"""
Builds the complete, production-grade end-to-end training and quantization script for Colab.
"""
import os

with open("dataset/generate_dataset_1.5b.py", "r", encoding="utf-8") as f:
    dataset_generator_source = f.read()

# Strip any main() invocation so we can control it cleanly
dataset_generator_source = dataset_generator_source.replace('if __name__ == "__main__":\n    main()', '')

template = '''# =====================================================================
# Claude Coder 1.5B Autonomous Training, Quantization & Export Pipeline
# Optimized for NVIDIA Tesla T4 GPU on Google Colab
# =====================================================================

import os
import sys
import glob
import json
import time
import random
import torch

print("=== System Diagnostics ===")
print("PyTorch Version:", torch.__version__)
print("CUDA Available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("Device Name:", torch.cuda.get_device_name(0))
    print("Total VRAM: {:.2f} GB".format(torch.cuda.get_device_properties(0).total_memory / 1e9))

# ==========================================
# Phase 1: High-Fidelity Dataset Generation
# ==========================================
print("\\n=== Phase 1: Generating 4,000 Trajectories in Colab ===")
__DATASET_GEN_CODE__

split_a = generate_split_a()
split_b = generate_split_b()
split_c = generate_split_c()
all_samples = split_a + split_b + split_c
random.shuffle(all_samples)

print(f"Generated Split A (Direct Dialogue): {len(split_a)}")
print(f"Generated Split B (Core Tools): {len(split_b)}")
print(f"Generated Split C (MCP Suppression): {len(split_c)}")
print(f"Total Trajectories: {len(all_samples)}")

os.makedirs("dataset", exist_ok=True)
train_path = "dataset/train_1.5b.jsonl"
val_path = "dataset/val_1.5b.jsonl"

split_idx = int(len(all_samples) * 0.95)
train_samples = all_samples[:split_idx]
val_samples = all_samples[split_idx:]

with open(train_path, "w", encoding="utf-8") as f:
    for s in train_samples:
        f.write(json.dumps(s, ensure_ascii=False) + "\\n")
with open(val_path, "w", encoding="utf-8") as f:
    for s in val_samples:
        f.write(json.dumps(s, ensure_ascii=False) + "\\n")
print(f"Dataset saved: {len(train_samples)} train, {len(val_samples)} val.")

# ==========================================
# Phase 2: Model & Tokenizer Initialization
# ==========================================
print("\\n=== Phase 2: Loading Qwen 2.5 Coder 1.5B with 4-bit NF4 ===")
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training, PeftModel
from trl import SFTTrainer, SFTConfig
from datasets import load_dataset

model_id = "Qwen/Qwen2.5-Coder-1.5B-Instruct"

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True,
)

tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=bnb_config,
    torch_dtype=torch.float16,
    device_map="auto",
    trust_remote_code=True,
)
model = prepare_model_for_kbit_training(model)

peft_config = LoraConfig(
    r=32,
    lora_alpha=64,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, peft_config)
# Cast LoRA parameters to float32 for clean gradient computation on T4
for p in model.parameters():
    if p.requires_grad:
        p.data = p.data.to(torch.float32)
model.print_trainable_parameters()

# ==========================================
# Phase 3: Tokenizing & Formatting Dataset
# ==========================================
print("\\n=== Phase 3: Formatting Dataset for SFTTrainer ===")
dataset = load_dataset("json", data_files={"train": train_path, "val": val_path})

def format_prompts(batch):
    texts = [tokenizer.apply_chat_template(convo, tokenize=False, add_generation_prompt=False) for convo in batch["messages"]]
    return {"text": texts}

formatted_dataset = dataset.map(format_prompts, batched=True)
print("Sample prompt formatted successfully:")
print(formatted_dataset["train"][0]["text"][:400])

# ==========================================
# Phase 4: Training Execution
# ==========================================
print("\\n=== Phase 4: Starting Fine-Tuning on GPU ===")
training_args = SFTConfig(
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
)

trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=formatted_dataset["train"],
    eval_dataset=formatted_dataset["val"],
    processing_class=tokenizer,
)

trainer.train()
print("Training successfully completed!")

# ==========================================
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
print("=== PIPELINE FULLY COMPLETED ===")
'''

final_script = template.replace("__DATASET_GEN_CODE__", dataset_generator_source)

with open("colab/master_pipeline.py", "w", encoding="utf-8") as f:
    f.write(final_script)

print(f"Generated colab/master_pipeline.py successfully! (Size: {len(final_script)} bytes)")
