import os
import sys
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.sta_tool import pack_sta, unpack_sta

UPDATE_STRING_DIR = r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\string\dlc"

TRANSLATIONS = {
    "dlc_dlc_figure_ja.sta": [
        "Wizard All Dragon",
        "Wizard"
    ],
    "dlc_dlc_form_ja.sta": [
        "Infinity Style",
        "Beast Hyper"
    ],
    "dlc_dlc_player_ja.sta": [
        "Infinity Style",
        "Beast Hyper"
    ],
    "dlc_dlc_rider_ja.sta": [
        "Kamen Rider Wizard Infinity Style",
        "Kamen Rider Beast Hyper"
    ],
    "dlc_dlc_skill_ja.sta": [
        "EXP Up (L)",
        "Greatly increases EXP earned."
    ],
    "dlc_dlc_special_ja.sta": [
        "",
        "",
        "＋",
        "Input another Special Move during any Special Move",
        "",
        "Light Speed Slash",
        "Infinity Motion",
        "Axe Smash",
        "Special Move Cancel",
        "Shining Strike",
        "Sharp dash forward, followed by rapid slashes\nover a wide area ahead.\n\nRapidly tap the button to increase hits.\nLeveling up further increases attacks.",
        "Rushes forward at high speed, then stops to\nmow down surrounding enemies with a spin slash.\n\nHold button to extend dash distance.",
        "Turns on and ascends, then slams the Axe\ndown onto the ground with force.\n\nCharge time increases attack power and range.",
        "Inputting another special move during recovery\nallows you to cancel the recovery.",
        "Rises forward while delivering 3 strikes\nwith the glowing Axcalibur, attacking enemies\nover a wide area.",
        "",
        "",
        "＋",
        "",
        "",
        "Mirage Shot",
        "Bite Attack",
        "Beast Hyper Rush",
        "Jump Cancel",
        "Magnum Strike",
        "Performs a roundhouse kick launching foes up,\nthen follows up with Mirage Magnum.\n\nAfter launching, hold button to increase\nMirage Magnum power and range.",
        "Leaps forward, grabs the foe, and slams\nthem into the ground.\n\nCharge time increases leap range and power.\nLeveling up allows branching into other moves.",
        "Rushes forward. On hit, unleashes a barrage\nwith the Mirage Magnum on the staggered foe.\n\nLeveling up allows holding button to extend\nrush distance.",
        "Jumping during move recovery allows you\nto cancel the recovery.",
        "Fires a colossal Chimera-shaped energy bullet\nstraight ahead."
    ],
    "dlc_dlc_unlock_ja.sta": [
        "Extra attack count for \"Light Speed Slash\" increased!",
        "\"Infinity Motion\" speed and travel distance upgraded.",
        "Normal attack added!",
        "\"Axe Smash\" can now be charged by holding the button!",
        "Skill slot added!",
        "Defense increased!",
        "Rank A skills can now be equipped!",
        "\"Special Move Cancel\" is now available!",
        "Skill slot added!",
        "Rank S skills can now be equipped!",
        "",
        "Follow-up input for \"Bite Attack\" is now available!",
        "\"Beast Hyper Rush\" has been upgraded!",
        "\"Bite Attack\" follow-up can branch into \"Mirage Shot\"!",
        "\"Bite Attack\" follow-up can branch into \"Beast Hyper Rush\"!",
        "Skill slot added!",
        "Defeating enemies now restores the Super Special Gauge!",
        "Rank A skills can now be equipped!",
        "\"Jump Cancel\" is now available!",
        "Skill slot added!",
        "Rank S skills can now be equipped!",
        ""
    ],
    "drama_chr_BSP_ja.sta": [
        "Well then, it's lunch time!"
    ],
    "drama_chr_WII_ja.sta": [
        "Now, it's showtime!"
    ]
}

def patch_dlc_strings():
    print("=== Patching Update 01.02 DLC Strings ===")
    for filename, en_strings in TRANSLATIONS.items():
        file_path = os.path.join(UPDATE_STRING_DIR, filename)
        if not os.path.exists(file_path):
            print(f"[SKIP] File not found: {file_path}")
            continue

        bak_path = file_path + ".bak"
        if not os.path.exists(bak_path):
            shutil.copyfile(file_path, bak_path)
            print(f"Created backup: {bak_path}")

        with open(bak_path, "rb") as f:
            data = unpack_sta(f.read())

        data["strings"] = en_strings
        new_sta_bytes = pack_sta(data)

        with open(file_path, "wb") as f:
            f.write(new_sta_bytes)
        print(f"[OK] Patched {filename} ({len(en_strings)} strings, {len(new_sta_bytes)} bytes)")

if __name__ == "__main__":
    patch_dlc_strings()
