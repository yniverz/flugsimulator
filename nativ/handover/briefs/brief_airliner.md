# Brief: getting an airliner fully done against the photos

Read `brief_photos.md` in this folder first; everything there applies, with the changes below. The owner has made the two airliners (A320, 747-8) the full focus of the project and wants them FULLY DONE: as close to the real aircraft as the photos and sound knowledge allow.

## The owner's standing rule: reality wins
This replaces the "what must not change" section of `brief_photos.md` where they conflict.
- Where the photos (or solid knowledge of the type, stated as such) show the real aircraft differs, make the game like the real aircraft. That includes layout: panels, gauges, displays, switches, levers and their click zones sit where the real ones sit, in the real size and look.
- A gauge, lamp, placard or control the real aircraft does not have is removed. A real one the game lacks is added: working if the game has a value or action for it, otherwise as a static/dark part, never as a fake that pretends to work.
- Click zones move with their controls and keep their actions. Every action the game offers today must still be possible somewhere real. The only exception: a control without which the game cannot be operated and which has no real counterpart stays, as inconspicuous as possible, and is listed in the report.
- When information stops being shown because its gauge is not real, say so in the report and say what the real aircraft uses instead.
- Physical positions (wheels, pivots, doors, lights, contact points) follow the real aircraft too. If the game then misbehaves, the cause is elsewhere in the plane's data: find and correct that towards the real aircraft; do not fall back to the unreal position. If the cause lies in the engine (`nativ/core`) rather than this plane's numbers, describe it exactly; make an engine change only if it is small, clearly needed for this plane to be right, and leaves the other six planes unchanged (prove with pictures or numbers), and document it in FORMAT.md.
- Lights: no beacon or strobe the real aircraft lacks (`[lights]`: a plane without a `beacon` line has none; `strobe none`). Both airliners do carry red beacons and white wing-tip strobes; check positions against the photos.
- Flight behaviour in the air must not change unless a correction to real data demands it; compare `--load` results and flight figures before/after and report.

## Division of work
Each airliner has two modellers working at the same time in separate worktrees:
- FLIGHT DECK: everything seen from the pilots' seats: the lining block written by the flight deck script, `[cockpit]` (panels, displays, controls, click zones, `eye`), `[gauges]`, cockpit colours, cockpit lamps. Not `[shape]`, `[paint]` outside colours, `[physics]`, gear, engines.
- EXTERIOR: everything seen from outside: `[shape]` including the `# outside` blocks and their scripts, `[paint]`, `[lights]`, `[move]` of outside parts, gear and wheel `[physics]` positions, `[crash]` contact points, the `[cabin]` behind the passenger windows. Not `[cockpit]`, `[gauges]` or the flight deck block.
Stay inside your part so the two merge cleanly: the plane files are hand-maintained with script-written blocks; edit your own blocks and sections only. If you need something in the other part (e.g. the flight deck needs the windscreen posts of the hull moved), write it into your HANDOVER.md and report; do not edit it.
A third person is making the cockpit windows see-through from outside in the renderer (no plane-file edits), and a reviewer's findings for your plane may be sent to you while you work.

## Working mode
- The account's usage limit can stop you without warning. Work in checkpoints: after every consistent piece, commit in your worktree, and keep `HANDOVER.md` in your work folder current (done and checked; in progress; remaining in priority order; measurements and photo observations). Never more than about half an hour of work uncommitted.
- Memory: every run of the game binary goes through `<work>/slot.sh <command>` (the scratchpad's `shot.sh` and `functest.sh` already do); one game process of your own at a time; long timeouts; a missing/empty picture, "Killed" or exit 137 means it was killed: rerun.
- Deliver in stages and hand back a report after each stage rather than one report at the very end: stage 1 = the comparison (every photo against the game, the full list of differences in priority order) plus the biggest corrections; then further stages until the list is done. Each stage report: commit, what changed, checks, sheets photo | before | after, what remains.
- `functest.sh` will differ by design where layout follows reality: report exactly which control lines differ, and prove that the set of actions reachable by click is the same as before (or list each removed/added one with the reason).

## Quality bar for "fully done"
From the pilot's eye and from outside, at midday, low sun and night: a pilot of the type and a photographer should not be able to point at something that is wrong, missing, invented, low-poly, leaking light, floating or poking through. What the photos do not show and knowledge does not settle stays a guess and is listed as one.
