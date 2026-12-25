"""処理時間が同じ2つのROM（直しを無効にした対照用など）に同じ操作をして、動きが同じか全ステージで比べる： python3 tests/same.py build/taisho.gbc fix 始め 間隔（同じROMどうしでも操作のタイミングで数面は違いが出る。対照どうしの数と比べて見る）"""
import random, sys
from lib import *
A, C = boot(sys.argv[1]), boot(sys.argv[2]); a, n = int(sys.argv[3]), int(sys.argv[4]); ng = 0
for g in (A, C): g.cmd('render 0')
def st(g): return g.peek(0xFF90) + g.peek(0xC201, 10) + g.peek(0xDD17, 3) + g.peek(0xDA41, 3) + g.peek(0xC711, 2)
for k in range(a, 101, n):
    load(A, k); A.wait(30); f = B + 'same%d.state' % a; A.save_state(f); A.load_state(f); C.load_state(f)   # まったく同じ状態から始める
    rnd = random.Random(k); side = 'R'; bad = None
    for i in range(120):
        if rnd.random() < .1: side = 'L' if side == 'R' else 'R'
        key = side + rnd.choice(['', 'A', '', 'B', 'A']) if rnd.random() < .7 else rnd.choice(['U', 'D', 'DR', 'UA', 'A', 'B']); w = rnd.choice([4, 8, 16, 30])
        for g in (A, C): g.down(key); g.wait(w); g.up(key); g.wait(1)
        s, t = st(A), st(C)
        if s != t: bad = (i, key, s, t); break
        if s[0] > 0x0B: break
    ng += bad is not None
    if bad: print('違い', k, bad, flush=True)
print('終わり', a, '違い', ng)
