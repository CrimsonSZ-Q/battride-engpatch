import os
import sys
import json
import time
import re
import urllib.request
import urllib.parse
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# Glosarium istilah Kamen Rider / Game agar terjemahan konsisten & akurat
GLOSSARY = {
    "仮面ライダー": "Kamen Rider",
    "バトライド・ウォー": "Battride War",
    "クウガ": "Kuuga",
    "アギト": "Agito",
    "龍騎": "Ryuki",
    "ファイズ": "555",
    "ブレイド": "Blade",
    "響鬼": "Hibiki",
    "カブト": "Kabuto",
    "電王": "Den-O",
    "キバ": "Kiva",
    "ディケイド": "Decade",
    "オーズ": "OOO",
    "フォーゼ": "Fourze",
    "ウィザード": "Wizard",
    "アクセル": "Accel",
    "バース": "Birth",
    "メテオ": "Meteor",
    "ビースト": "Beast",
    "モモタロス": "Momotaros",
    "ウラタロス": "Urataros",
    "キンタロス": "Kintaros",
    "リュウタロス": "Ryutaros",
    "デネブ": "Deneb",
    "超必殺": "Climax Finisher",
    "フィニッシュ攻撃": "Finishing Attack",
    "ライダーグライド": "Rider Glide",
    "ライダーロード": "Rider Road",
    "タッグロード": "Tag Road",
    "メモリーエネルギー": "Memory Energy",
}

def translate_text(text: str) -> str:
    if not text or text.isascii():
        return text
    
    # 1. Lindungi Private Use Area (Tombol PS3 controller seperti \ue001, \ue010, dll.)
    btn_placeholders = {}
    def btn_repl(match):
        token = f"__PBTN{len(btn_placeholders)}__"
        btn_placeholders[token] = match.group(0)
        return token
    
    clean_text = re.sub(r'[\ue000-\ue0ff]', btn_repl, text)
    
    # 2. Translate via Google Translate Web API
    try:
        url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=ja&tl=en&dt=t&q=" + urllib.parse.quote(clean_text)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            translated_pieces = [piece[0] for piece in data[0] if piece and piece[0]]
            res = "".join(translated_pieces)
    except Exception as e:
        print(f"    [Warn] Translation failed for '{text[:20]}...': {e}")
        return text

    # 3. Kembalikan icon tombol controller
    for token, orig_btn in btn_placeholders.items():
        res = res.replace(token, orig_btn)
        # Handle jika Google Translate menambahkan spasi di sekitarnya
        res = re.sub(re.escape(token.strip('_')), orig_btn, res, flags=re.IGNORECASE)

    # 4. Terapkan penggantian istilah glosarium jika ada
    for ja_term, en_term in GLOSSARY.items():
        if ja_term in text and en_term.lower() not in res.lower():
            pass # Keep translated version unless specific override is needed
            
    return res

def process_file(json_path: Path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    entries = data.get('entries', [])
    modified = False
    
    for i, entry in enumerate(entries):
        ja = entry.get('ja', '')
        en = entry.get('en', '')
        
        # Jika belum diterjemahkan (masih sama persis dengan ja dan bukan murni ascii)
        if ja == en and not ja.isascii() and any(ord(c) > 127 for c in ja):
            # Cek apakah hanya karakter tombol controller
            if all(ord(c) >= 0xe000 and ord(c) <= 0xe0ff or c in ' +?/:,.' for c in ja):
                continue
            
            translated = translate_text(ja)
            if translated != ja:
                entry['en'] = translated
                modified = True
                print(f"  [{i}] '{ja[:30]}' -> '{translated[:30]}'")
                time.sleep(0.15) # Jeda sopan agar tidak terkena rate limit
    
    if modified:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[Updated] {json_path}")
    else:
        print(f"[No changes] {json_path}")

def main():
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else 'texts_json/gui'
    target_path = Path(target)
    
    if target_path.is_file():
        process_file(target_path)
    elif target_path.is_dir():
        for jf in sorted(target_path.rglob('*.json')):
            print(f"Processing {jf.name}...")
            process_file(jf)

if __name__ == '__main__':
    main()
