# Realistic planes: state of the work and how to continue

This folder holds everything needed to continue the work on the look of the seven planes on a fresh machine, from the repository alone. Read this file first. The owner wants the folder to stay in the repository, also when the work is merged: it may help whoever works on it later.

## What the work is
The owner's request, in their words: improve the realism of the look of the game. Cockpits and insides "as real as possible. so no edges where there would be no edges due to low poly etc, making sure no light gets inside where no light should be, making sure the curves look good". Passenger windows see-through "like on a real plane ... when the sun is low and i look past its side i want to be able to see out the other side". Exterior reflections and surfaces like real engines and real surfaces ("optimal is real life"). All seven planes: c172, a320, b748, bu131, me262, ef2000, concorde.

## Decisions of the owner (binding)
- **Reality wins.** Where the reference photos (or solid knowledge, stated as such) show the real aircraft differs, the game follows the real aircraft, including layout: gauges and controls the real aircraft lacks are removed, real ones sit where the real ones sit, click zones move with their controls and keep their actions. Only a control without which the game cannot be operated stays, as inconspicuous as possible. Physical positions (wheels, pivots, lights) follow the real aircraft; if the game then misbehaves, the cause is elsewhere in the plane's data and that is corrected, not the position. This replaced the first instruction "no functionality should be changed".
- **No beacon or strobe the real aircraft lacks** (done for the Bücker and the Me 262).
- **Realism first, no limits on cost**; a setting dials detail down. It exists: *Optionen → Grafik → "Flugzeuge mit allen Details"*, default on, independent of the quality levels (keep it independent).
- **Focus now: the two airliners (A320, 747-8), to be fully done.** The other five planes are left as deliverable; further work on them later.
- **Git:** commits carry the owner's identity only. No `Co-Authored-By`, no "Generated with", no links to work sessions, no mention of the helpers or programs that wrote something, neither in commits nor in code nor in documents. No pull request until everything is done; when it is done and its checks have run, the owner wants a phone call. The owner does no work on the main line until then. Merged side branches may stay.
- Never edit `Flugsimulator.html` or `quellcode/` (check: `shasum -a 256 -c nativ/original/original.sha256` from the repo root).
- Reference photos are for looking at only and never go into the repository. The owner has them as `reference_photos.zip` (293 photos, folders per plane, `README.txt`, `sources.txt` with variants and licences); ask for the zip again. `briefs/photo_shot_list.md` is the list they were collected from.
- The owner's computer (a MacBook Pro M4 Max) may be used only after this work is done; a check on its graphics card is wanted then.
- 747-8: side walls light grey as on Lufthansa's aircraft; time of day as on the real aircraft (it is on the navigation display); the smaller view out, the tray beside the pilots, the white comma on the fan cones and all windows unblanked stay.
- A320: folded standby compass and the assumed variant (data link displays, integrated standby instrument) stay. Me 262: button colours stay.
- Wings that bend: wanted and done. Contrails that are disturbed by a plane flying through them: later.

## State per plane
Everything is merged into the working branch; nothing lies half finished on another one.

| Plane | Flight deck | Outside | Against photos | Notes |
|---|---|---|---|---|
| a320 | rebuilt to measured size | rebuilt to measured size | yes, several rounds and two independent reviews | `a320.md`, `review_airliners_2.md` |
| b748 | rebuilt to measured size | rebuilt | yes, several rounds and two independent reviews | `b748_flightdeck.md`, `b748_exterior.md`, `review_airliners_2.md` |
| bu131 | rebuilt | rebuilt | yes, two rounds | below |
| me262 | rebuilt, real board | rebuilt | yes, two rounds | `me262.md` |
| ef2000 | rebuilt, head-up display inside the glass | rebuilt | flight deck yes, outside first round | `ef2000.md` |
| concorde | rebuilt | rebuilt | begun, not merged (branch with "concorde-photos" in its name) | `nativ/NOTES_concorde_photos.md` there |
| c172 | rebuilt | rebuilt | begun, not merged (branch with "cessna-photos" in its name) | `nativ/NOTES_c172_photos.md` there |

