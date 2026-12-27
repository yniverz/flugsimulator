#!/bin/bash
# Screenshot of a real flight without a window (cockpit or outside). Usage: shot.sh <out.png> key=value ...
#   keys: type=<0 c172 1 a320 2 b748 3 bu131 4 me262 5 ef2000 6 concorde> or plane=<file.flugzeug>  cam=<0 cockpit 1 chase 2 orbit>  lx= ly= (radians: + is LEFT, + is UP)  zoom= hour= wx= scen= secs= skip= press= keys= w= h= q=
#   BIN=<binary> uses another build. TIME=<s> limit (default 600). Defaults below can be overridden, the last value of a key wins.
#   Exits 1 when the game reports an error (plane file not accepted, no picture).
set -u
BIN=${BIN:-$(cd "$(dirname "$0")/../.." && pwd)/build/linux/flugsimulator}; out=$1; shift
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export HOME=$T XDG_CONFIG_HOME=$T/c  # no saved settings, several can run side by side
def=(type=1 scen=2 cam=0 wx=0 wind=0 turb=0 secs=.01 w=960 h=540)
"$(dirname "$0")/slot.sh" timeout "${TIME:-600}" xvfb-run -a "$BIN" --fly "$T/s.bmp" "${def[@]}" "$@" >"$T/log" 2>&1
[ -s "$T/s.bmp" ] || { echo "shot.sh: no picture" >&2; tail -20 "$T/log" >&2; exit 1; }
python3 -c 'import sys;from PIL import Image;Image.open(sys.argv[1]).convert("RGB").save(sys.argv[2])' "$T/s.bmp" "$out"
grep -E '^(import|state)' "$T/log" | sed "s|^|$(basename "$out"): |"
! grep -q -i -E 'import: .*(Zeile|fehl|unbekannt|Keine|\[cockpit\]|\[shape\])' "$T/log"
