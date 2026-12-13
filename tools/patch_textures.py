import os
import sys
import time
import shutil
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.stdout.reconfigure(encoding='utf-8')

HDD0_BASE = r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR'
GAME_BASE = r'extracted_game\PS3_GAME\USRDIR'
UPDATE_BASE = r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR'

FONT_BOLD = 'C:/Windows/Fonts/arialbd.ttf'
FONT_IMPACT = 'C:/Windows/Fonts/impact.ttf'

MODIFIED_DDS = {}  # norm_fpk_entry_name -> dds_bytes


def fast_encode_dxt5(im: Image.Image) -> bytes:
    """Encode RGBA PIL Image into DXT5 DDS bytes using vectorized numpy."""
    w, h = im.size
    arr = np.array(im.convert('RGBA'))
    bh, bw = h // 4, w // 4
    blocks = arr.reshape(bh, 4, bw, 4, 4).swapaxes(1, 2).reshape(bh * bw, 16, 4)
    n_blocks = bh * bw

    # 1. ALPHA (DXT5)
    a_pix = blocks[:, :, 3].astype(np.float32)
    a_min = a_pix.min(axis=1)
    a_max = a_pix.max(axis=1)

    a_pal = np.zeros((n_blocks, 8), dtype=np.float32)
    a_pal[:, 0] = a_max
    a_pal[:, 1] = a_min
    for i in range(1, 7):
        a_pal[:, i + 1] = ((7 - i) * a_max + i * a_min) / 7.0

    diffs_a = (a_pix[:, :, None] - a_pal[:, None, :]) ** 2
    idx_a = np.argmin(diffs_a, axis=2).astype(np.uint64)

    shifts_a = np.arange(16, dtype=np.uint64) * 3
    val_a = np.bitwise_or.reduce(idx_a << shifts_a[None, :], axis=1)

    # 2. COLOR (DXT1)
    c_pix = blocks[:, :, :3].astype(np.float32)
    c_min = c_pix.min(axis=1)
    c_max = c_pix.max(axis=1)

    def to_565(c):
        return (
            ((c[:, 0].astype(np.uint16) >> 3) << 11)
            | ((c[:, 1].astype(np.uint16) >> 2) << 5)
            | (c[:, 2].astype(np.uint16) >> 3)
        )

    c0 = to_565(c_max)
    c1 = to_565(c_min)
    swap = c0 < c1
    c0[swap], c1[swap] = c1[swap], c0[swap]
    c_max[swap], c_min[swap] = c_min[swap], c_max[swap]

    c_pal = np.zeros((n_blocks, 4, 3), dtype=np.float32)
    c_pal[:, 0] = c_max
    c_pal[:, 1] = c_min
    c_pal[:, 2] = (2.0 * c_max + c_min) / 3.0
    c_pal[:, 3] = (c_max + 2.0 * c_min) / 3.0

    diffs_c = ((c_pix[:, :, None, :] - c_pal[:, None, :, :]) ** 2).sum(axis=3)
    idx_c = np.argmin(diffs_c, axis=2).astype(np.uint32)

    shifts_c = np.arange(16, dtype=np.uint32) * 2
    val_c = np.bitwise_or.reduce(idx_c << shifts_c[None, :], axis=1)

    hdr = bytearray(128)
    hdr[0:4] = b'DDS '
    linear_size = bw * bh * 16
    struct.pack_into('<7I', hdr, 4, 124, 0x81007, h, w, linear_size, 0, 0)
    struct.pack_into('<2I4s5I', hdr, 76, 32, 4, b'DXT5', 0, 0, 0, 0, 0)
    struct.pack_into('<I', hdr, 108, 0x1000)

    # Vectorized block packing
    out_blocks = np.zeros((n_blocks, 16), dtype=np.uint8)
    out_blocks[:, 0] = a_max.astype(np.uint8)
    out_blocks[:, 1] = a_min.astype(np.uint8)
    for i in range(6):
        out_blocks[:, 2 + i] = ((val_a >> (8 * i)) & 0xFF).astype(np.uint8)
    out_blocks[:, 8] = (c0 & 0xFF).astype(np.uint8)
    out_blocks[:, 9] = ((c0 >> 8) & 0xFF).astype(np.uint8)
    out_blocks[:, 10] = (c1 & 0xFF).astype(np.uint8)
    out_blocks[:, 11] = ((c1 >> 8) & 0xFF).astype(np.uint8)
    for i in range(4):
        out_blocks[:, 12 + i] = ((val_c >> (8 * i)) & 0xFF).astype(np.uint8)

    return bytes(hdr) + out_blocks.tobytes()


