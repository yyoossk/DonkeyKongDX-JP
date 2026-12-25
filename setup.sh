#!/bin/bash
# 作業環境の準備（最初に1回）
#   動かす環境：SameBoy ハーネスと rgbds 0.9.4 を取ってきてビルド
#   調べる環境：逆アセンブラと、参考にする解析資料を build/ に取ってくる
set -e
cd "$(dirname "$0")"
python3 -c 'import PIL' 2>/dev/null || pip install pillow --break-system-packages
./sameboy-harness/setup.sh build
mkdir -p build
for r in mattcurrie/mgbdis tdotlab/rivet CelestialAmber/DKGBDisasm; do
  d=build/$(basename $r); [ -d "$d" ] || git clone -q --depth 1 https://github.com/$r "$d"
done
echo "OK: 次は roms/README.md のとおりROMを置いて ./build.sh"
