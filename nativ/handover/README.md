# Realistic planes: state of the work and how to continue

This folder holds everything needed to continue the work on the look of the seven planes after a pause, on a fresh machine, from the repository alone. Read this file first. Remove the folder before the work is merged into `main`, unless it is wanted there.

## What the work is
The owner's request, in their words: improve the realism of the look of the game. Cockpits and insides "as real as possible. so no edges where there would be no edges due to low poly etc, making sure no light gets inside where no light should be, making sure the curves look good". Passenger windows see-through "like on a real plane ... when the sun is low and i look past its side i want to be able to see out the other side". Exterior reflections and surfaces like real engines and real surfaces ("optimal is real life"). All seven planes: c172, a320, b748, bu131, me262, ef2000, concorde.

## Decisions of the owner (binding)
- **Reality wins.** Where the reference photos (or solid knowledge, stated as such) show the real aircraft differs, the game follows the real aircraft, including layout: gauges and controls the real aircraft lacks are removed, real ones sit where the real ones sit, click zones move with their controls and keep their actions. Only a control without which the game cannot be operated stays, as inconspicuous as possible. Physical positions (wheels, pivots, lights) follow the real aircraft; if the game then misbehaves, the cause is elsewhere in the plane's data and that is corrected, not the position. This replaced the first instruction "no functionality should be changed".
- **No beacon or strobe the real aircraft lacks** (done for the Bücker and Me 262).
- **Realism first, no limits on cost**; a setting dials detail down. It exists: *Optionen → Grafik → "Flugzeuge mit allen Details"*, default on, independent of the quality levels (keep it independent).
- **Focus now: the two airliners (A320, 747-8), to be fully done.** The other five planes are left as deliverable; further work on them later.
- **Git:** commits carry the owner's identity only. NO `Co-Authored-By`, no "Generated with", no links to work sessions, no mention of assistants, tools or model names in commits, code or docs. Work on branch `claude/great-mayer-4r50ri`. NO pull request until everything is done; when it is done and the PR's checks have run, the owner wants a phone call.
- Never edit `Flugsimulator.html` or `quellcode/` (check: `shasum -a 256 -c nativ/original/original.sha256` from the repo root).
- Reference photos are for looking at only and never go into the repository. The owner has them as `reference_photos.zip` (293 photos, folders per plane, `README.txt`, `sources.txt` with variants and licences); ask for the zip again. `briefs/photo_shot_list.md` is the list they were collected from.
- The owner's computer (a MacBook Pro M4 Max) may be used only after this work is done; a real-GPU check is wanted then.

## Where everything is
- **`claude/great-mayer-4r50ri`**: the main working branch; everything merged and checked.
- **Unfinished branches**, each with notes (see table). They are NOT checked and must not be merged as they are.

| Branch | What | Notes file on that branch |
|---|---|---|
| `claude/wip-a320-flightdeck` | A320 flight deck against photos, stage 1 in progress | `nativ/handover/a320_flightdeck.md` if present, else the commit messages |
| `claude/wip-a320-exterior` | A320 exterior against photos, stage 1 in progress | `nativ/handover/a320_exterior.md` if present |
| `claude/wip-b748-flightdeck` | 747-8 flight deck against photos, stage 1 in progress | `nativ/handover/b748_flightdeck.md` if present |
| `claude/wip-b748-exterior` | 747-8 exterior against photos, stage 1 in progress | `nativ/handover/b748_exterior.md` if present |
| `claude/wip-cockpit-windows` | cockpit windows see-through from outside (renderer; new `core/deck*.cpp`, `tools/patches_deck.js`) | `nativ/handover/cockpit_windows_from_outside.md` if present |
| `claude/wip-renderer` | fixes for the reviewer's renderer findings | `nativ/handover/renderer_findings.md` if present |
| `claude/wip-ef2000` | Eurofighter: HUD symbology inside the glass (wrap-up) | `nativ/handover/ef2000.md` if present |
| `claude/wip-me262` | Me 262 second round: real panel, gear/flap buttons, nose gear door, trim wheel | `nativ/handover/me262.md` if present |
| `claude/wip-concorde-photos` | Concorde against photos, parked | `nativ/NOTES_concorde_photos.md` |
| `claude/wip-cessna-photos` | Cessna against photos, parked | `nativ/NOTES_c172_photos.md` |

