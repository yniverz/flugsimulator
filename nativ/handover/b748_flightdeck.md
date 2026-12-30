# Boeing 747-8 flight deck: state, measurements, open work

The flight deck on top of the rebuilt outside of the plane (same plane file). First the points a merge depends on, then who draws what, the measurements and the open list.

## State before merging

- **Flood light at night: solved.** Cause: the engine kept its light strip at a fixed place, 37 cm below and 38 cm ahead of the eye. The board stands about 85 cm ahead, so the strip hung in the air almost half a metre in front of it, below the edge of the glareshield. The outer part of the board got a fifth of the light it had in the old deck, the middle as much as before, the side walls beside the strip far more; with the real, darker brown of the board and the pale real walls the board looked black beside them. The plane file now says where strips are: `floodstrip`, one under the glareshield for the board, one under its lip for the mode control panel (`glare()`).
- **Lettering lit from behind** was lost because the real lettering is small and the threshold in the shader was made for large white text on light grey. `letterglow` sets it.
- **Function:** `functest.sh` against the file before the work differs by design. All 256 switch actions (64 names, left, right, wheel up, wheel down) are identical when the click zones are listed in the old order (the test clicks them one after the other, so its later lines depend on the order); new are only `clr` and `rcl`. Every one of the 138 click zones is seen from the eye and picked by a click on it; only the middle of the flap lever zone lies behind the thrust grips, six of nine points of it are free; of the light switches at the far right of the overhead panel at least six of nine points. `[info]`, `[physics]`, `[start]`, `[gauges]`, `[crash]`, `[move]`, `[lights]`, `eye`, `curve`, `lampcell` unchanged. Changed: all `hot` and `pivot` places; `pane` (rain runs over the new window openings) and `wiper` (0.46 m instead of 0.86, to fit them); `move`: trim scales gone, second panel light knob, second runway light and logo light switch new, gear lever travels 42 mm instead of 56, dome, seat belt and no smoking selectors turn 50, 40 and 40 degrees instead of 22.
- **Light leaks:** `handover/tools/rays.cpp`, 400,000 rays from each of eight head positions: they leave only through glass, none of 3.2 million goes elsewhere.
- **Other planes:** cockpit pictures of all six pixel for pixel the same as before the engine changes (by day, the A320 also at night).
- **Speed brake lever:** it stood at UP in flight since the outside of the plane had got its new curves. The plane file has 17 `curve` lines, the engine took 16 and dropped the last one (`sblev`) silently, so the lever got the fixed channel. The limit is 32 now (`NCURVE` in `core/plane.h`).
- **Colours:** one mechanism, `inside1` to `inside6` (materials 53 to 58) with a kind of surface each, plus `panelcolour`, `plasticcolour`, `knobcolour`. The five colour lines this work had before (`interior1` to `3`, `carpet`, `seatcloth`) are gone.
- `server/traffic.wasm` has to be rebuilt, as after every change of a plane file.

## Who draws what

| Part | Source |
|---|---|
| Panels, buttons, knobs, lettering, levers, click zones (`hot`), pivots, lamp places, screen places | plane file, `[cockpit]` between `# panels begin` and `# panels end`, written by `tools/panels_b748.py` (new) |
| Lining, windows, glareshield, cheeks, ledges, aisle stand body, columns, yokes, pedals, tiller, consoles, seats, rear wall, compass; pivots of column, yoke and tiller | plane file between `# deck begin` and `# deck end`, written by `tools/flightdeck_b748.py` |
| `move` lines, `wiper` | plane file, behind `# deck end`, by hand; the `pane` lines there are written by `tools/flightdeck_b748.py` |
| Cockpit colours | `[paint]`: `panelcolour` (material 40), `plasticcolour` (46), `knobcolour` (45), `inside1` lining (53), `inside2` posts, sills, rails (54), `inside3` shells of the seats (55), `inside4` carpet (56), `inside5` seat cloth (57), `inside6` leather of glareshield and headrests (58) |
| Content of all displays: flight display, navigation display, both engine displays, windows of the mode control panel, standby instrument, flight computer pages, radio and transponder digits, compass card, green/amber lamps | engine, `core/glass747.cpp`, into a picture of 2048 x 1024; the plane file only says where a part of it appears (`screen`, `quaduv` with material 22) |
| What a click does | engine, `core/flightdeck.cpp` and `core/game.cpp` (`act`), by the name in `hot` |

