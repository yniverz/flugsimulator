# Final checks of the work on the planes

State: the last round (joints of the hulls, start on the final approach, lights and the rest of `README.md`, "What was done", point 9). "Start" is the state before that round. Linux, software drawing.

| Check | Result |
|---|---|
| Build, Ubuntu 24.04, clang 18.1.3 with libstdc++ 14 (what the build service has) and 13 | no warning, no error. Two files used `std::copy` and `std::clamp` without naming `<algorithm>`: corrected |
| `--check` | 54 programs compile and link, GL error 0 |
| `--load`, all seven planes | ok. A320 743,531 triangles, 263 kt 900 m; 747-8 1,071,558, 249 kt 1009 m (both flights as before) |
| `original.sha256` | all lines OK |
| Generator scripts | all eleven reproduce the seven plane files byte for byte |
| Windows version (`make win`, clang and mingw-w64) | builds, 3.9 MB; not run |
| Browser version (`make web`) | builds, 6.1 MB; not run |
| macOS version | not built here |
| `make server-check` | up to date (rebuilt: 0.2 MB). `test_traffic.js 12`, `test_radar.js`, `test_update.js`: all right |
| `make perf`, `make route` | 0 of 157 values outside the tolerance; all routes all right |
| `--regplane 1`, `--reg747` | identical line by line with the start |
| Plane files | largest 3.1 MB (limit 4) |
| Commits | one author, no foreign lines, no links; no photo in the repository |
| FORMAT.md | explains every statement of the two airliners (new section "Reference") |

## Functions

`functest.sh` against the start: A320 929, 747-8 803 click places and switch actions identical. Control lines that differ, all wanted: `[start]` of the final approach on both (`finalPit`, `finalVs`, `finalThr`, `finalN1`; 747-8 also `finalV`, `jetFinalTrim`), 747-8 new `move holeV%` (lettering on the nose gear doors).

Against the plane files of the main line:

| Plane | Click zones | What differs |
|---|---|---|
| Cessna | 16, all the same | nothing |
| A320 | 116, now 117; same names | places of zones, pivots, panes, eye (measured flight deck), lamps, outside moves, six contact points, start values |
| 747-8 | 135, now 138; new `clr`, `rcl` | the same kinds; `[physics]` the same |
| Bücker | 3, the same | one zone moved with its lever, gauges of the real board, stance |
| Me 262 | `gear`, `flaps` became `gearup`, `geardn`, `flapup`, `flapdn` | the real one has push buttons |
| Eurofighter | 21, the same names | places: real front panel |
| Concorde | 27, the same | four outside moves |

The five planes besides the airliners were not touched in the last round.

## Pictures

Cockpit by day, two views outside by day, cockpit by night for each plane, looked at one by one: nothing broken. For the five other planes the program with the engine of this state and the two airliner files of the start gives 20 pictures that are identical to the start in every pixel. With the new airliner files 2 to 63 pixels in eight of them differ: the airliners parked at the airport far away.

## Autobrake

| Plane | Before this whole work | Now |
|---|---|---|
| A320, 747-8 | after a landing down to 8 m/s, nothing after a broken off take-off | to a stop and held, until thrust or the pedals switch it off; broken off above 72 kt likewise, in the upper position with full brakes (A320 from 62 m/s: 580 m, 747-8: 600 m) |
| Concorde, Eurofighter | after a landing down to 8 m/s | the same as before. Concorde had no autobrake, for the Eurofighter none is known: see `README.md`, "Other planes" |
| Me 262 | none | none |

## Final approach, hands off, autothrust on, still air

| | Start | Now |
|---|---|---|
| 747-8, rate of descent | 1040 to 1160 ft/min | 840 to 890 ft/min (path: 850) |
| 747-8, distance from the glide path | 58 m below after 60 s | within 7 m for 80 s |
| A320, distance from the glide path | 13.5 m above after 60 s | within 3 m |

## Frame time outside, close to the hull (software drawing, 720 x 480, ten pictures each)

| 747-8, front door from walking distance | Before the last round | Now |
|---|---|---|
| Round 1 | 4144 ms | 4067 ms |
| Round 2 | 4185 ms | 4308 ms |
| Round 3 | 4015 ms | 4769 ms |
| Average | 4114 ms | 4381 ms (+6 %) |

Single runs scatter by about 5 %, and the third run of the new state stands apart. A cost of the joints and rivets of a few per cent is possible; it cannot be told from the scatter here. The A320 was not measured in this round. A real graphics card is untested.

## Never tested

A real graphics card; macOS and Windows in play; the browser in play; multiplayer with the new looks.

## Cross-check of the last round by a second pair of eyes

Looked at again after the pull request was opened, with nineteen close views of both hulls, engines and undersides by day and at low sun: joints, rivets, access panels and lettering are clean, lettering reads the right way round on both sides, nothing breaks up at flat angles. By the numbers: the 747-8 on the final approach descends at 890 ft/min hands off at 20 s and 60 s; after the automatic landing (`scen=3 land=1`) the 747-8 stands at 300 s and the A320 at 320 s. Terrain display and tyre smoke looked at: plausible.

One fault found, older than the last round: at a flat angle the picture of the wing in the hull had a torn white edge on both airliners (the picture of the plane in itself is not smoothed at flat angles). It now fades out below about 17 degrees and leaves sky and ground (`blurred()` in `tools/patches_surface.js`); this applies to every plane with `finish`. Not looked at again: the rhythm of the strobes and the beams of the turn-off lights (stills do not show them), flicker in motion.
