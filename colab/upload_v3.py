import urllib.request, urllib.parse

with open(r'c:\Users\Splash\Desktop\Fine tune ai\colab\master_pipeline_v3.py', 'r', encoding='utf-8') as f:
    code = f.read()

data = urllib.parse.urlencode({
    'content': code,
    'syntax': 'python',
    'expiry_days': 7,
}).encode('utf-8')

req = urllib.request.Request('https://dpaste.org/api/', data=data)
with urllib.request.urlopen(req) as resp:
    url = resp.read().decode('utf-8').strip().strip('"')
    print('Raw URL:', url + '/raw')
