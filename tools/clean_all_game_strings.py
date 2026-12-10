import os
import sys
import json
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.sta_tool import pack_sta

NAME_FIXES = {
    'braid': 'Blade',
    'Bath': 'Birth',
    'Oz': 'OOO',
    'accelerator': 'Accel',
    'accelerator booster': 'Accel Booster',
    'accelerator trial': 'Accel Trial',
    'Majesty demon': 'Ibuki',
    'Galen': 'Garren',
    'diendo': 'Diend',
    'night': 'Knight',
    'dark kiba': 'Dark Kiva',
    'Gatak': 'Gatack',
    'lion trooper': 'Riotrooper',
    'dastard': 'Dustard',
    'rat fangaia': 'Rat Fangire',
    'weather dopant': 'Weather Dopant',
    'beast': 'Beast',
    'beast hyper': 'Beast Hyper',
    'wizard': 'Wizard',
    'infinity style': 'Infinity Style',
    'fang joker': 'Fang Joker',
    'faiz': 'Faiz',
    'decade': 'Decade',
    'Kaiza': 'Kaixa',
    'Zeronos': 'Zeronos',
    'eternal': 'Eternal',
    'skull': 'Skull',
    'birthday': 'CLAWs Sasori',
    'antlord': 'Ant Lord',
    'raid lagoon': 'Raydragoon',
    'Gernewt': 'Gelnewt',
    'shocker': 'Shocker Combatant',
    'masquerade': 'Masquerade Dopant',
    'Kuzu Yummy': 'Waste Yummy',
    'worm': 'Worm',
    'dark roach': 'Dark Roach',
    'leo soldier': 'Leo Soldier',
    'blizzard': 'Blizzard',
    'gravity': 'Gravity',
    'thunder': 'Thunder',
    'all dragon': 'All Dragon',
    'dragon form': 'Dragon Form',
    'mighty form': 'Mighty Form',
    'titan form': 'Titan Form',
    'Ultimate form': 'Ultimate Form',
    'Pegasus form': 'Pegasus Form',
    'grand form': 'Grand Form',
    'flame form': 'Flame Form',
    'storm form': 'Storm Form',
    'rising mighty': 'Rising Mighty',
    'rising dragon': 'Rising Dragon',
    'rising pegasus': 'Rising Pegasus',
    'rising titan': 'Rising Titan',
    'amazing mighty': 'Amazing Mighty',
}

def clean_name(s: str) -> str:
    if not s:
        return s
    for k, v in NAME_FIXES.items():
        if s.lower() == k.lower():
            return v
    # Capitalize title words if all lowercase
    if s.islower():
        return s.title()
    return s

def fix_and_compile():
    print("=== Fixing and compiling game string JSONs ===")

    # 1. Update JSON files
    json_dir = r"texts_json"
    dirs_to_process = ["game", "gui", "common", "ptse"]

    for d in dirs_to_process:
        curr_dir = os.path.join(json_dir, d)
        if not os.path.exists(curr_dir):
            continue
        for fn in os.listdir(curr_dir):
            if not fn.endswith(".json"):
                continue
            jp = os.path.join(curr_dir, fn)
            with open(jp, "r", encoding="utf-8") as f:
                data = json.load(f)

            entries = data.get("entries", [])
            modified = False
            sta_strings = []

            for e in entries:
                ja = e.get("ja", "")
                en = e.get("en", "")

                # Fix names
                cleaned = clean_name(en)
                if cleaned != en:
                    e["en"] = cleaned
                    en = cleaned
                    modified = True

                sta_strings.append(en)

            if modified:
                with open(jp, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

            # Build STA
            sta_data = {
                "version": data.get("version", 0x20120313),
                "unknown": data.get("unknown", 0),
                "strings": sta_strings
            }
            sta_bytes = pack_sta(sta_data)

            # Target locations
            rel_sta = os.path.join("nativePS", "string", d, fn.replace(".json", ".sta"))
            for base in [
                r"extracted_game\PS3_GAME\USRDIR",
                r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR",
                r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR"
            ]:
                target_p = os.path.join(base, rel_sta)
                os.makedirs(os.path.dirname(target_p), exist_ok=True)
                with open(target_p, "wb") as f:
                    f.write(sta_bytes)

            print(f"[OK] Compiled & synced {rel_sta} ({len(sta_strings)} strings)")

if __name__ == "__main__":
    fix_and_compile()
