import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/mission/info/mission_info_chapter_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('=== Chapter Titles ===')
for e in d['entries']:
    print(f"[{e['id']}] {repr(e['ja'])}")

with open('texts_json/mission/info/mission_info_missionOBJ_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('=== Mission Objectives ===')
for e in d['entries']:
    print(f"[{e['id']}] {repr(e['ja'])}")
