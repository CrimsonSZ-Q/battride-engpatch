import os
import sys
import struct
import hashlib
import zipfile
import shutil

sys.stdout.reconfigure(encoding='utf-8')

BLJS_ROOT = r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219"
UPD_USRDIR = os.path.join(BLJS_ROOT, "USRDIR")
OUT_DIR = r"mod_release"

CONTENT_ID = "JP0700-BLJS10219_00-PE01000000000000"  # Matches Update 01.02 (installs into BLJS10219)
PKG_NAME = "KamenRiderBattrideWar_BLJS10219_v01.02_EN_Mod.pkg"
ZIP_NAME = "KamenRiderBattrideWar_BLJS10219_v01.02_EN_Mod.zip"

ELF_DIGEST_CONSTANT = bytes.fromhex("627CB1808AB938E32C8C091708726A579E2586E4")


def align_up(val: int, align: int) -> int:
    return (val + align - 1) & ~(align - 1)


def make_fself(elf_path: str, orig_self_path: str) -> bytes:
    """Wrap a decrypted PS3 ELF into a Debug FSELF (se_flags=0x8000, make_fself format).
    Compatible with RPCS3 and real PS3 (CFW / PS3HEN).
    """
    with open(elf_path, "rb") as f:
        elf = f.read()
    if elf[:4] != b"\x7fELF":
        raise ValueError("Input is not a valid ELF file")

    with open(orig_self_path, "rb") as f:
        orig_hdr = f.read(0x500)

    # Read original Program Identification Header (auth_id, vendor_id, app_type, sce_ver)
    _, orig_prog_id_off = struct.unpack_from(">QQ", orig_hdr, 0x20)
    prog_id_hdr = bytearray(orig_hdr[orig_prog_id_off : orig_prog_id_off + 0x20])

    # Parse ELF64 header
    e_phoff, e_shoff = struct.unpack_from(">QQ", elf, 0x20)
    e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum = struct.unpack_from(">HHHHH", elf, 0x34)

    ehdr_bytes = elf[0:e_ehsize]
    phdr_bytes = elf[e_phoff : e_phoff + e_phnum * e_phentsize]

    # Layout of FSELF header (all offsets relative to file start):
    # 0x00: SCE Header (0x20)
    # 0x20: SELF Extended Header (0x50)
    # 0x70: Program Identification Header (0x20)
    # 0x90: ELF Header (0x40)
    # 0xD0: ELF Program Headers (e_phnum * 0x38)
    prog_id_off = 0x70
    ehdr_off = 0x90
    phdr_off = ehdr_off + len(ehdr_bytes)
    seg_ext_off = align_up(phdr_off + len(phdr_bytes), 0x10)
    ver_hdr_off = seg_ext_off + e_phnum * 0x20
    supp_off = ver_hdr_off + 0x10

    # Build Supplemental Headers:
    # 1. Control Flags (type=1, size=0x30, next=1)
    supp_ctrl = struct.pack(">IIQ", 1, 0x30, 1) + struct.pack(">I", 1) + b"\x00" * 0x1C
    # 2. ELF Digest (type=2, size=0x40, next=0)
    elf_sha1 = hashlib.sha1(elf).digest()
    supp_digest = struct.pack(">IIQ", 2, 0x40, 0) + ELF_DIGEST_CONSTANT + elf_sha1 + struct.pack(">Q", 0)
    supp_bytes = supp_ctrl + supp_digest
    supp_sz = len(supp_bytes)

    # Align ELF payload start to 0x1000 (standard make_fself header size)
    se_hsize = align_up(supp_off + supp_sz, 0x1000)
    shdr_off = se_hsize + e_shoff if e_shoff != 0 else 0

    # Build Segment Extended Headers (0x20 each)
    seg_ext_bytes = bytearray()
    for i in range(e_phnum):
        p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from(
            ">IIQQQQQQ", elf, e_phoff + i * e_phentsize
        )
        seg_off = (se_hsize + p_offset) if p_filesz > 0 else 0
        # offset(8), size(8), compression(4: 1=plain), unknown(4: 0), encryption(8: 0=none)
        seg_ext_bytes.extend(struct.pack(">QQIIQ", seg_off, p_filesz, 1, 0, 0))

    # Version header (0x10)
    ver_hdr_bytes = struct.pack(">IIII", 1, 0, 0x10, 0)

    # SCE Header (0x20): magic, ver=2, flags=0x8000 (Debug FSELF), type=1 (SELF), meta_off=0, hsize, esize
    sce_hdr = struct.pack(
        ">IIHHIQQ",
        0x53434500,  # SCE\0
        2,           # version
        0x8000,      # Debug/Fake SELF
        1,           # SELF
        0,           # metadata offset (unused for debug SELF)
        se_hsize,    # header size
        len(elf),    # ELF size
    )

    # Extended Header (0x50)
    ext_hdr = struct.pack(
        ">10Q",
        3,            # ext header version
        prog_id_off,
        ehdr_off,
        phdr_off,
        shdr_off,
        seg_ext_off,
        ver_hdr_off,
        supp_off,
        supp_sz,
        0,
    )

    out = bytearray(se_hsize)
    out[0x00 : 0x20] = sce_hdr
    out[0x20 : 0x70] = ext_hdr
    out[prog_id_off : prog_id_off + len(prog_id_hdr)] = prog_id_hdr
    out[ehdr_off : ehdr_off + len(ehdr_bytes)] = ehdr_bytes
    out[phdr_off : phdr_off + len(phdr_bytes)] = phdr_bytes
    out[seg_ext_off : seg_ext_off + len(seg_ext_bytes)] = seg_ext_bytes
    out[ver_hdr_off : ver_hdr_off + len(ver_hdr_bytes)] = ver_hdr_bytes
    out[supp_off : supp_off + len(supp_bytes)] = supp_bytes

    out.extend(elf)
    return bytes(out)


