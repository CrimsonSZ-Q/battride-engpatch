import os
import struct
import json
import argparse
from pathlib import Path

STA_MAGIC = 0x00415453  # \x00ATS

def unpack_sta(data: bytes):
    magic, ver, count, unk = struct.unpack('>IIII', data[:16])
    if magic != STA_MAGIC:
        raise ValueError(f"Bukan file STA yang valid (magic: {magic:x})")
    
    pos = 16
    strings = []
    for _ in range(count):
        str_len = struct.unpack('>I', data[pos:pos+4])[0]
        pos += 4
        s = data[pos:pos+str_len].decode('utf-8', errors='replace')
        pos += str_len
        strings.append(s)
    
    return {
        'version': ver,
        'unknown': unk,
        'strings': strings
    }

def pack_sta(d: dict) -> bytes:
    ver = d.get('version', 0x20120313)
    unk = d.get('unknown', 0)
    strings = d['strings']
    encoded = [s.encode('utf-8') for s in strings]
    
    hdr = struct.pack('>IIII', STA_MAGIC, ver, len(strings), unk)
    body = bytearray()
    for s_bytes in encoded:
        body.extend(struct.pack('>I', len(s_bytes)))
        body.extend(s_bytes)
    return hdr + bytes(body)

def dump_sta_file(sta_path: Path, out_path: Path):
    with open(sta_path, 'rb') as f:
        data = f.read()
    parsed = unpack_sta(data)
    
    out_obj = {
        'version': parsed['version'],
        'unknown': parsed['unknown'],
        'entries': [{'id': idx, 'ja': text, 'en': text} for idx, text in enumerate(parsed['strings'])]
    }
    
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out_obj, f, ensure_ascii=False, indent=2)

def build_sta_file(json_path: Path, out_path: Path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Ambil teks terjemahan 'en' jika ada, fallback ke 'ja'
    strings = []
    for entry in data['entries']:
        text = entry.get('en') or entry.get('ja', '')
        strings.append(text)
    
    sta_dict = {
        'version': data.get('version', 0x20120313),
        'unknown': data.get('unknown', 0),
        'strings': strings
    }
    sta_bytes = pack_sta(sta_dict)
    
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        try:
            os.chmod(out_path, 0o666)
        except Exception:
            pass
    with open(out_path, 'wb') as f:
        f.write(sta_bytes)

def main():
    parser = argparse.ArgumentParser(description="Tool Ekstraksi & Rebuild Teks STA Kamen Rider: Battride War PS3")
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # Dump single / folder
    p_dump = subparsers.add_parser('dump', help='Ekstrak file STA ke JSON')
    p_dump.add_argument('input', help='Path ke file .sta atau folder berisi file .sta')
    p_dump.add_argument('output', help='Folder atau file tujuan penyimpanan JSON')
    
    # Build single / folder
    p_build = subparsers.add_parser('build', help='Rebuild JSON kembali ke file STA')
    p_build.add_argument('input', help='Path ke file .json atau folder berisi file .json')
    p_build.add_argument('output', help='Folder atau file tujuan penyimpanan STA')
    
    args = parser.parse_args()
    
    in_path = Path(args.input)
    out_path = Path(args.output)
    
    if args.command == 'dump':
        if in_path.is_file():
            dump_sta_file(in_path, out_path if out_path.suffix == '.json' else out_path / (in_path.stem + '.json'))
            print(f"[OK] Dumped {in_path} -> {out_path}")
        elif in_path.is_dir():
            count = 0
            for sta_file in in_path.rglob('*.sta'):
                rel = sta_file.relative_to(in_path)
                target_json = out_path / rel.with_suffix('.json')
                dump_sta_file(sta_file, target_json)
                count += 1
            print(f"[OK] Berhasil mengekstrak {count} file STA ke folder: {out_path}")
    
    elif args.command == 'build':
        if in_path.is_file():
            build_sta_file(in_path, out_path if out_path.suffix == '.sta' else out_path / (in_path.stem + '.sta'))
            print(f"[OK] Built {in_path} -> {out_path}")
        elif in_path.is_dir():
            count = 0
            for json_file in in_path.rglob('*.json'):
                rel = json_file.relative_to(in_path)
                target_sta = out_path / rel.with_suffix('.sta')
                build_sta_file(json_file, target_sta)
                count += 1
            print(f"[OK] Berhasil merebuild {count} file JSON ke file STA di: {out_path}")

if __name__ == '__main__':
    main()
