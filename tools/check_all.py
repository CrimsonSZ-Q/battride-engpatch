import json
from pathlib import Path

for cat in ['gui', 'common', 'ptse']:
    print(f"=== {cat} ===")
    for f in sorted(Path(f'texts_json/{cat}').rglob('*.json')):
        with open(f, encoding='utf-8') as fp:
            d = json.load(fp)
        total = len(d['entries'])
        trans = sum(1 for e in d['entries'] if e['ja'] != e['en'] or (e['ja'].isascii() and e['ja']))
        print(f"  {f.name:<30} : {trans:3d}/{total:3d} translated ({trans*100/total:.1f}%)")
