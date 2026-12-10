import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

targets = ['ダメージ', 'コンボ', '体']

print("=== Checking EBOOT.elf ===")
with open(r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.elf', 'rb') as f:
    raw = f.read()

for t in targets:
    u = t.encode('utf-8')
    pos = 0
    cnt = 0
    while True:
        idx = raw.find(u, pos)
        if idx == -1: break
        # read null-terminated string
        end = raw.find(b'\x00', idx)
        start = raw.rfind(b'\x00', max(0, idx-50), idx) + 1
        s = raw[start:end].decode('utf-8', errors='replace')
        print(f'EBOOT: 0x{idx:08X} ({end-start}B): {repr(s)}')
        cnt += 1
        pos = idx + len(u)
        if cnt > 15:
            print("  ...more occurrences...")
            break

print("\n=== Checking .sta files in string/ ===")
from tools.sta_tool import unpack_sta

for base in [r'extracted_game\PS3_GAME\USRDIR\nativePS\string']:
    for root, dirs, files in os.walk(base):
        for f in files:
            if not f.endswith('.sta') or f.endswith('.bak'): continue
            p = os.path.join(root, f)
            try:
                with open(p, 'rb') as fp:
                    d = unpack_sta(fp.read())
                for i, s in enumerate(d['strings']):
                    if s in ['ダメージ', 'コンボ', '体', ' 体', ' ダメージ', ' コンボ']:
                        rel = os.path.relpath(p, base)
                        print(f'.sta: {rel} [{i}]: {repr(s)}')
            except:
                pass
