#!/bin/zsh
# tests/flights.sh <dir>: flies tests/flights.txt natively into <dir>/nat (4 at a time) and compares with <dir>/ref
cd "$(dirname "$0")/.."; d=$1; mkdir -p $d/nat; [ -x build/imgdiff ] || swiftc -O tests/imgdiff.swift -o build/imgdiff 2>/dev/null; B=build/Flugsimulator.app/Contents/MacOS/Flugsimulator
one() { n=$1; shift; $B --fly $d/nat/$n.bmp "$@" 2>&1 | grep -v "UNSUPP\|GL 0"; sips -s format png $d/nat/$n.bmp --out $d/nat/$n.png >/dev/null; [ -f $d/nat/$n.bmp.p0.bmp ] && { sips -s format png $d/nat/$n.bmp.p0.bmp --out $d/nat/${n}_dyn.png >/dev/null; sips -s format png $d/nat/$n.bmp.p1.bmp --out $d/nat/${n}_cmp.png >/dev/null; [ $n = f_c1 ] && sips -s format png $d/nat/$n.bmp.p2.bmp --out $d/nat/full172.png >/dev/null; }; rm -f $d/nat/$n.bmp*; }
i=0; while read -r n r; do one $n ${=r} </dev/null & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done < tests/flights.txt; wait
awk '{print $1; if (/panel=1/) print $1"_dyn\n"$1"_cmp"} END{print "full172"}' tests/flights.txt > build/flights_list.txt; build/imgdiff $d build/flights_list.txt $2
