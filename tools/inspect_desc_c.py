import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/mission/info/mission_info_description_c_ja.json', encoding='utf-8') as f:
    d = json.load(f)
for e in d['entries'][:5]:
    print(f"[{e['id']}] {repr(e['ja'])}")
