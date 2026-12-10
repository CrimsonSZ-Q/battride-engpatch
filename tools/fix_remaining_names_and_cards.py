import os
import sys
import json
import re

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.sta_tool import pack_sta

STA_TARGETS = [
    r"extracted_game\PS3_GAME\USRDIR\nativePS\string",
    r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR\nativePS\string",
    r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\string",
]

EBOOT_TARGETS = [
    (r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.elf", r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.BIN"),
    (r"extracted_game\PS3_GAME\USRDIR\EBOOT.ELF", r"extracted_game\PS3_GAME\USRDIR\EBOOT.BIN"),
]


def save_and_compile_json(rel_json: str, data: dict):
    jp = os.path.join("texts_json", rel_json)
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    sta_bytes = pack_sta({
        "version": data.get("version", 0x20120313),
        "unknown": data.get("unknown", 0),
        "strings": [e.get("en", "") for e in data["entries"]],
    })
    rel_sta = rel_json[:-5] + ".sta"
    for base in STA_TARGETS:
        dst = os.path.join(base, rel_sta)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(sta_bytes)
    print(f"[OK] Compiled & synced: {rel_sta}")


def fix_sta_files():
    # 1. gui_unlock_ja.json (32 remaining JP entries)
    unlock_fixes = {
        30: "Flame Form's Special Attack moves\nhave been added!",
        39: "\"Advent\" is now available!",
        60: "\"Kick Locust\" is now available!",
        61: "\"Thunder Deer\" is now available!",
        62: "\"Metal Trilobite\" is now available!",
        64: "\"Lightning Slash\" is now available!",
        65: "\"Lightning Blast\" is now available!",
        66: "\"Lightning Sonic\" is now available!",
        68: "\"Jack Form\" is now available!",
        97: "\"Taunt\" is now available!",
        115: "Kamen Ride \"Ryuki\" is now available!",
        116: "Kamen Ride \"Blade\" is now available!",
        118: "Kamen Ride \"Faiz\" is now available!",
        119: "Kamen Ride \"Agito\" is now available!",
        120: "Kamen Ride \"Den-O\" is now available!",
        122: "Kamen Ride \"Kabuto\" is now available!",
        129: "CycloneJoker's Normal Attack moves\nhave been added!",
        130: "HeatMetal's Normal Attack moves\nhave been added!",
        131: "LunaTrigger's Normal Attack moves\nhave been added!",
        137: "Ratorartah Combo is now available!",
        138: "SaGohZo Combo is now available!",
        140: "Tajadol Combo is now available!",
        142: "Shauta Combo is now available!",
        153: "\"Gyro Switch\" is now available!",
        182: "Caterpillar Leg is now available!",
        183: "Shovel Arm is now available!",
        184: "Crane Arm is now available!",
        186: "Breast Cannon is now available!",
        193: "Jupiter Hammer is now available!",
        195: "Mars Breaker is now available!",
        197: "Saturn Sorcery is now available!",
        219: "\"Memory of Fang\" is now available!",
    }
    rel = r"gui\gui_unlock_ja.json"
    d = json.load(open(os.path.join("texts_json", rel), "r", encoding="utf-8"))
    for e in d["entries"]:
        if e["id"] in unlock_fixes:
            e["en"] = unlock_fixes[e["id"]]
    save_and_compile_json(rel, d)

    # 2. game_special_ja.json (Blade Rouse Card official names)
    special_fixes = {
        211: "Slash Lizard",
        212: "Beat Lion",
        213: "Tackle Boar",
        214: "Kick Locust",
        215: "Thunder Deer",
        216: "Metal Trilobite",
    }
    rel = r"game\game_special_ja.json"
    d = json.load(open(os.path.join("texts_json", rel), "r", encoding="utf-8"))
    for e in d["entries"]:
        if e["id"] in special_fixes:
            e["en"] = special_fixes[e["id"]]
    save_and_compile_json(rel, d)

    # 3. talk/ZER remaining 3 JP lines
    rel = r"talk\ZER\MCmn_boSit_ja.json"
    d = json.load(open(os.path.join("texts_json", rel), "r", encoding="utf-8"))
    for e in d["entries"]:
        if e["id"] == 11:
            e["en"] = "Gwaaaah!"
    save_and_compile_json(rel, d)

    rel = r"talk\ZER\MCmn_ptSit_ja.json"
    d = json.load(open(os.path.join("texts_json", rel), "r", encoding="utf-8"))
    for e in d["entries"]:
        if e["id"] in (0, 3):
            e["en"] = "Well, of course."
    save_and_compile_json(rel, d)

    # 4. gui_tutorial_ja.json: replace Japanese bullet ・ with -
    rel = r"gui\gui_tutorial_ja.json"
    d = json.load(open(os.path.join("texts_json", rel), "r", encoding="utf-8"))
    for e in d["entries"]:
        if "・" in e["en"]:
            e["en"] = e["en"].replace("・", "- ")
    save_and_compile_json(rel, d)


