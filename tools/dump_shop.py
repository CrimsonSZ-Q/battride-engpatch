import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/gui/gui_shop_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('Total entries in gui_shop:', len(d['entries']))
for e in d['entries']:
    print(f"{e['id']:2d}: {repr(e['ja'])}")
