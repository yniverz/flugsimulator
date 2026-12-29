# Boeing 747-8 flight deck: state, measurements, open work

The flight deck on top of the rebuilt outside of the plane (same plane file). First the points a merge depends on, then who draws what, the measurements and the open list.

## State before merging

- **Flood light at night: solved.** Cause: the engine kept its light strip at a fixed place, 37 cm below and 38 cm ahead of the eye. The board stands about 85 cm ahead, so the strip hung in the air almost half a metre in front of it, below the edge of the glareshield. The outer part of the board got a fifth of the light it had in the old deck, the middle as much as before, the side walls beside the strip far more; with the real, darker brown of the board and the pale real walls the board looked black beside them.. The plane file now says where strips are: `floodstrip`, one under the glareshield for the board, one under its lip for the mode control panel (`glare()`).
- **Lettering lit from behind** was lost because the real lettering is small and the threshold in the shader was made for large white text on light grey. `letterglow` sets it.
- **Function:** `functest.sh` against the file before the work differs by design. All 256 switch actions (64 names, left, right, wheel up, wheel down) are identical when the click zones are listed in the old order (the test clicks them one after the other, so its later lines depend on the order); new are only `clr` and `rcl`. Every one of the 138 click zones is seen from the eye and picked by a click on it; only the middle of the flap lever zone lies behind the thrust grips, six of nine points of it are free. `[info]`, `[physics]`, `[start]`, `[gauges]`, `[crash]`, `[move]`, `[lights]`, `eye`, `curve`, `lampcell`, `pane`, `wiper` unchanged. Changed: all `hot` and `pivot` places; `move`: trim scales gone, second panel light knob, second runway light and logo light switch new, gear lever travels 42 mm instead of 56, dome, seat belt and no smoking selectors turn 50, 40 and 40 degrees instead of 22.
- **Light leaks:** `handover/tools/rays.cpp`, 400,000 rays from each of eight head positions: they leave only through glass (one single ray of 3.2 million at the edge of a pane, the same one as in the old deck).
- **Other planes:** cockpit pictures of all six pixel for pixel the same as before the engine changes (by day, the A320 also at night).
- **Colours:** one mechanism, `inside1` to `inside6` (materials 53 to 58) with a kind of surface each, plus `panelcolour`, `plasticcolour`, `knobcolour`. The five colour lines this work had before (`interior1` to `3`, `carpet`, `seatcloth`) are gone.
- `server/traffic.wasm` has to be rebuilt, as after every change of a plane file.

## Who draws what

| Part | Source |
|---|---|
| Panels, buttons, knobs, lettering, levers, click zones (`hot`), pivots, lamp places, screen places | plane file, `[cockpit]` between `# panels begin` and `# panels end`, written by `tools/panels_b748.py` (new) |
| Lining, windows, glareshield, cheeks, ledges, aisle stand body, columns, yokes, pedals, tiller, consoles, seats, rear wall, compass; pivots of column, yoke and tiller | plane file between `# deck begin` and `# deck end`, written by `tools/flightdeck_b748.py` |
| `move` lines, `pane`, `wiper` | plane file, behind `# deck end`, by hand |
| Cockpit colours | `[paint]`: `panelcolour` (material 40), `plasticcolour` (46), `knobcolour` (45), `inside1` lining (53), `inside2` posts, sills, rails (54), `inside3` shells of the seats (55), `inside4` carpet (56), `inside5` seat cloth (57), `inside6` leather of glareshield and headrests (58) |
| Content of all displays: flight display, navigation display, both engine displays, windows of the mode control panel, standby instrument, flight computer pages, radio and transponder digits, compass card, green/amber lamps | engine, `core/glass747.cpp`, into a picture of 2048 x 1024; the plane file only says where a part of it appears (`screen`, `quaduv` with material 22) |
| What a click does | engine, `core/flightdeck.cpp` and `core/game.cpp` (`act`), by the name in `hot` |

`tools/cockpit_b748.js` is out of date for the whole cockpit now; do not use it.

Engine changes, all documented in `flugzeuge/FORMAT.md`: the colour lines above, `letterglow`, `floodstrip`. `core/glass747.cpp` (747 only): radio windows with "VHF L 118.300" and a standby line, smaller transponder digits, running stopwatch "ET mm:ss" at the bottom of the navigation display.

## Finished

Seen in pictures from the pilot's eye and from the places of the photographers, midday, sun from ahead and behind:

