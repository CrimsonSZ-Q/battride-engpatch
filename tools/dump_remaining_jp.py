import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
jp_re = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')

for p in [r'texts_json\gui\gui_unlock_ja.json', r'texts_json\talk\ZER\MCmn_boSit_ja.json', r'texts_json\talk\ZER\MCmn_ptSit_ja.json']:
    print('===', p, '===')
    d = json.load(open(p, 'r', encoding='utf-8'))
    for e in d['entries']:
        if jp_re.search(e['en']):
            print(f"[{e['id']}] JA={repr(e['ja'])} | EN={repr(e['en'])}")
