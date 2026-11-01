import json
import os

with open('dataset/generate_dataset_1.5b.py', 'r', encoding='utf-8') as f:
    generator_code = f.read()

cells = [
    {
        'cell_type': 'markdown',
        'metadata': {},
        'source': [
            '# Claude Coder 1.5B Training & Quantization Pipeline\n',
            'This notebook fine-tunes `Qwen2.5-Coder-1.5B-Instruct` using Unsloth QLoRA on a free Colab Tesla T4 GPU,\n',
            'exports the merged weights to GGUF format with `Q4_K_M` quantization (~1.05 GB),\n',
            'and packages it for Ollama and Claude Code.'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 1: Install Unsloth & dependencies\n',
            '!pip install --no-deps "xformers<0.0.29" "trl<0.9.0" peft accelerate bitsandbytes\n',
            '!pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"\n',
            '!pip install datasets huggingface_hub\n'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 2: Generate High-Fidelity Dataset (4,000 samples)\n',
            'import os\n',
            'os.makedirs("dataset", exist_ok=True)\n',
            f'with open("dataset/generate_dataset_1.5b.py", "w", encoding="utf-8") as f:\n    f.write({repr(generator_code)})\n\n',
            '!python dataset/generate_dataset_1.5b.py\n'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 3: Load Model with Unsloth\n',
            'from unsloth import FastLanguageModel\n',
            'import torch\n\n',
            'max_seq_length = 4096\n',
            'dtype = None # Auto detection (FP16 on T4)\n',
            'load_in_4bit = True\n\n',
            'model, tokenizer = FastLanguageModel.from_pretrained(\n',
            '    model_name = "Qwen/Qwen2.5-Coder-1.5B-Instruct",\n',
            '    max_seq_length = max_seq_length,\n',
            '    dtype = dtype,\n',
            '    load_in_4bit = load_in_4bit,\n',
            ')\n\n',
            'model = FastLanguageModel.get_peft_model(\n',
            '    model,\n',
            '    r = 32,\n',
            '    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj",\n',
            '                      "gate_proj", "up_proj", "down_proj"],\n',
            '    lora_alpha = 64,\n',
            '    lora_dropout = 0,\n',
            '    bias = "none",\n',
            '    use_gradient_checkpointing = "unsloth",\n',
            '    random_state = 3407,\n',
            ')\n'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 4: Format Dataset with ChatML Template\n',
            'from datasets import load_dataset\n\n',
            'dataset = load_dataset("json", data_files={\n',
            '    "train": "dataset/train_1.5b.jsonl",\n',
            '    "val": "dataset/val_1.5b.jsonl"\n',
            '})\n\n',
            'def formatting_prompts_func(examples):\n',
            '    convos = examples["messages"]\n',
            '    texts = [tokenizer.apply_chat_template(convo, tokenize=False, add_generation_prompt=False) for convo in convos]\n',
            '    return {"text": texts}\n\n',
            'dataset = dataset.map(formatting_prompts_func, batched=True)\n',
            'print("Sample formatted prompt:")\n',
            'print(dataset["train"][0]["text"][:500])\n'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 5: Train Model with SFTTrainer\n',
            'from trl import SFTTrainer\n',
            'from transformers import TrainingArguments\n\n',
            'trainer = SFTTrainer(\n',
            '    model = model,\n',
            '    tokenizer = tokenizer,\n',
            '    train_dataset = dataset["train"],\n',
            '    eval_dataset = dataset["val"],\n',
            '    dataset_text_field = "text",\n',
            '    max_seq_length = max_seq_length,\n',
            '    dataset_num_proc = 2,\n',
            '    packing = False,\n',
            '    args = TrainingArguments(\n',
            '        per_device_train_batch_size = 4,\n',
            '        gradient_accumulation_steps = 4,\n',
            '        warmup_steps = 20,\n',
            '        num_train_epochs = 3,\n',
            '        learning_rate = 2e-4,\n',
            '        fp16 = not torch.cuda.is_bf16_supported(),\n',
            '        bf16 = torch.cuda.is_bf16_supported(),\n',
            '        logging_steps = 25,\n',
            '        optim = "adamw_8bit",\n',
            '        weight_decay = 0.01,\n',
            '        lr_scheduler_type = "cosine",\n',
            '        seed = 3407,\n',
            '        output_dir = "outputs",\n',
            '        save_strategy = "no"\n',
            '    ),\n',
            ')\n\n',
            'trainer_stats = trainer.train()\n'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 6: Export to GGUF (Q4_K_M Quantization)\n',
            'print("Merging weights and converting to Q4_K_M GGUF...")\n',
            'model.save_pretrained_gguf("claude-coder-1.5b-gguf", tokenizer, quantization_method = "q4_k_m")\n',
            'print("GGUF Export complete!")\n',
            '!ls -lh claude-coder-1.5b-gguf\n'
        ]
    },
    {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Step 7: Create Modelfile and Download\n',
            'modelfile_content = """FROM ./claude-coder-1.5b-gguf/unsloth.Q4_K_M.gguf\n'
            'PARAMETER stop "<|im_start|>"\n'
            'PARAMETER stop "<|im_end|>"\n'
            'PARAMETER stop "<|endoftext|>"\n'
            'PARAMETER num_ctx 16384\n'
            'PARAMETER temperature 0.2\n\n'
            'SYSTEM """You are Claude Code, an expert coding assistant built to write, inspect, debug, and run code directly in the user\'s local terminal and workspace.\n'
            'When answering questions or greetings, be direct, helpful, and concise.\n'
            'When interacting with the filesystem or running commands, invoke the appropriate tools cleanly without unnecessary conversational filler.\n'
            'Never call dummy placeholder tools or invent nonexistent parameters."""\n'
            '"""\n\n'
            'with open("Modelfile", "w") as f:\n'
            '    f.write(modelfile_content)\n\n'
            'print("Modelfile created!")\n'
            'import glob\n'
            'gguf_files = glob.glob("claude-coder-1.5b-gguf/*.gguf")\n'
            'if gguf_files:\n'
            '    print(f"Target GGUF file: {gguf_files[0]}")\n'
        ]
    }
]

notebook = {
    'cells': cells,
    'metadata': {
        'accelerator': 'GPU',
        'colab': {
            'provenance': []
        },
        'kernelspec': {
            'display_name': 'Python 3',
            'name': 'python3'
        },
        'language_info': {
            'name': 'python'
        }
    },
    'nbformat': 4,
    'nbformat_minor': 0
}

os.makedirs('colab', exist_ok=True)
with open('colab/train_claude_coder_1.5b.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2)

print('Generated colab/train_claude_coder_1.5b.ipynb successfully!')