- Instrument board in its real width with flight displays in front of the pilots (they were outboard, at 0.795 m), navigation displays beside them, lower engine display between the two flight computers on the sloping forward stand.
- Mode control panel, display control panels, display select panel, gear panel with autobrake selector, standby instrument, source selectors, brake and ground proximity strips.
- Thrust levers with black housings, joined cream grips and reversers; speed brake, flap lever, fuel control panel, parking brake lever, aft stand with radios, audio panels, third flight computer, trims, printer.
- Overhead panel in three columns with two breaker panels behind it.
- Glareshield with shoulders and sloping ends, light panels at the ends, cheeks, ledge under the windows, wall tiller, column and yoke shape, board between the pedals, brown compass housing.
- Boeing brown, tan posts, light lining, purple-grey carpet, dark leather headrests.

Removed because the 747-8 does not have it: round clocks on the board (time of day is now only visible as arrival times on the navigation display and in the flight computer), stabiliser trim scales beside the thrust levers (value is on the engine page), handles on the window posts, tiller wheel on the console, digital window for rudder trim and fuel to remain, breaker rows below the light switches.
Added click zones: `clr` and `rcl` (CANC, RCL on the display select panel).

## Facts from the photos

Real 747-8: `b747_flightdeck_1` (test aircraft N6067E), `b747_flightdeck_2` (D-ABYA), `b747_flightdeck_overhead_2` (D-ABYL), `b747_flightdeck_pedestal_1` and `_2` (test aircraft; the grey and red test boxes are not standard). `b747_flightdeck_overhead_1`: variant not stated, its board looks like a 747-8.
747-400: `b747_flightdeck_3`, `_4`, `_5`, `b747_flightdeck_dim_light_1..3`, `b747_flightdeck_night_1`. Differences seen there: round clocks, round standby instruments (4, 5, dim lights), trim scales beside the levers, autobrake selector on the aisle stand, two selectors above the displays instead of one.

Scale: a display with its frame is taken as 209 mm wide (assumption, everything else follows from it; about 5 % uncertain). Millimetres, x from the middle, y from the middle of the displays, up is positive.

| Item | Value | Photo |
|---|---|---|
| Navigation display / flight display, middle | x 322 / 538 | overhead_2, 3 |
| Instrument board half width, lower edge | 860, y -190 | 3 (747-400) |
| Upper engine display controls | 210 x 57, y +99..+155 | overhead_2 |
| Standby instrument panel | x -212..-108, 274 high | overhead_2 |
| Gear panel | x +107..+211, 278 high; autobrake selector at its lower end | overhead_2, 2 |
| Source selectors | five, x 779 | 2, 3 |
| Brake pressure gauge | x -341, y -142 | overhead_2 |
| Mode control panel with display controls | 828 wide, 82 to 84 high: 139 + 477 + 74 + 135 | overhead_2 |
| Aisle stand | about 530 wide at the flight computers, 465 behind; three units of 146 side by side | 2, pedestal_1 |
| Lever slots from the middle | speed brake -157, thrust about 47 apart, flaps +166 to +177; grips 38 wide and touching | pedestal_2 |
| Aft stand below the middle of the displays | 340 to 410 (pitch of the camera unknown) | 3 |
| Pedal openings | two for each pilot, 170 left and right of his middle, with a board and a cream crank between them | 3 |
| Yoke | about 365 wide, 210 high | 3 |

Colours: panels mid brown; posts, sills and rails lighter tan; side walls light grey (2) to cream (1, 4, 5); glareshield dark grey-brown, not black; column and yoke very dark olive brown, half gloss; knobs cream; carpet purple-grey; seat backs tan shells, tweed at the sides, sheepskin on cushion and back, headrest dark grey-blue or grey-brown leather. The fleece look of the seat covers is right for the real aircraft.
Tiller: a crank with a round grip on the side wall below the window, over a leaf-shaped blue-grey plate (1, 2, 4, 5).

## Differences not yet corrected, in priority order

