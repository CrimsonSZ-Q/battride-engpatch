import json, sys
sys.stdout.reconfigure(encoding='utf-8')

for name in ['gui_event_ja.json', 'gui_tutorial_ja.json', 'gui_shop_ja.json']:
    print('===', name, '===')
    with open('texts_json/gui/' + name, encoding='utf-8') as f:
        d = json.load(f)
    for e in d['entries'][:15]:
        print(f"{e['id']:2d}: {e['ja']}")
