import json
from pathlib import Path

categories = ['gui', 'common', 'ptse', 'mission', 'outline', 'scenario', 'drama', 'talk', 'game']

print(f"{'Category':<12} | {'Files':<6} | {'Translated Lines':<16} | {'Percentage':<10}")
print("-" * 52)

grand_trans = 0
grand_total = 0

for cat in categories:
    cat_dir = Path(f'texts_json/{cat}')
    if not cat_dir.is_dir():
        continue
    files = list(cat_dir.rglob('*.json'))
    trans_lines = 0
    total_lines = 0
    for f in files:
        with open(f, encoding='utf-8') as fp:
            d = json.load(fp)
        entries = d.get('entries', [])
        total_lines += len(entries)
        for e in entries:
            ja = e.get('ja', '')
            en = e.get('en', '')
            if en != ja or (ja.isascii() and ja):
                trans_lines += 1
    pct = (trans_lines / total_lines * 100) if total_lines else 0
    print(f"{cat:<12} | {len(files):<6} | {trans_lines:5d} / {total_lines:5d}     | {pct:6.1f}%")
    grand_trans += trans_lines
    grand_total += total_lines

print("-" * 52)
print(f"{'TOTAL':<12} | {'':<6} | {grand_trans:5d} / {grand_total:5d}     | {grand_trans*100/grand_total:6.1f}%")
