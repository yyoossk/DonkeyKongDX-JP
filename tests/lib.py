"""試験の共通部分：起動・ステージ呼び出し・画面写真"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'sameboy-harness', 'python'))
from gr import GR
from PIL import Image
B = os.path.join(ROOT, 'build', '')
ROM = {'v0': 'roms/v0.gb', 'v1': 'roms/v1.gb', 'dx': 'roms/dx.gbc', 'fix': 'build/fix.gbc'}
def path(r): return os.path.join(ROOT, ROM.get(r, r))
_b = open(path('v1'), 'rb').read(); _o = 12 * 0x4000 + 0xF97      # 進行の台本（種類, 番号）
Q = [(_b[_o + 2 * i], _b[_o + 2 * i + 1]) for i in range(330)]
IDX = {x[1]: i for i, x in enumerate(Q) if x[0] == 1}              # ステージ番号 -> 台本の位置
def files(g):
    g.wait(900); g.press('S', 4, 200)                              # セーブ選択画面まで
def boot(r):
    g = GR(path(r)); files(g); g.press('A', 4, 60)
    for i in range(60):
        g.wait(30)
        if g.peek(0xFF8E)[0] == 0x10 and g.peek(0xFF90)[0] == 0x0C: break
    g.wait(30); return g
def playing(g, k):
    s = g.peek(0xFF8E, 3)
    return s[0] == 0x10 and 3 <= s[2] <= 12 and g.peek(0xC829)[0] == k
def load(g, k):
    """ステージ k（0〜100）を呼び出す。始まれば True"""
    i = IDX[k]
    while i > 0 and Q[i][0] != 2: i -= 1
    for a, v in ((0xDA43, 5), (0xC85C, i & 255), (0xC85D, i >> 8), (0xC70F, 0), (0xFF90, 0), (0xFF8E, 0x14)): g.poke(a, v)
    g.wait(48)
    for t in range(200):
        if playing(g, k): return True
        s = g.peek(0xFF8E, 3)
        if s[0] == 0x14 and (s[2] in (1, 10, 17) or t > 60): g.press('A', 4, 8)
        else: g.wait(12)
    return False
def img(g):
    p = B + 'shot%d.png' % os.getpid(); im = Image.open(g.shot(p)).convert('RGB').copy(); os.remove(p); return im
def sheet(ims, cols, out):
    im = Image.new('RGB', (cols * 164, ((len(ims) + cols - 1) // cols) * 148), 'gray')
    for k, i in enumerate(ims): im.paste(i, (k % cols * 164, k // cols * 148))
    im.save(out)
