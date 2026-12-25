"""元ロムのバグ6つの再現試験。DX では起き、修正版では起きないことを確かめる
使い方: python3 tests/test_bugs.py        （dx と fix を同時に動かして比べる）"""
import os, subprocess, sys
from lib import *
def run(r):
    out = {}
    g = boot(r); load(g, 4); g.wait(40); S = B + 'bugs_%s.state' % r; g.save_state(S)
    AIR = (24, 32)                                                 # 1-1 の足場のない場所（X, Y）
    def hold(n):
        m = 0
        for i in range(n):
            g.poke(0xC203, AIR[1]); g.poke(0xC207, AIR[0]); g.wait(1); m = max(m, g.peek(0xDD1F)[0])
        return m
    # 1 無限落下：落下の段階が 3 を超えるか
    out['1 無限落下'] = hold(900) > 3
    # 2 バック宙中につかむ：長く落ちても手放さないか
    g.load_state(S); q = g.peek(0xC200 + 31 * 32, 8)
    for f in range(3): g.poke(0xC203, q[3] - 10); g.poke(0xC207, q[7]); g.wait(1)
    g.poke(0xFF92, g.peek(0xFF92)[0] | 0x20)
    g.down('B'); g.wait(3); g.up('B'); g.wait(60)
    assert g.peek(0xDD18)[0] == 3, 'つかめていない'
    hold(60); out['2 バック宙中のつかみ'] = g.peek(0xDD18)[0] == 3
    # 3 空中ジャンプ：連続ジャンプの待ち（段階1と3）で、落ちている間に A が効くか
    air = []; ground = []
    for st in (1, 3):
        for a in (0, 1):
            g.load_state(S)
            if a: hold(12)
            g.poke(0xDD18, 9); g.poke(0xC213, st); g.poke(0xC20C, 8); g.wait(1); y = g.peek(0xC203)[0]
            g.down('A'); g.wait(3); g.up('A'); g.wait(6); (air if a else ground).append(g.peek(0xC203)[0] < y)
    out['3 空中ジャンプ'] = any(air); assert all(ground), '地上の連続ジャンプができない'
    g.close(); os.remove(S)
    # 4 開始ステージ選択：到達していない番号がセーブに書かれるか
    log = B + 'watch_%s.log' % r; os.environ['GBWATCHLOG'] = log
    def put(g, cur, prog):
        g.poke(0, 0x0A); g.poke(0xBFBE, 0); g.poke(0xBFBF, 1)
        for i, v in enumerate([5, 0, cur & 15, cur >> 4, prog & 15, prog >> 4, 0, 0]): g.poke(0xBFC0 + i, v)
        g.poke(0, 0)
    g = GR(path(r)); files(g); over = False
    for prog, cur, key, want in ((5, 4, 'U', 5), (5, 5, 'U', 0), (5, 5, 'D', 4), (16, 15, 'U', 16), (16, 16, 'U', 0),
                                 (16, 16, 'D', 15), (24, 24, 'U', 0), (24, 24, 'D', 23)):
        put(g, cur, prog); g.wait(5); n = len(open(log).readlines()) if os.path.exists(log) else 0
        g.cmd('watch bfc2 1'); g.press(key, 4, 50); g.cmd('wflush'); g.poke(0, 0x0A); v = g.peek(0xBFC2, 2); g.poke(0, 0)
        if r == 'dx': assert (v[0] & 15) | (v[1] & 15) << 4 == want, ('選択の結果が違う', prog, cur, key, v)
        for l in open(log).readlines()[n:]:
            f = l.split()
            if len(f) == 4 and f[0] == 'bfc2' and int(f[1], 16) > prog: over = True
    out['4 未到達の番号を保存'] = over; g.close(); os.remove(log)
    # 5 壊れた開始番号：31 を読みこんだとき、最初のステージ以外へ飛ぶか
    g = GR(path(r)); files(g); put(g, 31, 31); g.press('A', 4, 400); out['5 壊れた開始番号'] = g.peek(0xC85C, 2) != [0, 0]; g.close()
    # 6 新品のセーブ：最初の4面を終える前に SAVE+END すると、次の起動で消えるか
    sav = B + 'fresh_%s.sav' % r
    g = boot(r); load(g, 20); g.wait(60); g.press('S', 4, 60)
    for i in range(2 if r == 'fix' else 1): g.press('D', 4, 10)
    g.press('A', 4, 200); g.bsave(sav); g.close()
    g = GR(path(r), sav=sav); files(g); g.poke(0, 0x0A); out['6 新品のセーブが消える'] = not g.peek(0xBFBF)[0] & 1; g.close(); os.remove(sav)
    return out
if len(sys.argv) > 1:
    for k, v in run(sys.argv[1]).items(): print('%s\t%d' % (k, v))
else:
    P = {r: subprocess.Popen([sys.executable, __file__, r], stdout=subprocess.PIPE, text=True) for r in ('dx', 'fix')}
    R = {r: dict(l.split('\t') for l in p.communicate()[0].splitlines()) for r, p in P.items()}
    ok = len(R['dx']) == len(R['fix']) == 6
    for k in R['fix']:
        a, b = R['dx'].get(k) == '1', R['fix'][k] == '1'; ok &= a and not b
        print(k, '| DX:', 'バグが起きる' if a else '起きない', '| 修正版:', 'バグが起きる' if b else '直っている')
    print('合格' if ok else '不合格'); sys.exit(not ok)
