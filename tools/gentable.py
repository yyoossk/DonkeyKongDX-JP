"""DXのROMから、1面ごとの表（ワールド・面・台本の位置・区切り）を作る -> build/stages.inc"""
import sys
b = open(sys.argv[1], 'rb').read()
o = 12 * 0x4000 + 0xF97
Q = [(b[o + 2 * i], b[o + 2 * i + 1]) for i in range(330)]
S = {}
for i, (c, n) in enumerate(Q):
    if c == 1 and n not in S and n <= 100: S[n] = i
assert sorted(S) == list(range(101)) and [S[k] for k in range(101)] == sorted(S.values())
cp = [b[0x5E99 + 2 * i] | b[0x5E9A + 2 * i] << 8 for i in range(25)]     # 区切りの始まり
first = [min(k for k in S if S[k] >= c) for c in cp]
out = ['StageTable: ; ワールド, 面, 区切り, 台本の位置(下位), (上位)']
for k in range(101):
    g = max(i for i in range(25) if first[i] <= k)
    i = S[k]
    while Q[i][0] not in (2, 0x15): i -= 1
    m = Q[i][1]                                                          # 地図の番号（C8h〜 は 0-1〜0-4）
    t = 0x18 * 0x4000 + 0x934 + 8 * m
    w, n = (0, m - 0xC7) if m >= 0xC8 else (b[t], b[t + 6])
    if k == first[g]: i = cp[g]
    out.append('    db %d,%d,%d,%d,%d ; %d' % (w, n, g, i & 255, i >> 8, k))
out.append('FirstStage: ; 区切り -> 最初のステージ番号\n    db ' + ','.join(map(str, first)))
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