For all planes: light in the cockpit (the hull keeps the sun out except through glass, light grid worked out with rays, contact shadows, dome and flood lamps, `core/cabinlight.cpp`), surfaces outside (materials 70 to 89, baked share of open sky, wires that fade, blurred fans, `core/surface.cpp`, `renderer_findings.md`), passenger windows with a cabin behind them, cockpit windows see-through from outside (`cockpit_windows_from_outside.md`), wings of the airliners that bend (`wing_flex.md`).

## Open work
### Airliners (the focus)
The faults of the second review are done; what happened to each is written behind it in `review_airliners_2.md`. The lists of what still differs from the real aircraft: `a320.md` section 3, `b748_flightdeck.md` "Still open", `b748_exterior.md` section 4. Most visible, in this order:
1. The rear parts of both flight decks are guesses (no photo): rear wall, door, lockers, third and fourth seat.
2. Joints and rivets exist on the hulls only; wings, fins and tailplanes have fewer joints than the real ones and no rivets.
3. Places of the access panels and of the butt joints behind the wings come from knowledge of the type, not from a photo.
4. Hands off, the 747-8 stays on the glide path for about 80 s only: with the autothrust holding the speed every small error in trim grows (more thrust lifts the nose). The real one has the same tendency; how strong it is there is not known.
5. The jet of hot air frays the edges of what is seen through it (wheels behind the engine).
6. Lamps of the flight decks throw no shadows; landing and turn-off lights neither.

### Other planes, for later
- **Bücker:** fuel is shown nowhere (the real plane has no gauge; the rod on the tank is modelled but fixed: needs a `fuel` channel for `[move]`; the owner wants it). Full brakes with the stick free nose it over from 10 m/s (brake force is the same for all planes: add a strength per plane; the owner wants it). Upper wing centre shows a hard colour edge from the cockpit light. Tail position light: no photo shows one. Side walls are guesses.
- **Me 262:** camouflage mottle needs shader support (separate soft spots of 10 to 25 cm); guide vanes look black, real ones are brass.
- **Eurofighter:** wing height, foreplane droop, main gear doors and wells, landing lamps on the main legs, nozzles open at idle, reheat drawn as hard discs, canopy mirrors show grey. Main wheel wells of Eurofighter and Concorde are painted areas, because `[move]` hides the doors when the gear is up.
- **Concorde, Cessna:** see their notes. Cessna: gear legs and strut end in flat caps.
- **Me 262 and Concorde, start on the final approach:** not trimmed. Hands off the Me 262 pulls up to 29 degrees within 10 s, Concorde climbs after 20 s. The cure is `finalPit`, `finalVs`, `jetFinalTrim`, `finalThr`, `finalN1` in `[start]`, as done for the 747-8.
- **Autobrake:** Concorde had none, for the Eurofighter none is known. Both files still have `brakelo` and `brakemed`, so they are slowed down to 8 m/s after a landing as they always were in the game. Setting both to 0 takes it away.

### Not tested anywhere
Frame rate and look on a real graphics card (everything was developed with software drawing); macOS and Windows in play (the Windows version builds here, the macOS version only on the build service); the browser version in play (it builds); multiplayer with the new looks.

## Next steps
1. Pull request; watch its checks; phone the owner. The last look at both airliners and the final checks are done: `final_checks.md`.
2. Later: the check on the owner's computer, the other five planes, contrails.

