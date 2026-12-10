import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/gui/gui_unlock_ja.json', encoding='utf-8') as f:
    d = json.load(f)
for e in d['entries'][:20]:
    print(e['id'], repr(e['ja']))
