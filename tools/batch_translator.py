import os
import sys
import json
import time
import re
import requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

GLOSSARY = [
    ("仮面ライダークウガ", "Kamen Rider Kuuga"),
    ("仮面ライダーアギト", "Kamen Rider Agito"),
    ("仮面ライダー龍騎", "Kamen Rider Ryuki"),
    ("仮面ライダーファイズ", "Kamen Rider Faiz"),
    ("仮面ライダーブレイド", "Kamen Rider Blade"),
    ("仮面ライダー響鬼", "Kamen Rider Hibiki"),
    ("仮面ライダーカブト", "Kamen Rider Kabuto"),
    ("仮面ライダー電王", "Kamen Rider Den-O"),
    ("仮面ライダーキバ", "Kamen Rider Kiva"),
    ("仮面ライダーディケイド", "Kamen Rider Decade"),
    ("仮面ライダーＷ", "Kamen Rider W"),
    ("仮面ライダーダブル", "Kamen Rider W"),
    ("仮面ライダーオーズ", "Kamen Rider OOO"),
    ("仮面ライダーフォーゼ", "Kamen Rider Fourze"),
    ("仮面ライダーウィザード", "Kamen Rider Wizard"),
    ("仮面ライダーアクセル", "Kamen Rider Accel"),
    ("仮面ライダーバース", "Kamen Rider Birth"),
    ("仮面ライダーメテオ", "Kamen Rider Meteor"),
    ("仮面ライダービースト", "Kamen Rider Beast"),
    ("仮面ライダー", "Kamen Rider"),
    ("バトライド・ウォー", "Battride War"),
    ("ムネモシュネ", "Mnemosyne"),
    ("カナリア", "Canaria"),
    ("カラス", "Karasu"),
    ("鳥籠", "Birdcage"),
    ("ライオトルーパー", "Riotrooper"),
    ("ホースオルフェノク", "Horse Orphnoch"),
    ("オルフェノク", "Orphnoch"),
    ("グロンギ", "Grongi"),
    ("アンノウン", "Unknown"),
    ("ミラーモンスター", "Mirror Monster"),
    ("ドラグレッダー", "Dragreder"),
    ("アンデッド", "Undead"),
    ("魔化魍", "Makamou"),
    ("ワーム", "Worm"),
    ("イマジン", "Imagin"),
    ("ファンガイア", "Fangire"),
    ("ドーパント", "Dopant"),
    ("ヤミー", "Yummy"),
    ("グリード", "Greeed"),
    ("ゾディアーツ", "Zodiarts"),
    ("ファントム", "Phantom"),
    ("メモリーエネルギー", "Memory Energy"),
    ("メモリーポッド", "Memory Pod"),
    ("メモリータンク", "Memory Tank"),
    ("ライダーロード", "Rider Road"),
    ("クロニクル", "Chronicle"),
    ("超必殺", "Climax Finisher"),
    ("フィニッシュ攻撃", "Finishing Attack"),
    ("ライダーグライド", "Rider Glide"),
    ("変身", "Henshin"),
]

DELIMITER = "\n\n<<<BWR_DIV>>>\n\n"

def get_session():
    s = requests.Session()
    s.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })
    return s

THREAD_LOCAL_SESSIONS = {}

def get_thread_session():
    import threading
    tid = threading.get_ident()
    if tid not in THREAD_LOCAL_SESSIONS:
        THREAD_LOCAL_SESSIONS[tid] = get_session()
    return THREAD_LOCAL_SESSIONS[tid]

def protect_tags_and_buttons(text: str):
    btn_map = {}
    def btn_repl(match):
        token = f"PBTNZ{len(btn_map)}Z"
        btn_map[token] = match.group(0)
        return token
    clean = re.sub(r'[\ue000-\ue0ff]', btn_repl, text)

    tag_map = {}
    def tag_repl(match):
        token = f"PTAGZ{len(tag_map)}Z"
        tag_map[token] = match.group(0)
        return token
    clean = re.sub(r'<[^>]+>', tag_repl, clean)

    return clean, btn_map, tag_map

def restore_tags_and_buttons(text: str, btn_map: dict, tag_map: dict):
    for token, orig_tag in tag_map.items():
        text = text.replace(token, orig_tag)
        text = re.sub(re.escape(token), orig_tag, text, flags=re.IGNORECASE)

    for token, orig_btn in btn_map.items():
        text = text.replace(token, orig_btn)
        text = re.sub(re.escape(token), orig_btn, text, flags=re.IGNORECASE)

    for ja, en in GLOSSARY:
        if ja == "変身" and "metamorphosis" in text.lower():
            text = re.sub(r'\bmetamorphosis\b', 'transformation', text, flags=re.IGNORECASE)
        if ja == "超必殺" and ("deadly" in text.lower() or "super special" in text.lower()):
            text = re.sub(r'\b(super deadly|super special|deadly move)\b', 'Climax Finisher', text, flags=re.IGNORECASE)

    return text.strip()

