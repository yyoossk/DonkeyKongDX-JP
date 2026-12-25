"""画面を調べる道具：ステージを呼び出して、画面写真・地図・タイル・状態を書き出す
使い方: python3 tests/look.py fix 20 [ボタン ...]   例: python3 tests/look.py fix 20 S D
  -> build/look.png（画面）、build/tiles0.png・tiles1.png（VRAM）、地図と状態は文字で表示"""
import sys
from lib import *
r, k = sys.argv[1], int(sys.argv[2]); g = boot(r); print('呼び出し', load(g, k)); g.wait(40)
for b in sys.argv[3:]: g.press(b, 4, 60)
img(g).resize((640, 576), 0).save(B + 'look.png')
print('場面', g.peek(0xFF8E, 3), 'ステージ', g.peek(0xC829), '台本', g.peek(0xC85C, 2), '残り', g.peek(0xDA43), 'マリオY,X', g.peek(0xC203), g.peek(0xC207), g.pc()); print(g.pals())
for base in (0x9800, 0x9C00):
    print('%04X' % base)
    for y in range(18): print('%2d' % y, bytes(g.vpeek(0, base + 32 * y, 20)).hex(' '), '|', bytes(g.vpeek(1, base + 32 * y, 20)).hex(' '))
for bank in (0, 1):
    im = Image.new('L', (16 * 9, 24 * 9), 80)
    for t in range(384):
        d = g.vpeek(bank, 0x8000 + t * 16, 16)
        for y in range(8):
            for x in range(8): im.putpixel((t % 16 * 9 + x, t // 16 * 9 + y), 255 - 80 * ((d[2 * y] >> (7 - x) & 1) | (d[2 * y + 1] >> (7 - x) & 1) << 1))
    im.resize((576, 864), 0).save(B + 'tiles%d.png' % bank)
