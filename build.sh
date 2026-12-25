#!/bin/bash
# DX適用済みROM ＋ src/dkdx_fix.asm -> build/fix.gbc と、両方の版に当てられる IPS
set -e
cd "$(dirname "$0")"
export PATH="$PWD/sameboy-harness/deps/rgbds:$PATH"
python3 tools/checkroms.py
mkdir -p build
python3 tools/gentable.py roms/dx.gbc build/stages.inc
python3 tools/genpause.py build/pause.inc
rgbasm -o build/fix.o src/dkdx_fix.asm
rgbasm -o build/kairyou.o src/kairyou.asm
rgblink -O roms/dx.gbc -n build/fix.sym -o build/fix.gbc build/fix.o build/kairyou.o
rgbfix -Wno-overwrite -f hg build/fix.gbc
python3 tools/mkpatch.py roms/v0.gb roms/v1.gb build/fix.gbc "build/ドンキーコングDX 改良版.ips"
