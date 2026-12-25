"""全101面を呼び出してでたらめに操作し、始まらない面・暴走を探す。画面の一覧も作る
使い方: python3 tests/test_stages.py fix [処理の数=2]   -> build/stages_fix_*.png"""
import random, subprocess, sys
from lib import *
def run(r, part, n):
    g = boot(r); ims = []; bad = 0
    for k in range(part, 101, n):
        if not load(g, k): print('始まらない', k, g.peek(0xFF8E, 3), g.pc()); bad = 1
        ims.append(img(g)); rnd = random.Random(k)
        for i in range(40):
            key = rnd.choice(['R', 'L', 'U', 'D', 'RA', 'LA', 'A', 'B', 'DA', 'RB', 'LB', 'UB'])
            g.down(key); g.wait(rnd.choice([4, 8, 16, 24])); g.up(key); g.wait(2)
        ims.append(img(g)); sp = int(g.pc().split('sp=')[1], 16)
        if sp < 0xDF00: print('スタックがおかしい', k, g.pc()); bad = 1
    sheet(ims, 10, B + 'stages_%s_%d.png' % (r, part)); return bad
r = sys.argv[1] if len(sys.argv) > 1 else 'fix'; n = int(sys.argv[2]) if len(sys.argv) > 2 else 2
if len(sys.argv) > 3: sys.exit(run(r, int(sys.argv[3]), n))
P = [subprocess.Popen([sys.executable, __file__, r, str(n), str(i)]) for i in range(n)]
bad = sum(p.wait() != 0 for p in P); print('不合格' if bad else '合格（101面）'); sys.exit(bool(bad))
