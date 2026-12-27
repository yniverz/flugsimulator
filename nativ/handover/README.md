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
