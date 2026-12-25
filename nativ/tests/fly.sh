#!/bin/zsh
# tests/fly.sh <out.png> key=value ...  (type scen wx hour wind turb cam secs skip keys press zoom lx ly w h q)
cd "$(dirname "$0")/.."; o=$1; shift; build/Flugsimulator.app/Contents/MacOS/Flugsimulator --fly "${o%.png}.bmp" "$@" 2>&1 | grep -v UNSUPP && sips -s format png "${o%.png}.bmp" --out "$o" >/dev/null && rm -f "${o%.png}.bmp"