EBOOT_PATCHES = [
    # Blade Rouse Cards & Combos (official Wiki names)
    ("リザードスラッシュ", "Slash Lizard"),
    ("ライオンビート", "Beat Lion"),
    ("ボアタックル", "Tackle Boar"),
    ("ローカストキック", "Kick Locust"),
    ("ディアーサンダー", "Thunder Deer"),
    ("トリロバイトメタル", "Metal Trilobite"),
    ("ライトニングスラッシュ", "Lightning Slash"),
    ("ライトニングブラスト", "Lightning Blast"),
    ("ライトニングソニック", "Lightning Sonic"),
    ("ジャックフォーム", "Jack Form"),

    # Birth CLAWs
    ("ドリルアーム", "Drill Arm"),
    ("キャタピラレッグ", "Caterpillar Leg"),
    ("ショベルアーム", "Shovel Arm"),
    ("クレーンアーム", "Crane Arm"),
    ("ブレストキャノン", "Breast Cannon"),

    # Accel Forms
    ("アクセルトライアル", "Accel Trial"),
    ("アクセルブースター", "Accel Booster"),
    ("アクセル", "Accel"),

    # Rider Full Names (CardSelect / HUD / Menus)
    ("仮面ライダーディケイド", "Kamen Rider Decade"),
    ("仮面ライダークウガ", "Kamen Rider Kuuga"),
    ("仮面ライダーアギト", "Kamen Rider Agito"),
    ("仮面ライダー龍騎", "Kamen Rider Ryuki"),
    ("仮面ライダーファイズ", "Kamen Rider Faiz"),
    ("仮面ライダー５５５", "Kamen Rider Faiz"),
    ("仮面ライダーブレイド", "Kamen Rider Blade"),
    ("仮面ライダー響鬼", "Kamen Rider Hibiki"),
    ("仮面ライダーカブト", "Kamen Rider Kabuto"),
    ("仮面ライダー電王", "Kamen Rider Den-O"),
    ("仮面ライダーキバ", "Kamen Rider Kiva"),
    ("コンプリートフォーム", "Complete Form"),
    ("ソードフォーム", "Sword Form"),

    # Short Rider Names (Decade HUD / Complete Form)
    ("ディケイド", "Decade"),
    ("フォーゼ", "Fourze"),
    ("リュウキ", "Ryuki"),
    ("ファイズ", "Faiz"),
    ("ブレイド", "Blade"),
    ("デンオウ", "Den-O"),
    ("クウガ", "Kuuga"),
    ("アギト", "Agito"),
    ("ヒビキ", "Hibiki"),
    ("カブト", "Kabuto"),
    ("キバ", "Kiva"),
    ("響鬼", "Hibiki"),

    # Imagin Names & Catchphrases
    ("モモタロス", "Momotaros"),
    ("ウラタロス", "Urataros"),
    ("キンタロス", "Kintaros"),
    ("リュウタロス", "Ryutaros"),
    ("俺、参上！", "Here I come!"),
    ("僕に釣られてみる？", "Care to take the bait?"),
    ("俺の強さにお前が泣いた！", "My strength makes you cry!"),
    ("答えは聞いてない！", "I'm not asking!"),
    ("通りすがりの仮面ライダーだ！", "Just a passing Kamen Rider!"),

    # Decade Card Moves & Descriptions
    ("ディメンションスラッシュ", "Dimension Slash"),
    ("ディメンションブラスト", "Dimension Blast"),
    ("ディメンションキック", "Dimension Kick"),
    ("イリュージョン", "Illusion"),
    ("スラッシュ", "Slash"),
    ("ブラスト", "Blast"),
    (
        "前方へ突進しながらライド\nブッカーのソードモードで\n攻撃します。\n敵に攻撃がヒットした時に\nボタンを押すと、最大４回\nまで連続で攻撃できます。",
        "Dash forward and slash with\nRide Booker Sword Mode.\nPress button on hit for up\nto 4 consecutive strikes.",
    ),
    (
        "ライドブッカーのガンモー\nドで前方をなぎ払うように\n攻撃します。\n攻撃をした後にボタンを押\nすと、最大４回まで連続で\n攻撃できます。",
        "Sweep ahead with Ride Booker\nGun Mode.\nPress button after firing\nfor up to 4 shots.",
    ),
    (
        "ディケイドが２体に分身し\nライドブッカーのソードモ\nードで前方を攻撃します。",
        "Decade splits into 2 clones\nand slashes ahead with\nRide Booker Sword Mode.",
    ),
    (
        "目の前にカードを出現させ\n相手を空中に浮かせた後、\n前方に向かってキックで突\n進します。",
        "Summons cards ahead, launches\nfoes, then charges forward\nwith a flying kick.",
    ),
    (
        "目の前にカードを出現させ\nライドブッカーのソードモ\nードで前方に向かって突進\nします。",
        "Summons cards ahead and\ncharges forward with Ride\nBooker Sword Mode.",
    ),
    (
        "目の前にカードを出現させ\nライドブッカーのガンモー\nドでカードを撃ち抜くよう\nに前方を攻撃します。",
        "Summons cards ahead and\nfires through them with\nRide Booker Gun Mode.",
    ),

    # Main Menu / Gallery Footer Descriptions
    ("ライダー達が織り成す濃密なストーリーに沿ってプレイします。", "Play through the Riders' story."),
    ("様々な条件が設定されたミッションや協力ミッションをプレイします。", "Play special & co-op missions."),
    ("好きなライダーを選択し、好きなミッションをプレイします。", "Pick any Rider & any mission."),
    ("操作設定など、ゲームの設定を行います。", "Configure controls & settings."),
    ("ポイントを消費して各種アイテムの購入を行います。", "Spend points to buy items."),
    ("これまでの戦績の閲覧を行います。", "View your battle records."),
    ("各種ゲーム設定を行います。", "Adjust game settings."),
    ("カスタムサウンドトラックの設定を行います。", "Configure Custom Soundtrack."),
    ("しばらくお待ち下さい。", "Please wait..."),
    ("ＢＧＭ", "BGM"),
]