`tools/cockpit_b748.js` is out of date for the whole cockpit now; do not use it.

Engine changes, all documented in `flugzeuge/FORMAT.md`: the colour lines above, `letterglow`, `floodstrip`. `core/glass747.cpp` (747 only): radio windows with "VHF L 118.300" and a standby line, smaller transponder digits; later the whole layout, see the third round.

## Finished

Seen in pictures from the captain's eye in every direction and from several other places, midday, low sun from the left and nearly ahead, dusk, night with flood light, dome light and none:

- Instrument board, mode control panel, display controls, gear panel, standby instrument, flight computers, levers, aft stand, overhead panel in three columns, glareshield, columns, yokes, pedals (first round).
- **Windows, posts, ceiling and side walls in the size of the photos (second round).** The deck had been laid out with the room of another airliner: windscreen 0.80 m high, ceiling and side walls up to 25 cm outside the hull. Now the openings lie on the hull where the photos show them (see "Windows"), the overhead panel hangs just behind the frame of the windscreen and rises to the back, breaker panels follow behind it, the ceiling slopes from there to the windows.
- Side walls: tan ledge with two rows of air holes and the plate for charts, one cream wall from the board to the rear wall, loudspeaker, round air outlet, tiller over its blue-grey plate, hand microphone, folded table, pocket with manuals, long trough, low box with air slots along the floor, box with a cup well and a square well, headset on the rear post, counter with a breaker cabinet and a torch behind the pilots. Oxygen box, map case and the torch on the console are gone.
- Pilots' seats: tan shell with straight edges and a dark bar on top, cushion with the cut-out for the column, armrests folded up beside the back, headrest between two tan arms, pedestal, rails bent outwards in front, lever box, hand wheels, pouch for the life vest, belts.
- Glareshield whose ends sweep down and back along the windscreen, leather; knobs and handle under the frame of the windscreen, track for the sun visors.

Removed because the 747-8 does not have it: round clocks on the board (time of day: see the third round), stabiliser trim scales beside the thrust levers (value is on the engine page), handles on the window posts, tiller wheel on the console, digital window for rudder trim and fuel to remain, breaker rows below the light switches; big dark sun visor plates (no photo shows them stowed).
Added click zones: `clr` and `rcl` (CANC, RCL on the display select panel).

## Windows

Measured on `b747_flightdeck_5` (747-400, same section 41 windows). The camera was worked out from 16 corners of the displays (known size) and the horizon outside: it stood at x 0.26 to 0.46, 0.47 m above the middle of the displays; remaining error 5 pixels of 2560. The lines of sight to the window edges, laid on the hull of the plane file, come out symmetrical left and right of the middle post to within 1 cm and agree with lines from `_3`, `dim_light_1` and `dim_light_2`. Heights of the clear opening in the plane's coordinates (y):

| Edge | y | azimuth from z -29.7 |
|---|---|---|
| Windscreen, upper edge at the middle post / outer corner | 4.01 / 4.03 | 4 / 50 degrees |
| Windscreen, lowest visible point (the glareshield hides the rest) middle / outer | 3.74 / 3.64 | 4 / 42 |
| Second window, front edge top / bottom | 4.05 to 4.08 / 3.61 | 60 to 63 / 49 |
| Second window, rear edge top / bottom | 4.05 to 4.08 / 3.49 to 3.50 | 67 to 72 / 71 to 74 |

So the band runs from about 3.50 at the back and 3.62 in front to 4.01 to 4.08: 0.42 m high in front, 0.57 m at the rear of the second window. Uncertainty about 3 cm, plus the assumption that the deck sits at the right height in the hull. The painted band on the hull (3.72 to 4.17) has about the right height but lies 10 to 20 cm too high; the outside photo with taped covers gave the same lower edge (3.50 to 3.56), its upper edge (4.25 to 4.36) belongs to the covers. The hull was not changed. Posts: middle post 172 mm wide between the panes below and 216 mm above, second post about 15 cm, third about 20 cm. The third window's rear edge and the hidden lower edge of the windscreen are estimates.
From the captain's eye: 7 to 8 degrees up to the frame of the windscreen, 15 degrees down over the glareshield.
Since then the hull has the same windows: `pane1` to `pane3` in `[paint]` are the corners `W` of `tools/flightdeck_b748.py` moved straight out to the skin. Change both together (`cockpit_windows_from_outside.md`).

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

