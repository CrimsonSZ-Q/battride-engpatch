import os
import re
import sys
import json
import shutil

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.sta_tool import pack_sta

TAG_RE = re.compile(r'(<[^>]+>)')

TARGETS = [
    r"extracted_game\PS3_GAME\USRDIR\nativePS\string",
    r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR\nativePS\string",
    r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\string",
]


def visible_len(s: str) -> int:
    """Count visible character width, ignoring <COLOR=...> / </COLOR> tags."""
    plain = TAG_RE.sub('', s)
    w = 0
    for ch in plain:
        o = ord(ch)
        if 0xE000 <= o <= 0xE0FF:
            w += 2  # PS3 button icon
        elif o > 0x2E80:
            w += 2  # CJK / wide char
        else:
            w += 1
    return w


def wrap_paragraph(para: str, max_width: int) -> str:
    """Word-wrap a single paragraph without breaking <COLOR=...> tags."""
    if visible_len(para) <= max_width:
        return para

    # Split into whitespace-separated tokens while keeping tags glued to words
    # First replace spaces inside tags? Tags here have no spaces (<COLOR=0xFF0000FF>).
    tokens = para.split(' ')
    lines = []
    cur = ''
    cur_len = 0

    for tok in tokens:
        if not tok:
            continue
        tlen = visible_len(tok)
        if not cur:
            cur = tok
            cur_len = tlen
        elif cur_len + 1 + tlen <= max_width:
            cur += ' ' + tok
            cur_len += 1 + tlen
        else:
            lines.append(cur)
            cur = tok
            cur_len = tlen

    if cur:
        lines.append(cur)

    return '\n'.join(lines)


def smart_wrap(text: str, max_width: int, join_existing_lines: bool = True) -> str:
    """Wrap text to max_width visible chars per line.
    Preserves double-newline paragraph breaks (\n\n).
    """
    if not text or not text.strip():
        return text

    # Check if every existing line already fits
    existing_lines = text.split('\n')
    if all(visible_len(ln) <= max_width for ln in existing_lines):
        return text

    if join_existing_lines:
        # Preserve paragraph breaks (\n\n), reflow single \n within paragraphs
        paragraphs = text.split('\n\n')
        wrapped_paras = []
        for p in paragraphs:
            joined = re.sub(r'\s*\n\s*', ' ', p).strip()
            wrapped_paras.append(wrap_paragraph(joined, max_width))
        return '\n\n'.join(wrapped_paras)
    else:
        # Wrap each line independently
        return '\n'.join(wrap_paragraph(ln, max_width) for ln in existing_lines)


def shorten_skill_name(name: str) -> str:
    """Compact verbose English skill names so they fit in SKILL SLOTS & Figure Cards (<= 26 chars)."""
    if name == '?????' or len(name) <= 24:
        return name

    replacements = [
        ("Climax Finisher gauge recovery amount increased (large)", "Climax Gauge Recov (L)"),
        ("Climax Finisher gauge recovery amount up/medium", "Climax Gauge Recov (M)"),
        ("Climax Finisher gauge recovery amount up/Small", "Climax Gauge Recov (S)"),
        ("Climax Finisher gauge recovery when near death", "Near-Death Climax Recov"),
        ("Climax Finisher gauge recovery", "Climax Gauge Recovery"),
        ("Climax Finisher", "Climax"),
        ("Physical strength", "HP"),
        ("physical strength", "HP"),
        ("Increased HP", "HP Up"),
        ("Increase HP", "HP Up"),
        ("HP recovery amount", "HP Recov"),
        ("Attack power", "ATK"),
        ("attack power", "ATK"),
        ("Defense power", "DEF"),
        ("defense power", "DEF"),
        ("Guard durability", "Guard"),
        ("guard durability", "Guard"),
        ("Normal skill", "Normal"),
        ("Normal move", "Normal"),
        ("Special move", "Special"),
        ("special move", "Special"),
        ("Experience points", "EXP"),
        ("experience points", "EXP"),
        ("Experience", "EXP"),
        ("Shop points", "Shop Pts"),
        ("shop points", "Shop Pts"),
        ("recovery amount", "Recov"),
        ("Recovery amount", "Recov"),
        ("consumption", "Cost"),
        ("Consumption", "Cost"),
        ("acceleration", "Accel"),
        ("Acceleration", "Accel"),
        ("increased", "Up"),
        ("Increased", "Up"),
        ("decreases", "Down"),
        ("decrease", "Down"),
        ("significantly", "++"),
        ("greatly", "++"),
        ("up/Small", "Up (S)"),
        ("up/medium", "Up (M)"),
        ("up/Medium", "Up (M)"),
        ("up/Large", "Up (L)"),
        ("up/large", "Up (L)"),
        ("Up/Small", "Up (S)"),
        ("Up/Medium", "Up (M)"),
        ("Up/Large", "Up (L)"),
        ("(small)", "(S)"),
        ("(Small)", "(S)"),
        ("(medium)", "(M)"),
        ("(Medium)", "(M)"),
        ("(large)", "(L)"),
        ("(Large)", "(L)"),
        ("amount", ""),
        ("  ", " "),
    ]
    out = name
    for old, new in replacements:
        out = out.replace(old, new)
    out = re.sub(r'\s+', ' ', out).strip()
    out = out.replace(' / ', '/').replace(' /', '/').replace('/ ', '/')
    return out


