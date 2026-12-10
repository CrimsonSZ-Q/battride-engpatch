import json, sys
sys.stdout.reconfigure(encoding='utf-8')

for p in ['texts_json/common/common_chrinfo_002_ja.json', 'texts_json/common/common_chrinfo_003_ja.json']:
    print('===', p, '===')
    with open(p, encoding='utf-8') as f:
        d = json.load(f)
    for e in d['entries']:
        print(f"[{e['id']}] {repr(e['ja'])}")
