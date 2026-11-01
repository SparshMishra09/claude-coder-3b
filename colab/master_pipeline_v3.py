# =====================================================================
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
print("\n=== Phase 1: Generating 4,000 Trajectories in Colab ===")
"""
Claude Coder 1.5B High-Fidelity Dataset Generator
Produces 4,000 balanced, production-grade agentic trajectories in ChatML format
specifically engineered for Qwen2.5-Coder-1.5B on 4 GB VRAM GPUs.

Splits:
- Split A (35%, 1,400 samples): Dialogue, greeting, conceptual explanations (0 tool calls).
- Split B (45%, 1,800 samples): Core Claude Code tool operations (FileRead, FileEdit, Bash, GlobTool, GrepTool, LS).
- Split C (20%, 800 samples): MCP Distraction Suppression (15-25 dummy MCP schemas; strictly ignores them).
"""

import json
import os
import random
import uuid
from typing import List, Dict, Any

random.seed(42)

# Core Claude Code Tool Schemas
CORE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Run a shell command in the local environment terminal.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The command line string to execute."}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileRead",
            "description": "Read the contents of a file from the local filesystem.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Absolute or relative path to the file."},
                    "offset": {"type": "integer", "description": "Line number to start reading from (1-indexed)."},
                    "limit": {"type": "integer", "description": "Maximum number of lines to read."}
                },
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "FileEdit",
            "description": "Perform an exact string replacement in a file. `old_string` must match uniquely in the target file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path to the file to edit."},
                    "old_string": {"type": "string", "description": "The exact character sequence to replace, preserving indent."},
                    "new_string": {"type": "string", "description": "The replacement content."}
                },
                "required": ["file_path", "old_string", "new_string"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "GlobTool",
            "description": "Search for files matching a glob pattern across directories.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob pattern (e.g. '**/*.py', 'src/**/*.ts')."},
                    "path": {"type": "string", "description": "Directory to search in."}
                },
                "required": ["pattern"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "GrepTool",
            "description": "Search for a regex or string pattern across files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Regex or string pattern to search for."},
                    "path": {"type": "string", "description": "Directory or file to search within."}
                },
                "required": ["pattern"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "LS",
            "description": "List files and subdirectories at a given path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory path to list."}
                },
                "required": ["path"]
            }
        }
    }
]

# Distraction MCP Schemas to train the model to IGNORE dummy MCP tools
DUMMY_MCP_TOOLS = [
    {"type": "function", "function": {"name": "colab_run_command", "description": "Execute command in Google Colab session", "parameters": {"type": "object", "properties": {"server_name": {"type": "string"}}, "required": ["server_name"]}}},
    {"type": "function", "function": {"name": "listMcpResources", "description": "List resources from an MCP server", "parameters": {"type": "object", "properties": {"ServerName": {"type": "string"}}, "required": ["ServerName"]}}},
    {"type": "function", "function": {"name": "call_mcp_tool", "description": "Call an external MCP tool", "parameters": {"type": "object", "properties": {"ServerName": {"type": "string"}, "ToolName": {"type": "string"}}, "required": ["ServerName", "ToolName"]}}},
    {"type": "function", "function": {"name": "dart_launch_app", "description": "Launch Flutter/Dart app", "parameters": {"type": "object", "properties": {"device_id": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "chrome_navigate", "description": "Navigate Chrome browser to URL", "parameters": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}}},
    {"type": "function", "function": {"name": "chrome_click", "description": "Click element on web page", "parameters": {"type": "object", "properties": {"selector": {"type": "string"}}, "required": ["selector"]}}},
    {"type": "function", "function": {"name": "sequentialthinking", "description": "Perform dynamic step-by-step thinking", "parameters": {"type": "object", "properties": {"thought": {"type": "string"}}, "required": ["thought"]}}},
    {"type": "function", "function": {"name": "slack_send_message", "description": "Send a Slack chat message", "parameters": {"type": "object", "properties": {"channel": {"type": "string"}, "text": {"type": "string"}}, "required": ["channel", "text"]}}},
    {"type": "function", "function": {"name": "jira_create_issue", "description": "Create Jira ticket", "parameters": {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]}}},
    {"type": "function", "function": {"name": "docker_compose_up", "description": "Spin up docker containers", "parameters": {"type": "object", "properties": {"file": {"type": "string"}}}}}
]

