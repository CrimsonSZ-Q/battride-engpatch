import os
import shutil

SRC = r"extracted_game\PS3_GAME\USRDIR\nativePS\string"
TARGETS = [
    r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219DATA\USRDIR\nativePS\string",
    r"D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\string"
]

print("=== Syncing all translated .sta files ===")
count = 0
for root, dirs, files in os.walk(SRC):
    for f in files:
        if f.endswith('.sta') and not f.endswith('.bak'):
            src_file = os.path.join(root, f)
            rel = os.path.relpath(src_file, SRC)
            for dst_base in TARGETS:
                dst_file = os.path.join(dst_base, rel)
                os.makedirs(os.path.dirname(dst_file), exist_ok=True)
                shutil.copyfile(src_file, dst_file)
            count += 1

print(f"Successfully synced {count} .sta files to both BLJS10219DATA and BLJS10219!")