## How to work
- Build: `cd nativ && make -j2 linux` (3 to 4 minutes). Shaders: `xvfb-run -a build/linux/flugsimulator --check` (54 programs). Load test: `--load flugzeuge/<plane>.flugzeug`.
- Plane files: `flugzeuge/FORMAT.md`. bu131, me262, ef2000, concorde are written completely by `python3 tools/shape_<plane>.py flugzeuge/<plane>.flugzeug` (byte for byte the same). In a320, b748 and c172 scripts write marked blocks, the rest is edited by hand: `tools/cockpit_a320.py`, `tools/outside_a320.py`; `tools/panels_b748.py`, then `tools/flightdeck_b748.py`, `tools/outside_b748.py`; `tools/cabin_c172.py`, `tools/outside_c172.py`.
- Shaders are text patches of the original: `tools/patches*.js`, in the order of `patches.js`.
- `make server` builds `server/traffic.wasm` (needs `wasi-libc libc++-18-dev-wasm32 libc++abi-18-dev-wasm32 libclang-rt-18-dev-wasm32 lld`) and is due whenever a file listed under `SRVALL` in the Makefile changes, every plane file among them; `make server-check` tells. Test: `node ../server/tools/test_traffic.js 12`. The file has only what is needed to fly in it: 0.2 MB. (With shapes and cockpits of all planes packed into it, it had grown to 1.7 MB.)
- **`tools/`** here: `shot.sh` (a picture of a flight without a window, read its header), `functest.sh <plane> <new file> [old file]` (control lines, every click place and switch action compared), `slot.sh` (at most 4 game processes at once; each holds about 2.5 GB with software drawing), `freecam.py` and `views.py` (free camera for close outside views), `cockpitviews.py` (fixed folders inside, adjust them), `sheet.py` (pictures side by side), `pick.py` (what a ray meets), `meshinfo.sh`, `rays.cpp` (light leaks), `flexsim.sh` (bent wings in numbers).
- Preview without light in seconds, for both flight decks: `tools/preview_a320/quick.py PLANE_FILE OUT.png view ...`; which click zones the pilot can see: `tools/preview_a320/see.py`; click zones in the order of an older file, for `functest.sh`: `tools/preview_a320/order.py`.
- `--fly` with `list=FILE` draws many pictures in one process, one line each. Useful options: `eye=x/y/z` head somewhere else in the cockpit, `act=l_ann,-flaps` works switches by name (`act=` of an earlier line stays: a second `l_ann` switches the lamp test off again), `rx= ry= rz= sx= sy= sz= rfov=` a camera that flies along, `skip=` seconds flown before the picture, `land=1` somebody sets flaps and gear, `flood= integ= dome=` lights of the cockpit.
- Pitfalls: `plane=` with a path that is not found silently draws the built-in plane, and in a list it holds only for the first line. `secs` below .05 leaves the displays black, below about .2 the small lamps dark. Thin strips in front of the skin belong into parts called `hole...`, otherwise they leave dark smears. Lettering that must not glow at night belongs into the corner of the art picture that `letterglow` leaves dark.
- **`briefs/`**: the working instructions used so far. `rules.md`, `brief_photos.md` and `brief_airliner.md` are current; the others are the design notes written before each part of the work (partly superseded, but they explain why things are built as they are). `<work>/` in them stands for a scratch folder.
- Machine limits met: with 4 cores and 15 GB more than four game processes are too many; a picture takes 1 to 5 minutes with software drawing.

## What was done, in short
1. All seven cockpits and outsides rebuilt with finer shapes; light in the cockpit; surfaces outside; cabins behind the windows; detail setting.
2. Renderer: teeth on dark edges, white pixels, streaks of the turning fan, orange rays, hard line in white paint, light worked out on threads and kept on disk (first A320 cockpit picture 10.0 s before, 2.1 s now).
3. Eurofighter: head-up display inside the glass, symbols follow the head, real front panel. Me 262: real stepped board, push buttons for gear and flaps, trim lever.
4. 747-8 outside (gear, wells, doors, reverser cascades, pylons), flight deck (measured windows, layout after the photos), three rounds of corrections, night.
5. A320 outside and flight deck in measured size, three rounds of corrections, night, lamps of the overhead panel driven by the systems.
6. Cockpit windows see-through from outside. Bent wings.
7. Main line merged in (cirrus, higher free camera, map, radar). Second independent review.
8. Its faults corrected on both airliners, with the changes to the engine they needed: terrain display without the plain around the airport, autobrake to a full stop, trim for the final approach of the 747, complete lamp test, small file for the server.
9. Last round: joints, rivets, access panels, small lettering and registration below the wing on both airliners; pylon, exhaust nozzle and spiral of the A320; terrain display in the densities of the real computer; the 747 begins the final approach on the glide path; autobrake after a broken off take-off; rhythm of the strobes, turn-off lights, tyre smoke. Final checks: `final_checks.md`.

## Questions waiting for the owner
- None at present. Answered: the Me 262 shows no load factor anywhere (the real one had no gauge for it); the Bücker is to have no tail position light (none is needed to fly one by day today): remove it in the later session on the other planes; this folder stays in the repository and goes into the pull request; the old `wip` branches stay.
- Photos that would settle guesses: backwards from the pilots' seats in both airliners, the A320's side console, an A320 in level flight from the front or behind, nose gear and tail cone of a 747-8, a night photo of a 747-8 flight deck.
