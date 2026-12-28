#!/bin/bash
# Runs a command while holding one of 4 machine-wide slots, so that at most 4 game processes are in memory at once (15 GB RAM, about 2.5 GB each). Usage: slot.sh <command> [args...]
# The command does not inherit the lock: a display server left behind by a killed run would otherwise hold its slot for ever.
D=${SLOTS:-${TMPDIR:-/tmp}/flugsim-slots}; mkdir -p "$D"
while :; do for i in 1 2 3 4; do exec 9>"$D/$i"; if flock -n 9; then "$@" 9>&-; exit $?; fi; exec 9>&-; done; sleep 2; done
