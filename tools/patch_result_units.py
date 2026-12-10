import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

TARGETS = [
    (r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.elf", r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\EBOOT.BIN"),
    (r"extracted_game\PS3_GAME\USRDIR\EBOOT.ELF", r"extracted_game\PS3_GAME\USRDIR\EBOOT.BIN")
]

PATCH_STRINGS = [
    # Result Units
    ("%d ダメージ", "%d Damage"),
    ("%d 体　　　", "%d Kills"),
    ("%d コンボ　", "%d Hits"),
    ("獲得ショップポイント", "Acquired Shop Points"),

    # Rider Road Prompt
    ("ライダーロードを中断しますか？\n（ライダーロードの進行はオートセーブされます。）", "Suspend Rider Road?\n(Progress is auto-saved.)"),

    # Stats Colored Labels
    ("<COLOR=0x0088FFFF>体力</COLOR>", "<COLOR=0x0088FFFF>HP</COLOR>"),
    ("<COLOR=0xFF0000FF>攻撃力</COLOR>", "<COLOR=0xFF0000FF>ATK</COLOR>"),
    ("<COLOR=0x00FF00FF>ガード耐久値</COLOR>", "<COLOR=0x00FF00FF>GUARD</COLOR>"),
    ("<COLOR=0xFFFF00FF>変身時間</COLOR>", "<COLOR=0xFFFF00FF>TIME</COLOR>"),

    # Result Actions
    ("続ける", "Continue"),
    ("中断する", "Suspend"),
    ("終了する", "Quit"),
]

def patch_executable(elf_p, bin_p):
    if not os.path.exists(elf_p):
        print(f"[SKIP] {elf_p} not found")
        return

    with open(elf_p, "rb") as f:
        data = bytearray(f.read())

    count = 0
    for ja, en in PATCH_STRINGS:
        ja_b = ja.encode("utf-8")
        en_b = en.encode("utf-8")
        if len(en_b) > len(ja_b):
            print(f"[WARN] Too long: {en} ({len(en_b)}B > {len(ja_b)}B)")
            continue

        rep = en_b + b"\x00" * (len(ja_b) - len(en_b))
        start = 0
        while True:
            idx = data.find(ja_b, start)
            if idx == -1:
                break
            data[idx : idx + len(ja_b)] = rep
            count += 1
            print(f"  [OK] '{ja}' -> '{en}' at 0x{idx:08X}")
            start = idx + len(ja_b)

    print(f"Total patched in {elf_p}: {count}")
    with open(elf_p, "wb") as f:
        f.write(data)
    with open(bin_p, "wb") as f:
        f.write(data)
    print(f"Saved: {elf_p} and {bin_p}")

def main():
    print("=== Patching Result Units and Labels in EBOOT Executables ===")
    for elf, bin_f in TARGETS:
        print(f"\nTarget: {elf}")
        patch_executable(elf, bin_f)

if __name__ == "__main__":
    main()
