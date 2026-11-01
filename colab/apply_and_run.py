"""
Autonomous Updater & Trigger for Colab Fine-Tuning Pipeline
Writes cleanly formatted commands to cmd.json for monitor_and_fix.py
"""
import json
import time

PIPELINE_CODE = r'''# =====================================================================
# Claude Code 3B Fine-Tuning & GGUF Pipeline
# Automated end-to-end execution on Google Colab T4 GPU
# =====================================================================

# Step 1: Install packages
!pip install -q -U transformers datasets peft accelerate bitsandbytes trl

import os
import sys
import glob
import json
import random
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training, PeftModel
from trl import SFTTrainer, SFTConfig
from datasets import Dataset

print("PyTorch Version:", torch.__version__)
print("CUDA Available:", torch.cuda.is_available(), "GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None")

# Step 2: Load Qwen 2.5 Coder 3B in 4-bit NF4
model_id = "Qwen/Qwen2.5-Coder-3B-Instruct"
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

# Step 3: Setup LoRA
peft_config = LoraConfig(
    r=16,
    lora_alpha=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, peft_config)

# Cast LoRA parameters to float32
for p in model.parameters():
    if p.requires_grad:
        p.data = p.data.to(torch.float32)

model.print_trainable_parameters()

# Step 4: Synthetic Claude Code Dataset Generation
CLAUDE_SYSTEM_PROMPT = """You are Claude Code, Anthropic's official CLI for software development.
You have access to tools: Bash, Read, Edit, Write, Glob, Grep.
Use Bash to test, Edit for surgical diffs, Read to inspect code."""

samples = []
languages = [("Python", "py", "pytest", "    "), ("TypeScript", "ts", "npm test", "  "), ("Rust", "rs", "cargo test", "    ")]
bugs = [
    ("NullPointer check", "if obj is None: return None"),
    ("Index bound check", "if idx < len(arr): return arr[idx]"),
    ("Catch exception", "try:\n    task()\nexcept Exception as e:\n    logger.error(e)"),
    ("Type assertion", "if not isinstance(val, str): raise TypeError('Expected string')"),
    ("Zero division guard", "if denominator == 0: return 0"),
]

for i in range(2500):
    lang, ext, test_cmd, indent = random.choice(languages)
    b_name, b_fix = random.choice(bugs)
    call_id = f"call_{i}"
    file_name = f"src/module_{i%50}.{ext}"
    
    msgs = [
        {"role": "system", "content": CLAUDE_SYSTEM_PROMPT},
        {"role": "user", "content": f"Fix {b_name} in `{file_name}` and verify tests pass."},
        {"role": "assistant", "content": f"Let's inspect `{file_name}` first.", "tool_calls": [{"id": call_id, "type": "function", "function": {"name": "Read", "arguments": json.dumps({"file_path": file_name})}}]},
        {"role": "tool", "name": "Read", "tool_call_id": call_id, "content": f"def process():\n{indent}return compute()"},
        {"role": "assistant", "content": f"Applying surgical fix for {b_name}.", "tool_calls": [{"id": f"edit_{i}", "type": "function", "function": {"name": "Edit", "arguments": json.dumps({"file_path": file_name, "old_string": f"{indent}return compute()", "new_string": f"{indent}{b_fix}\n{indent}return compute()"})}}]},
        {"role": "tool", "name": "Edit", "tool_call_id": f"edit_{i}", "content": "Successfully replaced 1 occurrence"},
        {"role": "assistant", "content": f"Running verification tests with Bash.", "tool_calls": [{"id": f"bash_{i}", "type": "function", "function": {"name": "Bash", "arguments": json.dumps({"command": test_cmd})}}]},
        {"role": "tool", "name": "Bash", "tool_call_id": f"bash_{i}", "content": "1 passed, 0 failed in 0.12s"},
        {"role": "assistant", "content": f"Fixed {b_name} in `{file_name}`. All tests passed."}
    ]
    samples.append({"messages": msgs})

raw_dataset = Dataset.from_list(samples)

def format_prompts(batch):
    texts = [tokenizer.apply_chat_template(convo, tokenize=False, add_generation_prompt=False) for convo in batch["messages"]]
    return {"text": texts}

dataset = raw_dataset.map(format_prompts, batched=True)
print(f"Dataset formatted: {len(dataset)} examples ready.")

# Step 5: Fine-Tune with SFTConfig & SFTTrainer
training_args = SFTConfig(
    output_dir="./claude-code-3b-adapter",
    dataset_text_field="text",
    max_length=2048,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    warmup_steps=10,
    max_steps=80,
    learning_rate=2e-4,
    fp16=False,
    bf16=False,
    logging_steps=10,
    optim="paged_adamw_8bit",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    save_strategy="no",
)

trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    processing_class=tokenizer,
)

print("Starting model training on GPU...")
trainer.train()

# Step 6: Save LoRA Adapter
adapter_path = "./claude-code-3b-adapter-final"
print("Saving fine-tuned adapter...")
trainer.model.save_pretrained(adapter_path)
tokenizer.save_pretrained(adapter_path)
print("LoRA adapter saved successfully.")

# Step 7: Merge LoRA weights into float16 base model for GGUF
print("Merging LoRA weights with base model...")
del model
del trainer
torch.cuda.empty_cache()

base_model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cpu",
    trust_remote_code=True,
)
merged = PeftModel.from_pretrained(base_model, adapter_path).merge_and_unload()
merged_dir = "./claude-code-3b-merged"
merged.save_pretrained(merged_dir)
tokenizer.save_pretrained(merged_dir)
print("Merged model saved successfully.")

# Step 8: Convert to GGUF using llama.cpp
print("Converting merged model to GGUF...")
!pip install -q -r llama.cpp/requirements.txt
!python llama.cpp/convert_hf_to_gguf.py ./claude-code-3b-merged --outfile ./claude-code-3b-q8_0.gguf --outtype q8_0

# Step 9: Quantize to Q4_K_M
print("Building llama-quantize...")
!cmake -B llama.cpp/build llama.cpp && cmake --build llama.cpp/build --config Release -j2 -t llama-quantize
!./llama.cpp/build/bin/llama-quantize ./claude-code-3b-q8_0.gguf ./claude-code-3b-q4_k_m.gguf Q4_K_M

# Step 10: Automatic Download to PC
from google.colab import files
if os.path.exists("./claude-code-3b-q4_k_m.gguf"):
    print("SUCCESS: claude-code-3b-q4_k_m.gguf generated! Triggering browser download...")
    files.download("./claude-code-3b-q4_k_m.gguf")
elif os.path.exists("./claude-code-3b-q8_0.gguf"):
    print("SUCCESS: claude-code-3b-q8_0.gguf generated! Triggering browser download...")
    files.download("./claude-code-3b-q8_0.gguf")
else:
    print("Zipping adapter as fallback...")
    !zip -r claude-code-3b-adapter.zip ./claude-code-3b-adapter-final
    files.download("claude-code-3b-adapter.zip")
'''

def main():
    target_cell_id = "7Yhq6SlTcu9B"
    print(f"Step 1: Sending update_cell command for {target_cell_id}...")
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "update_cell", "args": {"cellId": target_cell_id, "content": PIPELINE_CODE}}, f)
    
    print("Waiting 10 seconds for Colab MCP monitor to apply update...")
    time.sleep(10)
    
    print(f"Step 2: Sending run_code_cell command for {target_cell_id}...")
    with open("colab/cmd.json", "w", encoding="utf-8") as f:
        json.dump({"tool": "run_code_cell", "args": {"cellId": target_cell_id}}, f)
        
    print("Trigger command written successfully! Execution is starting on Colab GPU.")

if __name__ == "__main__":
    main()
