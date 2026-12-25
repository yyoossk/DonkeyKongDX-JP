"""未知のフリーズ・セーブ破損を探す：ランダムなステージで激しく操作し続ける
使い方: python3 tests/fuzz.py fix 種 分数   （止まった・暴走した・セーブが変わったら、その直前のステートと操作を build/ に残す）"""
import random, sys, time
from lib import *
r, seed, mins = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
rnd = random.Random(seed); g = boot(r); g.cmd('render 0'); end = time.time() + mins * 60; runs = bad = fr = 0
def sram(): g.poke(0, 0x0A); q = g.peek(0xBFBE, 28) + g.peek(0xBE2A, 2); g.poke(0, 0); return q
MOVE = ['R', 'L', 'RA', 'LA', 'U', 'D', 'A', 'B', 'RB', 'LB', 'DR', 'DL', 'DA', 'UA', 'UB', 'DB', 'RAB', 'LAB']
while time.time() < end:
    k = rnd.randrange(101)
    if not load(g, k): print('始まらない', k, g.peek(0xFF8E, 3), g.pc(), flush=True); g.close(); g = boot(r); g.cmd('render 0'); continue
    st = B + 'fuzz_%s_%d.state' % (r, seed); g.save_state(st); s0 = sram(); log = []; runs += 1; why = None
    side = rnd.choice('RL')
    for i in range(170):
        if not playing(g, k): break
        if rnd.random() < .06: side = 'L' if side == 'R' else 'R'
        key = rnd.choice(MOVE) if rnd.random() < .55 else side + rnd.choice(['', 'A', 'A', 'B'])
        n, w = rnd.choice([1, 2, 3, 6, 12, 24, 40]), rnd.choice([0, 1, 2, 4]); log.append((key, n, w))
        c0 = g.peek(0xFF95)[0]; g.down(key); g.wait(n); g.up(key); g.wait(w + 1); fr += n + w + 1
        p = g.pc(); pc = int(p[3:7], 16); sp = int(p.split('sp=')[1], 16)
        if sp < 0xDF00 or 0x8000 <= pc < 0xFF80: why = '暴走'
        if g.peek(0xDD1F)[0] > 4 or g.peek(0xDD1A)[0] > 8: why = '状態の値が範囲外'
        if g.peek(0xFF95)[0] == c0 and n + w + 1 < 200:
            g.wait(30)
            if g.peek(0xFF95)[0] == c0 and g.peek(0xFF8E)[0] == 16: g.wait(120); why = '停止' if g.peek(0xFF95)[0] == c0 else why
        if why: break
    if not why and playing(g, k) and sram() != s0: why = 'セーブが変わった'
    if why:
        bad += 1; print(why, 'ステージ', k, 'DD1A', g.peek(0xDD1A), 'DD1F', g.peek(0xDD1F), 'DD18', g.peek(0xDD18), g.pc(), '操作', log[-6:], flush=True)
        os.replace(st, B + 'fuzz_%s_%d_%d.state' % (r, seed, bad)); open(B + 'fuzz_%s_%d_%d.txt' % (r, seed, bad), 'w').write(repr((k, log))); g.close(); g = boot(r); g.cmd('render 0')
print(r, '種', seed, '回数', runs, '時間にすると', round(fr / 3600), '分ぶん 見つかった', bad)
