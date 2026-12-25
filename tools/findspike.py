"""トゲのすぐ下に、すり抜けられる足場（1マス）＋壁 が重なっている所（5-5 と同じ形）を全ステージから探す"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tests'))
from lib import *
g = boot('dx'); g.cmd('render 0'); a, n = int(sys.argv[1]), int(sys.argv[2])
for k in range(a, 101, n):
    load(g, k); g.wait(20); m = []
    for q in range(8): m += g.peek(0xC86D + q * 512, 512)
    T = lambda r, c: (m[r * 128 + c * 4], m[r * 128 + c * 4 + 1])
    h = [(r, c, '%02x%02x' % T(r + 1, c)) for r in range(1, 27) for c in range(32) if T(r, c)[0] & 0x20 and T(r, c)[0] & 0x1F and T(r + 1, c)[0] & 0x80 == 0 and T(r + 1, c)[0] & 0x1F and T(r + 2, c)[0] & 0xBF == 0x82]
    if h: print('ステージ', k, h, flush=True)
print('終わり', a)
