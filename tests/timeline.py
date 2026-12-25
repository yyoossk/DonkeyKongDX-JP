"""面をクリアしてから次の面までの、場面の番号と長さ（コマ）を記録する（演出や早送りを調べる）
使い方: python3 tests/timeline.py fix 7 [B]   B を付けると押し続ける -> build/timeline.png"""
import sys
from lib import *
r, k = sys.argv[1], int(sys.argv[2]); g = boot(r); load(g, k); g.wait(40)
if len(sys.argv) > 3: g.down('B')
M = sum([g.peek(0xC86D + i * 256, 256) for i in range(14)], [])
c = [(i // 128, i % 128 // 4) for i in range(0, len(M), 4) if M[i] == 6]                    # 出口のマス
if not c: sys.exit('出口が見つからない面です（別の面で試す）')
row, col = c[0]; low = max(y for y, x in c if x == col and y - row < 4)
for f in range(8):                                                                           # カギを持って出口に立たせる
    if g.peek(0xFF90)[0] > 12: break
    g.poke(0xC203, (low + 1) * 8 - 8 + f % 4); g.poke(0xC207, col * 8 + 4); g.poke(0xDD1A, 0); g.poke(0xFF92, g.peek(0xFF92)[0] | 1); g.wait(3)
last = None; t = t0 = 0; ims = []
while t < 14000:
    s = g.peek(0xFF8E, 3); n = 'プレイ中' if s[0] == 16 and 3 <= s[2] <= 10 else '%d-%02X' % (s[0], s[2])
    if n != last:
        if last: print(last, t - t0, 'コマ')
        last = n; t0 = t
    if len(ims) < 80 and t % 120 == 0: ims.append(img(g))
    if n == 'プレイ中' and t - t0 > 60: break
    if t - t0 > 1300: g.press('A', 4, 4); t += 8
    g.wait(2); t += 2
print('合計', t, 'コマ ステージ', g.peek(0xC829)[0], '残り', g.peek(0xDA43)[0]); sheet(ims, 10, B + 'timeline.png')
