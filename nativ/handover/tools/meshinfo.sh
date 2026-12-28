#!/bin/bash
# Builds meshinfo from the CURRENT sources of a checkout (default the repo; pass NATIV=<dir>/nativ) into $OUT (default next to this script) and runs it. Usage: meshinfo.sh <args of meshinfo>
D=$(cd "$(dirname "$0")" && pwd); N=${NATIV:-/home/user/flugsimulator/nativ}; B=$D/tmp/meshinfo_$(echo "$N" | md5sum | cut -c1-8); mkdir -p "$D/tmp"
S="$D/meshinfo.cpp $D/meshinfo_stub.cpp"; for f in world physics plane models math unpack cockpits meshbuilder atmo program canvas plate gauges flightplan fms routemap panel172 glass320 glass747 glassef; do S="$S $N/core/$f.cpp"; done
new=; for f in $S $N/core/*.h $N/build/gen/planes_gen.h; do [ "$f" -nt "$B" ] && new=1; done
if [ -n "$new" ]; then clang++ -std=c++20 -O1 -fno-rtti -ffunction-sections -fdata-sections -w -I$N/core $(pkg-config --cflags freetype2 fontconfig) $S -fuse-ld=lld -Wl,--gc-sections -lfreetype -lfontconfig -o "$B.$$" && mv "$B.$$" "$B" || exit 1; fi
exec "$B" "$@"