2. Seats (`seat()`): the real cushion has a deep U-shaped cut-out in front for the column (1, 5); large tan backs with straight edges, long upholstered armrests folded up beside the back, lever box and black hand wheels at the front inner corner, cream or tan discs that carry the headrest (1, 3, 4); belts black.
3. Rails (`seat()`): real ones are light metal rails with a bend outward at the front (1, 2, 4), ours are two straight bars.
4. Side walls (`console()`, `cheeks()`): a long map pocket is let into the wall, on some aircraft a hinged table; the 747-8 has a tablet or a square screen on a sloping box where the cup holder is (1), or a tray with a round and a long well (2). Our oxygen box with red flaps, map case and torch on the console are inventions. The ledge should have long rows of air slots and a flat clip (5). Hand microphone hangs on a coiled cord below the ledge (1).
5. The loudspeaker in the cheek (`cheeks()`) is still half buried in the wall; the holes need 2 to 3 mm more distance. The tiller hides partly behind the ledge from the pilot's eye and was never seen from close.
6. Overhead (`overhead()` in `panels_b748.py`): the breaker panels run much further back, about 1.5 times the length of the switch panel, with a recessed middle strip (4); the small lamps are lit amber when systems are off (5); fire handles, start knobs and landing light switches are right in place and count, names of the rest partly from knowledge of the type. Sides of the overhead: light brown rails, a loudspeaker, an oval lamp and a deep square pocket on each side (1, 4). Our dark sun visors, their rail, the escape hatch and the black gaspers are guesses.
7. Windscreen posts: real ones are broader (middle post about 150 to 180 mm across, 3 and 5), flat-faced with visible screws; ours are narrow and round. Needs the hull windows, see below.
8. Windscreen frames above: small black knob rows of the visors or lamps hang under the brow (3, dim_light_2), not modelled.
9. Display content (`core/glass747.cpp`): the real upper engine display is emptier, bars start at the top left in groups of four, amber list at the right, gear and flaps at the lower right (overhead_2). Navigation display shows range and map boxes at the top, radio data in green at the bottom. The lower display has a violet or blue tint only because of reflections.
10. Lettering is hard to read from the pilot's eye at 960 x 540; not checked at full size. Real lettering is white and thin.
11. Handset behind the stand sits on its box correctly, the curled cord needs a look. Behind it the real aircraft has a cream or black telephone and a larger box (4).
12. Rear wall, doors and rear ceiling: no usable photo. Everything there stays a guess.

Labels that are guesses: display select panel (ENG, STAT, ELEC, FUEL, ECS, FCTL, HYD, DRS, GEAR, INFO, CHKL, CANC, RCL), flap limit speeds, call sign plate "BR-FK", bag names on breakers, right half of the ground proximity strip, where the stopwatch is shown.
The knob NO SMOKING stands beside SEATBELTS so that the switch stays reachable; on D-ABYA only SEATBELTS is there, a 747-400 (5) has both. The flood light is now only on the overhead panel (GLARESHIELD FLOOD) and by its key, no longer on the aisle stand.

## Needs the outside of the plane

The openings of the flight deck windows in the hull decide the posts. The three windows on each side are fixed by `W` in `flightdeck_b748.py`, `pane` in `[cockpit]` and `cockpit`, `panes1`, `panes2` in `[paint]`; broader posts must be changed in all of them together.

## How to work on this

- `cd nativ && python3 tools/flightdeck_b748.py flugzeuge/b748.flugzeug && python3 tools/panels_b748.py flugzeuge/b748.flugzeug`, both write only between their marks. Needs numpy. Then `make -j2 linux`.
- Both scripts use the same own coordinates: floor y 0, eye (-.55, 1.24, -14.02), offset (0, 2.69, -16.14) to the plane. The shape of the board's upper edge exists in both (`board()` and `bedge`); the stand's slope as well (`A0`, `B0` and `stand()`). Change them together.
- The art picture is 4096 x 4096 and 79 % full; `place()` finds free room, large panels are reserved first in `BIG`. The panels of `flightdeck_b748.py` keep fixed places.
- One picture: `build/linux/flugsimulator --fly out.bmp type=2 scen=2 cam=0 wx=0 wind=0 turb=0 secs=.01 w=960 h=540 hour=12.5 ly=-.3` under `xvfb-run -a`. `--fly x.bmp list=FILE` with one picture per line saves most of the time. Do not combine `list=` with `plane=` for the same plane: from the second line on the old plane or black displays appear. Build the plane in instead.
- To stand where a photographer stood, change `eye` in a copy of the plane file and load it with `plane=`. Used: middle behind the seats (0, 4.0, -29.4) for photo 3 and 2, (0, 4.45, -29.05) with `zoom=-.6` for photo 1.
- After copying an older plane file back, `touch` it, otherwise `make` keeps the old one.
- `both()` mirrors by the sign in `P()`: inside, `e = +1` is always the outer side.

## Questions for the owner

1. Which cabin colour: light grey walls as on the Lufthansa aircraft (2) or cream as on the test aircraft (1)? The file now has a light cream-grey in between.
2. Tablet holder or cup holder beside the pilots? Both exist on real 747-8s.
3. Is it acceptable that the time of day is no longer shown on a clock?
