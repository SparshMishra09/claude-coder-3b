with open(r'c:\Users\Splash\Desktop\Fine tune ai\colab\master_pipeline.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update max_length to 1024
content = content.replace('max_length=2048,', 'max_length=1024,')

# 2. Update num_train_epochs to 1
content = content.replace('num_train_epochs=2,', 'num_train_epochs=1,')

# 3. Add pip uninstall -y torchao before Phase 5
phase5_old = 'print("\\n=== Phase 5: Merging 16-bit Base Weights ===")'
phase5_new = 'os.system("pip uninstall -y torchao")\nprint("\\n=== Phase 5: Merging 16-bit Base Weights ===")'
content = content.replace(phase5_old, phase5_new)

# 4. Improve Tunnel logging
old_tunnel = """time.sleep(8)
print("=== TUNNEL URL READY ===")
os.system('grep -o "https://[a-zA-Z0-9-]*\\.trycloudflare\\.com" cf.log | head -n 1')
print("=== PIPELINE FULLY COMPLETED ===")"""

new_tunnel = """import re
tunnel_url = None
for _ in range(15):
    if os.path.exists("cf.log"):
        with open("cf.log") as f:
            cf_text = f.read()
            match = re.search(r"https://[a-zA-Z0-9-]+\\.trycloudflare\\.com", cf_text)
            if match:
                tunnel_url = match.group(0)
                break
    time.sleep(2)

print("\\n" + "=" * 60)
if tunnel_url:
    print(f"=== TUNNEL URL READY ===: {tunnel_url}")
    print(f"Direct Model Download: {tunnel_url}/claude-coder-1.5b-q4_k_m.gguf")
else:
    print("Warning: Checking cf.log for tunnel URL:")
    os.system("grep -o 'https://[a-zA-Z0-9-]*\\\\.trycloudflare\\\\.com' cf.log | head -n 1")
print("=" * 60 + "\\n")
print("=== PIPELINE FULLY COMPLETED ===")"""

content = content.replace(old_tunnel, new_tunnel)

with open(r'c:\Users\Splash\Desktop\Fine tune ai\colab\master_pipeline_v2.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('master_pipeline_v2.py written successfully, length:', len(content))
