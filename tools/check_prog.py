import json
for fname in ['texts_json/common/common_help_ja.json', 'texts_json/common/common_gamehint_ja.json']:
    with open(fname, encoding='utf-8') as f:
        d = json.load(f)
    trans = sum(1 for e in d['entries'] if e['ja'] != e['en'])
    print(f"{fname}: {trans}/{len(d['entries'])}")
