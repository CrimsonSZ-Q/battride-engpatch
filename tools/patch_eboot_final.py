import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

EBOOT_TARGETS = [
    (r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.elf", r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.BIN"),
    (r"extracted_game\PS3_GAME\USRDIR\EBOOT.ELF", r"extracted_game\PS3_GAME\USRDIR\EBOOT.BIN"),
]

# Exact raw byte patches for already-partially-patched strings + all remaining JP strings
RAW_PATCHES = [
    # Fix Decade Illusion description (was split by earlier Decade patch)
    (
        b"Decade\x00\x00\x00\x00\x00\x00\x00\x00\x00" + "が２体に分身し\nライドブッカーのソードモ\nードで前方を攻撃します。".encode("utf-8"),
        b"Decade splits into 2 clones\nand slashes ahead with\nRide Booker Sword Mode.",
    ),
    # Fix Gallery footer strings
    (
        "収集したFigure\x00\x00\x00\x00\x00\x00\x00\x00\x00やView your battle records.".encode("utf-8"),
        b"View collected Figures and battle records.",
    ),
    (
        "Figure\x00\x00\x00\x00\x00\x00\x00\x00\x00の閲覧を行います。".encode("utf-8"),
        b"View collected Figures.",
    ),
    (
        "Voice\x00\x00\x00\x00の閲覧を行います。".encode("utf-8"),
        b"Listen to Voices.",
    ),
    (
        "の閲覧を行います。".encode("utf-8"),
        b"View collection.",
    ),
]

TEXT_PATCHES = [
    # Premium TV Sound playlist warning
    (
        "このプレイリストにはプレミアム TV サウンドエディションでのみ\n使用可能な曲が設定されています。\n該当の楽曲の設定をリセットして編集を行いますか？",
        "This playlist has Premium TV Sound tracks.\nReset those tracks and continue editing?",
    ),
    # DLC messages
    (
        "ダウンロードコンテンツをダウンロードした本体ではない、\nまたはダウンロード コンテンツを\nダウンロードしたユーザーではないため、\nダウンロードコンテンツを使用できません。",
        "Cannot use DLC: this console or user did\nnot download this content.",
    ),
    (
        "ダウンロードコンテンツのアクセス権が無効な状態のため、\nダウンロードコンテンツを利用するには再度ダウンロードしてください。",
        "DLC license is invalid.\nPlease re-download the DLC to use it.",
    ),
    (
        "ダウンロードコンテンツの読み込みに失敗しました。\nダウンロードコンテンツが使用できません。",
        "Failed to load DLC.\nDLC cannot be used.",
    ),
    ("ダウンロードコンテンツをチェックしています。", "Checking DLC..."),

    # Game Title & HDD / Install messages
    ("仮面ライダー　バトライド･ウォー\nプレミアム TV サウンドエディション", "Kamen Rider: Battride War\nPremium TV Sound Edition"),
    ("仮面ライダー　バトライド・ウォー", "Kamen Rider: Battride War"),
    (
        "ゲームデータが壊れています。\nゲームを終了して、仮面ライダー　バトライド・ウォー　プレミアム TV サウンドエディション のゲームデータの削除を行ってください。",
        "Game data is corrupted.\nExit the game and delete the Game Data.",
    ),
    (
        "ゲームデータのアクセスに失敗しました。\nゲームを終了して、仮面ライダー　バトライド・ウォー　プレミアム TV サウンドエディション のゲームデータの削除を行ってください。",
        "Failed to access game data.\nExit the game and delete the Game Data.",
    ),
    (
        "仮面ライダー　バトライド・ウォー　プレミアム TV サウンドエディション をプレイするには、\n本ゲームのゲームデータを\nPlayStation®3本体のハードディスクにインストールする必要があります。\nデータの書き込み中はHDDアクセスランプが点滅します。\nその間はPlayStation®3本体の電源を切らないでください。",
        "Game data must be installed to the HDD\nto play. Do not turn off the PS3 while\nthe HDD access indicator is flashing.",
    ),
    (
        "仮面ライダー　バトライド・ウォー　プレミアム TV サウンドエディション をインストール中です。\nインストール中はPlayStation®3本体の電源を切らないでください。",
        "Installing game data...\nDo not turn off the PS3 system.",
    ),
    (
        "仮面ライダー　バトライド・ウォー　プレミアム TV サウンドエディション のインストールが完了しました。",
        "Game data installation complete.",
    ),
    (
        "ゲームデータをインストール中にエラーが発生しました。\nゲームを終了してください。",
        "Error installing game data.\nPlease exit the game.",
    ),
    (
        "ハードディスクの空き容量が不足しています。\n空き容量があと%dKB以上必要です。",
        "Not enough free HDD space.\nAt least %dKB more is required.",
    ),
    (
        "ゲームを終了して、ハードディスクの空き容量を確保してください。",
        "Please exit the game and free up HDD space.",
    ),

    # Trophy & Auto-Save messages
    (
        "トロフィーデータをインストール中です。\nインストール中はPlayStation®3本体の電源を切らないでください。",
        "Installing trophy data...\nDo not turn off the PS3 system.",
    ),
    (
        "トロフィーデータをインストール中です。\nインストール中はPlayStation®3本体の電源を切らないで下さい。",
        "Installing trophy data...\nDo not turn off the PS3 system.",
    ),
    (
        "トロフィーデータを更新しています。\n更新中はPlayStation®3本体の電源を切らないで下さい。",
        "Updating trophy data...\nDo not turn off the PS3 system.",
    ),
    (
        "トロフィーデータが破損しているので、再インストールを行います。\n再インストール中はPlayStation®3本体の電源を切らないで下さい。",
        "Trophy data is corrupted. Reinstalling...\nDo not turn off the PS3 system.",
    ),
    (
        "トロフィーデータのインストール中に、エラーが発生しました。\nトロフィーデータがインストールできない場合、ゲームを開始する事ができません。\n\nゲームを終了して下さい。",
        "Error installing trophy data.\nCannot start the game.\nPlease exit the game.",
    ),
    (
        "トロフィーデータをインストールするための、本体ストレージの空き容量が不足しています。\n空き容量があと %dKB 以上必要です。\n\nPlease exit the game and free up storage.",
        "Not enough space to install trophy data.\nAt least %dKB more is needed.\nPlease exit and free up space.",
    ),
    (
        "トロフィーデータのインストールが中断されました。\nOKを押すとインストールを再開します。",
        "Trophy data installation interrupted.\nPress OK to resume.",
    ),
    ("トロフィーデータをチェック中です。", "Checking trophy data..."),
    (
        "仮面ライダー　バトライド・ウォー　プレミアム TV サウンドエディション はオートセーブに対応しています。\nオートセーブ中はHDDアクセスランプが点滅します。\n点滅中は電源を切らないでください。",
        "This game supports Auto-Save.\nDo not turn off the PS3 while the\nHDD access indicator is flashing.",
    ),

    # Save Data Loading / Creating / Checking fragments
    ("チェック中・・・・", "Checking...."),
    ("チェック中・・・", "Checking..."),
    ("チェック中・・", "Checking.."),
    ("チェック中・", "Checking."),
    ("を作成しています・・・・", "Creating...."),
    ("を作成しています・・・", "Creating..."),
    ("を作成しています・・", "Creating.."),
    ("を作成しています・", "Creating."),
    ("の作成が終了しました。", "Creation complete."),
    ("の作成に失敗しました。\nハードディスクが損傷している可能性があります。", "Creation failed.\nThe HDD may be damaged."),
    ("の作成を行います。", "Creating data..."),
    ("の作成を行ってください。", "Please create data."),
    ("のロードを行います。", "Loading data..."),
    ("のロードを行ってください。", "Please load data."),
    ("を削除してください。", "Please delete it."),
    ("を削除することをお勧めします。", "Recommended to delete it."),
    ("が見つかりません。\n新しいSave Data", " not found.\nNew Save Data"),
    ("を保存します。\nよろしいですか？", " will be saved.\nAre you sure?"),
    ("へのアクセスに失敗しました。\nSave Data", " access failed.\nSave Data"),
    ("が破損している可能性があります。\n破損しているSave Data", " may be corrupted.\nCorrupted Save Data"),
    ("のユーザーIDが一致しませんでした。\nユーザーが一致しないSave Data", " user ID mismatch.\nMismatched Save Data"),
    ("へのアクセスに失敗しました。\nハードディスクが損傷している可能性があります。", " access failed.\nThe HDD may be damaged."),
    ("ゲームを終了させるか\n再度Save Data", "Exit the game or\nreload Save Data"),
    ("再度Save Data", "Reload Data"),
    ("所有者が異なるため、一部情報のセーブを行うことができません。\nOverwrite owner info and save?", "Different owner. Cannot save some data.\nOverwrite owner info and save?"),
    ("所有者が異なるためトロフィー等の一部情報を使用する事ができません。", "Different owner. Trophies and some data are unavailable."),
    ("エラーが発生したため処理を終了します。 \n ( 0x%08x ).", "An error occurred. Terminating.\n ( 0x%08x )."),
    ("【テストアプリケーション】", "[Test Application]"),
    ("ELIB（タイトル未設定）", "ELIB (Untitled)"),
]


