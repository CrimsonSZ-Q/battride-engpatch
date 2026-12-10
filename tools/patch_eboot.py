import os
import sys

def patch_eboot():
    sys.stdout.reconfigure(encoding='utf-8')
    
    elf_path = r'extracted_game\PS3_GAME\USRDIR\EBOOT.ELF'
    eboot_path = r'extracted_game\PS3_GAME\USRDIR\EBOOT.BIN'
    bak_path = r'extracted_game\PS3_GAME\USRDIR\EBOOT.BIN.bak'
    
    if not os.path.exists(bak_path):
        import shutil
        shutil.copyfile(eboot_path, bak_path)
        print(f"Created backup: {bak_path}")

    with open(elf_path, 'rb') as f:
        data = bytearray(f.read())
        
    translations = [
        # (Japanese original, English translation)
        ("このミッションを遊びます。よろしいですか？", "Play this mission. Are you sure?"),
        ("ミッションを終了します。よろしいですか？", "Quit mission. Are you sure?"),
        ("ライダーロードを終了して\nメインメニューに戻りますか？", "Quit Rider Road and\nreturn to main menu?"),
        ("ライダーロードを開始します。よろしいですか？", "Start Rider Road. Are you sure?"),
        ("前回までのライダーロードを終了しますか？", "Quit previous Rider Road?"),
        ("前回の続きからゲームを開始しますか？", "Continue from previous save?"),
        ("攻略するライダーロードを選んでください。", "Select a Rider Road to play."),
        ("設定の変更を反映しますか？", "Apply setting changes?"),
        ("この商品を購入しますか？", "Purchase this item?"),
        ("プレイリストを初期化しますか？", "Reset playlist to default?"),
        ("使用する曲の種類を選んでください", "Select the type of BGM to use."),
        ("作成するプレイリストのタイプを選んでください", "Select playlist type to create."),
        ("選択したスキルで決定", "Confirm selected skill"),
        ("キャラクターの設定を確認します。", "Check character settings."),
        ("設定されているカードが確認できます。", "View currently set cards."),
        ("設定されている必殺技が確認できます。", "View set special moves."),
        ("ショッカー戦闘員を倒せ！", "Defeat Shocker combatants!"),
        ("セーブデータ", "Save Data"),
        ("新規作成セーブデータ", "Create New Save Data"),
        ("セーブを中止しました。", "Save was cancelled."),
        ("致命的なエラーが発生しました。", "A fatal error has occurred."),
        ("システムチェック中です。", "Checking system..."),
        ("メモリーエネルギー", "Memory Energy"),
        ("ゲームを終了して、必要な空き容量を確保してください。", "Please exit the game and free up storage."),
        ("所有者情報を上書きしセーブを行いますか？", "Overwrite owner info and save?"),
        ("フィギュア", "Figure"),
        ("ボイス", "Voice"),
    ]
    
    total_patched = 0
    for ja, en in translations:
        ja_bytes = ja.encode('utf-8')
        en_bytes = en.encode('utf-8')
        
        if len(en_bytes) > len(ja_bytes):
            print(f"[SKIP] English too long: '{en}' ({len(en_bytes)}B) > '{ja}' ({len(ja_bytes)}B)")
            continue
            
        replacement = en_bytes + b'\x00' * (len(ja_bytes) - len(en_bytes))
        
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
            print(f"[OK] Patched ({count}x): '{ja}' -> '{en}'")
            total_patched += count
        else:
            print(f"[NOT FOUND]: '{ja}'")
            
    print(f"\nTotal string occurrences patched: {total_patched}")
    
    # Save patched ELF directly to EBOOT.BIN
    with open(eboot_path, 'wb') as f:
        f.write(data)
    print(f"Successfully saved patched ELF to: {eboot_path}")
    
    # Also save EBOOT.ELF
    with open(elf_path, 'wb') as f:
        f.write(data)
    print(f"Updated: {elf_path}")

if __name__ == '__main__':
    patch_eboot()
