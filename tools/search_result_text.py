import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

targets = ['ダメージ', 'コンボ', '体']

def check(p):
    try:
        with open(p, 'rb') as f:
            data = f.read()
        for t in ['ダメージ', 'コンボ']:
            u = t.encode('utf-8')
            if u in data:
                cnt = data.count(u)
                print(f'[UTF-8] Found "{t}" ({cnt}x) in {p}')
            try:
                s = t.encode('shift-jis')
                if s in data:
                    cnt = data.count(s)
                    print(f'[Shift-JIS] Found "{t}" ({cnt}x) in {p}')
            except:
                pass
            try:
                e = t.encode('euc-jp')
                if e in data:
                    cnt = data.count(e)
                    print(f'[EUC-JP] Found "{t}" ({cnt}x) in {p}')
            except:
                pass
    except:
        pass

print("Searching result UI files...")
for root, dirs, files in os.walk(r'extracted_game\PS3_GAME\USRDIR\nativePS\ui\result'):
    for f in files:
        check(os.path.join(root, f))

print("Searching EBOOT.elf...")
check(r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.elf')

print("Searching string/...")
for root, dirs, files in os.walk(r'extracted_game\PS3_GAME\USRDIR\nativePS\string'):
    for f in files:
        if f.endswith('.sta') and not f.endswith('.bak'):
            check(os.path.join(root, f))
