# 作業の再開のしかた

1. `git clone https://github.com/yyoossk/DonkeyKongDX-JP` して `./setup.sh`（約1〜2分）
2. `roms/README.md` のとおり ROM を3つ置く（ROM はリポジトリに入れない）
3. `./build.sh`。最後に「一致」が2つ出て、CRC32 が README の値と同じなら準備完了

## 直すとき
- バグ修正は `src/dkdx_fix.asm`、機能は `src/kairyou.asm`。どちらも DX の ROM に上書きする形
- 直したら `./build.sh` → 試験 → README の CRC32 を新しい値に直す → `docs/kaiseki.md` に原因と場所を書く → プッシュ
- 初期版・後期版のどちらに当てても同じになるかは、`build.sh` が毎回確かめる

## 調べる道具
| 道具 | 使い道 |
|---|---|
| `tools/dis.py` | ROM の一部を逆アセンブルする |
| `tools/findref.py` | メモリの番地を使っている所を探す。ROM の空きを探す |
| `tools/romdiff.py` | 2つの ROM の違いを一覧にする |
| `tests/look.py` | ステージを呼び出して、画面・地図・タイル・状態を書き出す |
| `tests/timeline.py` | クリアから次の面までの演出の流れと長さを記録する |
| `build/rivet`、`build/DKGBDisasm` | 後期版・初期版の解析資料（setup.sh が取ってくる） |

## 試験
| 試験 | 内容 | 目安 |
|---|---|---|
| `tests/test_bugs.py` | 直したバグ6つ（DX で起き、修正版で起きない） | 約2分 |
| `tests/test_kairyou.py 2` | 残り人数・早送り・全面のやり直し | 約10分 |
| `tests/test_score.py fix` | 得点の表示と上限 | 約1分 |
| `tests/test_oob.py fix` | 画面外クリアと 5-5 のトゲ抜け | 約3分 |
| `tests/same.py 対照ROM fix 始め 間隔` | 同じ操作で動きが同じか、全ステージで比べる | 約5分 |
| `tests/fuzz.py fix 種 分数` | でたらめな操作でフリーズ・暴走・セーブの変化を探す。「始まらない」は試験側の呼び出し失敗 | 指定した分数 |
| `tests/test_select.py 2` | 全101面を選んで始める | 約10分 |
| `tests/test_stages.py fix 2` | 全101面の暴走チェック | 10分以上 |
