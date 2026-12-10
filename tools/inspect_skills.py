import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('texts_json/game/game_skill_ja.json', encoding='utf-8') as f:
    d = json.load(f)
print('Total entries in game_skill:', len(d['entries']))
for e in d['entries'][:15]:
    print(f"[{e['id']}] {repr(e['ja'])}")
