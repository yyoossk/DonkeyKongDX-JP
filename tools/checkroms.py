"""roms/ のROMが正しいか CRC32 で確かめる"""
import os, sys, zlib
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'roms')
bad = 0
for n, c in (('v0.gb', 0xEDAB3378), ('v1.gb', 0xF777A5D8), ('dx.gbc', 0xF6D88EE0)):
    p = os.path.join(R, n)
    if not os.path.exists(p): print('ありません:', 'roms/' + n); bad = 1; continue
    k = zlib.crc32(open(p, 'rb').read())
    if k != c: print('違うROMです: roms/%s CRC32 %08X（正しくは %08X）' % (n, k, c)); bad = 1
sys.exit(bad)
