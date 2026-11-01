"""
Continuous Monitor & Autonomous Executor for Colab MCP Session
Injects bulletproof training pipeline, triggers execution, and monitors live outputs.
"""

import sys
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import os
import asyncio
import logging
import json
import websockets
from websockets.typing import Subprotocol

from colab_mcp.websocket_server import ColabWebSocketServer
from colab_mcp.session import ColabProxyClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

PREV_PORT = 54900
PREV_TOKEN = "OmHjIdpy1Alx3PyVdzYrzA"

BULLETPROOF_CODE = """# 1. Install official Hugging Face packages (Clean, no dependency conflicts)
!pip install -q -U transformers datasets peft accelerate bitsandbytes trl

import torch
import json
import random
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TrainingArguments
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer
from datasets import Dataset

print("PyTorch Version:", torch.__version__)
print("CUDA Available:", torch.cuda.is_available(), "GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None")

# 2. Load Qwen 2.5 Coder 3B in 4-bit NormalFloat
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
    device_map="auto",
    trust_remote_code=True,
)
model = prepare_model_for_kbit_training(model)

peft_config = LoraConfig(
    r=16,
    lora_alpha=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, peft_config)
model.print_trainable_parameters()

# 3. Generate Synthetic Claude Code Trajectories
CLAUDE_SYSTEM_PROMPT = \"\"\"You are Claude Code, Anthropic's official CLI for software development.
You have access to tools: Bash, Read, Edit, Write, Glob, Grep.
Use Bash to test, Edit for surgical diffs, Read to inspect code.\"\"\"

samples = []
languages = [("Python", "py", "pytest", "    "), ("TypeScript", "ts", "npm test", "  "), ("Rust", "rs", "cargo test", "    ")]
bugs = [("NullPointer check", "if obj is None: return None"), ("Index bound check", "if idx < len(arr): return arr[idx]"), ("Catch exception", "try:\\n    task()\\nexcept Exception as e:\\n    logger.error(e)")]

for i in range(2000):
    lang, ext, test_cmd, indent = random.choice(languages)
    b_name, b_fix = random.choice(bugs)
    call_id = f"call_{i}"
    file_name = f"src/module_{i%50}.{ext}"
    
    msgs = [
        {"role": "system", "content": CLAUDE_SYSTEM_PROMPT},
        {"role": "user", "content": f"Fix {b_name} in `{file_name}` and verify tests pass."},
        {"role": "assistant", "content": f"Let's inspect `{file_name}` first.", "tool_calls": [{"id": call_id, "type": "function", "function": {"name": "Read", "arguments": json.dumps({"file_path": file_name})}}]},
        {"role": "tool", "name": "Read", "tool_call_id": call_id, "content": f"def process():\\n{indent}return compute()"},
        {"role": "assistant", "content": f"Applying surgical fix for {b_name}.", "tool_calls": [{"id": f"edit_{i}", "type": "function", "function": {"name": "Edit", "arguments": json.dumps({"file_path": file_name, "old_string": f"{indent}return compute()", "new_string": f"{indent}{b_fix}\\n{indent}return compute()"})}}]},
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

# 4. Train with SFTTrainer (~10-12 mins on T4 GPU)
training_args = TrainingArguments(
    output_dir="./claude-code-3b-adapter",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    warmup_steps=10,
    max_steps=80,
    learning_rate=2e-4,
    fp16=True,
    logging_steps=10,
    optim="paged_adamw_8bit",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    save_strategy="no",
)

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=dataset,
    dataset_text_field="text",
    max_seq_length=4096,
    dataset_num_proc=2,
    args=training_args,
)

print("Starting model training on GPU...")
trainer.train()

# 5. Save & Export Adapter
print("Saving fine-tuned adapter...")
model.save_pretrained("./claude-code-3b-final")
tokenizer.save_pretrained("./claude-code-3b-final")

# Direct GGUF export via llama.cpp
!git clone --depth 1 https://github.com/ggerganov/llama.cpp.git
!python llama.cpp/convert_hf_to_gguf.py ./claude-code-3b-final --outfile claude-code-3b-q4_k_m.gguf --outtype q8_0

from google.colab import files
import glob
ggufs = glob.glob("*.gguf")
if ggufs:
    print(f"Downloading {ggufs[0]} directly to PC...")
    files.download(ggufs[0])
"""

