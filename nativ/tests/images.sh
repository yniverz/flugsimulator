#!/bin/zsh
# tests/images.sh <dir>: renders all views of tests/views.txt natively into <dir>/nat and compares with <dir>/ref
cd "$(dirname "$0")/.."; d=$1; mkdir -p $d/nat; [ -x build/imgdiff ] || swiftc -O tests/imgdiff.swift -o build/imgdiff 2>/dev/null
while read -r n r; do tests/shot.sh $d/nat/$n.png ${=r} </dev/null 2>&1 | grep -v "UNSUPP\|GL error 0"; done < tests/views.txt; build/imgdiff $d tests/views.txt