def pkg_debug_crypt(data: bytes, qa_digest: bytes) -> bytes:
    """PS3 Debug PKG SHA-1 stream cipher (matches rpcs3/Crypto/unpkg.cpp)."""
    q0, q1 = struct.unpack(">QQ", qa_digest[:16])
    prefix = struct.pack(">QQQQQQQ", q0, q0, q1, q1, 0, 0, 0)
    total = len(data)
    padded_len = align_up(total, 16)
    buf = bytearray(data)
    if padded_len > total:
        buf.extend(b"\x00" * (padded_len - total))

    out = bytearray(padded_len)
    blocks = padded_len // 16
    for i in range(blocks):
        keystream = hashlib.sha1(prefix + struct.pack(">Q", i)).digest()[:16]
        off = i * 16
        for b in range(16):
            out[off + b] = buf[off + b] ^ keystream[b]

    return bytes(out[:total])


def build_debug_pkg(file_entries: list, out_pkg_path: str, content_id: str):
    """Build a valid PS3 Debug PKG (Game Data / Patch) installable on RPCS3 and PS3 CFW/HEN.
    file_entries: list of (pkg_rel_path, bytes_or_None_for_dir, is_dir)
    """
    # Sort: directories first, then files (clean hierarchy)
    dirs = []
    seen_dirs = set()
    files = []

    for rel_path, content, is_dir in file_entries:
        rel_path = rel_path.replace("\\", "/").lstrip("/")
        # Ensure parent dirs exist
        parts = rel_path.split("/")
        for depth in range(1, len(parts)):
            d = "/".join(parts[:depth])
            if d not in seen_dirs:
                seen_dirs.add(d)
                dirs.append((d, None, True))
        if is_dir:
            if rel_path not in seen_dirs:
                seen_dirs.add(rel_path)
                dirs.append((rel_path, None, True))
        else:
            files.append((rel_path, content, False))

    all_items = sorted(dirs, key=lambda x: x[0]) + sorted(files, key=lambda x: x[0])
    file_count = len(all_items)

    # Layout inside encrypted data region:
    # 1. File entry table: file_count * 32 bytes
    # 2. Filenames (16-byte aligned each)
    # 3. File data (16-byte aligned each)
    table_size = file_count * 32
    name_cursor = table_size
    name_offsets = []
    name_blobs = bytearray()

    for rel_path, _, _ in all_items:
        nb = rel_path.encode("utf-8")
        name_offsets.append((name_cursor, len(nb)))
        padded_len = align_up(len(nb), 16)
        name_blobs.extend(nb + b"\x00" * (padded_len - len(nb)))
        name_cursor += padded_len

    data_cursor = name_cursor
    table_bytes = bytearray()
    data_blobs = bytearray()

    for idx, (rel_path, content, is_dir) in enumerate(all_items):
        n_off, n_sz = name_offsets[idx]
        if is_dir:
            # PKG_FILE_ENTRY_FOLDER (4) | PKG_FILE_ENTRY_OVERWRITE (0x80000000)
            entry_type = 4 | 0x80000000
            table_bytes.extend(struct.pack(">IIQQII", n_off, n_sz, 0, 0, entry_type, 0))
        else:
            # PKG_FILE_ENTRY_REGULAR (3) | PKG_FILE_ENTRY_OVERWRITE (0x80000000)
            entry_type = 3 | 0x80000000
            f_sz = len(content)
            f_off = data_cursor
            table_bytes.extend(struct.pack(">IIQQII", n_off, n_sz, f_off, f_sz, entry_type, 0))
            padded_len = align_up(f_sz, 16)
            data_blobs.extend(content)
            if padded_len > f_sz:
                data_blobs.extend(b"\x00" * (padded_len - f_sz))
            data_cursor += padded_len

    plain_data = bytes(table_bytes) + bytes(name_blobs) + bytes(data_blobs)
    data_size = len(plain_data)

    # Compute QA digest (SHA-1 of plain data, first 16 bytes used as debug cipher seed)
    qa_digest = hashlib.sha1(plain_data).digest()[:16]

    # Encrypt payload with PS3 Debug PKG SHA-1 stream cipher
    enc_data = pkg_debug_crypt(plain_data, qa_digest)

    # Build PKG Metadata packets (at 0xC0)
    # 0x01: DRM Type (3 = Free / Local)
    # 0x02: Content Type (4 = Game Data / Patch)
    # 0x03: Package Type / Flags (0x12 = PKG_FLAG_PATCH | PKG_FLAG_EBOOT)
    # 0x04: Package Size (u64) - filled after calculating total size
    # 0x05: Make Package Version (0x00000001)
    # 0x06: Title ID / Version (0x00010200 -> 01.02)
    meta_packets = [
        (0x01, struct.pack(">I", 3)),      # DRM Type: Free
        (0x02, struct.pack(">I", 4)),      # Content Type: GameData / Patch
        (0x03, struct.pack(">I", 0x12)),   # Flags: PATCH | EBOOT
    ]
    meta_offset = 0xC0
    # Compute metadata size: 3 packets of (8+4=12) + 1 packet of (8+8=16) = 52 -> align to 16 = 0x40
    meta_count = 4
    meta_size = 0x40
    data_offset = meta_offset + meta_size  # 0x100
    trailer_size = 0x60
    pkg_size = data_offset + data_size + trailer_size

    meta_bytes = bytearray()
    for pid, pval in meta_packets:
        meta_bytes.extend(struct.pack(">II", pid, len(pval)) + pval)
    meta_bytes.extend(struct.pack(">IIQ", 0x04, 8, pkg_size))
    if len(meta_bytes) < meta_size:
        meta_bytes.extend(b"\x00" * (meta_size - len(meta_bytes)))

    # Build 0x80-byte PKG Header
    cid_bytes = content_id.encode("ascii").ljust(48, b"\x00")[:48]
    klic_nonce = b"\x00" * 16
    hdr = struct.pack(
        ">4sHHIIIIQQQ",
        b"\x7fPKG",
        0x0000,       # PKG_RELEASE_TYPE_DEBUG
        0x0001,       # PKG_PLATFORM_TYPE_PS3
        meta_offset,
        meta_count,
        meta_size,
        file_count,
        pkg_size,
        data_offset,
        data_size,
    ) + cid_bytes + qa_digest + klic_nonce

    assert len(hdr) == 0x80

    # Header digest area (0x80..0xC0 = 64 bytes)
    hdr_digest = hashlib.sha1(hdr).digest().ljust(0x40, b"\x00")

    # Assemble full PKG without trailer
    pkg_body = hdr + hdr_digest + bytes(meta_bytes) + enc_data
    # 0x60-byte trailer (SHA-1 of entire body + zero pad)
    trailer = hashlib.sha1(pkg_body).digest().ljust(trailer_size, b"\x00")

    full_pkg = pkg_body + trailer
    assert len(full_pkg) == pkg_size

    with open(out_pkg_path, "wb") as f:
        f.write(full_pkg)

    return file_count, pkg_size, qa_digest


