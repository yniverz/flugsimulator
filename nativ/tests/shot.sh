#!/bin/zsh
# tests/shot.sh <out.png> key=value ...   (keys: x z alt|agl hdg pitch fov hour wx q ac jet achdg ll hy n w h)
cd "$(dirname "$0")/.."; o=$1; shift; build/Flugsimulator.app/Contents/MacOS/Flugsimulator --shot "${o%.png}.bmp" "$@" && sips -s format png "${o%.png}.bmp" --out "$o" >/dev/null && rm "${o%.png}.bmp"