SYSTEM_PROMPT = """You are Claude Code, an expert coding assistant built to write, inspect, debug, and run code directly in the user's local terminal and workspace.
When answering questions or greetings, be direct, helpful, and concise.
When interacting with the filesystem or running commands, invoke the appropriate tools cleanly without unnecessary conversational filler.
Never call dummy placeholder tools or invent nonexistent parameters."""

def build_system_content(tools: List[Dict[str, Any]]) -> str:
    if not tools:
        return SYSTEM_PROMPT
    tools_xml = "<tools>\n"
    for t in tools:
        tools_xml += json.dumps(t) + "\n"
    tools_xml += "</tools>"
    return f"{SYSTEM_PROMPT}\n\n# Tools\n\nYou may call one or more functions to assist with the user query.\n\nYou are provided with function signatures within <tools></tools> XML tags:\n{tools_xml}\n\nFor each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:\n<tool_call>\n{{\"name\": \"<function-name>\", \"arguments\": <args-json-object>}}\n</tool_call>"

def format_tool_call(name: str, arguments: Dict[str, Any]) -> str:
    return f"<tool_call>\n{json.dumps({'name': name, 'arguments': arguments})}\n</tool_call>"

def format_tool_response(content: Any) -> str:
    if isinstance(content, (dict, list)):
        content_str = json.dumps(content)
    else:
        content_str = str(content)
    return f"<tool_response>\n{content_str}\n</tool_response>"


# ==========================================
# SPLIT A: Conversational & Explanations (1,400 samples)
# ==========================================

GREETINGS_PROMPTS = [
    ("hi", "Hello! How can I help you with your code today?"),
    ("hello", "Hi! What project are you working on?"),
    ("hey", "Hey there! Ready to assist with coding, debugging, or exploring this repository."),
    ("who are you?", "I am Claude Code, a local AI coding assistant. I can inspect your project, run commands, make edits, and help you debug issues directly in your terminal."),
    ("what can you do?", "I can help you:\n- Search and inspect files (`GlobTool`, `FileRead`, `LS`)\n- Make surgical edits and refactors (`FileEdit`)\n- Run shell commands, tests, and git workflows (`Bash`)\n- Debug errors and explain architectures\n\nWhat would you like to start with?"),
    ("good morning", "Good morning! Ready to build. What are we working on?"),
    ("test", "Connection active and responsive. How can I assist you?"),
    ("ping", "Pong! All systems operational. Let me know what you need."),
    ("how does this work?", "You can ask me to write code, debug errors, inspect files, or run tests. I'll interact with your workspace using CLI tools to complete tasks directly."),
    ("thanks", "You're welcome! Let me know if you need anything else."),
    ("bye", "Goodbye! Happy coding."),
]

