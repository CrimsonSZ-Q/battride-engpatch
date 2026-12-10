import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/gui/gui_unlock_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('Total entries:', len(d['entries']))
for e in d['entries'][20:60]:
    print(f"{e['id']:2d}: {repr(e['ja'])}")
