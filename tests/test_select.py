"""1面ごとの選択の試験：全101面を選んで始められるか。番号の表示の一覧も作る（約10分）
使い方: python3 tests/test_select.py [処理の数=2]   -> build/select_*.png"""
import subprocess, sys
from lib import *
def put(g, k):                                               # 全部到達ずみで、ステージ k を選んだセーブ
    cur = min(k // 4, 24); g.poke(0, 0x0A); g.poke(0xBFBE, 0); g.poke(0xBFBF, 1)
    for i, x in enumerate([5, 0, cur & 15, cur >> 4, 8, 1, 0, 0]): g.poke(0xBFC0 + i, x)
    g.poke(0xA4C0, k); g.poke(0xA4C1, 100)
    z = sum(x & 15 for i in range(4) for x in g.peek(0xA000 + 100 * i, 100)) & 255; g.poke(0xBE2A, z & 15); g.poke(0xBE2B, z >> 4)
    g.poke(0xBFD8, 2); g.poke(0xBFD9, 7); s = sum(x & 15 for x in g.peek(0xBFC0, 26)) & 255
    g.poke(0xBFDA, s & 15); g.poke(0xBFDB, s >> 4); g.poke(0, 0)
def run(part, n):
    ims = []; bad = 0; sav = B + 'select%d.sav' % part
    for k in range(part, 101, n):
        g = GR(path('fix')); files(g); put(g, k); g.bsave(sav); g.close()
        g = GR(path('fix'), sav=sav); files(g); ims.append(img(g)); g.press('A', 4, 300)
        for i in range(150):
            ok = g.peek(0xFF8E)[0] == 16 and g.peek(0xC829)[0] == k and g.peek(0xFF90)[0] >= 1
            if ok: break
            g.press('A', 4, 20)
        if not ok: print('NG', k, g.peek(0xFF8E, 3), g.peek(0xC829), g.pc(), flush=True); bad = 1
        g.close()
    os.remove(sav); sheet(ims, 10, B + 'select_%d.png' % part); return bad
n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
if len(sys.argv) > 2: sys.exit(run(int(sys.argv[2]), n))
P = [subprocess.Popen([sys.executable, __file__, str(n), str(i)]) for i in range(n)]
bad = sum(p.wait() != 0 for p in P); print('不合格' if bad else '合格（101面）'); sys.exit(bool(bad))
