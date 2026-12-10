import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/mission/guide/Chronicle_gui_chl001gui_ja.json', encoding='utf-8') as f:
    d = json.load(f)
for e in d['entries']:
    print(f"[{e['id']}] {repr(e['ja'])}")
