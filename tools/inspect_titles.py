import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/mission/info/mission_info_missionTITLE_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('Total Mission Titles:', len(d['entries']))
for e in d['entries'][:15]:
    print(f"[{e['id']}] {repr(e['ja'])}")