def get_width_rule(rel_json: str):
    """Return (max_width, join_existing_lines) for a JSON file relative to texts_json/."""
    rel = rel_json.replace('\\', '/').lower()
    if rel.startswith('mission/') or rel.startswith('scenario/') or rel.startswith('talk/') or rel.startswith('drama/'):
        return (36, True)
    if rel.startswith('common/common_chrinfo_'):
        return (44, True)
    if rel == 'common/common_gamehint_ja.json':
        return (30, True)
    if rel == 'common/common_help_ja.json':
        return (42, True)
    if rel == 'gui/gui_shop_ja.json':
        return (28, True)
    if rel in ('gui/gui_tutorial_ja.json', 'gui/gui_unlock_ja.json', 'gui/gui_event_ja.json'):
        return (40, True)
    if rel == 'game/game_special_ja.json':
        return (38, True)
    if rel.startswith('outline/'):
        return (44, True)
    return None


def main():
    json_root = "texts_json"
    files_changed = 0
    entries_changed = 0

    for root, _, files in os.walk(json_root):
        for fn in sorted(files):
            if not fn.endswith('.json'):
                continue
            jp = os.path.join(root, fn)
            rel = os.path.relpath(jp, json_root)
            if rel.lower().startswith('common\\ps3_game'):
                continue

            with open(jp, 'r', encoding='utf-8') as f:
                data = json.load(f)

            entries = data.get('entries', [])
            modified = False
            rel_norm = rel.replace('\\', '/').lower()

            # Special fix 1: common_common_ja.json -> 'Sec' to 's'
            if rel_norm == 'common/common_common_ja.json':
                for e in entries:
                    if e.get('en') == 'Sec':
                        e['en'] = 's'
                        modified = True
                        entries_changed += 1
                        print("[FIX] common_common_ja.json: 'Sec' -> 's'")

            # Special fix 2: game_skill_ja.json (0..139 titles, 140..279 descriptions)
            elif rel_norm == 'game/game_skill_ja.json':
                for e in entries:
                    idx = e.get('id', 0)
                    en = e.get('en', '')
                    if idx < 140:
                        new_en = shorten_skill_name(en)
                    else:
                        new_en = smart_wrap(en, 34, join_existing_lines=True)
                    if new_en != en:
                        e['en'] = new_en
                        modified = True
                        entries_changed += 1

            else:
                rule = get_width_rule(rel)
                if rule:
                    max_w, join_ln = rule
                    for e in entries:
                        en = e.get('en', '')
                        # Skip button-only / short strings
                        if not en or visible_len(en) <= max_w:
                            continue
                        new_en = smart_wrap(en, max_w, join_existing_lines=join_ln)
                        if new_en != en:
                            e['en'] = new_en
                            modified = True
                            entries_changed += 1

            if modified:
                files_changed += 1
                with open(jp, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                # Compile STA and sync to all 3 target locations
                sta_bytes = pack_sta({
                    'version': data.get('version', 0x20120313),
                    'unknown': data.get('unknown', 0),
                    'strings': [e.get('en', '') for e in entries],
                })
                rel_sta = rel[:-5] + '.sta'
                for base in TARGETS:
                    dst = os.path.join(base, rel_sta)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    with open(dst, 'wb') as out_f:
                        out_f.write(sta_bytes)

    print(f"\n[DONE] Wrapped/shortened {entries_changed} entries across {files_changed} .sta files and synced to all 3 directories!")


if __name__ == '__main__':
    main()
