# ドンキーコングDX 改良版

ゲームボーイ「ドンキーコング」（1994年）のカラー化パッチ Donkey Kong DX に、元ロムのバグ修正と、遊びやすくする機能を加えたものです。
**初期版・後期版のどちらに当てても、完全に同じROM**になります。

ROM・パッチ済みROM・パッチ（.ips）は、このリポジトリには入れていません。

| 当てるROM | 当てる前の CRC32 | 当てた後の CRC32 |
|---|---|---|
| 初期版 | EDAB3378 | 20347CAC |
| 後期版 | F777A5D8 | 20347CAC |

## 改良機能
| 機能 | 操作 |
|---|---|
| 残り人数が減らない設定 | ポーズ画面で SELECT（右下に ON / OFF が出る。最初は OFF。電源を切っても残る） |
| ステージのやり直し | ポーズ画面の RETRY（残り人数は減らない。9-9 は元からポーズできないので使えない） |
| 1面ごとのステージ選択 | セーブ選択画面で上下。SELECT を押しながら上下で区切り（約4面）ごと。選べるのは到達した面まで |
| 演出の早送り | デモ・ミス・クリアの演出中に B を押し続ける（約3倍。エンディングは対象外） |

## 組み立て方（Linux x86_64）
1. `./setup.sh`（最初に1回。SameBoy ハーネスと rgbds 0.9.4、解析の道具を用意する。gcc・make・git・python3 が必要）
2. `roms/README.md` のとおりに ROM を3つ置く
3. `./build.sh` → `build/fix.gbc` と `build/ドンキーコングDX 改良版.ips` ができる

## 試験
- `python3 tests/test_bugs.py`：直したバグ6つを、DX と修正版で比べる（約1分）
- `python3 tests/test_score.py fix`：得点の表示と上限（約1分）
- `python3 tests/test_oob.py fix`：画面外クリアと 5-5 のトゲ抜け（約3分）
- `python3 tests/fuzz.py fix 1 10`：でたらめな操作を続けて、フリーズ・暴走・セーブの変化を探す（最後の数字は分）
- `python3 tests/test_kairyou.py 2`：残り人数・早送り・全面のやり直し（約10分）
- `python3 tests/test_select.py 2`：全101面を選んで始める（約10分）
- `python3 tests/test_stages.py fix 2`：全101面を呼び出して操作し、暴走を探す（10分以上）

## フォルダ
| 場所 | 内容 |
|---|---|
| `src/dkdx_fix.asm` | バグ修正のソース |
| `src/kairyou.asm` | 改良機能のソース |
| `tools/` | パッチ作成・ROMの確認・逆アセンブル |
| `tests/` | 試験 |
| `sameboy-harness/` | 画面なしで動かすための環境（ソース） |
| `docs/sagyou.md` | 作業の再開のしかた・道具と試験の一覧 |
| `docs/kaiseki.md` | 解析のメモ（メモリの場所・原因・直していないバグ） |

## 元になったもの
- Donkey Kong DX：Marc Max（プログラム）、Kensu William・Jorge 2D・toruzz（絵） https://www.marcrobledo.com/game-boy/donkey-kong-dx/
- 後期版の逆アセンブル（解析の参考） https://github.com/tdotlab/rivet
- 初期版の逆アセンブル（解析の参考） https://github.com/CelestialAmber/DKGBDisasm
- SameBoy https://github.com/LIJI32/SameBoy
