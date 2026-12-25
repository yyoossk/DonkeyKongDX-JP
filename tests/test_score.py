"""得点の表示と上限の試験： python3 tests/test_score.py dx（不具合が出る） / fix（合格になる）"""
import sys
from lib import *
r = sys.argv[1]; g = boot(r); load(g, 20); g.wait(60); st = B + 'score.state'; g.save_state(st); ng = 0; ims = []
def digits(): return ''.join(str(x - 1) if 1 <= x <= 10 else '?' for x in g.peek(0xD847, 5))   # 書きこみ予約の数字
def shown(): return ''.join(str(x - 1) if 1 <= x <= 10 else '?' for x in g.vpeek(0, 0x9C08, 5))
def paused(v):    # 得点を書いてポーズすると、画面の得点が書き直される。見た目も確かめる
    g.load_state(st); g.wait(1); g.poke(0xDA41, v & 255); g.poke(0xDA42, v >> 8)
    g.press('S', 4, 60); ims.append(img(g)); t = shown(); g.press('S', 4, 60); return t
def call(ad, a):   # ad を a つきで呼ぶ小さな命令を WRAM に置いて実行
    g.pokes(0xDF00 - 0x40, [0x3E, a, 0xCD, ad & 255, ad >> 8, 0xC9]); g.cmd('call %x' % (0x70000 + 0xDF00 - 0x40)); g.wait(3)
def put(v): g.load_state(st); g.wait(1); g.poke(0xDA41, v & 255); g.poke(0xDA42, v >> 8)
for v in (0, 1, 9999, 10000, 32767, 32768, 42767, 42768, 45000, 50000, 60000, 65534):
    w = '%05d' % (v + 1); put(v); call(0x0E29, 1); s = digits(); t = paused(v + 1); ok = s == t == w; ng += not ok
    print(v, '+1 -> 加算', s, '画面', t, 'OK' if ok else 'NG')
for v, a in ((65535, 1), (65500, 200), (65535, 255)):
    put(v); call(0x0E29, a); s = digits(); ng += s != '65535'; print('上限', v, '+', a, '->', s, 'OK' if s == '65535' else 'NG')
sheet(ims, 4, B + 'score_%s.png' % r); print(r, '合格' if not ng else '不具合 %d' % ng)
