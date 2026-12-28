# Common rules for everyone on the cockpit-realism project

Repo: a C++20 / OpenGL 4.1 (+WebGL2) flight simulator. Native code in `nativ/`, planes are text files
`nativ/flugzeuge/*.flugzeug` (format: `nativ/flugzeuge/FORMAT.md`), project rules in `nativ/PLAN.md`.
You work in your own git worktree. Other people work in parallel in other worktrees.

## What the owner asked for (paraphrased closely)
Improve the realism of the look of the cockpits and insides. "I want those to look as real as possible. So no
edges where there would be no edges due to low poly etc, making sure no light gets inside where no light should
be, making sure the curves look good, and all of that. Be very careful and diligent and pay a lot of attention
to detail and make it as realistic as possible. No functionality should be changed."
Decisions already taken with the owner:
- All seven planes. Realism first: no fixed limit on triangles or program size (report the cost).
- New NON-FUNCTIONAL detail is welcome (window frames and posts with real section, sidewall/ceiling lining,
  seats with cushions/headrests/harness, glareshield padding, trim, coamings, handles, sun visors, floor,
  rudder-pedal wells, structure) as on the real aircraft. Nothing clickable is added, removed or moved.
- Passenger windows / cabin are handled by a separate person. Leave `[cabin]`, the hull shader windows and
  the outside "windscreen from outside" topic alone.

## Hard rules
1. Never edit `Flugsimulator.html` or anything in `quellcode/`. At the end run, from the repo root:
   `shasum -a 256 -c nativ/original/original.sha256` (every line OK).
2. No functional change: every `hot` click zone (name, position, radius), `eye`, `pane`, `wiper`, every
   `[move]` channel behaviour, `[physics]`, `[gauges]` values, screens and their content, keys: identical.
   Labels/switches/knobs/screens stay where they are and stay readable and un-occluded from the pilot's eye.
   New geometry must not cover a click zone or hide an instrument from `eye` (check with the scout's pick tool).
   Prove it with the scout's `functest.sh` (see the brief) before you finish.
3. Existing custom plane files must still load: any new statement/option in the format is purely additive
   and documented in FORMAT.md.
4. In-game text stays German and unchanged. Code comments and docs in English, in the terse style of the repo.
5. Source lines in `core/*.cpp` and tools are extremely long. Every existing line you touch is a merge
   conflict for somebody else. Prefer adding new lines/functions. Do not reformat. Stay inside your assignment
   (your plane's file/generator, or your engine topic). If you need an engine change that is not yours,
   do NOT make it: describe it precisely in your final report instead.
6. Source of truth per plane (do not get this wrong):
   - bu131, me262, ef2000, concorde: edit the Python generator (`nativ/tools/shape_<plane>.py`, plus
     `cockpit_*.py`, `plane_kit.py`, `head_*.txt` as applicable) and regenerate with
     `cd nativ && python3 tools/shape_<plane>.py flugzeuge/<plane>.flugzeug`. Commit generator AND file.
     `plane_kit.py` is shared by several planes: if you must change it, only ADD functions, never change
     the output of existing ones.
   - a320, c172, b748: the `.flugzeug` file itself is the source. Do NOT regenerate it (hand-edited physics
     and paint would be lost). Edit the file directly (scripted edits are fine, keep the script out of the repo
     unless it is clearly useful, then put it in `nativ/tools/`).
7. Git: commit in your worktree branch, logical commits, one plain English sentence each in the style of
   `git log --oneline`. The git identity is already configured. NO Co-Authored-By / "Generated with" /
   links to work sessions / any mention of assistants or tools that wrote the change in commits, code, comments or docs. Do not push, no PRs.
8. `make server-check` will fail after plane-file changes until `server/traffic.wasm` is rebuilt; that is done
   once at the very end by the lead. Do not try to fix it.

## Environment
- Linux, 4 cores shared by several jobs, software OpenGL. Build: `cd nativ && make -j3 linux`
  (a fresh worktree needs a full build once, a few minutes). `plane=<file>` loads a plane file at runtime, so
  plane-file work needs no rebuild.
- Scratchpad `S=<work>/`. READ `S/brief_cockpit.md` FIRST AND FULLY: it has the
  cockpit pipeline, all statements, materials, lighting, the screenshot recipe and the tools:
  `S/shot.sh`, `S/views.sh` (12 standard views per plane), `S/sheet.py` (contact sheets), `S/meshinfo.sh`
  (triangles, click zones, OBJ export), `S/pick.py` (what a ray hits), `S/functest.sh` (functions unchanged),
  `S/shaders/` (readable patched shaders). Baselines of today's look: `S/baseline/<plane>_<view>.png`.
  Those tools were written for the main checkout: pass your own binary/worktree paths (env `BIN`, etc.;
  read the scripts) so you test YOUR tree.
- Cockpit screenshots need `--fly` with `cam=0` (not `--shot`). One picture per process, 11 s idle, up to a
  minute when the machine is busy. Run at most ONE render at a time. Write your images to `S/work_<yourtopic>/`.
- Network: only a few hosts are reachable (en.wikipedia.org, www.airbus.com, www.boeing.com, skybrary.aero,
  www.easa.europa.eu ...). Photos are mostly not reachable; rely on your knowledge of the real aircraft and
  say where you are unsure rather than inventing.

## How to work
- This is visual work: the picture is the deliverable. LOOK at your renders (Read tool on the PNG), from many
  head directions (forward, left, right, up, down, behind/over the shoulder, both seats' sides), at midday,
  with low sun from each side (`hour=19.5` puts the sun 9 degrees up exactly on the left; turn the plane with
  hdg for the other side) and at night (`hour=23`), and iterate until it holds up. Compare with the baselines.
  Zoom into suspicious areas (`zoom`, narrower fov) instead of guessing.
- Look specifically for: facet edges on surfaces that are smooth in reality; kinked tubes/bows; gaps and slits
  where sky/landscape or sunlight comes through; surfaces lit by the sun that should be in shade; missing
  walls/floor/ceiling; parts poking through other parts (e.g. wing or outer skin inside the cabin); z-fighting;
  floating parts; razor-thin slabs where the real thing has thickness; uniform flat colour where the real thing
  has panels, joints, padding, different materials.
- Be honest in your report. A defect you could not fix is to be listed, with a picture, not hidden.

## Final report (concise, factual)
Branch and commits; files changed (and which existing lines of shared files, if any); before/after picture
paths with one line each; triangle counts before/after; functest result; defects that remain and why; engine
changes you need from others; anything unverified.
