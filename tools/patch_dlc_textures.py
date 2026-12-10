import os
import sys
import shutil
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.patch_textures import fast_encode_dxt5, draw_box_text, STYLE_CYAN, STYLE_SILVER

UPDATE_DIR = r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR"
HDD0_DIR   = r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR"
GAME_DIR   = r"extracted_game\PS3_GAME\USRDIR"

def save_to_all(rel_path: str, dds_bytes: bytes):
    for base in [UPDATE_DIR, HDD0_DIR, GAME_DIR]:
        target = os.path.join(base, rel_path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        bak = target + ".bak"
        if os.path.exists(target) and not os.path.exists(bak):
            shutil.copyfile(target, bak)
        with open(target, "wb") as f:
            f.write(dds_bytes)
    print(f"[OK] Patched & synced: {rel_path}")

def load_or_backup(target_path: str) -> Image.Image:
    bak = target_path + ".bak"
    if os.path.exists(target_path) and not os.path.exists(bak):
        shutil.copyfile(target_path, bak)
    src = bak if os.path.exists(bak) else target_path
    return Image.open(src).convert("RGBA")

def patch_dlc_ui_textures():
    print("=== Patching DLC UI Textures ===")

    # 1. riderselectDL1_CO.dds -> BEAST HYPER
    rel1 = r"nativePS\ui\dlc\CharacterSelect2\textures\riderselectDL1_CO.dds"
    im1 = load_or_backup(os.path.join(UPDATE_DIR, rel1))
    draw_box_text(im1, (0, 0, 192, 62), "BEAST HYPER", STYLE_CYAN, 32, "left", use_impact=True)
    save_to_all(rel1, fast_encode_dxt5(im1))

    # 2. riderselectDL2_CO.dds -> INFINITY STYLE
    rel2 = r"nativePS\ui\dlc\CharacterSelect2\textures\riderselectDL2_CO.dds"
    im2 = load_or_backup(os.path.join(UPDATE_DIR, rel2))
    draw_box_text(im2, (0, 0, 192, 62), "INFINITY STYLE", STYLE_CYAN, 30, "left", use_impact=True)
    save_to_all(rel2, fast_encode_dxt5(im2))

    # 3. PausemenuBSP_CO.dds -> BEAST HYPER
    rel_pm_bsp = r"nativePS\ui\dlc\PauseMenu\textures\PausemenuBSP_CO.dds"
    im_bsp = load_or_backup(os.path.join(UPDATE_DIR, rel_pm_bsp))
    draw_box_text(im_bsp, (0, 160, 112, 192), "BEAST HYPER", STYLE_SILVER, 22, "left")
    save_to_all(rel_pm_bsp, fast_encode_dxt5(im_bsp))

    # 4. PausemenuWII_CO.dds -> WIZARD INFINITY
    rel_pm_wii = r"nativePS\ui\dlc\PauseMenu\textures\PausemenuWII_CO.dds"
    im_wii = load_or_backup(os.path.join(UPDATE_DIR, rel_pm_wii))
    draw_box_text(im_wii, (0, 160, 112, 192), "WIZARD INFINITY", STYLE_SILVER, 20, "left")
    save_to_all(rel_pm_wii, fast_encode_dxt5(im_wii))

    # 5. logoBSP_CO.dds -> BEAST HYPER
    rel_lg_bsp = r"nativePS\ui\dlc\PauseSpecial\textures\logoBSP_CO.dds"
    im_lg_bsp = load_or_backup(os.path.join(UPDATE_DIR, rel_lg_bsp))
    draw_box_text(im_lg_bsp, (180, 440, 504, 504), "BEAST HYPER", STYLE_SILVER, 44, "right", use_impact=True)
    save_to_all(rel_lg_bsp, fast_encode_dxt5(im_lg_bsp))

    # 6. logoWII_CO.dds -> WIZARD INFINITY
    rel_lg_wii = r"nativePS\ui\dlc\PauseSpecial\textures\logoWII_CO.dds"
    im_lg_wii = load_or_backup(os.path.join(UPDATE_DIR, rel_lg_wii))
    draw_box_text(im_lg_wii, (180, 440, 504, 504), "WIZARD INFINITY", STYLE_SILVER, 40, "right", use_impact=True)
    save_to_all(rel_lg_wii, fast_encode_dxt5(im_lg_wii))

    # 7. ParameterBSP_CO.dds and ParameterWII_CO.dds (ChallengeMenu & ResultChallenge2)
    param_files = [
        r"nativePS\ui\dlc\ChallengeMenu\textures\ParameterBSP_CO.dds",
        r"nativePS\ui\dlc\ChallengeMenu\textures\ParameterWII_CO.dds",
        r"nativePS\ui\dlc\ResultChallenge2\textures\ParameterBSP_CO.dds",
        r"nativePS\ui\dlc\ResultChallenge2\textures\ParameterWII_CO.dds",
    ]
    for rel_param in param_files:
        im_p = load_or_backup(os.path.join(UPDATE_DIR, rel_param))
        draw_box_text(im_p, (0, 0, 72, 32), "HP", STYLE_SILVER, 20, "left")
        draw_box_text(im_p, (0, 32, 72, 64), "SP", STYLE_SILVER, 20, "left")
        draw_box_text(im_p, (0, 64, 72, 96), "ATK", STYLE_SILVER, 20, "left")
        draw_box_text(im_p, (0, 96, 72, 128), "DEF", STYLE_SILVER, 20, "left")
        draw_box_text(im_p, (0, 128, 72, 160), "EXP", STYLE_SILVER, 20, "left")
        save_to_all(rel_param, fast_encode_dxt5(im_p))

    # 8. Copy repacked GalleryData2.fpk to update directory
    src_fpk = os.path.join(GAME_DIR, r"nativePS\_fpk\ui\menu\GalleryData2.fpk")
    dst_fpk = os.path.join(UPDATE_DIR, r"nativePS\_fpk\ui\menu\GalleryData2.fpk")
    bak_fpk = dst_fpk + ".bak"
    if os.path.exists(dst_fpk) and not os.path.exists(bak_fpk):
        shutil.copyfile(dst_fpk, bak_fpk)
    shutil.copyfile(src_fpk, dst_fpk)
    print(f"[OK] Repacked GalleryData2.fpk copied to update: {dst_fpk}")

if __name__ == "__main__":
    patch_dlc_ui_textures()
