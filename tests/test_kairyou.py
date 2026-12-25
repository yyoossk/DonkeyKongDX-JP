"""改良機能の試験（修正版だけ）：残り人数・早送り・全100面のやり直し（9-9 は元からポーズできないので除く）
使い方: python3 tests/test_kairyou.py [処理の数=2]"""
import subprocess, sys
from lib import *
def pause(g):
    g.press('S', 4, 60); return g.peek(0xFF8E)[0] == 17
def misc():
    bad = 0; T = {}
    for inf in (0, 1):
        for b in (0, 1):
            g = boot('fix'); load(g, 20); g.wait(60)
            if inf: assert pause(g); g.press('s', 4, 20); g.press('A', 4, 60)
            g.poke(0xDA43, 3); g.poke(0xC711, 1); g.poke(0xC712, 0); g.wait(30); t = 0
            if b: g.down('B')
            while g.peek(0xFF8E)[0] == 16 and t < 900: g.wait(2); t += 2
            n = g.peek(0xDA43)[0]; T[inf, b] = t; ok = n == (3 if inf else 2); bad |= not ok
            print('減らない設定' if inf else 'ふつう', '早送り' if b else '', 'ミスの演出', t, 'コマ 残り 3 ->', n, 'OK' if ok else 'NG'); g.close()
        bad |= not T[inf, 1] * 2 < T[inf, 0]
    return bad
def retry(part, n):
    g = boot('fix'); bad = 0
    for k in range(part, 100, n):                            # 9-9（100）は元からポーズできない
        load(g, k); g.wait(30); g.poke(0xDA43, 5)
        for i in range(20):                                  # 動けるようになるまで待ってポーズ
            if pause(g): break
        g.press('D', 4, 8); g.press('A', 4, 60)
        for i in range(120):
            if playing(g, k) and g.peek(0xC200)[0]: break
            g.press('A', 4, 12)
        ok = playing(g, k) and g.peek(0xDA43)[0] == 5
        if not ok: print('やり直し NG', k, g.peek(0xFF8E, 3), g.peek(0xC829), g.peek(0xDA43), g.pc(), flush=True); bad = 1
    return bad
n = int(sys.argv[1]) if len(sys.argv) == 2 else 2
if len(sys.argv) > 2: sys.exit(retry(int(sys.argv[2]), int(sys.argv[1])) if sys.argv[2] != 'misc' else misc())
P = [subprocess.Popen([sys.executable, __file__, str(n), str(i)]) for i in range(n)] + [subprocess.Popen([sys.executable, __file__, str(n), 'misc'])]
bad = sum(p.wait() != 0 for p in P); print('不合格' if bad else '合格'); sys.exit(bool(bad))
