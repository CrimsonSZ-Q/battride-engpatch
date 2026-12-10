# Kamen Rider: Battride War — English Translation Patch (`BLJS10219` v01.02)

English translation mod and toolchain for **Kamen Rider: Battride War — Premium TV Sound Edition** (`BLJS10219`, Update `v01.02`) on **RPCS3** and **PlayStation 3 (CFW / PS3HEN)**.

> **Disclaimer:** This repository contains **only** translation scripts and text JSON files. No copyrighted game binaries, ISOs, or original Sony/Bandai Namco assets are included in the source tree. You must own and dump your own copy of the game and install the official `v01.02` update.

---

## What Is Translated
- **502 `.sta` text archives** (`14,000+` strings): Story / Chronicle mode, Mission objectives, Rider Road, Character Info, Skills, Figures, Forms, Shop dialogs, Battle subtitles & Drama lines, Tutorials, Hints, Unlock notifications, and `v01.02` DLC content (Wizard Infinity Style & Beast Hyper).
- **Blade Rouse Cards & Rider Terms**: Official Kamen Rider Wiki naming (`Slash Lizard`, `Beat Lion`, `Tackle Boar`, `Kick Locust`, `Thunder Deer`, `Metal Trilobite`, `Lightning Slash/Blast/Sonic`, `Jack Form`, Birth CLAWs, Decade cards, Imagin names).
- **106 UI `.dds` textures & 15 repacked UI `.fpk` archives**: Main Menu, Preparation Menu, Pause Menu, Character Select, Options, Shop, Gallery, Results, and Notice screen (compressed with Eighting Big-Endian PRS).
- **`EBOOT.BIN` (`v01.02`)**: System prompts, mission confirmation dialogs, in-battle Form HUD labels, Result screen units (`Damage`, `Kills`, `Hits`), and menu footer descriptions.

---

## Installation (Pre-built Release)

> **Requirement:** Install the official **`BLJS10219` v01.02** game update first before installing this patch.

Download the latest release package from the **[Releases](https://github.com/CrimsonSZ-Q/battride-engpatch/releases)** page:

### Method 1: Loose Mod `.zip` (RPCS3 / PS3 FTP / multiMAN)
1. Extract `KamenRiderBattrideWar_BLJS10219_v01.02_EN_Mod.zip`.
2. Copy the `dev_hdd0/game/BLJS10219/` folder and overwrite into your RPCS3 or PS3 `/dev_hdd0/game/BLJS10219/` directory.
   - `USRDIR/EBOOT.BIN` is packaged as a **Debug FSELF (`0x8000`)** compatible with both RPCS3 and PS3 CFW/HEN.
   - An unencrypted ELF fallback is also provided in `optional_rpcs3_raw_elf/EBOOT.BIN` for emulator use if needed.
3. Launch the game.

### Method 2: `.pkg` Installer (RPCS3 & PS3 CFW / PS3HEN)
- **RPCS3**: Drag and drop the `.pkg` file onto the RPCS3 window (or `File` -> `Install Packages/Raps/Edats`), then boot the game.
- **PS3 (CFW / PS3HEN)**:
  1. Enable HEN (for PS3HEN users).
  2. Copy the `.pkg` file to the root of a `FAT32` USB drive.
  3. On XMB: `Package Manager` -> `Install Package Files` -> `Standard`, then install.

---

## Building From Source

### Requirements
- Python 3.10+ (`pip install pillow numpy`)
- Extracted `BLJS10219` base game (`extracted_game/PS3_GAME/USRDIR/`)
- Installed `BLJS10219` `v01.02` update in RPCS3 (`dev_hdd0/game/BLJS10219/USRDIR/`) with `EBOOT.elf` decrypted via RPCS3 (`Utilities` -> `Decrypt PS3 Binaries`)

### Key Scripts (`tools/`)
| Script | Purpose |
| :--- | :--- |
| `tools/sta_tool.py` | Unpack and repack `.sta` string archives |
| `tools/fix_text_overflow.py` | Tag-aware word wrapping & skill name compaction, compiles all `.sta` files |
| `tools/fix_remaining_names_and_cards.py` | Applies official Rouse Card / Rider names and patches `EBOOT.elf` / `EBOOT.BIN` |
| `tools/patch_textures.py` | Patches UI `.dds` textures (DXT5) and repacks `.fpk` archives (Eighting Big-Endian PRS) |
| `tools/patch_dlc_strings.py` | Translates `v01.02` DLC `.sta` files |
| `tools/patch_dlc_textures.py` | Patches `v01.02` DLC UI `.dds` textures |
| `tools/build_mod_release.py` | Wraps `EBOOT.elf` into Debug FSELF (`0x8000`) and builds `.pkg` + `.zip` release packages |

---

## Credits
- Translation, texture patching, PRS repacker, FSELF/PKG builder: **CrimsonSZ-Q**
- Reference terminology: [Kamen Rider Wiki](https://kamenrider.fandom.com/)
