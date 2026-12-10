import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.sta_tool import unpack_sta

targets = [
    'オールドラゴン',
    'ブリザード',
    'マシンウィンガー',
    '未作成のプレイリスト',
    'バイク速度大アップ',
    'その場で周囲を凍結',
    'グラビティ',
    'サンダー',
    'クウガ マイティフォーム',
    'ライオトルーパー',
    'ショッカー戦闘員'
]

print("=== Scanning extracted_game .sta files ===")
for root, dirs, files in os.walk(r'extracted_game\PS3_GAME\USRDIR\nativePS\string'):
    for f in files:
        if f.endswith('.sta') and not f.endswith('.bak'):
            p = os.path.join(root, f)
            try:
                with open(p, 'rb') as fp:
                    data = unpack_sta(fp.read())
                for idx, s in enumerate(data['strings']):
                    for t in targets:
                        if t in s:
                            rel = os.path.relpath(p, r'extracted_game\PS3_GAME\USRDIR')
                            print(f'[{t}] in {rel} (idx {idx}): {s[:60]}')
            except Exception as e:
                pass
