# ドンキーコングDX バグ修正版

ゲームボーイ「ドンキーコング」（1994年）のカラー化パッチ Donkey Kong DX に、元ロムのバグ修正を加えたものです。
**初期版・後期版のどちらに当てても、完全に同じROM**になります。

ROM・パッチ済みROM・パッチ（.ips）は、このリポジトリには入れていません。

| 当てるROM | 当てる前の CRC32 | 当てた後の CRC32 |
|---|---|---|
| 初期版 | EDAB3378 | C9AC1D1D |
| 後期版 | F777A5D8 | C9AC1D1D |

## 組み立て方（Linux x86_64）
1. `./setup.sh`（最初に1回。SameBoy ハーネスと rgbds 0.9.4 を用意する。gcc・make・git・python3 が必要）
2. `roms/README.md` のとおりに ROM を3つ置く
3. `./build.sh` → `build/fix.gbc` と `build/ドンキーコングDX バグ修正版.ips` ができる

## 試験
- `python3 tests/test_bugs.py`：直したバグ5つを、DX と修正版で比べる（約1分）
- `python3 tests/test_stages.py fix 2`：全101面を呼び出して操作し、暴走を探す（10分以上）

## フォルダ
| 場所 | 内容 |
|---|---|
| `src/dkdx_fix.asm` | 修正のソース |
| `tools/` | パッチ作成・ROMの確認・逆アセンブル |
| `tests/` | 試験 |
| `sameboy-harness/` | 画面なしで動かすための環境（ソース） |
| `docs/kaiseki.md` | 解析のメモ（メモリの場所・原因・直していないバグ） |

## 元になったもの
- Donkey Kong DX：Marc Max（プログラム）、Kensu William・Jorge 2D・toruzz（絵） https://www.marcrobledo.com/game-boy/donkey-kong-dx/
- 後期版の逆アセンブル（解析の参考） https://github.com/tdotlab/rivet
- 初期版の逆アセンブル（解析の参考） https://github.com/CelestialAmber/DKGBDisasm
- SameBoy https://github.com/LIJI32/SameBoy
