#!/bin/zsh
# number comparison: original in Node against the native core, on the same terrain
cd "$(dirname "$0")/.." || exit 1; mkdir -p build/test; B=build/Flugsimulator.app/Contents/MacOS/Flugsimulator
[ -f build/test/raw.bin ] || $B --dump build/test || exit 1
node tests/reference.js .. build/test && $B --selftest build/test && node tests/compare.js build/test