## Third round: what changed

- **Displays** (`core/glass747.cpp`) laid out after `b747_flightdeck_overhead_2` (D-ABYL, a 747-8, all four upper screens lit), `b747_flightdeck_overhead_1` and `b747_flightdeck_1`; the lower engine page after `b747_flightdeck_night_1` (747-400). Navigation display: boxes with range and kind of map beside the heading, no range arcs (a tick half way up), radio data below in green with white numbers, RNP, ANP and GPS below, map choices (ARPT, STA, WPT, TERR) at the left. Engine page: tubes with a round foot, engines in four even columns, messages at the top right, GEAR box with its label below, stabiliser scale with green take-off band, weights and temperatures in the lower right. Flight display: 51 pixels for 10 degrees, compass segment with the selected heading inside it. Everything shown before is still shown; stabiliser, gross weight and air temperature moved from the lower to the upper engine page.
- **Time of day:** the real 747-8 has it on the navigation display, upper right, below next point, arrival time and distance: hours, minutes and seconds in white, "UTC" in blue. Seen on both navigation displays of `b747_flightdeck_overhead_2` and `_overhead_1`. Built there, driven by the clock of the game. `b747_flightdeck_1` and `_2` show other pages on these screens and no clock on the board. The stopwatch of the CLOCK button (`chrono`) runs on the line below as CHR; that button and stopwatch belong together there is known of the type, the exact place of the stopwatch is a guess (no photo shows it running).
- **Lining** light grey (`inside1 .45 .438 .405`), judged against the brown of the board on `b747_flightdeck_2`; posts a little darker and less orange. On `_overhead_1` the ceiling looks darker and warmer under its lamps; no photo shows the ceiling of a Lufthansa aircraft in daylight.
- **Aisle stand at night:** `floodspot`, a lamp in the overhead panel, on the knob of the flood light. It throws no shadows.
- **Overhead panel:** SYS FAULT, ENG PUMP PRESS, GEN CONT OFF and bleed ENG OFF are amber while the engines stand still (cells `oOFF`, `oPRESS`, `oSYS_FAULT`), and in the lamp test. The other small lamps stay dark. Breaker rows with gaps and coloured collars.
- **Breaker panel behind the right seat** painted darker than the limit of `letterglow`: only its lettering glows. White placards lie in the lowest strip of the art picture, from which nothing glows (fourth number of `letterglow`).
- **Seats:** both observers' seats are of the kind of the pilots' seats without the cut-out; recess at the back of the headrests, piping, readable placards (text of `b747_flightdeck_4`, a 747-400), cushions in the taupe of `_2` and `_overhead_2`. The second observer's seat was standing in the counter; it stands 0.86 m left of the middle now, in front of the rest compartment door.
- **Posts** with two ribs and bolts, green edge and yellow sealant of the panes (`_4`, `_5`). Beside each pilot a box with cup well and square well (`_2`).
- **Rear wall**, from knowledge of the type, not from a photo: panels that open when the pressure falls, joints, axe, smoke hood box, brown door frames.
- **File:** `both()` writes the right half only; `mark` and `again` in the plane file mirror it. 3.2 MB became 2.5 MB. 586,626 triangles.

## Night, compared with `b747_flightdeck_night_1`

With the panel light up the lettering glows amber now (`letterlamp`), the displays are 2.4 times as bright with a faint blue in their dark parts (`screenlamp`; the photo, a 747-400, has them black) and throw a little light on what is near (`screenlight`). With `letterlamp` the numbers of `letterglow` mean something else (FORMAT.md): the third is the left edge of the part that is never lit, so .001 keeps the placards in the lowest strip dark. Lettering of the breaker panels is painted below the limit and stays dark. All 803 click places and actions and all control lines identical. In the photo the board itself is darker and more orange than the game's with the flood light fully up; half way up it agrees.

## After the second independent review

