import json
import re

RIDER_NAMES = {
    "クウガ": "Kuuga",
    "アギト": "Agito",
    "龍騎": "Ryuki",
    "龍騎サバイブ": "Ryuki Survive",
    "ファイズ": "Faiz",
    "ブレイド": "Blade",
    "響鬼": "Hibiki",
    "カブト": "Kabuto",
    "電王": "Den-O",
    "キバ": "Kiva",
    "ディケイド": "Decade",
    "ダブル": "W",
    "オーズ": "OOO",
    "フォーゼ": "Fourze",
    "ウィザード": "Wizard",
    "アクセル": "Accel",
    "バース": "Birth",
    "メテオ": "Meteor",
    "ビースト": "Beast",
}

FORMS = {
    "ペガサスフォーム": "Pegasus Form",
    "タイタンフォーム": "Titan Form",
    "ドラゴンフォーム": "Dragon Form",
    "フレイムフォーム": "Flame Form",
    "ストームフォーム": "Storm Form",
    "バーニングフォーム": "Burning Form",
    "アクセルフォーム": "Axel Form",
    "ブラスターフォーム": "Blaster Form",
    "ジャックフォーム": "Jack Form",
    "キングフォーム": "King Form",
    "紅蓮": "Kurenai",
    "ライダーフォーム": "Rider Form",
    "ハイパーフォーム": "Hyper Form",
    "ロッドフォーム": "Rod Form",
    "アックスフォーム": "Ax Form",
    "ガンフォーム": "Gun Form",
    "ウイングフォーム": "Wing Form",
    "クライマックスフォーム": "Climax Form",
    "ライナーフォーム": "Liner Form",
    "ガルルフォーム": "Garulu Form",
    "バッシャーフォーム": "Basshaa Form",
    "ドッガフォーム": "Dogga Form",
    "エンペラーフォーム": "Emperor Form",
    "コンプリートフォーム": "Complete Form",
    "ヒートメタル": "HeatMetal",
    "ルナトリガー": "LunaTrigger",
    "ファングジョーカー": "FangJoker",
    "サイクロンジョーカーエクストリーム": "CycloneJokerXtreme",
    "ガタキリバ コンボ": "Gatakiriba Combo",
    "ラトラーター コンボ": "Latorartar Combo",
    "サゴーゾ コンボ": "Sagohzo Combo",
    "タジャドル コンボ": "Tajadol Combo",
    "シャウタ コンボ": "ShaUtar Combo",
    "プトティラ コンボ": "Putotyra Combo",
    "エレキステイツ": "Elek States",
    "ファイヤーステイツ": "Fire States",
    "マグネットステイツ": "Magnet States",
    "コズミックステイツ": "Cosmic States",
    "ウォータースタイル": "Water Style",
    "ハリケーンスタイル": "Hurricane Style",
    "ランドスタイル": "Land Style",
    "フレイムドラゴン": "Flame Dragon",
    "オールドラゴン": "All Dragon",
    "インフィニティースタイル": "Infinity Style",
}

def translate_unlock_entry(idx, ja):
    if not ja:
        return ""
    
    # Specific fixed entries
    if idx == 0: return "is now unlocked to play."
    if idx == 1: return "is now available to challenge.\nYou can access it from 'Rider Road' in the Main Menu."
    if idx == 2: return "Acquired \""
    if idx == 3: return "\"!"
    if idx == 4: return "In the Shop, \""
    if idx == 5: return "\" is now in stock!"
    if idx == 6: return "New items added to the Shop!"
    if idx == 7: return "acquired."
    if idx == 8: return "Since this figure is already acquired,\nobtained "
    if idx == 9: return " Shop Points!"
    if idx == 10: return "Difficulty 'VERY HARD' has been added!"
    if ja == "予備": return "Reserve"

    # Common patterns
    if ja == "スキル枠が追加されました！":
        return "A Skill slot has been added!"
    if ja == "Ａランクのスキルをセットできるようになりました！":
        return "Rank A skills can now be equipped!"
    if ja == "Ｓランクのスキルをセットできるようになりました！":
        return "Rank S skills can now be equipped!"
    
    # Form available
    m = re.match(r'^(.*?)が使えるようになりました！(?:\n\(.*?\))?$', ja)
    if m:
        name = m.group(1)
        en_name = FORMS.get(name, RIDER_NAMES.get(name, name))
        if "\n" in ja:
            return f"{en_name} is now available!\n(Added to form selection after dealing a certain amount of damage)"
        return f"{en_name} is now available!"
    
    # Moves added
    m = re.match(r'^(.*?)の通常技が追加されました！$', ja)
    if m:
        r = RIDER_NAMES.get(m.group(1), m.group(1))
        return f"{r}'s Normal Attack moves have been added!"

    m = re.match(r'^(.*?)の必殺技が追加されました！$', ja)
    if m:
        r = RIDER_NAMES.get(m.group(1), m.group(1))
        return f"{r}'s Special Attack moves have been added!"

    m = re.match(r'^(.*?)の通常技が、さらに追加されました！$', ja)
    if m:
        r = RIDER_NAMES.get(m.group(1), m.group(1))
        return f"More of {r}'s Normal Attack moves have been added!"

    # Kuuga Rising
    if "ライジング化" in ja:
        if "減少" in ja:
            return "Number of attacks required for Rising transformation decreased!"
        return "Rising transformation unlocked!\n(Transforms automatically after landing multiple charged attacks)"
        
    return ja

with open('texts_json/gui/gui_unlock_ja.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

changed = 0
for e in d['entries']:
    trans = translate_unlock_entry(e['id'], e['ja'])
    if trans != e['ja']:
        e['en'] = trans
        changed += 1

with open('texts_json/gui/gui_unlock_ja.json', 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)

print(f"Updated {changed}/{len(d['entries'])} entries in gui_unlock_ja.json!")
