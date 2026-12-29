#!/bin/bash
# Triangles and click zones of a plane file, or its mesh as OBJ: meshinfo.sh <plane.flugzeug> [-obj out.obj]. Builds itself from the sources of this checkout (after `make linux`, which writes build/gen)
D=$(cd "$(dirname "$0")" && pwd); N=$(cd "$D/../.." && pwd); B=$N/build/meshinfo
S="$D/meshinfo.cpp $D/meshinfo_stub.cpp"; for f in world physics plane models math unpack cockpits meshbuilder atmo program canvas plate gauges flightplan fms routemap panel172 glass320 glass747 glassef; do S="$S $N/core/$f.cpp"; done
new=; for f in $S $N/core/*.h $N/build/gen/planes_gen.h; do [ "$f" -nt "$B" ] && new=1; done
[ -z "$new" ] || clang++ -std=c++20 -O1 -fno-rtti -ffunction-sections -fdata-sections -w -I$N/core $(pkg-config --cflags freetype2 fontconfig) $S -fuse-ld=lld -Wl,--gc-sections -lfreetype -lfontconfig -o "$B" || exit 1
exec "$B" "$@"
