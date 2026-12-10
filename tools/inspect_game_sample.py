import json, sys
sys.stdout.reconfigure(encoding='utf-8')

for p in ['texts_json/game/game_series_ja.json', 'texts_json/game/game_form_ja.json']:
    print('===', p, '===')
    with open(p, encoding='utf-8') as f:
        d = json.load(f)
    for e in d['entries'][:10]:
        print(f"[{e['id']}] {repr(e['ja'])}")