def prs_compress(data: bytes) -> bytes:
    """Eighting Big-Endian PRS LZ77+RLE compressor (verified 100% against EBOOT 0x3b9f00)."""
    out = bytearray()
    flag_pos = 0
    bit_count = 0

    def put_bit(bit: int):
        nonlocal flag_pos, bit_count
        if bit_count == 0:
            flag_pos = len(out)
            out.append(0)
            bit_count = 8
        bit_count -= 1
        if bit:
            out[flag_pos] |= (1 << bit_count)

    n = len(data)
    pos = 0
    head = [-1] * 65536

    while pos < n:
        best_len = 0
        best_disp = 0
        if pos + 3 <= n:
            h = ((data[pos] << 8) ^ (data[pos + 1] << 4) ^ data[pos + 2]) & 0xFFFF
            p = head[h]
            head[h] = pos
            if p != -1 and 0 < pos - p <= 8192:
                max_l = min(256, n - pos)
                if data[p : p + 3] == data[pos : pos + 3]:
                    l = 3
                    while l < max_l and data[p + l] == data[pos + l]:
                        l += 1
                    best_len = l
                    best_disp = p - pos
        if pos > 0 and data[pos] == data[pos - 1]:
            max_l = min(256, n - pos)
            l = 1
            b_prev = data[pos - 1]
            while l < max_l and data[pos + l] == b_prev:
                l += 1
            if l > best_len and l >= 3:
                best_len = l
                best_disp = -1

        if best_len >= 3:
            if best_len <= 5 and best_disp >= -256:
                put_bit(0)
                put_bit(0)
                rem = best_len - 2
                put_bit((rem >> 1) & 1)
                put_bit(rem & 1)
                out.append((best_disp + 256) & 0xFF)
            else:
                put_bit(0)
                put_bit(1)
                rem_disp = (best_disp + 8192) & 0x1FFF
                if best_len <= 9:
                    word = (rem_disp << 3) | (best_len - 2)
                    out.append((word >> 8) & 0xFF)
                    out.append(word & 0xFF)
                else:
                    word = (rem_disp << 3) | 0
                    out.append((word >> 8) & 0xFF)
                    out.append(word & 0xFF)
                    out.append((best_len - 1) & 0xFF)
            pos += best_len
        else:
            put_bit(1)
            out.append(data[pos])
            pos += 1

    put_bit(0)
    put_bit(1)
    out.extend(b'\x00\x00\x00')
    return bytes(out)


def load_clean_rgba(rel_path: str) -> Image.Image:
    """Load RGBA from .bak if available, else original file (and create .bak)."""
    p1 = os.path.join(GAME_BASE, rel_path)
    bak1 = p1 + '.bak'
    if not os.path.exists(bak1) and os.path.exists(p1):
        shutil.copyfile(p1, bak1)
    src = bak1 if os.path.exists(bak1) else p1
    return Image.open(src).convert('RGBA')