def verify_pkg(pkg_path: str):
    """Verify the generated PKG can be parsed and decrypted cleanly using RPCS3's exact rules."""
    with open(pkg_path, "rb") as f:
        raw = f.read()

    magic, ptype, plat, m_off, m_cnt, m_sz, f_cnt, p_sz, d_off, d_sz = struct.unpack_from(">4sHHIIIIQQQ", raw, 0)
    assert magic == b"\x7fPKG", "Bad magic"
    assert ptype == 0x0000, "Not debug PKG"
    assert plat == 0x0001, "Not PS3 PKG"
    assert p_sz == len(raw), f"Size mismatch: {p_sz} != {len(raw)}"

    install_dir = raw[55:64].decode("ascii")
    assert install_dir == "BLJS10219", f"Install dir mismatch: {install_dir}"

    qa_digest = raw[0x60:0x70]
    enc = raw[d_off : d_off + d_sz]
    dec = pkg_debug_crypt(enc, qa_digest)

    # Check entries
    found_eboot = False
    found_sfo = False
    for i in range(f_cnt):
        n_off, n_sz, f_off, f_sz, etype, pad = struct.unpack_from(">IIQQII", dec, i * 32)
        name = dec[n_off : n_off + n_sz].decode("utf-8")
        if name == "USRDIR/EBOOT.BIN":
            fself_magic = dec[f_off : f_off + 4]
            assert fself_magic == b"SCE\x00", "EBOOT.BIN inside PKG is not FSELF!"
            found_eboot = True
        elif name == "PARAM.SFO":
            assert dec[f_off : f_off + 4] == b"\x00PSF", "PARAM.SFO invalid!"
            found_sfo = True

    assert found_eboot, "USRDIR/EBOOT.BIN missing from PKG!"
    assert found_sfo, "PARAM.SFO missing from PKG!"
    print(f"[VERIFIED] PKG OK! install_dir={install_dir}, entries={f_cnt}, size={p_sz/1024/1024:.2f} MB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    print("=== Step 1: Building Debug FSELF (EBOOT.BIN for PS3 CFW/HEN + RPCS3) ===")
    elf_path = os.path.join(UPD_USRDIR, "EBOOT.elf")
    orig_bak = os.path.join(UPD_USRDIR, "EBOOT.BIN.bak")
    fself_bytes = make_fself(elf_path, orig_bak)
    print(f"[OK] Built FSELF EBOOT.BIN ({len(fself_bytes)/1024/1024:.2f} MB)")

    print("\n=== Step 2: Collecting all translated/patched files ===")
    pkg_files = []  # (rel_to_BLJS10219, bytes, is_dir)

    # Root metadata files from Update 01.02 so version stays 01.02 on PS3 & RPCS3
    for root_fn in ["PARAM.SFO", "ICON0.PNG", "PIC1.PNG", "PS3LOGO.DAT"]:
        p = os.path.join(BLJS_ROOT, root_fn)
        if os.path.exists(p):
            with open(p, "rb") as f:
                pkg_files.append((root_fn, f.read(), False))

    # Add FSELF EBOOT.BIN
    pkg_files.append(("USRDIR/EBOOT.BIN", fself_bytes, False))

    # Add all 502 translated .sta files
    sta_cnt = 0
    for root, _, files in os.walk(os.path.join(UPD_USRDIR, r"nativePS\string")):
        for fn in sorted(files):
            if fn.endswith(".sta") and not fn.endswith(".bak"):
                full = os.path.join(root, fn)
                rel = "USRDIR/" + os.path.relpath(full, UPD_USRDIR).replace("\\", "/")
                with open(full, "rb") as f:
                    pkg_files.append((rel, f.read(), False))
                sta_cnt += 1

    # Add all repacked UI & effect .fpk archives
    fpk_cnt = 0
    for fpk_sub in [r"nativePS\_fpk\ui", r"nativePS\_fpk\chr\cmn"]:
        fpk_dir = os.path.join(UPD_USRDIR, fpk_sub)
        if not os.path.exists(fpk_dir):
            continue
        for root, _, files in os.walk(fpk_dir):
            for fn in sorted(files):
                if fn.endswith(".fpk") and not fn.endswith(".bak"):
                    full = os.path.join(root, fn)
                    rel = "USRDIR/" + os.path.relpath(full, UPD_USRDIR).replace("\\", "/")
                    with open(full, "rb") as f:
                        pkg_files.append((rel, f.read(), False))
                    fpk_cnt += 1

    # Add patched effect popup texture
    eff_tex = os.path.join(UPD_USRDIR, r"nativePS\data\chr\cmn\effect\tex\cmnmoji00_CO.dds")
    dds_cnt = 0
    if os.path.exists(eff_tex):
        with open(eff_tex, "rb") as f:
            pkg_files.append(("USRDIR/nativePS/data/chr/cmn/effect/tex/cmnmoji00_CO.dds", f.read(), False))
        dds_cnt += 1

    # Add all patched UI .dds textures
    ui_root = os.path.join(UPD_USRDIR, r"nativePS\ui")
    for root, _, files in os.walk(ui_root):
        for fn in sorted(files):
            if fn.endswith(".dds") and not fn.endswith(".bak"):
                full = os.path.join(root, fn)
                rel_ui = os.path.relpath(full, ui_root)
                if os.path.exists(full + ".bak") or not rel_ui.lower().startswith("dlc\\"):
                    rel = "USRDIR/" + os.path.relpath(full, UPD_USRDIR).replace("\\", "/")
                    with open(full, "rb") as f:
                        pkg_files.append((rel, f.read(), False))
                    dds_cnt += 1

    print(f"Collected: 4 root meta + EBOOT.BIN (FSELF) + {sta_cnt} .sta + {fpk_cnt} .fpk + {dds_cnt} .dds")

    print("\n=== Step 3: Building PS3 .pkg Installer ===")
    pkg_path = os.path.join(OUT_DIR, PKG_NAME)
    f_cnt, p_sz, _ = build_debug_pkg(pkg_files, pkg_path, CONTENT_ID)
    print(f"[OK] Created {pkg_path} ({p_sz/1024/1024:.2f} MB, {f_cnt} entries)")
    verify_pkg(pkg_path)

    print("\n=== Step 4: Building Loose Mod .zip Package ===")
    readme_text = """================================================================
Kamen Rider: Battride War (BLJS10219) - English Translation Mod
Target Game Version : v01.02 (Premium TV Sound Edition)
================================================================

[REQUIREMENT]
Install the official BLJS10219 v01.02 Game Update first before
installing this English patch!

----------------------------------------------------------------
METHOD 1: .PKG INSTALLER (Easiest - RPCS3 & PS3 CFW / PS3HEN)
----------------------------------------------------------------
* RPCS3:
  1. Open RPCS3.
  2. Drag & drop `KamenRiderBattrideWar_BLJS10219_v01.02_EN_Mod.pkg`
     into the RPCS3 window (or File -> Install Packages/Raps/Edats).
  3. Boot the game!

* Real PS3 (CFW / PS3HEN):
  1. Enable HEN (if using PS3HEN).
  2. Copy the `.pkg` file to the root of a FAT32 USB drive.
  3. On PS3 XMB: Package Manager -> Install Package Files -> Standard.
  4. Select the `.pkg` file and install.
  5. Launch the game!

----------------------------------------------------------------
METHOD 2: LOOSE FILES (Manual Copy / FTP / multiMAN)
----------------------------------------------------------------
1. Extract `dev_hdd0/game/BLJS10219/` from the ZIP.
2. Copy and overwrite into your RPCS3 or PS3 `/dev_hdd0/game/BLJS10219/`
   directory.
   (Note: `USRDIR/EBOOT.BIN` inside is FSELF-signed for PS3 CFW/HEN
    and RPCS3. A decrypted raw ELF backup is also included in
    `optional_rpcs3_raw_elf/EBOOT.BIN` if ever needed for emulators.)

----------------------------------------------------------------
INCLUDED TRANSLATIONS
----------------------------------------------------------------
- 502 translated .sta text files (Story, Missions, Skills, Forms,
  Figures, Shop, Hints, Drama, Battle Talk, DLC v01.02)
- 15 repacked UI .fpk archives + 106 patched UI .dds textures
- Patched v01.02 EBOOT.BIN (System prompts, In-battle Form HUD,
  Mission Confirm dialogs, Result screen units)
"""
    zip_path = os.path.join(OUT_DIR, ZIP_NAME)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("README.txt", readme_text)
        for rel_path, content, is_dir in pkg_files:
            if not is_dir:
                zf.writestr(f"dev_hdd0/game/BLJS10219/{rel_path}", content)
        # Also include raw ELF fallback for emulators just in case
        with open(elf_path, "rb") as f:
            zf.writestr("optional_rpcs3_raw_elf/EBOOT.BIN", f.read())

    zip_sz = os.path.getsize(zip_path)
    print(f"[OK] Created {zip_path} ({zip_sz/1024/1024:.2f} MB)")


if __name__ == "__main__":
    main()
