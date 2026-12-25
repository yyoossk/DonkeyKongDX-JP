#!/bin/bash
# 作業環境の準備（最初に1回）。SameBoy ハーネスと rgbds 0.9.4 を取ってきてビルドする
set -e
cd "$(dirname "$0")"
python3 -c 'import PIL' 2>/dev/null || pip install pillow --break-system-packages
./sameboy-harness/setup.sh build
echo "OK: 次は roms/README.md のとおりROMを置いて ./build.sh"