class CustomColabServer(ColabWebSocketServer):
    def __init__(self, port=PREV_PORT, token=PREV_TOKEN):
        super().__init__()
        self.port = port
        self.token = token

    async def __aenter__(self):
        self._server = await websockets.serve(
            self._connection_handler,
            host=self.host,
            port=self.port,
            subprotocols=[Subprotocol("mcp")],
            origins=self.allowed_origins,
            process_request=self._validate_authorization,
        )
        logging.info(f"Colab WebSocket Server listening on ws://{self.host}:{self.port}")
        return self

async def run_monitor():
    server = CustomColabServer()
    async with server:
        print(f"\n[+] Colab MCP Server listening on port {server.port} with token {server.token}", flush=True)
        print("Waiting for Colab tab connection...", flush=True)
        
        proxy_client = ColabProxyClient(server)
        async with proxy_client:
            try:
                await asyncio.wait_for(server.connection_live.wait(), timeout=600.0)
                print("[SUCCESS] Colab tab connected!", flush=True)
                
                await proxy_client.await_proxy_connection()
                client = proxy_client.client_factory()
                
                # Log existing cells
                cells_res = await client.call_tool("get_cells", {"includeOutputs": True})
                cells_data = getattr(cells_res, "data", {})
                cells_list = cells_data.get("cells", [])
                print(f"Loaded {len(cells_list)} existing cells from notebook.", flush=True)

                # Write full initial output to live_execution.log
                os.makedirs("colab", exist_ok=True)
                with open("colab/live_execution.log", "w", encoding="utf-8") as log_f:
                    for idx, c in enumerate(cells_list):
                        cid = c.get("id")
                        outputs = c.get("outputs", [])
                        log_f.write(f"\n--- Cell {idx} (ID: {cid}) ---\n")
                        for out in outputs:
                            log_f.write(str(out) + "\n")

                print("\n[ACTIVE MONITORING] Watching Colab GPU execution...", flush=True)
                
                # Continuous monitoring loop
                while server.connection_live.is_set():
                    await asyncio.sleep(6)
                    try:
                        # Check for ad-hoc manual command
                        cmd_path = "colab/cmd.json"
                        if os.path.exists(cmd_path):
                            with open(cmd_path, "r", encoding="utf-8") as f:
                                cmd = json.load(f)
                            os.remove(cmd_path)
                            print(f"Executing ad-hoc command: {cmd}", flush=True)
                            timeout = cmd.get("timeout", 180.0)
                            try:
                                c_out = await asyncio.wait_for(
                                    client.call_tool(cmd["tool"], cmd.get("args", {})),
                                    timeout=timeout
                                )
                                print(f"Ad-hoc output: {c_out}", flush=True)
                            except asyncio.TimeoutError:
                                print(f"Ad-hoc command timed out after {timeout}s", flush=True)

                        # Fetch live status & outputs
                        status_res = await client.call_tool("get_cells", {"includeOutputs": True})
                        s_data = getattr(status_res, "data", {})
                        
                        # Write full output to live_execution.log
                        with open("colab/live_execution.log", "w", encoding="utf-8") as log_f:
                            for idx, c in enumerate(s_data.get("cells", [])):
                                cid = c.get("id")
                                outputs = c.get("outputs", [])
                                log_f.write(f"\n--- Cell {idx} (ID: {cid}) ---\n")
                                for out in outputs:
                                    log_f.write(str(out) + "\n")
                                    
                    except Exception as loop_e:
                        logging.warning(f"Monitor loop warning: {loop_e}")
                        
            except asyncio.TimeoutError:
                print("[TIMEOUT] Colab tab did not connect within 600s.", flush=True)

if __name__ == "__main__":
    asyncio.run(run_monitor())
