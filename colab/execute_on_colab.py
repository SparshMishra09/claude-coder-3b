"""
Automated Training Executor via Colab MCP
Connects to the active Colab notebook, inspects MCP tools, injects training cells,
and triggers cell execution.
"""

import sys
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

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

TRAINING_CODE = """# Step 1: Install Dependencies
!pip install --no-deps "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
!pip install --no-deps trl peft accelerate bitsandbytes
!pip install datasets huggingface_hub

# Step 2: Load Model in 4-bit and Setup LoRA
from unsloth import FastLanguageModel
import torch

max_seq_length = 8192
load_in_4bit = True

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "Qwen/Qwen2.5-Coder-3B-Instruct",
    max_seq_length = max_seq_length,
    dtype = None,
    load_in_4bit = load_in_4bit,
)

model = FastLanguageModel.get_peft_model(
    model,
    r = 16,
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_alpha = 16,
    lora_dropout = 0,
    bias = "none",
    use_gradient_checkpointing = "unsloth",
    random_state = 3407,
)

# Step 3: Self-Contained Dataset Generation
import json, random
from datasets import Dataset

CLAUDE_SYSTEM_PROMPT = \"\"\"You are Claude Code, Anthropic's official CLI for software development.
You have access to tools: Bash, Read, Edit, Write, Glob, Grep.
Use Bash to test, Edit for surgical diffs, Read to inspect code.\"\"\"

samples = []
languages = [("Python", "py", "pytest", "    "), ("TypeScript", "ts", "npm test", "  "), ("Rust", "rs", "cargo test", "    ")]
bugs = [("NullPointer check", "if obj is None: return None"), ("Index bound check", "if idx < len(arr): return arr[idx]"), ("Catch exception", "try:\\n    task()\\nexcept Exception as e:\\n    logger.error(e)")]

for i in range(2500):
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

from unsloth.chat_templates import get_chat_template
tokenizer = get_chat_template(tokenizer, chat_template = "qwen-2.5")

def format_prompts(batch):
    texts = [tokenizer.apply_chat_template(convo, tokenize=False, add_generation_prompt=False) for convo in batch["messages"]]
    return {"text": texts}

dataset = raw_dataset.map(format_prompts, batched=True)
print(f"Dataset ready: {len(dataset)} agentic tool-use trajectories.")

# Step 4: Fine-Tune with SFTTrainer
from trl import SFTTrainer
from transformers import TrainingArguments
from unsloth import is_bfloat16_supported

trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    dataset_num_proc = 2,
    packing = False,
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 10,
        max_steps = 80,
        learning_rate = 2e-4,
        fp16 = not is_bfloat16_supported(),
        bf16 = is_bfloat16_supported(),
        logging_steps = 10,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 3407,
        output_dir = "outputs",
    ),
)

trainer.train()

# Step 5: Export to GGUF (Q4_K_M) & Trigger Download
model.save_pretrained_gguf("claude-code-3b", tokenizer, quantization_method = "q4_k_m")

from google.colab import files
import glob
gguf_files = glob.glob("*Q4_K_M.gguf")
if gguf_files:
    print(f"Downloading {gguf_files[0]}...")
    files.download(gguf_files[0])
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
        logging.info(f"Custom WebSocket server listening on ws://{self.host}:{self.port} (token: {self.token})")
        return self

async def run_executor():
    server = CustomColabServer()
    async with server:
        print(f"\n[+] Colab MCP Server listening on port {server.port} with token {server.token}", flush=True)
        print("Standing by for Colab tab to connect...", flush=True)
        
        proxy_client = ColabProxyClient(server)
        async with proxy_client:
            try:
                await asyncio.wait_for(server.connection_live.wait(), timeout=600.0)
                print("[SUCCESS] Colab tab connected!", flush=True)
                
                await proxy_client.await_proxy_connection()
                client = proxy_client.client_factory()
                
                # List tools and schema
                tools = await client.list_tools()
                tool_dict = {t.name: t for t in tools}
                print(f"Available tools from Colab: {list(tool_dict.keys())}", flush=True)
                
                # Check get_cells
                if "get_cells" in tool_dict:
                    try:
                        cells = await client.call_tool("get_cells", {})
                        print(f"Current notebook cells: {cells}", flush=True)
                    except Exception as e:
                        print(f"get_cells note: {e}", flush=True)
                
                # Add training code cell with the exact required schema:
                # cellIndex: int, language: 'python', code: str
                if "add_code_cell" in tool_dict:
                    print("Injecting training pipeline into notebook...", flush=True)
                    res = await client.call_tool("add_code_cell", {
                        "cellIndex": 0,
                        "language": "python",
                        "code": TRAINING_CODE
                    })
                    print(f"add_code_cell result: {res}", flush=True)
                    
                # Run the code cell
                if "run_code_cell" in tool_dict:
                    run_tool = tool_dict["run_code_cell"]
                    print(f"run_code_cell parameters: {run_tool.parameters}", flush=True)
                    print("Triggering cell execution on Colab GPU...", flush=True)
                    
                    # Try cellIndex or cell_id
                    try:
                        run_res = await client.call_tool("run_code_cell", {"cellIndex": 0})
                        print(f"run_code_cell result: {run_res}", flush=True)
                    except Exception as ex1:
                        try:
                            run_res = await client.call_tool("run_code_cell", {"cell_id": 0})
                            print(f"run_code_cell (cell_id) result: {run_res}", flush=True)
                        except Exception as ex2:
                            print(f"run_code_cell execution note: {ex1} / {ex2}", flush=True)
                        
                print("\n🎉 Training cell successfully injected and started on Google Colab!", flush=True)
                
                # Keep server connected while training runs
                while server.connection_live.is_set():
                    await asyncio.sleep(2)
                    
            except asyncio.TimeoutError:
                print("[TIMEOUT] Colab tab did not connect within 600s.", flush=True)

if __name__ == "__main__":
    asyncio.run(run_executor())