def translate_batch(texts: list) -> list:
    if not texts:
        return []

    session = get_thread_session()
    protected = []
    maps = []
    for t in texts:
        clean, bmap, tmap = protect_tags_and_buttons(t)
        protected.append(clean)
        maps.append((bmap, tmap))

    joined = DELIMITER.join(protected)
    try:
        r = session.get(
            'https://translate.googleapis.com/translate_a/single',
            params={'client': 'dict-chrome-ex', 'sl': 'ja', 'tl': 'en', 'dt': 't', 'q': joined},
            timeout=12
        )
        data = r.json()
        full_res = ''.join(p[0] for p in data[0] if p and p[0])
        parts = full_res.split('<<<BWR_DIV>>>')
        if len(parts) == len(texts):
            results = []
            for i, p in enumerate(parts):
                bmap, tmap = maps[i]
                results.append(restore_tags_and_buttons(p.strip(), bmap, tmap))
            return results
    except Exception:
        pass

    # Fallback jika batch gagal
    results = []
    for i, t in enumerate(texts):
        clean, bmap, tmap = maps[i]
        try:
            r = session.get(
                'https://translate.googleapis.com/translate_a/single',
                params={'client': 'dict-chrome-ex', 'sl': 'ja', 'tl': 'en', 'dt': 't', 'q': clean},
                timeout=6
            )
            data = r.json()
            res = ''.join(p[0] for p in data[0] if p and p[0])
            results.append(restore_tags_and_buttons(res.strip(), bmap, tmap))
        except Exception:
            results.append(t)
        time.sleep(0.04)
    return results

def process_json_file(json_file: Path):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    entries = data.get('entries', [])
    indices_to_trans = []
    texts_to_trans = []

    for idx, e in enumerate(entries):
        ja = e.get('ja', '')
        en = e.get('en', '')
        if ja == en and not ja.isascii() and any(ord(c) > 127 for c in ja):
            if all(ord(c) >= 0xe000 and ord(c) <= 0xe0ff or c in ' +?/:,.\n\r\t' for c in ja):
                continue
            indices_to_trans.append(idx)
            texts_to_trans.append(ja)

    if not texts_to_trans:
        return 0, len(entries)

    chunk_size = 40
    for i in range(0, len(texts_to_trans), chunk_size):
        chunk_texts = texts_to_trans[i:i+chunk_size]
        chunk_indices = indices_to_trans[i:i+chunk_size]
        translated_chunk = translate_batch(chunk_texts)

        for entry_idx, trans in zip(chunk_indices, translated_chunk):
            entries[entry_idx]['en'] = trans
        time.sleep(0.05)

    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return len(texts_to_trans), len(entries)

def translate_folder(folder_path: Path):
    all_files = sorted(folder_path.rglob('*.json'))
    total_files = len(all_files)
    print(f"\n=======================================================", flush=True)
    print(f"Memulai translasi folder: {folder_path.name} ({total_files} file)", flush=True)
    print(f"=======================================================", flush=True)

    t0 = time.time()
    total_updated = 0
    completed_count = 0

    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_file = {executor.submit(process_json_file, jf): jf for jf in all_files}
        for future in as_completed(future_to_file):
            jf = future_to_file[future]
            completed_count += 1
            try:
                upd, cnt = future.result()
                total_updated += upd
                if upd > 0:
                    print(f"[{completed_count:3d}/{total_files:3d}] {jf.parent.name}/{jf.name:<24}: {upd:3d}/{cnt:3d} diterjemahkan", flush=True)
            except Exception as e:
                print(f"[{completed_count:3d}/{total_files:3d}] {jf.name:<24}: ERROR {e}", flush=True)

    elapsed = time.time() - t0
    print(f"--- Selesai folder {folder_path.name}: {total_updated} baris dalam {elapsed:.1f} detik! ---\n", flush=True)

def main():
    targets = sys.argv[1:] if len(sys.argv) > 1 else ['talk']
    for t in targets:
        p = Path(t)
        if not p.is_absolute() and not p.exists():
            p = Path(f'texts_json/{t}')
        if p.is_dir():
            translate_folder(p)
        elif p.is_file():
            upd, cnt = process_json_file(p)
            print(f"{p.name}: {upd}/{cnt} diterjemahkan", flush=True)

if __name__ == '__main__':
    main()
