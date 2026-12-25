#!/bin/zsh
# tests/window.sh <dir> <script>: opens the real window, plays the script (see --keys in platform/mac/main.mm), stores the pictures as png
cd "$(dirname "$0")/.."; mkdir -p $1; rm -f $1/bild*(N); build/Flugsimulator.app/Contents/MacOS/Flugsimulator --out $1 --keys $2 2>&1 | grep -v UNSUPP; for f in $1/bild*.bmp; do sips -s format png $f --out ${f%.bmp}.png >/dev/null; rm $f; done
