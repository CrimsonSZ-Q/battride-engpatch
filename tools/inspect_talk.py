import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/talk/WIZ/MCmn_plSit_ja.json', encoding='utf-8') as f:
    d = json.load(f)
for e in d['entries'][:10]:
    print(f"[{e['id']}] {repr(e['ja'])}")
