"""画面外クリア（7-12・8-16 ほか）と 5-5 のトゲ抜けの試験： python3 tests/test_oob.py dx（起きる） / fix（合格になる）"""
import sys
from lib import *
r = sys.argv[1]; g = boot(r); g.cmd('render 0'); ng = 0; S = B + 'oob_%s.state' % r
def pos(y, x):
    for a, v in ((0xC203, y), (0xC204, 0), (0xC207, x), (0xC205, 0), (0xC206, 0), (0xC209, 0), (0xC20A, 0)): g.poke(a, v)
# 1) 画面の上の作業場所（30・31 行目）に「出口」の値が残っているとき、そこへ出る
for k in (75, 91, 20, 50):
    load(g, k); g.wait(60); g.save_state(S); hit = []
    for sub in (0x10, 0x18, 0x26, 0x2A, 0x2E):
        for y in list(range(0xE0, 0x100, 4)) + [0, 4]:
            g.load_state(S); g.wait(1)
            for i in range(4):
                for row in (30, 31):
                    for c in range(9, 13): g.poke(0xC86D + row * 128 + c * 4, 0x0B); g.poke(0xC86D + row * 128 + c * 4 + 1, sub)
                pos(y, 88); g.poke(0xDD1A, 0); g.poke(0xDD18, 0); g.wait(1)
                if g.peek(0xFF90)[0] > 0x0C: hit.append((hex(sub), hex(y), hex(g.peek(0xFF90)[0]))); break
    ng += len(hit) > 0; print('ステージ', k, '画面外でクリア', len(hit), hit[:4], flush=True)
# 2) 5-5 のトゲの下を、しゃがんで両側から通る
load(g, 48); g.wait(30); g.save_state(S); th = []
for x, key in ((90, 'DR'), (86, 'DR'), (112, 'DL'), (118, 'DL')):
    for y in range(80, 98, 2):
        g.load_state(S); g.down(key); pos(y, x); g.wait(90); g.up(key); e = g.peek(0xC207)[0]
        if g.peek(0xFF90)[0] < 0x0C and (e > 116 if x < 100 else e < 92): th.append((x, y, e))
ng += len(th) > 0; print('5-5 トゲ抜け', len(th), th[:6])
print(r, '合格' if not ng else '不具合 %d' % ng)
