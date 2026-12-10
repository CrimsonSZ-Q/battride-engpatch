import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/common/common_help_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('Total entries in common_help:', len(d['entries']))
for e in d['entries'][:10]:
    print(f"{e['id']:2d}: {repr(e['ja'])}")
