with open('colab/generator_b64.txt', 'r') as f:
    b64 = f.read().strip()

code = f'''import base64, os
b64_data = """{b64}"""
os.makedirs("dataset", exist_ok=True)
with open("dataset/generate_dataset_1.5b.py", "wb") as f:
    f.write(base64.b64decode(b64_data))
!python dataset/generate_dataset_1.5b.py
'''

with open('colab/run_gen_cell.py', 'w', encoding='utf-8') as out:
    out.write(code)

print('Prepared run_gen_cell.py successfully')