What was wrong and why: `review_airliners_2.md`. New here:
- `Panel.pb` in `panels_b748.py`: a key with a name and a lamp gets only a piece of the lamp cell (`lampcut`): names beginning with `m` and `e` the green bar below the name, `o` and `x` the amber lower half. `x...` lights only in the lamp test.
- Overhead panel after `b747_flightdeck_1` and `_4`: everything lies 62 mm further forward, up to the front edge (a second `Panel` over the same picture), behind it the rearmost row: emergency transmitter, tests, emergency lights, audio of the observer, service interphone, fuel transfer, light of the cabin, plain covers. DOME stands in the row of the light knobs now. The names in the rearmost row come from `_4` (747-400) and partly from knowledge.
- Thrust lever stand after `b747_flightdeck_pedestal_2`: SPEED BRAKE and FLAP on the grips, light strips that close the slots, sector of the flap lever with gates, take-off keys on the inner levers, two CURSOR CONTROL panels.
- `inner()` in `flightdeck_b748.py`: the strips of the ceiling lead round the front corners of the panel. Panes: one green edge. Compass: material 23. Placards that must not glow lie below 3702 in the art picture.
- Checks against the file before this round: control lines that differ: `[start]` of the final approach, `wiper` and `move wip...`, eight `lampcell`, places of `hot` and `pivot` on the overhead panel, `move holeG`, `move wipo%`. All 256 switch results identical with the zones in the old order; 138 zones seen and picked (tightest: flap lever 6 of 9).
- Light: from eight head positions no leak, except about 35 of 400,000 rays from (.30, 3.80, -30.20) and its mirror place, which graze the edge between frame and overhead panel; it was so before.

## Still open, in priority order

1. The third flight computer on the aisle stand shows the same page as the other two; the real one often shows ACARS or maintenance pages.
2. Sun visors, hatch, doors and rear ceiling: no usable photo, everything there stays a guess.
3. The tray (`_2`) exists beside a square screen on a sloping box (`_1`); the tray is built.
4. Glow of the panel light on the glareshield and the side walls near the board is a little stronger than on `b747_flightdeck_night_1`; the lamp over the aisle stand shines through the grips of the thrust levers (no shadow).
5. The display frames have no reflections of the screens that the photos show.

Labels that are guesses: display select panel (ENG, STAT, ELEC, FUEL, ECS, FCTL, HYD, DRS, GEAR, INFO, CHKL, CANC, RCL), flap limit speeds, call sign plate "BR-FK", names on breakers, right half of the ground proximity strip.
The knob NO SMOKING stands beside SEATBELTS so that the switch stays reachable; on D-ABYA only SEATBELTS is there, a 747-400 (5) has both. The flood light is only on the overhead panel (GLARESHIELD FLOOD) and by its key.

## How to work on this

- `cd nativ && python3 tools/panels_b748.py flugzeuge/b748.flugzeug && python3 tools/flightdeck_b748.py flugzeuge/b748.flugzeug`, both write only between their marks. Needs numpy. Then `make -j2 linux`.
- Both scripts use the same own coordinates: floor y 0, eye (-.55, 1.24, -14.02), offset (0, 2.69, -16.14) to the plane. `W` in `flightdeck_b748.py` holds the corners of the windows; the script writes the `pane` lines for the rain from them. `OHC`, `OHL`, `SL` and `glip()` there place the overhead panel and the light panels of `panels_b748.py`; run that script first, then `flightdeck_b748.py`. The shape of the board's upper edge exists in both (`board()` and `bedge`); the stand's slope as well (`A0`, `B0` and `stand()`). Change them together.
- The art picture is 4096 x 4096 and 86 % full; `place()` finds free room, large panels are reserved first in `BIG`. The panels of `flightdeck_b748.py` keep fixed places.
- One picture: `build/linux/flugsimulator --fly out.bmp type=2 scen=2 cam=0 wx=0 wind=0 turb=0 secs=.01 w=960 h=540 hour=12.5 ly=-.3` under `xvfb-run -a`. `--fly x.bmp list=FILE` with one picture per line saves most of the time. `flood` and `dome` keep their value from one line of the list to the next: set them in every line. Do not combine `list=` with `plane=` for the same plane: from the second line on the old plane or black displays appear. Build the plane in instead.
- To stand where a photographer stood, change `eye` in a copy of the plane file and load it with `plane=`. Used: middle behind the seats (0, 4.0, -29.4) for photo 3 and 2, (0, 4.45, -29.05) with `zoom=-.6` for photo 1.
- After copying an older plane file back, `touch` it, otherwise `make` keeps the old one.
- `both()` mirrors by the sign in `P()`: inside, `e = +1` is always the outer side.

## Questions for the owner

None at present. Decided: light grey walls, the tray, time of day as on the real aircraft.
