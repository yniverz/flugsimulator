#!/bin/bash
# Proves that a change of looks kept the functions of a cockpit. Usage: functest.sh <plane id> <new.flugzeug> [old.flugzeug, default: the file in git HEAD]   env BIN= new binary, BASE= old binary (default: BIN)
# 1 loads and flies (--load)  2 control lines identical (eye hot pivot move curve lampcell pane wiper)  3 click zones and every switch action identical in the running game (--fly hot=1)
set -u; D=$(cd "$(dirname "$0")" && pwd); R=$(cd "$D/../.." && pwd); BIN=${BIN:-$R/build/linux/flugsimulator}; BASE=${BASE:-$BIN}; p=$1; new=$(realpath "$2"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; bad=0
if [ $# -gt 2 ]; then cp "$3" "$T/old.flugzeug"; else git -C $R show HEAD:nativ/flugzeuge/$p.flugzeug > "$T/old.flugzeug" || exit 2; fi
declare -A N=([c172]=0 [a320]=1 [b748]=2 [bu131]=3 [me262]=4 [ef2000]=5 [concorde]=6)
"$BIN" --load "$new" || bad=1
ctl() { python3 - "$1" <<'P'
import sys
s = ''
for l in open(sys.argv[1], encoding='utf8'):
    w = l.split('#' if l.startswith('#') else '# ')[0].split()
    if not w: continue
    if w[0][0] == '[': s = w[0].strip('[]'); continue
    if s in ('info', 'physics', 'start', 'gauges', 'crash', 'move') or (s == 'cockpit' and w[0] in ('eye', 'hot', 'pivot', 'move', 'both', 'end', 'curve', 'lampcell', 'pane', 'wiper')): print(s, ' '.join(w))
P
}
diff <(ctl "$T/old.flugzeug") <(ctl "$new") > "$T/ctl" && echo "ok   control lines" || { echo "DIFF control lines (old <, new >)"; head -20 "$T/ctl"; bad=1; }
for q in old new; do f="$T/old.flugzeug"; b=$BASE; [ $q = new ] && { f=$new; b=$BIN; }; cp "$f" "$T/plane.flugzeug"
 for v in "ly=-.3" "ly=.9" "ly=-.9 lx=-.4"; do HOME=$T XDG_CONFIG_HOME=$T/c "$D/slot.sh" xvfb-run -a "$b" --fly "$T/s.bmp" type=${N[$p]} plane="$T/plane.flugzeug" scen=2 cam=0 wx=0 wind=0 turb=0 secs=.01 q=0 w=320 h=200 hot=1 $v > "$T/log" 2>&1; cat "$T/s.bmp.txt" >> "$T/$q.txt"; rm -f "$T/s.bmp.txt"; done; done
n=$(wc -l < "$T/old.txt"); diff "$T/old.txt" "$T/new.txt" > "$T/d" && echo "ok   $n click places and switch actions" || { echo "DIFF click places or switch actions"; head -20 "$T/d"; bad=1; }
[ $bad = 0 ] && echo "$p: PASSED" || echo "$p: FAILED"; exit $bad
