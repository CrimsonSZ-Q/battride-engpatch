import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

search_terms = [
    'ブリザード',
    'グラビティ',
    'マシンウィンガー',
    '未作成のプレイリスト',
    'バイク速度大アップ',
    'その場で周囲を凍結',
    'ライオトルーパー',
]

patterns = []
for term in search_terms:
    patterns.append((term, 'utf-8', term.encode('utf-8')))
    try:
        patterns.append((term, 'shift-jis', term.encode('shift-jis')))
    except:
        pass
    try:
        patterns.append((term, 'euc-jp', term.encode('euc-jp')))
    except:
        pass

print("Searching across extracted_game...")
for root, dirs, files in os.walk(r'extracted_game\PS3_GAME\USRDIR'):
    for f in files:
        if f.endswith('.bak'): continue
        p = os.path.join(root, f)
        try:
            with open(p, 'rb') as fp:
                data = fp.read()
            for term, enc, pat in patterns:
                if pat in data:
                    rel = os.path.relpath(p, r'extracted_game\PS3_GAME\USRDIR')
                    print(f"FOUND [{term}] ({enc}) in {rel}")
        except Exception as e:
            pass
print("Done search.")
