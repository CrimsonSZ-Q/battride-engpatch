import struct

def check_fpk(path):
    with open(path, 'rb') as f:
        data = f.read()
    magic = data[:4]
    entry_count = struct.unpack('>I', data[4:8])[0]
    print(f"{path}: magic={magic}, entries={entry_count}")
    pos = 8
    for i in range(entry_count):
        name_bytes = data[pos:pos+0x20].split(b'\x00')[0]
        pos += 0x20
        offset, size, comp_size = struct.unpack('>III', data[pos:pos+12])
        pos += 12
        name = name_bytes.decode('latin1', errors='replace')
        print(f"  [{i}] {name} off=0x{offset:x} sz={size} comp={comp_size}")

check_fpk(r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\_fpk\drama.fpk')
check_fpk(r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\_fpk\seq.fpk')
check_fpk(r'D:\Game\Emulator\RPCS3\dev_hdd0\game\BLJS10219\USRDIR\nativePS\_fpk\ui\menu\GalleryData2.fpk')
