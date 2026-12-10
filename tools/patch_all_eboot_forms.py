import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

EBOOT_TARGETS = [
    (r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.elf", r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.BIN"),
    (r"extracted_game\PS3_GAME\USRDIR\EBOOT.ELF", r"extracted_game\PS3_GAME\USRDIR\EBOOT.BIN")
]

TRANSLATIONS = [
    # Mission Dialogs
    ("ミッションを開始します。よろしいですか？", "Start mission. Are you sure?"),
    ("このミッションでよろしいですか？", "Play this mission. Are you sure?"),
    ("選択したカードで決定", "Confirm selected card"),
    ("新規作成Save Data", "Create New Save Data"),

    # Wizard Styles (In-battle HUD)
    ("フレイムスタイル", "Flame Style"),
    ("オールドラゴンスタイル", "All Dragon Style"),
    ("ウォータースタイル", "Water Style"),
    ("ハリケーンスタイル", "Hurricane Style"),
    ("ランドスタイル", "Land Style"),
    ("フレイムドラゴンスタイル", "Flame Dragon Style"),
    ("ウォータードラゴンスタイル", "Water Dragon Style"),
    ("ハリケーンドラゴンスタイル", "Hurricane Dragon Style"),
    ("ランドドラゴンスタイル", "Land Dragon Style"),

    # OOO Combos (In-battle HUD)
    ("タトバ コンボ", "Tatoba Combo"),
    ("プトティラ コンボ", "PuToTyra Combo"),
    ("ガタキリバ コンボ", "Gatakiriba Combo"),
    ("ラトラーター コンボ", "Ratorartah Combo"),
    ("サゴーゾ コンボ", "SaGohZo Combo"),
    ("タジャドル コンボ", "Tajadol Combo"),
    ("シャウタ コンボ", "Shauta Combo"),
    ("タトバコンボ", "Tatoba Combo"),
    ("プトティラコンボ", "PuToTyra Combo"),
    ("ガタキリバコンボ", "Gatakiriba Combo"),
    ("ラトラーターコンボ", "Ratorartah Combo"),
    ("サゴーゾコンボ", "SaGohZo Combo"),
    ("タジャドルコンボ", "Tajadol Combo"),
    ("シャウタコンボ", "Shauta Combo"),

    # W Forms (In-battle HUD)
    ("サイクロンジョーカーエクストリーム", "CJ Xtreme"),
    ("サイクロンジョーカー", "CycloneJoker"),
    ("ヒートメタル", "HeatMetal"),
    ("ルナトリガー", "LunaTrigger"),

    # Fourze States (In-battle HUD)
    ("ベースステイツ", "Base States"),
    ("コズミックステイツ", "Cosmic States"),
    ("エレキステイツ", "Elek States"),
    ("ファイヤーステイツ", "Fire States"),
    ("マグネットステイツ", "Magnet States"),

    # Den-O Forms (In-battle HUD)
    ("超クライマックスフォーム", "Super Climax Form"),
    ("クライマックスフォーム", "Climax Form"),
    ("ロッドフォーム", "Rod Form"),
    ("アックスフォーム", "Axe Form"),
    ("ガンフォーム", "Gun Form"),
    ("ライナーフォーム", "Liner Form"),

    # Kiva Forms (In-battle HUD)
    ("エンペラーフォーム", "Emperor Form"),
    ("ガルルフォーム", "Garulu Form"),
    ("バッシャーフォーム", "Basshaa Form"),
    ("ドッガフォーム", "Dogga Form"),
    ("ドガバキフォーム", "DoGaBaKi Form"),
    ("キバフォーム", "Kiva Form"),

    # Kuuga Forms (In-battle HUD)
    ("アルティメットフォーム", "Ultimate Form"),
    ("Ａマイティーフォーム", "A. Mighty Form"),
    ("Ｒマイティーフォーム", "R. Mighty Form"),
    ("Ｒドラゴンフォーム", "R. Dragon Form"),
    ("Ｒペガサスフォーム", "R. Pegasus Form"),
    ("Ｒタイタンフォーム", "R. Titan Form"),
    ("マイティーフォーム", "Mighty Form"),
    ("マイティフォーム", "Mighty Form"),
    ("ドラゴンフォーム", "Dragon Form"),
    ("ペガサスフォーム", "Pegasus Form"),
    ("タイタンフォーム", "Titan Form"),
    ("アメイジングマイティ", "Amazing Mighty"),
    ("ライジングマイティー", "Rising Mighty"),
    ("ライジングドラゴン", "Rising Dragon"),
    ("ライジングペガサス", "Rising Pegasus"),
    ("ライジングタイタン", "Rising Titan"),

    # Agito Forms (In-battle HUD)
    ("シャイニングフォーム", "Shining Form"),
    ("バーニングフォーム", "Burning Form"),
    ("フレイムフォーム", "Flame Form"),
    ("ストームフォーム", "Storm Form"),
    ("グランドフォーム", "Grand Form"),

    # Kabuto Forms (In-battle HUD)
    ("マスクドフォーム", "Masked Form"),
    ("ハイパーフォーム", "Hyper Form"),
    ("ライダーフォーム", "Rider Form"),

    # Faiz Forms (In-battle HUD)
    ("ブラスターフォーム", "Blaster Form"),
    ("アクセルフォーム", "Axel Form"),
    ("通常フォーム", "Normal Form"),
    ("ノーマルフォーム", "Normal Form"),

    # Meteor Moves (In-battle HUD)
    ("ジュピターハンマー", "Jupiter Hammer"),
    ("マーズブレイカー", "Mars Breaker"),
    ("サターンソーサリー", "Saturn Sorcery"),

    # Hibiki (In-battle HUD)
    ("装甲響鬼", "Armed"),
    ("響鬼紅", "Kurenai"),
]

def patch_file(elf_path, bin_path):
    if not os.path.exists(elf_path):
        print(f"[SKIP] Not found: {elf_path}")
        return

    with open(elf_path, "rb") as f:
        data = bytearray(f.read())

    total_patched = 0
    for ja, en in TRANSLATIONS:
        ja_bytes = ja.encode("utf-8")
        en_bytes = en.encode("utf-8")

        if len(en_bytes) > len(ja_bytes):
            print(f"[WARN] Translation too long: '{en}' ({len(en_bytes)}) > '{ja}' ({len(ja_bytes)})")
            continue

        replacement = en_bytes + b"\x00" * (len(ja_bytes) - len(en_bytes))
        count = 0
        start = 0
        while True:
            idx = data.find(ja_bytes, start)
            if idx == -1:
                break
            data[idx : idx + len(ja_bytes)] = replacement
            count += 1
            start = idx + len(ja_bytes)

        if count > 0:
            total_patched += count
            print(f"  [OK] {count}x: '{ja}' -> '{en}'")

    print(f"Total patched in {elf_path}: {total_patched} occurrences.")

    with open(elf_path, "wb") as f:
        f.write(data)
    with open(bin_path, "wb") as f:
        f.write(data)
    print(f"Saved to {elf_path} and {bin_path}!")

def main():
    print("=== Patching In-Game Forms and Prompts in EBOOT Executables ===")
    for elf, bin_p in EBOOT_TARGETS:
        print(f"\nProcessing {elf}...")
        patch_file(elf, bin_p)

if __name__ == "__main__":
    main()