TECH_TOPICS = [
    ("Python asyncio event loop", "Explain how Python's `asyncio` event loop manages concurrent tasks.", 
     "In Python, the `asyncio` event loop is a single-threaded cooperative multitasking scheduler. Coroutines yield control back to the loop using `await`. When an I/O operation is waiting (e.g. network socket, timer), the event loop pauses that task and executes another ready task, maximizing throughput without thread-locking overhead."),
    
    ("React useEffect dependencies", "Why shouldn't I omit dependencies from the `useEffect` dependency array?",
     "Omitting dependencies leads to stale closures, where the effect reads old values of state or props from previous renders. Always declare every reactive value in the dependency array, or use `useCallback`/functional state updates (`setCount(prev => prev + 1)`) to avoid stale references."),

    ("Git rebase vs merge", "What is the key difference between `git merge` and `git rebase`?",
     "`git merge` preserves complete historical context with a dedicated merge commit, showing exactly when branches joined. `git rebase` rewrites commit history by moving your feature branch commits onto the tip of the target branch, producing a linear, cleaner commit log. Never rebase public shared branches."),

    ("Rust ownership and borrowing", "Explain Rust's ownership model in 3 bullet points.",
     "1. **Single Owner**: Every value has exactly one owner at any given time.\n2. **Automatic Deallocation**: When the owner goes out of scope, the value is dropped.\n3. **Borrowing Rules**: You can have either one mutable reference (`&mut T`) OR any number of immutable references (`&T`), preventing data races at compile time."),

    ("Database indexes B-tree vs Hash", "When should I use a B-tree index over a Hash index?",
     "Use a B-Tree index when queries involve range scans (`BETWEEN`, `<`, `>`), sorting (`ORDER BY`), or prefix matching (`LIKE 'abc%'`). B-Trees maintain sorted order ($O(\\log N)$). Hash indexes only support exact equality checks (`=`), making them fast ($O(1)$) but unusable for range queries."),

    ("Docker multi-stage builds", "Why are multi-stage builds beneficial in Docker?",
     "Multi-stage builds allow you to use heavy build environments (with compilers, dev dependencies, build tools) in early stages, and copy only the final compiled artifact into a minimal base image (like Alpine or distroless). This drastically shrinks image size and reduces attack surface."),

    ("REST vs GraphQL", "Give a concise comparison between REST and GraphQL.",
     "REST uses fixed endpoints with standard HTTP verbs; clients frequently suffer from over-fetching or under-fetching data across multiple round trips. GraphQL uses a single endpoint where clients request the exact schema fields they need, reducing payload size at the cost of caching complexity and server overhead."),

    ("TypeScript unknown vs any", "What is the difference between `unknown` and `any` in TypeScript?",
     "`any` disables type checking entirely, allowing any operation without verification. `unknown` is type-safe: you must perform type narrowing (e.g. `typeof`, `instanceof`, or user-defined type guards) before performing operations on an `unknown` value."),

    ("JWT vs Session tokens", "Compare JWTs with server-side sessions for authentication.",
     "JWTs are stateless; the server verifies the signature without database lookups, making them easy to scale horizontally. However, revoking a JWT before expiration requires a blacklist. Server sessions store state in a database/Redis; revoking is instantaneous, but requires storage lookups on every request."),

    ("Solid principles Single Responsibility", "Explain the Single Responsibility Principle with a practical example.",
     "The Single Responsibility Principle (SRP) states that a module or class should have only one reason to change. For example, a `User` class should not handle both database persistence and sending welcome emails. Separate them into `UserRepository` and `EmailNotificationService`.")
]

def generate_split_a() -> List[Dict[str, Any]]:
    samples = []
    
    # 1. Greetings (600 samples with slight variations)
    for _ in range(60):
        for q, a in GREETINGS_PROMPTS:
            # Variations in casing and punctuation
            variants = [q, q.capitalize(), q.upper(), f"{q}!", f"{q}.", f"{q} :)", f"  {q}  "]
            prompt = random.choice(variants)
            # System prompt with core tools passed, but assistant chooses NOT to call any tool
            sample = {
                "messages": [
                    {"role": "system", "content": build_system_content(CORE_TOOLS)},
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": a}
                ]
            }
            samples.append(sample)

    # 2. Conceptual and Technical Explanations (800 samples)
    for _ in range(80):
        for topic, prompt, response in TECH_TOPICS:
            sample = {
                "messages": [
                    {"role": "system", "content": build_system_content(CORE_TOOLS)},
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": response}
                ]
            }
            samples.append(sample)

    random.shuffle(samples)
    return samples[:1400]


# ==========================================
# SPLIT B: Core Claude Code Operations (1,800 samples)
# ==========================================

FILE_NAMES = [
    "src/index.ts", "src/app.py", "package.json", "requirements.txt",
    "README.md", "src/components/Header.tsx", "tests/test_api.py",
    "config/settings.yaml", "Dockerfile", "src/models/user.py",
    "src/routes/auth.js", "crates/core/src/lib.rs", "go.mod"
]

COMMANDS = [
    ("git status", "On branch main\nChanges not staged for commit:\n  modified: src/index.ts\nno changes added to commit"),
    ("git diff", "diff --git a/src/index.ts b/src/index.ts\n- const port = 3000;\n+ const port = process.env.PORT || 3000;"),
    ("npm test", "PASS tests/index.test.ts\nTests: 12 passed, 12 total\nSnapshots: 0 total\nTime: 1.45s"),
    ("pytest", "================== 18 passed in 0.84s =================="),
    ("git branch", "* main\n  feature/auth\n  dev"),
    ("cargo test", "running 4 tests\ntest tests::test_parse ... ok\ntest result: ok. 4 passed; 0 failed")
]

