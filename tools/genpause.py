"""ポーズ画面のメニューの並びと、足した絵（Y・小さい文字）を作る -> build/pause.inc"""
import sys
T1 = 0x67
# 色: . 白  - 黒  + 緑  # 地の色
Y = ['''----#---
-..-#-..
-..-#-..
-..-#-..
-..-#-..
-..---..
-+.+.+.+
#-.+.+.-''', '''##-+++-#
##-+++-#
##-+++-#
##-+++-#
##-+++-#
##-----#
########
########''', '''-#######
-#######
-#######
-#######
-#######
-#######
-#######
########''', '\n'.join(['#' * 8] * 8)]
FONT = {
 'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
 'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
 'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
 'C': ['01110', '10001', '10000', '10000', '10000', '10001', '01110'],
 'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
 ':': ['00000', '00100', '00100', '00000', '00100', '00100', '00000'],
 'I': ['01110', '00100', '00100', '00100', '00100', '00100', '01110'],
 'V': ['10001', '10001', '10001', '10001', '10001', '01010', '00100'],
 'O': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'],
 'N': ['10001', '11001', '11001', '10101', '10011', '10011', '10001'],
 'F': ['11111', '10000', '10000', '11110', '10000', '10000', '10000']}
def small(c, ink): return '\n'.join('#' + r.replace('0', '#').replace('1', ink) + '##' for r in FONT[c]) + '\n########'
INF = ['################', '###...####...###', '##.###.##.###.##', '##.####..####.##', '##.###.##.###.##', '###...####...###', '################', '################']
order = 'SELCT:IV'                                            # 4〜11
tiles = Y + [small(c, '.') for c in order] + [small('O', '.'), small('N', '.'), small('F', '.')] \
      + ['\n'.join(r[:8] for r in INF), '\n'.join(r[8:] for r in INF)] + [small('O', '+'), small('N', '+'), '\n'.join(['#' * 8] * 8)]
def enc(t):
    o = []
    for r in t.split('\n'):
        assert len(r) == 8
        v = ['.-+#'.index(c) for c in r]
        o += [sum((x & 1) << (7 - i) for i, x in enumerate(v)), sum((x >> 1) << (7 - i) for i, x in enumerate(v))]
    return o
num = {c: T1 + 4 + i for i, c in enumerate(order)}; num.update({'O': T1 + 12, 'N': T1 + 13, 'F': T1 + 14, '<': T1 + 15, '>': T1 + 16})
W = 20
M = [[0x80 if (x + y) % 2 == 0 else 0x81 for x in range(W)] for y in range(9, 18)]
A = [[4] * W for _ in range(9)]
def put(x, y, t, a=5): M[y - 9][x] = t; A[y - 9][x] = a
for y in range(9, 17):
    for x in (range(3, 15) if y % 2 else range(2, 16)): put(x, y, 0x86)
for x in range(1, 19): put(x, 17, 0x86)
def word(y, top, bot):
    for i, t in enumerate(top): put(5 + i, y, *(t if isinstance(t, tuple) else (t,)))
    for i, t in enumerate(bot): put(5 + i, y + 1, *(t if isinstance(t, tuple) else (t,)))
k = lambda n: (T1 + n, 5 | 8)
word(9, range(0xA6, 0xAE), range(0xAE, 0xB6))                                                      # CONTINUE
word(11, [0xC4, 0xB9, 0xA9, 0xC4, k(0), k(2)], [0xBE, 0xC0, 0xB1, 0xBE, k(1), k(3)])               # RETRY
word(13, [0xB6, 0xB7, 0xB8, 0xB9, 0xBA, 0xB9, 0xA8, 0xBB, 0xBC], [0xBD, 0xBE, 0xBF, 0xC0, 0xC1, 0xC0, 0xB0, 0xC2, 0xC3])  # SAVE+END
word(15, [0xC4, 0xB9, 0xA6, 0xA7, 0xC4, 0xBB, 0xBC], [0xBE, 0xC0, 0xAE, 0xAF, 0xBE, 0xC2, 0xC3])   # RECORD
for i, c in enumerate('SELECT:<>LIVES'): put(1 + i, 17, num[c], 5 | 8)
for x in (16, 17, 18): put(x, 17, T1 + 19, 5 | 8)
db = lambda rows: '\n'.join('    db ' + ','.join('$%02X' % v for v in r) for r in rows)
open(sys.argv[1], 'w').write('PauseTiles:\n%s\nPauseTilesEnd:\nPauseMap:\n%s\nPauseAttr:\n%s\n' % (db(enc(t) for t in tiles), db(M), db(A)))
