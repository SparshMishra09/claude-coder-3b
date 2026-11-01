with open('colab/master_pipeline_b64.txt', 'r') as f:
    b64 = f.read().strip()

cell_code = f'''import base64
b64 = """{b64}"""
with open("master_pipeline.py", "wb") as f:
    f.write(base64.b64decode(b64))

print("master_pipeline.py written successfully! Starting execution...")
!python3 -u master_pipeline.py
'''

with open('colab/execute_cell.py', 'w', encoding='utf-8') as out:
    out.write(cell_code)

print("execute_cell.py prepared successfully!")
