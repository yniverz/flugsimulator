#!/bin/bash
# Builds and runs flexsim.cpp: how far the wings bend parked, in cruise, in a turn, in turbulence and at touchdown. Usage: flexsim.sh <1 A320, 2 747-8>   needs build/gen (after make linux)
D=$(cd "$(dirname "$0")" && pwd); N=$(cd "$D/../.." && pwd); B=$N/build/flexsim; S=$D/flexsim.cpp; for f in world physics flex plane models math unpack cockpits meshbuilder atmo program; do S="$S $N/core/$f.cpp"; done
clang++ -std=c++20 -O2 -flto -ffp-contract=off -ffunction-sections -fdata-sections -w $S -fuse-ld=lld -Wl,--gc-sections -o "$B" && exec "$B" "$@"