def save_texture_both(rel_path: str, dds_bytes: bytes):
    """Save DDS bytes to extracted_game, dev_hdd0 data, and update dir, and register for FPK repacking."""
    for base in [GAME_BASE, HDD0_BASE, UPDATE_BASE]:
        target = os.path.join(base, rel_path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        bak = target + '.bak'
        if os.path.exists(target) and not os.path.exists(bak):
            shutil.copyfile(target, bak)
        with open(target, 'wb') as f:
            f.write(dds_bytes)

    # Register normalized path relative to nativePS/ (lowercase, forward slashes)
    norm = rel_path.replace('\\', '/')
    if norm.lower().startswith('nativeps/'):
        norm = norm[len('nativeps/') :]
    MODIFIED_DDS[norm.lower()] = dds_bytes


# Color Palettes (Top RGB, Bottom RGB, Outline RGB)
STYLE_GOLD = ((255, 245, 190), (205, 155, 65), (20, 12, 4))
STYLE_SILVER = ((255, 255, 255), (185, 200, 220), (15, 20, 30))
STYLE_ORANGE = ((255, 225, 110), (235, 125, 15), (25, 10, 0))
STYLE_CYAN = ((210, 245, 255), (70, 175, 250), (10, 25, 50))
STYLE_RED_GLOW = ((255, 245, 245), (255, 180, 180), (210, 15, 15))
STYLE_MAROON = ((90, 45, 55), (50, 20, 28), (235, 235, 245))


def draw_box_text(
    im: Image.Image,
    box: tuple,
    text: str,
    style=STYLE_SILVER,
    font_size: int = 0,
    align: str = 'left',
    pad_x: int = 3,
    clear: bool = True,
    use_impact: bool = False,
):
    """Clear `box` (x0, y0, x1, y1) and draw stylized gradient + outlined text inside it."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if bw <= 0 or bh <= 0:
        return

    if clear:
        draw_clear = ImageDraw.Draw(im)
        draw_clear.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(0, 0, 0, 0))

    if not text:
        return

    if font_size <= 0:
        font_size = max(12, int(bh * 0.62))

    font_path = FONT_IMPACT if use_impact and os.path.exists(FONT_IMPACT) else FONT_BOLD
    font = ImageFont.truetype(font_path, font_size)

    # Measure text on a temporary canvas
    lines = text.split('\n')
    temp_d = ImageDraw.Draw(Image.new('L', (1, 1)))
    line_boxes = [temp_d.textbbox((0, 0), ln, font=font) for ln in lines]
    tw = max((b[2] - b[0]) for b in line_boxes) + 8
    th = sum((b[3] - b[1]) for b in line_boxes) + (len(lines) - 1) * 2 + 8

    # Render text mask and outline mask at native font size
    txt_mask = Image.new('L', (tw, th), 0)
    out_mask = Image.new('L', (tw, th), 0)
    td = ImageDraw.Draw(txt_mask)
    od = ImageDraw.Draw(out_mask)

    cur_y = 4
    for ln, b in zip(lines, line_boxes):
        lw = b[2] - b[0]
        lh = b[3] - b[1]
        if align == 'center':
            lx = (tw - lw) // 2 - b[0]
        elif align == 'right':
            lx = tw - lw - 4 - b[0]
        else:
            lx = 4 - b[0]
        ly = cur_y - b[1]
        for ox in (-2, -1, 0, 1, 2):
            for oy in (-2, -1, 0, 1, 2):
                if ox * ox + oy * oy <= 4:
                    od.text((lx + ox, ly + oy), ln, font=font, fill=255)
        td.text((lx, ly), ln, font=font, fill=255)
        cur_y += lh + 2

    # Crop to non-zero bounds of out_mask
    bbox = out_mask.getbbox()
    if not bbox:
        return
    txt_mask = txt_mask.crop(bbox)
    out_mask = out_mask.crop(bbox)
    cw, ch = txt_mask.size

    # Build vertical gradient RGBA for text body
    top_c, bot_c, out_c = style
    grad = np.zeros((ch, cw, 4), dtype=np.uint8)
    t = np.linspace(0.0, 1.0, ch)[:, None]
    for c_idx in range(3):
        grad[:, :, c_idx] = (top_c[c_idx] * (1.0 - t) + bot_c[c_idx] * t).astype(np.uint8)

    tm_arr = np.array(txt_mask, dtype=np.float32) / 255.0
    om_arr = np.array(out_mask, dtype=np.float32) / 255.0

    # Composite body over outline
    layer = np.zeros((ch, cw, 4), dtype=np.uint8)
    for c_idx in range(3):
        val = out_c[c_idx] * (1.0 - tm_arr) + grad[:, :, c_idx] * tm_arr
        layer[:, :, c_idx] = np.clip(val, 0, 255).astype(np.uint8)
    layer[:, :, 3] = np.clip(np.maximum(om_arr * 235.0, tm_arr * 255.0), 0, 255).astype(np.uint8)

    glyph_im = Image.fromarray(layer)

    # Scale down if wider or taller than target box
    avail_w = max(4, bw - pad_x * 2)
    avail_h = max(4, bh - 2)
    scale_w = min(1.0, avail_w / float(cw))
    scale_h = min(1.0, avail_h / float(ch))
    if scale_w < 1.0 or scale_h < 1.0:
        new_w = max(1, int(round(cw * scale_w)))
        new_h = max(1, int(round(ch * scale_h)))
        glyph_im = glyph_im.resize((new_w, new_h), Image.Resampling.LANCZOS)
        cw, ch = glyph_im.size

    if align == 'center':
        px = x0 + (bw - cw) // 2
    elif align == 'right':
        px = x1 - cw - pad_x
    else:
        px = x0 + pad_x
    py = y0 + (bh - ch) // 2

    im.alpha_composite(glyph_im, (px, py))


def patch_all_textures():
    # 1. ConfirmDialog Window02_CO.dds (YES / NO)
    rel = r'nativePS\ui\common\ConfirmDialog\textures\Window02_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 128, 128, 160), 'YES', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (128, 128, 256, 160), 'NO', STYLE_SILVER, 24, 'center')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 2. ConfirmDialog Text00_CO.dds
    rel = r'nativePS\ui\common\ConfirmDialog\textures\Text00_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 0, 512, 64), 'Start the game. Are you sure?', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (0, 64, 512, 128), 'Do you want to play this scenario?', STYLE_SILVER, 24, 'center')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 3. ChronicleMenu MissionSelect_CO.dds
    rel = r'nativePS\ui\menu\ChronicleMenu\textures\MissionSelect_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 1, 512, 153), 'CHRONICLE', STYLE_GOLD, 82, 'center', use_impact=True)
    draw_box_text(im, (0, 221, 256, 284), 'CHRONICLE', STYLE_GOLD, 42, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 4. OptionMenu Optiontext_CO.dds (carefully avoiding slider notches and arrows!)
    rel = r'nativePS\ui\menu\OptionMenu\textures\Optiontext_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 0, 140, 32), 'DIFFICULTY', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (0, 32, 175, 64), 'CUSTOM BGM', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (4, 64, 175, 96), 'SAVE / LOAD', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (179, 64, 277, 96), 'CAMERA', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (290, 64, 415, 96), 'GAME SETTINGS', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (4, 96, 114, 128), 'SOUND', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (0, 128, 140, 184), 'GALLERY', STYLE_GOLD, 34, 'left', use_impact=True)
    draw_box_text(im, (0, 184, 260, 240), 'OPTIONS', STYLE_GOLD, 42, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 5. MainMenu MainMenu02_CO.dds
    rel = r'nativePS\ui\menu\MainMenu\textures\MainMenu02_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 0, 368, 64), 'CHRONICLE', STYLE_GOLD, 48, 'left', use_impact=True)
    draw_box_text(im, (0, 64, 368, 128), 'RIDER ROAD', STYLE_GOLD, 48, 'left', use_impact=True)
    draw_box_text(im, (0, 128, 368, 192), 'FREE MISSION', STYLE_SILVER, 44, 'left', use_impact=True)
    draw_box_text(im, (0, 192, 368, 256), 'GALLERY', STYLE_SILVER, 44, 'left', use_impact=True)
    draw_box_text(im, (0, 256, 368, 320), 'OPTIONS', STYLE_SILVER, 44, 'left', use_impact=True)
    draw_box_text(im, (0, 320, 480, 464), 'MAIN MENU', STYLE_MAROON, 72, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 6. BriefingMenu & PauseMenu Briefing_CO.dds
    rel = r'nativePS\ui\menu\BriefingMenu\textures\Briefing_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 176, 241, 240), 'START MISSION', STYLE_SILVER, 34, 'left', use_impact=True)
    draw_box_text(im, (256, 176, 512, 240), 'QUIT MISSION', STYLE_SILVER, 34, 'left', use_impact=True)
    draw_box_text(im, (0, 240, 256, 288), 'SPECIAL MOVES', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (0, 288, 256, 336), 'SHOP', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (256, 288, 512, 336), 'GAME SETTINGS', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (0, 336, 256, 384), 'EQUIP SKILLS', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (256, 336, 512, 384), 'VIEW SKILLS', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (0, 384, 256, 432), 'EQUIP MODULES', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (256, 384, 512, 432), 'VIEW MODULES', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (0, 432, 256, 480), 'EQUIP CARDS', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (256, 432, 512, 480), 'VIEW CARDS', STYLE_SILVER, 28, 'left')
    draw_box_text(im, (0, 480, 240, 544), 'CUSTOM\nSOUNDTRACK', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (0, 548, 272, 604), 'PREPARATION', STYLE_GOLD, 42, 'left', use_impact=True)
    draw_box_text(im, (0, 608, 272, 672), 'PAUSE MENU', STYLE_GOLD, 42, 'left', use_impact=True)
    draw_box_text(im, (288, 480, 352, 512), 'INFO', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (352, 480, 416, 512), 'GOAL', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (288, 512, 368, 544), 'KOs', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (368, 512, 504, 544), 'SKILL SLOTS', STYLE_ORANGE, 20, 'left')
    draw_box_text(im, (288, 544, 480, 576), 'MAX COMBO', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (288, 576, 400, 608), 'TIME', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (288, 608, 400, 640), 'TIME LIMIT', STYLE_SILVER, 20, 'left')
    dds_briefing = fast_encode_dxt5(im)
    save_texture_both(rel, dds_briefing)
    save_texture_both(r'nativePS\ui\action\PauseMenu\textures\Briefing_CO.dds', dds_briefing)

    # 7. Briefing01_CO.dds (2x), PauseMenu01_CO.dds (1x), Parameter_CO.dds (7x)
    for rel_stat in [
        r'nativePS\ui\menu\BriefingMenu\textures\Briefing01_CO.dds',
        r'nativePS\ui\action\PauseMenu\textures\Briefing01_CO.dds',
        r'nativePS\ui\action\PauseMenu\textures\PauseMenu01_CO.dds',
    ]:
        im = load_clean_rgba(rel_stat)
        draw_box_text(im, (0, 0, 72, 32), 'HP', STYLE_SILVER, 20, 'left')
        draw_box_text(im, (0, 32, 72, 64), 'SP', STYLE_SILVER, 20, 'left')
        draw_box_text(im, (0, 64, 72, 96), 'ATK', STYLE_SILVER, 20, 'left')
        draw_box_text(im, (0, 96, 72, 128), 'DEF', STYLE_SILVER, 20, 'left')
        draw_box_text(im, (0, 160, 72, 192), 'EXP', STYLE_SILVER, 20, 'left')
        draw_box_text(im, (0, 192, 90, 224), 'GUARD', STYLE_SILVER, 20, 'left')
        draw_box_text(im, (0, 224, 90, 256), 'FINAL TIME', STYLE_SILVER, 18, 'left')
        save_texture_both(rel_stat, fast_encode_dxt5(im))

    im_param = load_clean_rgba(r'nativePS\ui\menu\SkillSelect2\textures\Parameter_CO.dds')
    draw_box_text(im_param, (0, 0, 72, 32), 'HP', STYLE_SILVER, 20, 'left')
    draw_box_text(im_param, (0, 32, 72, 64), 'SP', STYLE_SILVER, 20, 'left')
    draw_box_text(im_param, (0, 64, 72, 96), 'ATK', STYLE_SILVER, 20, 'left')
    draw_box_text(im_param, (0, 96, 72, 128), 'DEF', STYLE_SILVER, 20, 'left')
    draw_box_text(im_param, (0, 160, 72, 192), 'EXP', STYLE_SILVER, 20, 'left')
    draw_box_text(im_param, (0, 192, 96, 224), 'GUARD', STYLE_SILVER, 20, 'left')
    draw_box_text(im_param, (0, 224, 90, 256), 'FINAL TIME', STYLE_SILVER, 18, 'left')
    dds_param = fast_encode_dxt5(im_param)
    for rel_p in [
        r'nativePS\ui\action\PauseCard\textures\Parameter_CO.dds',
        r'nativePS\ui\menu\CardSelect\textures\Parameter_CO.dds',
        r'nativePS\ui\menu\ChallengeMenu\textures\Parameter_CO.dds',
        r'nativePS\ui\menu\GalleryData2\textures\Parameter_CO.dds',
        r'nativePS\ui\menu\GalleryFigure\textures\Parameter_CO.dds',
        r'nativePS\ui\menu\SkillSelect2\textures\Parameter_CO.dds',
        r'nativePS\ui\result\ResultChallenge2\textures\Parameter_CO.dds',
    ]:
        save_texture_both(rel_p, dds_param)

    # 8. CharacterSelect2 CharactorSelect01_CO.dds
    rel = r'nativePS\ui\menu\CharacterSelect2\textures\CharactorSelect01_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 384, 272, 448), 'SELECT RIDER', STYLE_GOLD, 42, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 9. FreeMission FreeModeSel_CO.dds
    rel = r'nativePS\ui\menu\FreeMission\textures\FreeModeSel_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 292, 312, 356), 'FREE MISSION', STYLE_GOLD, 42, 'left', use_impact=True)
    draw_box_text(im, (0, 432, 120, 456), 'CLEAR RANK', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (0, 560, 200, 592), 'MISSION LIST', STYLE_ORANGE, 22, 'left')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 10. CustomSoundtrack customsound01_CO.dds (menu & ptse)
    rel = r'nativePS\ui\menu\CustomSoundtrack\textures\customsound01_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (400, 40, 464, 72), 'NORMAL', STYLE_CYAN, 18, 'center')
    draw_box_text(im, (400, 72, 472, 104), 'BOSS', STYLE_CYAN, 18, 'center')
    draw_box_text(im, (440, 104, 512, 136), 'CO-OP', STYLE_CYAN, 18, 'center')
    ImageDraw.Draw(im).rectangle([0, 880, 511, 915], fill=(0, 0, 0, 0))
    draw_box_text(im, (0, 880, 180, 915), 'RIDER INTRO', STYLE_CYAN, 20, 'center', clear=False)
    draw_box_text(im, (184, 880, 336, 915), 'VS RIDER', STYLE_CYAN, 20, 'center', clear=False)
    draw_box_text(im, (340, 880, 504, 915), 'FINAL FORM', STYLE_CYAN, 20, 'center', clear=False)
    draw_box_text(im, (0, 912, 200, 948), 'EDIT PLAYLIST', STYLE_ORANGE, 22, 'left')
    draw_box_text(im, (0, 968, 360, 1024), 'CUSTOM SOUNDTRACK', STYLE_GOLD, 38, 'left', use_impact=True)
    draw_box_text(im, (364, 992, 512, 1024), 'PLAYLIST', STYLE_ORANGE, 22, 'center')
    dds_cs = fast_encode_dxt5(im)
    save_texture_both(rel, dds_cs)
    save_texture_both(r'nativePS\ui\ptse\CustomSoundtrack\textures\customsound01_CO.dds', dds_cs)

    # 11. SkillSelect2 & PauseSpecial settingskill_CO.dds
    rel = r'nativePS\ui\menu\SkillSelect2\textures\settingskill_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 336, 160, 368), 'BY NAME', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (0, 368, 160, 400), 'BY RANK', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (0, 400, 160, 432), 'BY HP', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (160, 336, 320, 368), 'BY FINAL TIME', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (160, 368, 320, 400), 'BY GUARD', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (160, 400, 320, 432), 'BY ATK', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (320, 336, 480, 368), 'BY SPECIAL', STYLE_ORANGE, 20, 'center')
    draw_box_text(im, (320, 368, 496, 400), 'SKILL SLOTS', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (0, 448, 249, 512), 'EQUIP SKILLS', STYLE_GOLD, 40, 'left', use_impact=True)
    draw_box_text(im, (256, 448, 505, 512), 'VIEW SKILLS', STYLE_GOLD, 40, 'left', use_impact=True)
    dds_ss = fast_encode_dxt5(im)
    save_texture_both(rel, dds_ss)
    save_texture_both(r'nativePS\ui\action\PauseSpecial\textures\settingskill_CO.dds', dds_ss)

    # 12. CardSelect & PauseCard cardset_CO.dds
    rel = r'nativePS\ui\menu\CardSelect\textures\cardset_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 336, 160, 368), 'SELECTED CARDS', STYLE_ORANGE, 18, 'left')
    draw_box_text(im, (0, 368, 160, 400), 'CARD LIST', STYLE_ORANGE, 18, 'left')
    draw_box_text(im, (0, 448, 221, 512), 'RIDER CARDS', STYLE_GOLD, 38, 'left', use_impact=True)
    draw_box_text(im, (224, 448, 320, 512), 'EQUIP', STYLE_GOLD, 36, 'center', use_impact=True)
    draw_box_text(im, (324, 448, 420, 512), 'VIEW', STYLE_GOLD, 36, 'center', use_impact=True)
    dds_card = fast_encode_dxt5(im)
    save_texture_both(rel, dds_card)
    save_texture_both(r'nativePS\ui\action\PauseCard\textures\cardset_CO.dds', dds_card)

    # 13. ChallengeMenu riderroad_01_CO.dds
    rel = r'nativePS\ui\menu\ChallengeMenu\textures\riderroad_01_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (384, 112, 512, 136), 'MISSION 1', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (384, 136, 512, 160), 'MISSION 2', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (384, 160, 512, 184), 'MISSION 3', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (320, 144, 384, 176), 'REWARD', STYLE_ORANGE, 16, 'left')
    draw_box_text(im, (320, 176, 424, 208), 'EXP GAINED', STYLE_ORANGE, 16, 'left')
    draw_box_text(im, (0, 232, 272, 290), 'RIDER ROAD', STYLE_GOLD, 42, 'left', use_impact=True)
    draw_box_text(im, (0, 292, 272, 356), 'RIDER ROAD', STYLE_GOLD, 42, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 14. ResultChallenge2 riderroadresult_01_CO.dds
    rel = r'nativePS\ui\result\ResultChallenge2\textures\riderroadresult_01_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (384, 0, 512, 32), 'MISSION 1', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (384, 32, 512, 64), 'MISSION 2', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (384, 64, 512, 96), 'MISSION 3', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (384, 112, 512, 136), 'MISSION 1', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (384, 136, 512, 160), 'MISSION 2', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (384, 160, 512, 184), 'MISSION 3', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (320, 144, 384, 176), 'REWARD', STYLE_ORANGE, 16, 'left')
    draw_box_text(im, (320, 176, 424, 208), 'EXP GAINED', STYLE_ORANGE, 16, 'left')
    draw_box_text(im, (176, 272, 368, 304), 'BONUS MISSION', STYLE_SILVER, 20, 'left')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 15. ResultBasic ResultParts1_CO.dds
    rel = r'nativePS\ui\result\ResultBasic\textures\ResultParts1_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 0, 72, 32), 'HP', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (0, 32, 72, 64), 'ATK', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (0, 64, 72, 96), 'GUARD', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (0, 96, 88, 128), 'FINAL TIME', STYLE_SILVER, 18, 'left')
    draw_box_text(im, (0, 160, 72, 192), 'EXP', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (284, 0, 512, 32), 'DAMAGE TAKEN', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (284, 32, 512, 64), 'ENEMIES DEFEATED', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (284, 64, 512, 96), 'MAX COMBO', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (284, 96, 512, 128), 'DIFFICULTY BONUS', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (264, 128, 512, 160), 'TOTAL EXP GAINED', STYLE_ORANGE, 22, 'left')
    draw_box_text(im, (256, 160, 512, 224), 'RESULTS', STYLE_GOLD, 48, 'left', use_impact=True)
    draw_box_text(im, (321, 257, 474, 288), 'SHOP POINTS', STYLE_SILVER, 18, 'left')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 16. GalleryData2 gallery_01_CO.dds
    rel = r'nativePS\ui\menu\GalleryData2\textures\gallery_01_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 336, 208, 368), 'FIGURE RATE', STYLE_GOLD, 20, 'left')
    draw_box_text(im, (0, 383, 192, 417), 'CLEAR RATE', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (196, 384, 344, 416), 'MAX COMBO', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (341, 380, 469, 420), 'MAX KOs', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (0, 420, 124, 460), 'TOTAL COMBO', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (128, 424, 232, 456), 'KO GRADE', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (360, 424, 392, 456), 'KOs', STYLE_SILVER, 18, 'center')
    draw_box_text(im, (0, 464, 128, 496), 'TOTAL PLAYS', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (136, 464, 168, 496), 'x', STYLE_SILVER, 20, 'center')
    draw_box_text(im, (176, 460, 288, 500), 'TOTAL KOs', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (296, 464, 384, 496), 'LEVEL', STYLE_SILVER, 20, 'left')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 17. GalleryFigure FigureViewer_CO.dds
    rel = r'nativePS\ui\menu\GalleryFigure\textures\FigureViewer_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (8, 336, 208, 368), 'FIGURE RATE', STYLE_GOLD, 20, 'left')
    draw_box_text(im, (0, 448, 249, 512), 'EQUIP SKILLS', STYLE_GOLD, 40, 'left', use_impact=True)
    draw_box_text(im, (256, 448, 505, 512), 'VIEW SKILLS', STYLE_GOLD, 40, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 18. GalleryShop galleryshop_CO.dds
    rel = r'nativePS\ui\menu\GalleryShop\textures\galleryshop_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 336, 156, 376), 'FIGURES', STYLE_RED_GLOW, 22, 'right')
    draw_box_text(im, (0, 376, 156, 416), 'VOICE/BGM', STYLE_RED_GLOW, 22, 'right')
    draw_box_text(im, (0, 416, 156, 456), 'ALL ITEMS', STYLE_RED_GLOW, 22, 'right')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 19. gallerytext_CO.dds (4 copies)
    rel = r'nativePS\ui\menu\GalleryData2\textures\gallerytext_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 0, 256, 40), 'MISSION CLEAR RATE', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (256, 0, 512, 40), 'OVERALL RECORD', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (0, 40, 176, 80), 'MAX KOs', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (176, 40, 336, 80), 'TOTAL COMBO', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (336, 40, 512, 80), 'KO GRADE', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (0, 80, 192, 120), 'MAX COMBO', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (192, 80, 456, 120), 'RIDER RANKING', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (456, 80, 512, 120), 'x', STYLE_GOLD, 24, 'center')
    draw_box_text(im, (160, 120, 201, 160), 'KOs', STYLE_GOLD, 22, 'center')
    draw_box_text(im, (201, 120, 377, 160), 'TOTAL SORTIES', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (376, 120, 512, 160), 'TOTAL KOs', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (0, 160, 96, 200), 'LEVEL', STYLE_GOLD, 24, 'left')
    draw_box_text(im, (96, 160, 192, 200), 'ITEM NAME', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (192, 160, 364, 200), 'POINTS NEEDED', STYLE_SILVER, 22, 'left')
    draw_box_text(im, (364, 160, 448, 200), 'PLAYING', STYLE_CYAN, 20, 'center')
    draw_box_text(im, (196, 208, 260, 256), '4th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (260, 208, 324, 256), '5th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (324, 208, 388, 256), '6th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (388, 208, 452, 256), '7th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (0, 272, 64, 320), '8th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (64, 272, 128, 320), '9th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (128, 272, 192, 320), '10th', STYLE_SILVER, 24, 'center')
    draw_box_text(im, (200, 256, 317, 288), 'SERIES LIST', STYLE_GOLD, 20, 'left')
    draw_box_text(im, (320, 256, 480, 288), 'SOUND LIST', STYLE_GOLD, 20, 'left')
    draw_box_text(im, (288, 288, 512, 320), 'SHOP POINTS HELD', STYLE_GOLD, 20, 'left')
    draw_box_text(im, (0, 328, 264, 384), 'DATA RECORDS', STYLE_GOLD, 40, 'left', use_impact=True)
    draw_box_text(im, (0, 384, 273, 440), 'SOUND TEST', STYLE_GOLD, 40, 'left', use_impact=True)
    draw_box_text(im, (272, 408, 472, 440), 'FIGURE LIST', STYLE_GOLD, 22, 'left')
    draw_box_text(im, (0, 438, 160, 495), 'SHOP', STYLE_GOLD, 40, 'left', use_impact=True)
    draw_box_text(im, (160, 440, 496, 496), 'FIGURE VIEWER', STYLE_GOLD, 40, 'left', use_impact=True)
    dds_gt = fast_encode_dxt5(im)
    for rel_g in [
        r'nativePS\ui\menu\GalleryData2\textures\gallerytext_CO.dds',
        r'nativePS\ui\menu\GalleryFigure\textures\gallerytext_CO.dds',
        r'nativePS\ui\menu\GalleryShop\textures\gallerytext_CO.dds',
        r'nativePS\ui\menu\GallerySound\textures\gallerytext_CO.dds',
    ]:
        save_texture_both(rel_g, dds_gt)

    # 20. MissionInfo MissionInfo_CO.dds
    rel = r'nativePS\ui\action\MissionInfo\textures\MissionInfo_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (320, 0, 512, 32), 'Enemies', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (320, 32, 512, 64), 'Worms', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (320, 64, 512, 96), 'Riotroopers', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (320, 96, 512, 128), 'Shocker Combatmen', STYLE_SILVER, 20, 'left')
    draw_box_text(im, (160, 80, 233, 112), 'Left:', STYLE_ORANGE, 18, 'center')
    draw_box_text(im, (233, 80, 320, 112), 'to defeat!', STYLE_ORANGE, 18, 'center')
    save_texture_both(rel, fast_encode_dxt5(im))

    # 21. Boot Warning starting_Chuuikanki_CO.dds
    rel = r'nativePS\ui\title\Logo\textures\starting_Chuuikanki_CO.dds'
    im = load_clean_rgba(rel)
    d = ImageDraw.Draw(im)
    d.rectangle([140, 250, 884, 740], fill=(235, 235, 235, 255))
    f_warn = ImageFont.truetype(FONT_BOLD, 46)
    f_body = ImageFont.truetype(FONT_BOLD, 24)
    d.text((425, 270), 'NOTICE', font=f_warn, fill=(210, 45, 20, 255))
    notice_lines = [
        'Unauthorized distribution or transmission of this',
        'game software over the internet without permission',
        'from the rights holders, as well as downloading',
        'from unauthorized sources, is prohibited by law.',
        '',
        'Thank you for your understanding and cooperation.',
        '[ English Patch v1.0 - Kamen Rider: Battride War ]',
    ]
    cy = 355
    for ln in notice_lines:
        d.text((168, cy), ln, font=f_body, fill=(75, 75, 75, 255))
        cy += 46
    save_texture_both(rel, fast_encode_dxt5(im))

    # 22. Per-Rider Name Textures (CharacterSelect2, PauseMenu, PauseSpecial)
    rider_names = {
        'ACL': 'ACCEL',
        'AGI': 'AGITO',
        'BIR': 'BIRTH',
        'BLD': 'BLADE',
        'BST': 'BEAST',
        'DCD': 'DECADE',
        'DEN': 'DEN-O',
        'DL1': 'DOWNLOAD 1',
        'DL2': 'DOWNLOAD 2',
        'FAZ': 'FAIZ',
        'FGJ': 'FANG JOKER',
        'FOZ': 'FOURZE',
        'HIB': 'HIBIKI',
        'KAB': 'KABUTO',
        'KIV': 'KIVA',
        'KRW': 'DOUBLE',
        'KUG': 'KUUGA',
        'MTO': 'METEOR',
        'OOO': 'OOO',
        'RYU': 'RYUKI',
        'WIZ': 'WIZARD',
    }

    for code, eng_name in rider_names.items():
        # CharacterSelect2 riderselect<CODE>_CO.dds (256x128, text in (0, 0, 192, 62))
        rel_rs = rf'nativePS\ui\menu\CharacterSelect2\textures\riderselect{code}_CO.dds'
        if os.path.exists(os.path.join(GAME_BASE, rel_rs)):
            im = load_clean_rgba(rel_rs)
            draw_box_text(im, (0, 0, 192, 62), eng_name, STYLE_CYAN, 36, 'left', use_impact=True)
            save_texture_both(rel_rs, fast_encode_dxt5(im))

        # PauseMenu Pausemenu<CODE>_CO.dds (256x256, text in (0, 160, 112, 192))
        rel_pm = rf'nativePS\ui\action\PauseMenu\textures\Pausemenu{code}_CO.dds'
        if os.path.exists(os.path.join(GAME_BASE, rel_pm)):
            im = load_clean_rgba(rel_pm)
            draw_box_text(im, (0, 160, 112, 192), eng_name, STYLE_SILVER, 22, 'left')
            save_texture_both(rel_pm, fast_encode_dxt5(im))

        # PauseSpecial logo<CODE>_CO.dds (512x512, text in (0, 438, 512, 508))
        rel_lg = rf'nativePS\ui\action\PauseSpecial\textures\logo{code}_CO.dds'
        if os.path.exists(os.path.join(GAME_BASE, rel_lg)):
            im = load_clean_rgba(rel_lg)
            draw_box_text(im, (180, 440, 504, 504), eng_name, STYLE_SILVER, 44, 'right', use_impact=True)
            save_texture_both(rel_lg, fast_encode_dxt5(im))

    # 23. Battle HUD: GadgetBlade_CO.dds (消費AP -> AP COST)
    rel = r'nativePS\ui\gadget\GadgetBlade\textures\GadgetBlade_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (256, 64, 348, 96), 'AP COST', STYLE_RED_GLOW, 22, 'left', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 24. Battle HUD: LockOn_CO.dds (ロックオン解除 / ロックオン可能)
    rel = r'nativePS\ui\action\Enemy0HP\textures\LockOn_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (2, 48, 126, 78), 'UNLOCK', STYLE_RED_GLOW, 22, 'center', use_impact=True)
    draw_box_text(im, (2, 80, 126, 112), 'LOCK-ON', STYLE_CYAN, 22, 'center', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 25. Battle Item Popups: cmnmoji00_CO.dds (packed in chr/cmn/effect.fpk)
    rel = r'nativePS\data\chr\cmn\effect\tex\cmnmoji00_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (0, 0, 512, 64), 'HP RECOVERED I', STYLE_CYAN, 44, 'center', use_impact=True)
    draw_box_text(im, (0, 64, 512, 128), 'HP RECOVERED II', STYLE_CYAN, 44, 'center', use_impact=True)
    draw_box_text(im, (0, 128, 512, 192), 'HP RECOVERED MAX', STYLE_CYAN, 44, 'center', use_impact=True)
    draw_box_text(im, (0, 192, 512, 256), 'CLIMAX GAUGE UP', STYLE_ORANGE, 44, 'center', use_impact=True)
    draw_box_text(im, (0, 256, 512, 320), 'CLIMAX GAUGE MAX', STYLE_ORANGE, 44, 'center', use_impact=True)
    draw_box_text(im, (0, 320, 512, 384), 'HP & CLIMAX FULL', STYLE_GOLD, 44, 'center', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 26. ResultBonus BonusParts_CO.dds (animated letter sprites: ボーナスミッション! -> BONUS WIN!)
    rel = r'nativePS\ui\result\ResultBonus\textures\BonusParts_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (70, 0, 188, 120), 'B', STYLE_GOLD, 84, 'center', use_impact=True)
    draw_box_text(im, (258, 0, 342, 86), 'O', STYLE_GOLD, 66, 'center', use_impact=True)
    draw_box_text(im, (344, 0, 432, 86), 'N', STYLE_GOLD, 66, 'center', use_impact=True)
    draw_box_text(im, (434, 0, 518, 86), 'U', STYLE_GOLD, 66, 'center', use_impact=True)
    draw_box_text(im, (522, 0, 608, 86), 'S', STYLE_GOLD, 66, 'center', use_impact=True)
    draw_box_text(im, (616, 0, 688, 86), '', STYLE_GOLD, 66, 'center')
    draw_box_text(im, (258, 92, 344, 174), 'W', STYLE_GOLD, 64, 'center', use_impact=True)
    draw_box_text(im, (350, 92, 426, 174), 'I', STYLE_GOLD, 64, 'center', use_impact=True)
    draw_box_text(im, (432, 92, 520, 174), 'N', STYLE_GOLD, 64, 'center', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))

    # 27. GadgetBirth gadgetbirth_CO.dds (Cell Medal unit 枚 -> M)
    rel = r'nativePS\ui\gadget\GadgetBirth\textures\gadgetbirth_CO.dds'
    im = load_clean_rgba(rel)
    draw_box_text(im, (415, 0, 450, 46), 'M', STYLE_SILVER, 26, 'center', use_impact=True)
    save_texture_both(rel, fast_encode_dxt5(im))


def repack_all_fpks():
    """Rebuild all .fpk archives in nativePS/_fpk that contain any modified .dds files."""
    fpk_root = os.path.join(GAME_BASE, r'nativePS\_fpk')
    compressed_cache = {}  # norm_name -> prs_bytes

    repacked_count = 0
    for dirpath, _, files in os.walk(fpk_root):
        for fn in sorted(files):
            if not fn.lower().endswith('.fpk'):
                continue
            p_game = os.path.join(dirpath, fn)
            rel_fpk = os.path.relpath(p_game, GAME_BASE)
            p_hdd0 = os.path.join(HDD0_BASE, rel_fpk)
            p_upd = os.path.join(UPDATE_BASE, rel_fpk)

            bak_game = p_game + '.bak'
            if not os.path.exists(bak_game):
                shutil.copyfile(p_game, bak_game)

            orig_data = open(bak_game, 'rb').read()
            magic_crc, count, table_off, total_size = struct.unpack('>4I', orig_data[:16])

            # Check if any entry in this FPK was modified
            entries = []
            has_mod = False
            for i in range(count):
                eoff = table_off + i * 0x58
                raw_entry = bytearray(orig_data[eoff : eoff + 0x58])
                name = bytes(raw_entry[:0x40]).split(b'\x00')[0].decode('ascii', errors='ignore')
                crc, data_off, comp_sz, uncomp_sz, f1, f2 = struct.unpack('>6I', raw_entry[0x40:0x58])
                norm_name = name.replace('\\', '/').lower()
                if norm_name in MODIFIED_DDS:
                    has_mod = True
                entries.append((raw_entry, norm_name, data_off, comp_sz, uncomp_sz))

            if not has_mod:
                continue

            # Rebuild FPK
            header_and_table_sz = table_off + count * 0x58
            cur_data_off = (header_and_table_sz + 15) & ~15
            new_table = bytearray()
            new_data_chunks = []

            mod_in_this_fpk = 0
            for raw_entry, norm_name, data_off, comp_sz, uncomp_sz in entries:
                if norm_name in MODIFIED_DDS:
                    dds_bytes = MODIFIED_DDS[norm_name]
                    if norm_name not in compressed_cache:
                        compressed_cache[norm_name] = prs_compress(dds_bytes)
                    chunk = compressed_cache[norm_name]
                    new_comp_sz = len(chunk)
                    new_uncomp_sz = len(dds_bytes)
                    mod_in_this_fpk += 1
                else:
                    chunk = orig_data[data_off : data_off + comp_sz]
                    new_comp_sz = comp_sz
                    new_uncomp_sz = uncomp_sz

                struct.pack_into('>3I', raw_entry, 0x44, cur_data_off, new_comp_sz, new_uncomp_sz)
                new_table.extend(raw_entry)

                pad_len = ((len(chunk) + 15) & ~15) - len(chunk)
                new_data_chunks.append(chunk + (b'\x00' * pad_len))
                cur_data_off += len(chunk) + pad_len

            new_total_size = cur_data_off
            new_hdr = struct.pack('>4I', magic_crc, count, table_off, new_total_size)
            pad_after_table = ((header_and_table_sz + 15) & ~15) - header_and_table_sz
            fpk_bytes = new_hdr + bytes(new_table) + (b'\x00' * pad_after_table) + b''.join(new_data_chunks)

            for target in [p_game, p_hdd0, p_upd]:
                os.makedirs(os.path.dirname(target), exist_ok=True)
                bak = target + '.bak'
                if os.path.exists(target) and not os.path.exists(bak):
                    shutil.copyfile(target, bak)
                with open(target, 'wb') as f:
                    f.write(fpk_bytes)

            repacked_count += 1
            print(f'Repacked {rel_fpk}: {mod_in_this_fpk}/{count} textures updated (size {total_size} -> {new_total_size})')

    print(f'Total FPK archives repacked: {repacked_count}')


if __name__ == '__main__':
    t0 = time.time()
    print('=== Patching UI DDS Textures ===')
    patch_all_textures()
    print(f'Patched {len(MODIFIED_DDS)} unique UI DDS textures in {time.time() - t0:.1f}s.')
    print('\n=== Repacking UI FPK Archives ===')
    repack_all_fpks()
    print(f'All done in {time.time() - t0:.1f}s!')
