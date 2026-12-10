import json, sys
sys.stdout.reconfigure(encoding='utf-8')

for p in ['texts_json/mission/Chronicle_chl001tex_ja.json', 'texts_json/mission/guide/m_chl001_ja.json', 'texts_json/mission/info/m_chl001_ja.json']:
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        print('===', p, '===')
        for e in d['entries'][:8]:
            print(f"  [{e['id']}] {repr(e['ja'])}")
    except Exception as e:
        print('Err:', p, e)
