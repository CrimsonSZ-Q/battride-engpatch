import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

targets = ['ミッションを開始します', 'ウォータースタイル']

def check_file(p):
    try:
        with open(p, 'rb') as f:
            data = f.read()
        for t in targets:
            if t.encode('utf-8') in data:
                print(f'[UTF-8] Found "{t}" in {p}')
            try:
                s_b = t.encode('shift-jis')
                if s_b in data:
                    print(f'[Shift-JIS] Found "{t}" in {p}')
            except:
                pass
            try:
                e_b = t.encode('euc-jp')
                if e_b in data:
                    print(f'[EUC-JP] Found "{t}" in {p}')
            except:
                pass
    except Exception as e:
        pass

print("Searching extracted_game and RPCS3...")
for base in [
    r'extracted_game\PS3_GAME\USRDIR',
    r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR',
    r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR',
    r'texts_json'
]:
    for root, dirs, files in os.walk(base):
        for f in files:
            if f.endswith('.bak'): continue
            check_file(os.path.join(root, f))

print("Search complete.")