def patch_eboots():
    for elf_p, bin_p in EBOOT_TARGETS:
        if not os.path.exists(elf_p):
            continue
        with open(elf_p, "rb") as f:
            data = bytearray(f.read())

        total = 0
        for ja, en in EBOOT_PATCHES:
            ja_b = ja.encode("utf-8")
            en_b = en.encode("utf-8")
            if len(en_b) > len(ja_b):
                print(f"[SKIP TOO LONG] {en} ({len(en_b)}B > {len(ja_b)}B)")
                continue
            rep = en_b + b"\x00" * (len(ja_b) - len(en_b))
            start = 0
            cnt = 0
            while True:
                idx = data.find(ja_b, start)
                if idx == -1:
                    break
                data[idx : idx + len(ja_b)] = rep
                cnt += 1
                start = idx + len(ja_b)
            if cnt > 0:
                total += cnt

        with open(elf_p, "wb") as f:
            f.write(data)
        with open(bin_p, "wb") as f:
            f.write(data)
        print(f"[OK] Patched {total} occurrences in {elf_p} & {bin_p}")


if __name__ == "__main__":
    print("=== Fixing remaining .sta strings & Rouse Cards ===")
    fix_sta_files()
    print("\n=== Patching remaining names & Rouse Cards in EBOOT ===")
    patch_eboots()