def patch_file(elf_p: str, bin_p: str):
    if not os.path.exists(elf_p):
        return
    with open(elf_p, "rb") as f:
        data = bytearray(f.read())

    total = 0
    for old_b, new_b in RAW_PATCHES:
        if len(new_b) > len(old_b):
            print(f"[SKIP RAW] too long: {len(new_b)} > {len(old_b)}")
            continue
        rep = new_b + b"\x00" * (len(old_b) - len(new_b))
        start = 0
        while True:
            idx = data.find(old_b, start)
            if idx == -1:
                break
            data[idx : idx + len(old_b)] = rep
            total += 1
            start = idx + len(old_b)

    for ja, en in TEXT_PATCHES:
        old_b = ja.encode("utf-8")
        new_b = en.encode("utf-8")
        if len(new_b) > len(old_b):
            print(f"[SKIP] {en[:35]} ({len(new_b)}B > {len(old_b)}B)")
            continue
        rep = new_b + b"\x00" * (len(old_b) - len(new_b))
        start = 0
        while True:
            idx = data.find(old_b, start)
            if idx == -1:
                break
            data[idx : idx + len(old_b)] = rep
            total += 1
            start = idx + len(old_b)

    with open(elf_p, "wb") as f:
        f.write(data)
    with open(bin_p, "wb") as f:
        f.write(data)
    print(f"[OK] Patched {total} remaining EBOOT strings in {elf_p}")


if __name__ == "__main__":
    for elf_p, bin_p in EBOOT_TARGETS:
        patch_file(elf_p, bin_p)
