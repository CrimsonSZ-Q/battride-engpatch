import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/common/common_gamehint_ja.json', encoding='utf-8') as f:
    d = json.load(f)
for e in d['entries']:
    print(f"{e['id']:2d}: {repr(e['ja'])}")
