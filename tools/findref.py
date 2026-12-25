"""ROMの中で、あるアドレスを使っている命令らしい所と、バンクの空きを探す
使い方: python3 tools/findref.py roms/dx.gbc DA43 C85C ...   （アドレスなしなら空きの一覧）"""
import re, sys
b = open(sys.argv[1], 'rb').read()
f = lambda o: '%02X:%04X' % (o >> 14, o & 0x3FFF | (0x4000 if o >> 14 else 0))
for x in sys.argv[2:]:
    a = int(x, 16); p = bytes([a & 255, a >> 8])
    print(x, [f(m.start() - 1) + {0xEA: ' 書く', 0xFA: ' 読む'}.get(b[m.start() - 1], ' 番地') for m in re.finditer(re.escape(p), b) if b[m.start() - 1] in (0x01, 0x11, 0x21, 0xEA, 0xFA)])
if len(sys.argv) == 2:
    for k in range(len(b) >> 14):
        r = [(f((k << 14) + m.start()), len(m[0])) for m in re.finditer(rb'\xff{64,}|\x00{64,}', b[k << 14:(k + 1) << 14])]
        if r: print('%02X' % k, r)