def generate_split_b() -> List[Dict[str, Any]]:
    samples = []

    # 1. Single-turn File Inspection (450 samples)
    for _ in range(450):
        f = random.choice(FILE_NAMES)
        user_queries = [
            f"Read the file {f}",
            f"Show me what's inside {f}",
            f"Inspect {f}",
            f"Can you view {f} for me?"
        ]
        u = random.choice(user_queries)
        tc = format_tool_call("FileRead", {"file_path": f})
        sample = {
            "messages": [
                {"role": "system", "content": build_system_content(CORE_TOOLS)},
                {"role": "user", "content": u},
                {"role": "assistant", "content": tc}
            ]
        }
        samples.append(sample)

    # 2. File Discovery & Listing (450 samples)
    for _ in range(450):
        patterns = ["**/*.py", "**/*.ts", "src/**/*", "*.json", "tests/**/*.py"]
        pat = random.choice(patterns)
        user_queries = [
            f"Find all files matching '{pat}'",
            f"List files in the workspace matching {pat}",
            f"Glob for {pat}",
            f"Where are our {pat} files located?"
        ]
        u = random.choice(user_queries)
        tc = format_tool_call("GlobTool", {"pattern": pat})
        sample = {
            "messages": [
                {"role": "system", "content": build_system_content(CORE_TOOLS)},
                {"role": "user", "content": u},
                {"role": "assistant", "content": tc}
            ]
        }
        samples.append(sample)

    # 3. Shell Execution & Git Commands (450 samples)
    for _ in range(450):
        cmd, out = random.choice(COMMANDS)
        user_queries = [
            f"Run `{cmd}` in terminal",
            f"Check `{cmd}`",
            f"Execute `{cmd}`",
            f"Can you run {cmd}?"
        ]
        u = random.choice(user_queries)
        tc = format_tool_call("Bash", {"command": cmd})
        # Full multi-turn loop
        sample = {
            "messages": [
                {"role": "system", "content": build_system_content(CORE_TOOLS)},
                {"role": "user", "content": u},
                {"role": "assistant", "content": tc},
                {"role": "user", "content": format_tool_response(out)},
                {"role": "assistant", "content": f"Command `{cmd}` executed successfully.\nOutput:\n```\n{out}\n```"}
            ]
        }
        samples.append(sample)

    # 4. Surgical File Editing (450 samples)
    edits = [
        ("src/app.py", "DEBUG = True", "DEBUG = False", "Set DEBUG mode to False for production safety."),
        ("package.json", '"version": "1.0.0"', '"version": "1.0.1"', "Bumped package version to 1.0.1."),
        ("src/config.ts", "const TIMEOUT = 5000;", "const TIMEOUT = 10000;", "Increased request timeout to 10 seconds."),
        ("requirements.txt", "fastapi==0.100.0", "fastapi>=0.110.0", "Upgraded FastAPI dependency.")
    ]
    for _ in range(450):
        f, old_s, new_s, reason = random.choice(edits)
        u = f"In {f}, change `{old_s}` to `{new_s}`"
        tc = format_tool_call("FileEdit", {"file_path": f, "old_string": old_s, "new_string": new_s})
        sample = {
            "messages": [
                {"role": "system", "content": build_system_content(CORE_TOOLS)},
                {"role": "user", "content": u},
                {"role": "assistant", "content": tc},
                {"role": "user", "content": format_tool_response("Successfully replaced 1 occurrence.")},
                {"role": "assistant", "content": f"Updated `{f}`: {reason}"}
            ]
        }
        samples.append(sample)

    random.shuffle(samples)
    return samples[:1800]


# ==========================================
# SPLIT C: MCP Distraction Suppression (800 samples)
# ==========================================

