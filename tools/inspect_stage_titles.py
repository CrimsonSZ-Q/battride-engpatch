import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/mission/info/mission_info_stage_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('=== Stages ===')
for e in d['entries'][:10]:
    print(f"[{e['id']}] {repr(e['ja'])}")

with open('texts_json/mission/info/mission_info_title_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('=== Mission Titles ===')
for e in d['entries'][:15]:
    print(f"[{e['id']}] {repr(e['ja'])}")