The first eight were saved in a hurry before a pause: the last commit on each ("Unfinished state ... saved before a pause") may hold half-finished edits. The people working on them had been asked to write the notes files named above; where a file is missing, the notes were not written in time and the state has to be understood from the diff against `claude/great-mayer-4r50ri`.

## State per plane on the main branch
| Plane | Cockpit | Exterior | Against photos |
|---|---|---|---|
| c172 | rebuilt | engines/gear/nose rebuilt | no (parked branch) |
| a320 | rebuilt + second pass (glass, no leaks, smaller file) | rebuilt | in progress (branches) |
| b748 | rebuilt + second pass | rebuilt | in progress (branches) |
| bu131 | rebuilt | rebuilt | yes, two rounds: real wing position, struts, windscreens, real wheel positions, aileron cables, real panel (D-EQXA), no beacon/strobes |
| me262 | rebuilt | rebuilt | first round merged (panel colour, consoles, canopy bows, intake, exhaust, paint; no beacon/strobes); second round on branch |
| ef2000 | rebuilt | rebuilt | first round merged (intake, nozzles, nose leg, seat, HUD glass plate); HUD rows still partly on the glareshield (branch) |
| concorde | rebuilt + second pass; visor timing corrected | rebuilt | no (parked branch) |

Also merged: see-through passenger windows with a cabin behind (a320, b748, concorde); cockpit light (hull blocks the sun except through glass, ray-cast sky-light grid, contact shadows, dome/flood lamps) and its corrections; exterior surface materials 70–88, baked sky occlusion, wires that fade instead of flickering, fan blur; the detail setting.