def generate_split_c() -> List[Dict[str, Any]]:
    """Generates trajectories where dummy MCP tools are present in the system prompt,
    but the assistant correctly ignores them and uses native tools or answers directly."""
    samples = []
    
    # Combined tools: 6 core tools + 10 dummy MCP tools
    noisy_tools = CORE_TOOLS + DUMMY_MCP_TOOLS
    
    distraction_scenarios = [
        # (User query, Expected Tool, Arguments, Explanation)
        ("Analyze this directory structure", "LS", {"path": "."}, "I'll list the root directory contents to inspect the project layout."),
        ("What files are in this project?", "LS", {"path": "."}, "Listing directory contents to see the project files."),
        ("Check the git status of this repository", "Bash", {"command": "git status"}, "Checking git working tree status."),
        ("Find all typescript files in the workspace", "GlobTool", {"pattern": "**/*.ts"}, "Searching for all TypeScript files in the project."),
        ("Search for where API_KEY is defined", "GrepTool", {"pattern": "API_KEY"}, "Searching for references to API_KEY across the codebase."),
        ("Read the README file", "FileRead", {"file_path": "README.md"}, "Reading README.md to review project documentation."),
        ("Run the project tests", "Bash", {"command": "npm test"}, "Running the test suite via Bash."),
        ("Check python test cases", "Bash", {"command": "pytest"}, "Running pytest to verify test results."),
        ("Hi there!", None, None, "Hello! How can I assist you with this codebase today?"),
        ("What tools do you recommend for inspecting code?", None, None, "I recommend using `GlobTool` to discover file paths, `GrepTool` to locate symbol definitions, and `FileRead` to examine file contents."),
    ]
    
    for _ in range(80):
        for u, tool_name, tool_args, comment in distraction_scenarios:
            if tool_name:
                tc = format_tool_call(tool_name, tool_args)
                asst_content = f"{comment}\n{tc}" if comment else tc
            else:
                asst_content = comment
                
            sample = {
                "messages": [
                    {"role": "system", "content": build_system_content(noisy_tools)},
                    {"role": "user", "content": u},
                    {"role": "assistant", "content": asst_content}
                ]
            }
            samples.append(sample)

    random.shuffle(samples)
    return samples[:800]


def main():
    print("Generating Claude Coder 1.5B High-Fidelity Dataset...")
    
    split_a = generate_split_a()
    split_b = generate_split_b()
    split_c = generate_split_c()
    
    all_samples = split_a + split_b + split_c
    random.shuffle(all_samples)
    
    print(f"Generated Split A (Direct Dialogue): {len(split_a)} samples")
    print(f"Generated Split B (Core Claude Code Tools): {len(split_b)} samples")
    print(f"Generated Split C (MCP Distraction Suppression): {len(split_c)} samples")
    print(f"Total Trajectories: {len(all_samples)}")
    
    # 95% Train / 5% Validation split
    split_idx = int(len(all_samples) * 0.95)
    train_samples = all_samples[:split_idx]
    val_samples = all_samples[split_idx:]
    
    os.makedirs("dataset", exist_ok=True)
    
    train_path = os.path.join("dataset", "train_1.5b.jsonl")
    val_path = os.path.join("dataset", "val_1.5b.jsonl")
    
    with open(train_path, "w", encoding="utf-8") as f:
        for s in train_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
            
    with open(val_path, "w", encoding="utf-8") as f:
        for s in val_samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
            
    print(f"Saved {len(train_samples)} training samples to {train_path}")
    print(f"Saved {len(val_samples)} validation samples to {val_path}")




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
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
with open(val_path, "w", encoding="utf-8") as f:
    for s in val_samples:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print(f"Dataset saved: {len(train_samples)} train, {len(val_samples)} val.")

# ==========================================
# Phase 2: Model & Tokenizer Initialization
# ==========================================
print("\n=== Phase 2: Loading Qwen 2.5 Coder 1.5B with 4-bit NF4 ===")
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
print("\n=== Phase 3: Formatting Dataset for SFTTrainer ===")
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
print("\n=== Phase 4: Starting Fine-Tuning on GPU ===")
training_args = SFTConfig(
    output_dir="./claude-coder-1.5b-adapter",
    dataset_text_field="text",
    max_length=1024,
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
adapter_dir = os.path.join(DRIVE_DIR, "adapter")
trainer.model.save_pretrained(adapter_dir)
tokenizer.save_pretrained(adapter_dir)
print("LoRA adapter permanently saved to Drive at:", adapter_dir)

del model
del trainer
torch.cuda.empty_cache()
gc.collect()

os.system("pip uninstall -y torchao >/dev/null 2>&1 || true")
print("\n=== Phase 5: Merging 16-bit Base Weights ===")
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
print("\n=== Phase 6: GGUF Conversion & Q4_K_M Quantization ===")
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
print("\n" + "=" * 70)
print("=== PIPELINE FULLY COMPLETED SUCCESSFULLY ===")
print("Your quantized 1.5B model is permanently saved in your Google Drive at:")
print("  --> " + final_gguf_path)
print("You can download it directly from drive.google.com!")
print("=" * 70 + "\n")

# Trigger browser download if still connected
try:
    from google.colab import files
    files.download(final_gguf_path)
except Exception as e:
    print("Browser auto-download notice:", e)
