"""2つのROMの違いを、バンク:アドレスで一覧にする
使い方: python3 tools/romdiff.py roms/dx.gbc build/fix.gbc [つなげる間隔=4]"""
import sys
from collections import Counter
a, b = (open(p, 'rb').read() for p in sys.argv[1:3]); gap = int(sys.argv[3]) if len(sys.argv) > 3 else 4
D = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]; R = []
for i in D:
    if R and i - R[-1][1] < gap: R[-1][1] = i
    else: R.append([i, i])
f = lambda o: '%02X:%04X' % (o >> 14, o & 0x3FFF | (0x4000 if o >> 14 else 0))
for s, e in R: print(f(s), e - s + 1, a[s:e + 1][:16].hex(), '->', b[s:e + 1][:16].hex())
print('違うバイト', len(D), 'バンクごと', {'%02X' % k: v for k, v in sorted(Counter(i >> 14 for i in D).items())})