## Known defects and open work
### Airliners (the focus)
See `review_airliners.md` (reviewer's findings, written out) and `review_notes.md`. Summary:
- 747: body gear legs end on a closed belly, no well or door. A320: main leg and side stay end on a closed wing; rudder cut off above the tail cone with a see-through wedge; polygonal sharklet bend. Both: reverser shows no cascades.
- Cockpits: one-pixel teeth on dark edges against light lining at medium/high quality (contact shadow looked up per pixel). Stray white pixels, view dependent.
- A320 low sun: light shafts from the cabin windows across the outer skin; white fuselage shows a hard horizon line. 747 fan blur breaks into streaks. Cabin at night evenly bright.
- The cockpit light precompute freezes the first cockpit picture for seconds; the outside baked shading takes tens of seconds to complete (test pictures force it complete with the `surfAll` option, so they hide this).
- Cockpit windows are opaque from outside on the main branch (see-through version on its branch; the owner saw two faults in its pictures: the view into the flight deck looked rippled, and ragged outlines around the openings).
- A320 lining tone is neutral/greenish because material 50 is a fixed colour in the shader; the real one is light grey-blue.

### Other planes, for later
- **Bücker:** fuel is shown nowhere (the real plane has no gauge; the rod on the tank is modelled but fixed: needs a `fuel` channel for `[move]`). Full brakes with the stick free nose it over from 10 m/s (the engine's brake force is the same for all planes: add a per-plane strength). Upper wing centre shows a hard colour edge from the cockpit light. Tail position light: no photo shows one. Side walls are guesses.
- **Me 262:** camouflage mottle needs shader support (separate soft spots of 10–25 cm); guide vanes look black, real ones brass; see the branch for the panel work.
- **Eurofighter:** the list in the branch notes (box under the HUD with the autopilot keys, gear handle on the left console, standby display, throttle block, wing height, foreplane droop, main gear doors and wells, landing lamps on the main legs, nozzles open at idle). Reheat is drawn as hard discs. Canopy mirrors show grey.
- **Concorde, Cessna:** see their notes files on the parked branches. Cessna: gear legs and strut end in flat caps, windows opaque from outside.
- Main wheel wells of Eurofighter and Concorde are painted areas, because `[move]` hides the doors when the gear is up.

## Not tested anywhere
Frame rate and look on a real graphics card (everything was developed on software OpenGL); macOS and Windows builds; the browser build; multiplayer with the new looks. `server/traffic.wasm` was not rebuilt (`make server-check` fails until `make server`; the toolchain was missing).

## How to work
- Build: `cd nativ && make -j2 linux` (3–4 minutes). Check shaders: `xvfb-run -a build/linux/flugsimulator --check` (52 programs must compile). Load test: `--load flugzeuge/<plane>.flugzeug`.
- Plane files: `flugzeuge/FORMAT.md`. bu131, me262, ef2000, concorde are GENERATED (`python3 tools/shape_<plane>.py flugzeuge/<plane>.flugzeug`, byte-identical); a320, b748, c172 are hand-maintained with script-written blocks (`tools/cockpit_a320.py`, `tools/flightdeck_b748.py`, `tools/cabin_c172.py`, `tools/outside_<plane>.py`).
- Shaders are text-patched from the original: `tools/patches*.js` (`patches_surface.js` after `patches_planes.js`).
- **`tools/`** in this folder: `shot.sh` (a screenshot of a flight without a window: `shot.sh out.png type=1 cam=0 hour=19.5 ...`, read its header), `functest.sh <plane> <new file> [old file]` (control lines and every click place and switch action compared), `slot.sh` (limits game processes to 4 at once; each holds about 2.5 GB with software rendering), `freecam.py`/`views.py` (free camera for close outside views), `cockpitviews.py`, `sheet.py` (contact sheets), `pick.py`, `meshinfo.sh`. They were moved here from a work folder; paths inside some still need adjusting (`/tmp/flugsim-work` stands for a scratch folder).
- **`briefs/`**: the working instructions used so far. `rules.md`, `brief_photos.md` and `brief_airliner.md` are current; `brief_cockpit.md`, `brief_exterior.md`, `brief_windows.md`, `brief_light.md`, `surface_materials.md` are the design notes written before each part of the work (partly superseded, but they explain why things are built as they are). `<work>/` in them stands for a scratch folder.
- Function check before merging anything that changes a plane: `functest.sh` against the file before the change; where layout follows reality it differs by design: list the differing lines and confirm the set of actions is the same.
- Machine limits met: 4 cores and 15 GB RAM were too little for more than four game processes; a picture takes 1–5 minutes with software OpenGL.

## Next steps, in order
1. For each unfinished branch: read its notes, look at the plane in the game, finish or take out what is half done, run the checks, merge into `claude/great-mayer-4r50ri`. Order: renderer fixes and cockpit windows first (they affect all pictures), then the four airliner branches, then Eurofighter HUD and Me 262.
2. Continue the airliners by the reality rule until the lists in their notes are done; then an independent review of both.
3. Final checks on the merged state for all seven planes: generators reproduce, `--load`, `--check`, `functest.sh`, checksums of the originals.
4. Remove or keep this folder as the owner wishes; open the pull request; watch its checks; phone the owner.
5. Later: the lists for the other five planes; the real-GPU check on the owner's computer.

## State of the unfinished branches when the work was paused
All ten branches are on GitHub with their notes files. Verdicts are those of whoever worked on each; none was checked independently, so treat "safe to merge" as "probably, after the checks listed are run".

| Branch | Verdict | To do before merging |
|---|---|---|
| `claude/wip-b748-exterior` | safe to merge | run `functest.sh b748`; look at flaps and spoilers out, open reverser, gear in mid-travel, low sun and night in the game (seen only in a quick preview); dark patch at the rear tip of each pylon. Adds a `[move]` channel `air` (wheel height above ground) in `core/models.cpp`. 594,546 → 753,194 triangles |
| `claude/wip-me262` | safe to merge | pictures right, down, night, buttons close up, gear moving; click the new gear and flap buttons by hand. `functest.sh` differs by design (`[gauges]`, `move nd`, places of gear, flaps, trim, engine switch) |
| `claude/wip-ef2000` | safe to merge | `--check` on the final build; pictures at night, low sun, HUD from the side; in the function test, switching autothrust back on gave 450 kt instead of 333 kt (probably the changed key order, not proven). Changes `core/glassef.cpp` (HUD rows end at line 312 of 440) |
| `claude/wip-b748-flightdeck` | only with fixes | night: with the flood light the board stays nearly black (the new glareshield probably hides the light strip); `functest.sh`, ray test for light leaks, `--load`, `--check` not run on the final state; seats and side walls still wrong. Small engine changes (six optional cockpit colour lines in `core/plane.cpp`, `core/cabinlight.cpp`, `tools/patches_planes.js`; radio text and stopwatch in `core/glass747.cpp`), not yet in FORMAT.md |
| `claude/wip-a320-flightdeck` | NO | the deck was rebuilt to measured dimensions (displays 159 mm not 200 mm; windscreen .42 m high at the centre post, not .78 m; main panel leans 24.5°, not 12°) and has been seen in ONE picture only. Known faults: spikes and gaps around the loudspeaker panel, lining too white, pedals hardly show, visors/blinds/side consoles not fitted to the new windows. Nothing checked. Must be merged together with the exterior branch: the top of the real windscreen lies about 20 cm outside the current hull until the nose is reshaped. Commit `35e7974` (six interior materials a plane file can colour) is safe on its own |
| `claude/wip-a320-exterior`, `claude/wip-cockpit-windows`, `claude/wip-renderer` | see their notes | no verdict was reported before the pause |
| `claude/wip-concorde-photos`, `claude/wip-cessna-photos` | NO | see their notes |

Two flight deck branches each added interior colour materials independently (A320: six materials in a commit of its own; 747: six colour lines): reconcile them into one mechanism when merging.

## Questions waiting for the owner
- Me 262: the outer pair of push buttons is taken to be the gear and the inner pair the flaps (the photos do not label them). No longer shown anywhere, because the real aircraft has no gauge for it: load factor, flap angle, distance to the runway, total fuel in kg, speed limits.
- A320: the standby compass is folded away as in every photo, so it can no longer be read. The variant assumed has data link displays and an integrated standby instrument.
- 747-8: side walls light grey or cream? Tablet holder or cup holder beside the pilots? The round clocks are gone, as on the real 747-8; time of day now only shows as arrival times.
- Bücker: remove the tail position light too (no photo shows one)?

### Added after the A320 exterior report
`claude/wip-a320-exterior`: verdict "not yet". New nose and tail cone outlines, wing 0.43 m higher with the belly fairing to match, fin further back, rudder reaching the tail cone, smooth sharklet bend, engine at real CFM56-5B size (cowl 2.20 m wide, was 2.43 m), real gear pivots with a folding side stay and a bay in the wing, cabin doors and windows at their real positions. Loads and flies; seen in only two game pictures. The reverser is built as four pivoting doors per engine (the photos show "PIVOTING DOOR" on the CFM56 cowl), not cascades; which edge opens and the 50° angle are from knowledge. Not run: `functest.sh`, `--check`. Pitfall: `plane=` with a path that is not found silently draws the built-in plane, so "after" pictures can show the old model.
Question for the owner: the cockpit windows are the most visible remaining fault on the A320: their upper edge is about 0.4 m too high and they are about 0.67 m tall instead of 0.45 m. Correcting it changes paint, shader rule and flight deck together and lowers the pilot's eye by about 0.2 m. The flight deck branch measured the same independently (windscreen .42 m at the centre post). Both branches have to be merged together.

### Added after the renderer report (`claude/wip-renderer`, notes `nativ/handover/renderer_findings.md`)
Separate commits, verdict per item by whoever did the work:
- `ccc31fd` the browser version did not build at the base commit: fixed. Merge.
- `8931dbe` one-pixel teeth at dark edges in the cockpit (cause confirmed: one contact shadow per pixel): fixed, seen in pictures. Merge.
- `709af77` orange rays across the A320's outer skin in low sun (the sun rays drawn over the finished picture counted the sky seen through the windows): fixed, seen. Merge.
- `59cf96d` hard horizon line in white paint: fixed, seen. The second line lower down is the A320's grey belly paint from the plane file (`tailband -.60`), not the renderer: ask the owner whether the hard-edged grey belly is wanted.
- `f960909` cabin at night: changed and seen, then made a fifth darker without looking again. Look once, then merge.
- `14c8394` white pixels (power of a negative number where a surface faces the camera exactly): fixed in all shaders, not looked at again. Merge after one A320 picture looking up (`ly=1.0 lx=-.25`).
- `5cef32a` turning 747 fan: streaks gone, fine grain close up, seen only at idle speed. Merge.
- `88a7756` cockpit light and outside shading on threads, fading in, kept on disk: compiles only, never run the way a player meets it. Do NOT merge before running the 747 outside and the A320 cockpit with the new test option `surf=0`, each twice with the same settings folder; if that fails, leave this commit out.
Not finished: `--check`, both `functest.sh` runs, pictures of all seven planes, `q=0`, `detail=0`.

### Added after the cockpit windows report (`claude/wip-cockpit-windows`, notes `nativ/handover/cockpit_windows_from_outside.md`, design in `nativ/PLAN.md` section 24)
Verdict: NOT YET. Before any merge: prove the pilot's view is pixel-identical (no result yet), run `functest.sh` for A320 and 747, compare the change to painted windows at distance.
Works in pictures from outside: A320 and 747 by day close up (crisp frame, seal, reveal, straight interior, view out through the far windows), A320 in low sun, both at night with the dome light off and on; Concorde and Cessna by day from the same mechanism. No plane file edits.
The owner's two observations, causes found: the rippled view inside was not the glass (the shader has no refraction); the copy of the cockpit behind the windows was bent while being fitted to the hull (a hull radius table read without interpolation, a corner pull reaching 50 cm, panes assigned triangle by triangle), all three fixed. The ragged outline was the edge and back of the cockpit lining; each window now has a traced seal and a smooth reveal.
Thresholds (width of a cockpit window in the picture): own plane from 12 px, other planes from 30 px; with reduced detail 40 and 90 px; lowest quality stays painted. Cost near: about 300,000–330,000 triangles and 4 draw calls, plus 2–3 into the shadow map.
Untested: the last fix (bright strip behind the A320's left seat at night), 747 in low sun, reduced detail, other planes in the picture, real GPU, browser. New close-ups are needed once the A320 and 747 are remodelled.
Pitfall when several builds run on one machine: `pkill -f "make -j2 linux"` matches every working copy's build.

## Progress after the pause
- **Renderer fixes: merged** into the main working branch (was `claude/wip-renderer`). All seven items checked; the threaded light calculation is kept: the first A320 cockpit frame took 10.0 s before and 2.1 s now (1.8 s with stored data); final light identical to the all-at-once result for A320 and 747; stored data that is stale, cut off or garbage is recomputed; one race found and fixed; a thread sanitizer run reported nothing. Two fixes were improved: the fan (no woven pattern at 60 and 95 % N1; very faint waves remain when enlarged) and single pixels (second cause: baked shading ran past the corners of narrow triangles). New test option `film=<n>` saves every nth picture. `functest.sh` a320 and b748 passed. Details: `renderer_findings.md`. Still untested on a real graphics card.
- Next, one at a time: Eurofighter, Me 262, 747 exterior, 747 flight deck, A320 exterior and flight deck together (the owner agreed: cockpit windows and eye point go to the measured size), cockpit windows from outside, then continuing both airliners.
- **Eurofighter: merged** (was `claude/wip-ef2000`). Head-up display: all text inside the glass above the first solid thing behind it; lines pure green and readable by day, in low sun and at night; symbols now follow the pilot's head (in a hard pull-up they were 4° wrong before); flight path marker held steadily at the edge on approach; localizer and glide path lines only when armed, gear down or within scale. Front panel after photos. The gear lever stood the wrong way round (also before this work) and is corrected. The "450 kt instead of 333 kt" in the function test is the order of the test's clicks, proven by swapping the order; all 80 action lines are identical with the old order. `functest.sh` differs by design (`hot`/`pivot` of the moved controls, `move gearLv`). Open: outside items (wing height, wheel wells and doors, nozzles at idle, foreplane droop, landing lamps), see `ef2000.md`; with negative load the lowest head-up display rows can touch the nose.
- **Me 262, second round: merged** (was `claude/wip-me262`). Real stepped board with the real gauges; gear and flap push buttons, each doing only its own thing (new click names `gearup`, `geardn`, `flapup`, `flapdn` in `core/game.cpp`, documented in FORMAT.md). From a US Army pilot's handbook of January 1946 with numbered cockpit photos: the pair of buttons at the wall is the flaps, the pair towards the pilot the gear (certain); red = down/out and blue = up/in is probable, not proven. Flap position the real way: marks 0–50 on top of the left inner flap, 20 in red, seen over the left shoulder (size and place guessed). Trim lever, nose gear door on the right, canopy 2.38 m with its frames repaired. Tested in flight at about 170 kt: gear out and in, flaps 20/55/20/0, trim, throttle, engines off and on. The mouse wheel no longer works the flaps on this plane (click and keyboard do). With full tail-heavy trim the trim lever's red disc covers about two thirds of the "gear up" button. `functest.sh` differs by design. Open: camouflage spots (shader), face of the artificial horizon, canopy height and windscreen slope, the two fuel cock levers beside the throttles; see `me262.md`. Question for the owner: should load factor be shown somewhere outside the cockpit?
- **747-8 exterior: merged** (was `claude/wip-b748-exterior`). The earlier verdict "safe to merge" was not right; faults seen in the real game and fixed: wing gear side stay ending in mid-air, gear vanishing while the doors were open, leg door hanging 1.2 m below the wing then jumping shut, parts poking through belly and wing, body gear wheels sinking into the runway before touchdown, dark closed doors, dark patch at the pylon tips, 25 cm gaps at rudder and elevators. New `[move]` channels `air`, `airbody`, `level`, `gearup` (`core/models.cpp`; the channel table in `core/plane.h` grew from 96 to 112); parts named `lid...` only shade themselves (`core/surface.cpp`). All 783 click places and switch actions identical; every line of `--reg747` identical (autoland 209 ft/min, take-off run 1078 m). 754,270 triangles (19,072 of them, the reverser grids, drawn only with the reverser open). Open, most visible first: exhaust plug colours (small shader change, described in `b748_exterior.md`), wing-root landing lamps glow but cast no beam (the engine draws one beam from the nose leg), fan blade edge narrow near the tip (shader), stowed wing and body gear overlap by about half a metre inside the well, brake hoses do not follow the tilted bogie, some panel lines break up at a grazing angle; rear cargo door, bulk door and belly covers placed from knowledge; nose gear after photos of older 747s. Cockpit window band on the hull: one photo gives about 0.75 m height (y 3.50–3.56 to 4.25–4.36), the game has 0.45 m (3.72 to 4.17); the windows wear taped covers in that photo: compare a second photo before changing. Questions for the owner: keep the white comma on the fan cones? Copy one airline's blanked windows?
- **747-8 flight deck: merged** (was `claude/wip-b748-flightdeck`). Layout after the photos; windows, posts, ceiling and side walls rebuilt to the measured size (the deck had a windscreen 0.80 m high with walls and ceiling up to 25 cm outside the hull; openings are now 0.42 m high in front, 0.57 m at the rear of the second window; from the captain's seat the view is 7–8 degrees up and 15 degrees down); pilots' seats and side walls after the photos; invented oxygen box, map case and console torch removed. Dark board at night: the engine kept the flood light strip at a fixed place 38 cm ahead of the eye while the board stands 85 cm ahead; new plane-file lines `floodstrip` and `letterglow`. ONE mechanism for cockpit colours: `inside1`–`inside6` with a surface type each (plus surface 6 matt paint, `knobcolour`), documented in FORMAT.md; the A320 work must drop its own copy of that commit and should get its own `floodstrip`. A bug also on the main branch before: the engine silently dropped the 747's 17th curve, so the speed brake lever stood at UP in flight; the limit is now 32 curves. 138 click zones (was 135), all visible and picked from the captain's eye; with the zones in the old order all 256 switch results are identical; new `clr`, `rcl`. 0 of 3.2 million rays leave except through glass (new tool `handover/tools/rays.cpp`). 981,180 triangles; plane file 3.2 MB of a 4 MB limit. Open, in order: the hull's PAINTED cockpit windows do not match the inside ones (right height, but 10–20 cm too high; suggested `[paint]` numbers in `b748_flightdeck.md`), which will show once the cockpit is see-through from outside; content of engine and navigation displays; amber lamps and gaps on the overhead; no flood light on the aisle stand; observers' seats; rear wall, doors, visors and escape hatch are guesses. Not tested: rain on the new windows, low sun from straight ahead or behind. Questions for the owner: wall colour light grey or cream (in between now); tray with two wells or a square screen beside the pilots; no clock shows the time of day any more, as on the real aircraft.
