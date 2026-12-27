# Concorde after photos: unfinished state

This branch corrects the Concorde (flight deck and outside) against 57 reference photos. The work was stopped in the middle. The plane file loads and flies, but **most of the new flight deck has never been looked at in the game**, only in a rough preview without textures. Photos are named by file name without `.jpg`; they are not in the repository and must not be put there.

Coordinates as in the plane files: metres, x right, y up, z to the back, nose tip at z -33.8.

## 1. State of this branch

"Seen in the game" means a picture of the real program. "Preview" means a simple ray tracer with flat colours.

### Finished and looks right (seen in the game by day)
| Part | What was done |
|---|---|
| Visor | the cage of thin rods with a hoop is gone; front end at z -28.40 instead of -29.35; flat white bars, two flat panes with a ridge between them, a bent pane on each side, a flat one below that, rounded corners, white band in front and behind. The front end and what lies below the glass were changed again afterwards, see below |
| Strakes | new, on both sides of the nose, z -25.96 to -23.85, y about -.24, .24 wide |
| Intakes | sharp corners, white walls and ramps, black mats behind the upper lip, on the side walls and on the dividing wall |
| Wing | black mats in six pieces below the front edge, x 1.75 to 7.1 |
| Nozzles | side plates beside the shells, slanted fences above them, two corrugated inner sheets, four plates per nozzle that stand into the jet, 24 hinges on the primary nozzle |
| Main gear | thick long leg housing, short piston, side brace with lock, steep front brace, links, block on the beam, deflector in front of the front wheels, 20 bolts drawn on the rims (`hubs 20`) |
| Nose gear | the jack now leans to the rear, not to the front; two side struts; steering jacks as a cross bar; guard with arms over the tyres, plates beside the wheels and a low board behind. The two lamps on the leg are gone |
| Tail wheels | long trailing arm with fairing hinged in front, shock strut, two small open doors, dark opening |

### Done, but not seen in the game (preview only, or not at all)
- Visor: skirt from its front end down to the nose, lower edge moved down (`vs`), dark bay as wide as the visor, dark area on the hull between nose joint and windscreen (`dark`, `onfront`). A thin light ring at the joint (z about -26.6) is still visible in the preview.
- White bar on the hull between the two side windows (az 1.48). Not looked at in any picture. Check from inside too: material 60 is not hidden from the pilots.
- Rear part of the engine boxes from z 9.64: material changed from 85 to 73, because 85 was too light and blue. Not looked at. It may now be too brown or too shiny. Side plates and fences are still 85.
- `joints` strength .11 to .08; landing light moved from the nose leg to 0 -1.36 -20.1. **No lamp is modelled there**: the light comes out of the bare belly.
- Cover of the rudder jacks (two pieces, y 4.24), blade aerials (two on the back at z -13.4 and -4.5, one below at -9.0). Their number and place are not measured.
- Flight deck, all of it except the view straight ahead: new control columns, dark window frames, quilted roof lining, dark lining in the rear, moulded coaming with ribs, row of four red engine handles in front of the overhead panel, white switches and coloured captions at the flight engineer, grey seats, tiller handle, lighter desk, new panel colours. The night look with the darker lining is untested.
- Visor lowered: only a short hole test was run at nose position 12, on an earlier version. No picture of any lowered position, from inside or outside. The visor must disappear in the nose; it was only worked out on paper that it does.
- Reverse on, gear moving, low sun, overcast: no pictures of the new state.

### Looks wrong or half done
- **Visor from inside**: the rear white band shows as a large dark sheet left and right in front of the first side window, with a slightly wavy, polygonal edge; landscape shows between it and the fuselage. It hides more of the view than in reality. In the only picture of the new flight deck this is the worst fault. The rear ends of the panes were moved back (`zr_`) but the band still begins at z -25.30.
- The visor hood stays polygonal from inside (about 14 to 18 steps along z, coarse steps across near the corners).
- **Ribs of the coaming**: hardly visible or not visible in the only game picture. The photos show them clearly. They may be too low (9 to 11 mm) or too close in colour.
- The window corner beside the pilot's head still has visible facets; not touched.
- A small part of the panel is newly covered from the pilot's eye: 365 of 658,127 rays on painted faces and displays (.06 %), at the edges of the pedestal and lower panel (handles) and at the top edge (coaming). No click zone is covered.
- Tail wheels: arm and fairing turn with the old `[move]` around z 19 and swing through the hull while the gear moves.

### Checks on this state
| Check | Result |
|---|---|
| generator run twice | identical |
| `--load` | ok, 444,696 triangles (before 425,124), file 892 kB (before 738 kB) |
| `[move]`, `[gauges]`, click zones, pivots, physics compared as text | identical |
| every switch action in the running game | **not finished**: the comparison was broken off for lack of time; run it before merging |
| rays from 8 head positions | none leaves where the hull is closed, none without glass (nose up); nose at 12 was only tested at three positions and on a version before the last changes of the visor |
| fingerprint of the original (`original.sha256`) | all OK |
| `--check` | not run on this branch |
| `server/traffic.wasm` | not rebuilt; `make server-check` will fail until it is |

## 2. What the photos show

Airframes: G-BBDG (102) is a development aircraft of production standard. G-BOAA, G-BOAB, G-BOAD, G-BOAF, G-BOAG and the aircraft of Sinsheim, Le Bourget and the Air France aircraft in `concorde_from_above_1` and `concorde_intake_3` are service aircraft, as far as captions and markings tell. `concorde_wing_top_1` and `_2` are G-AXDN (101, pre-production). `concorde_visor_prototype_solid_1` is the prototype 002 (G-BSST): metal visor with two small windows, another panel, another coaming; nothing was taken from it. `concorde_visor_outside_1` to `_3`: airframe not named, production visor.

Positions measured in the photos were scaled from the known length (61.66 m) in oblique pictures: about +-.3 m along the hull unless noted.

### Nose, visor, windows
- Six panes: two flat ones with a slight ridge in the middle, one bent on each side, one flat, roughly triangular pane with five corners below each of those (`concorde_visor_outside_2`). No hoop across. Bars flat, white, flush, about 3 to 4 cm wide in front, with a row of flush screws. Front corners of the bent panes round. Sure.
- White band in front of the panes, triangular pieces below the middle panes; behind the panes a white band whose joint with the hull has the shape of a flat M. Sure. The M is not modelled.
- Front end of the visor about 72 % as wide as the nose there (`concorde_visor_outside_2`).
- Dark slot in the nose with the visor down: z about -28.2 to -26.5 (`concorde_whole_1`, `concorde_whole_2`). From this comes the front end at -28.40.
- Below the glass everything is dark grey-brown, with small bonded wires on the panes. Glass tinted grey-brown.
- Two side windows on each side, separate, with a white bar of about 10 cm. The first is a leaning four-sided window, the rear one has a slanted rear edge. The first slides open; its opening has a thick black edge (`concorde_flightdeck_windows_outside_1`, `_2`).
- Joint of the drooping nose slanted: further back at the top than below by about 1 m (`concorde_whole_1`). In the game it is upright.
- Strakes: z about -25.9 to -23.8, y between -.05 and -.3, front corner round, thin (`concorde_whole_1`, `_2`, `concorde_overcast_1`, `concorde_visor_outside_1`). Width .15 to .30 depending on the photo; .24 is a compromise.
- Small sensor vanes on the nose, lamp at the lower edge just behind the nose joint (`concorde_whole_1`).

### Intakes
- Two rectangular openings per box, corners sharp, dividing wall thin, reaching a little below the lower lip like a small fin (`concorde_intake_2`, `_3`).
- Inside white: ramps, side walls, dividing wall. Dirty and brown towards the rear in `concorde_intake_3`. Dark behind the ramps.
- Black mats about .20 to .25 m deep behind the upper lip, along the side walls and on both sides of the front of the dividing wall. Not on the lower lip. Lips bare, scuffed metal.
- Front ramp in two parts with a hinge line at about a quarter of its length, rows of screws. Large warning "DANGER" with several smaller lines: red on British, black on French aircraft. The same on the flaps below the box.
- Auxiliary flap below: `concorde_intake_3` shows it open, two panels side by side.
- Yellow boards in some photos are museum covers.
- Black mats also below the front edge of the wing, in pieces with narrow gaps, from the root to a little outside the intakes (`concorde_intake_4`, `_5`).

### Engine boxes and nozzles
- Outside white for about the front 60 to 65 %, then bare metal, dark brown-grey, brushed, in two sections with a joint (`concorde_nozzle_3`, `_6`, `concorde_intake_5`). In the game from z 9.64, joint at 11.45.
- Red dashed line and warning text in front of the bare part.
- Silvery edged plate beside each outer shell; upright slanted metal fence above each outer rear corner, about .5 to .65 m high (`concorde_nozzle_2`, `_3`).
- Shells: light grey and silvery on top (`concorde_nozzle_5`), dark, brown and rusty below (`concorde_nozzle_2`). Riveted rows around. Inside corrugated lengthwise, therefore a wavy rear edge (`concorde_nozzle_1`). Round discs (pivots) on the sides inside.
- Four plates per nozzle that stand into the jet, two from each shell, about .3 m long, near the sides.
- Primary nozzle well inside, a ring with many hinges (`concorde_nozzle_2`); behind it the flame holder and turbine.
- On the ground the upper shell is raised so that a gap to the box is open (`concorde_nozzle_3`, `_4`). No photo shows certainly the reverse position.

### Main gear
- Leg housing thick with several collars, piston visible only for about 20 to 30 cm (`concorde_main_gear_3`, `_4`). Metallic grey, many pipes and hoses, blue bands.
- Side brace from low on the leg to the root of the wing, polished tube, large lock cylinder at its top (`concorde_main_gear_2`, `_5`). Second thinner jack above it. Steep strut along the leg in `concorde_main_gear_1`.
- Beam with a tall block in the middle, links from the lowest collar to front and rear.
- Flat board about 1 m wide in front of the front wheels, on an open bracket (`concorde_main_gear_4`).
- Rims light grey, about 20 to 22 bolts in a ring, dark grille of the brake fan in the middle; blue flange on `_3` and `_4`, plain elsewhere. Tyres with 5 to 6 grooves.
- Large leg door outside, white outside, green-grey or brown inside, about as long as from the wing to two thirds of the leg. Wells open round leg and brace, ribbed walls, yellow-brown or green.

### Nose gear
- Leg with two side struts in V shape from a collar at about 40 % of the length up to the hull (`concorde_nose_gear_1`). Jack to the **rear** and up, with a small ladder-like door along it (`concorde_nose_gear_2`, `_4`).
- Horizontal steering cylinder low on the leg, links at the rear.
- Guard: tube over each tyre, tapering plate outside each wheel, box low behind.
- With the wheels down **only one small door on each side stands open**; the long front doors are closed again. The game has 4.8 m long doors hanging open.
- No lamps on the leg. Round flush lamps in the belly in front of the gear, one near the wing root (`concorde_nose_gear_1`, `_4`).

### Tail wheels
- Twin wheels on a long arm hinged in front, about .85 m long and 32 degrees steep, hull fairing fixed below it, shock strut steeper and leaning forward, two short struts between, two small doors behind that stay open (`concorde_tail_wheel_1` to `_3`).

### Paint
- Fuselage and wing the same white, both glossy with soft reflections; no visible difference in tone (`concorde_wing_top_1` to `_4`; 1 and 2 are the pre-production aircraft). Joints thin and weak, few dark spots, thin dark outline of one panel on the wing. Below the wing glossy as well, uneven where it was repaired (`concorde_wing_top_5`).
- Compared with this the wing in the game is too grey in low sun and by day shows too much drawing.

### Flight deck
- Panels blue-grey. Linear values from several photos: .12/.16/.17 (`concorde_flightdeck_panel_3`), .19/.19/.19 with flash (`concorde_engineer_panel_1`, `_2`), .07 to .10/.13 to .18/.16 to .21 (`_panel_5`, `_6`, processed bluish). Chosen: `#626b71` on the plates.
- The picture of the gauges has `#33373a` and is darker and less blue than the real panel.
- Every instrument sits in a grey square frame with cut corners and four screws. The engine block is 4 columns by 5 rows: N2, N1, fuel flow, EGT, nozzle area; white tape round groups, coloured corners green, yellow, blue on the N2 row (`concorde_flightdeck_panel_6`). The CG scale and vertical speed are vertical strips. The nose and visor lever is **on the panel** right of the engine block, the gear lever to the right below it.
- Coaming: moulded, grey, a hump on each side of the autopilot strip, then falling outwards; ribs like an egg crate on the sloping outer parts; small radio panel on each side of the strip. Autopilot strip with two rows of white-grey buttons and paddle switches.
- Control columns: thick blue-grey tube, about 9 cm, black round boss with a white ring at its head, above it two black arms in V shape, across each end a handle that slopes outwards and down: together an M. One arm carries a metal switch block. Brown leather gaiter below (`concorde_flightdeck_panel_1`, `_2`, `concorde_flightdeck_seats_1`).
- Window frames black or very dark with rows of bolts. Middle post dark and wide. Through the windscreen one sees the bars of the visor.
- Lining above and behind the windows: quilted dark grey fabric with diamonds of about 8 to 12 cm. Below the windows cream to light grey (`_panel_2`, `concorde_flightdeck_seats_2`). Roof in the rear: bare grey sheet with round lamps and a square lit panel (`_seats_3`).
- Side consoles blue-grey with a storm-window handle, cup holder, weather radar or display, tiller as a black knob on a short arm. No steering wheel.
- Overhead panel: near black to dark slate. Front row: four red handles 1 to 4; below them a row of guarded switches with white tabs "OFF"; lowest a block of warning lamps, 12 columns by 3 rows. A thick grey bent pipe on each side.
- Pedestal: grey, four throttle levers with fluted grey-white ends, large round pitch and roll trim knobs, black and white striped trim wheel on the left side, keyboards with white, yellow and red keys, thick grab bar at the rear end.
- Seats: salt-and-pepper tweed, dark grey-olive shells with a waisted head part, metal bar on top, tweed arm rests. No sheepskin. A red caution label on the back of the captain's seat.
- Flight engineer: slate panels full of gauges, white bat switches, amber, red and brown captions, white flow lines, red guards; panel leans over his head; cream-white table with a dark edge.

## 3. Still different from the real aircraft, by priority

1. **Rear band of the visor from inside** (`shape_concorde.py`: `ends`, `zr_`; `flightdeck_concorde.py`: `VIS`). It must end at the edge of the windscreen. Try its rear end at z -25.45 and the lower part following `REAR_EDGE`-like the first post (az 1.03); then the hood no longer stands beside the side window. Finer steps in `ZV`, `GI_`.
2. **Look at the whole flight deck** and correct what the preview cannot show: brightness of the dark lining (materials 46 and 52), size of the quilt (`quilt`, now 10.5 cm and 9 mm), ribs of the coaming (`fz` and the two loops after it: raise to 15 to 20 mm), red handles.
3. Long nose gear doors: need a change in `[move]`, see section 4.
4. Outside of the side windows: painted by the shader from `[paint] panes1/panes2`; one upright shape from az 1.06 to 1.86. Real: two leaning windows. The bar at 1.48 is the cheap way; real shapes need new shader parameters.
5. Rear engine boxes: check material 73 against `concorde_nozzle_3` and `_6` (wanted: linear about .12, brown-grey).
6. Warning texts at the intakes: `[shape]` has no lettering. Would need an engine extension.
7. Overhead panel: lamp block below the red handles, white "OFF" tabs, darker ground. Click zones for lamps, belts, engines are on this panel and must stay.
8. Flight engineer: more gauges in square frames, sloping upper part. Only two gauge groups are live.
9. Slanted joint of the nose: `tip` and `body` end upright at z -26.6; the turning axis is in `[move]`.
10. Lamps in the belly and in the wing root; vanes on the nose; M-shaped joint behind the visor; red caution label.
11. Pedestal: large trim knobs, grab bar, keyboards in colour. Levers and click zones must stay.

### Older open points, still true
- The visor hood seen from inside is polygonal and landscape shows between it and the fuselage.
- The window corner beside the pilot's head has visible facets (`pane_`, corner points `n[0]` = 8).
- The overhead panel is nearly black at night with the dome light. In `concorde_engineer_panel_3` it is nearly black as well, so this may partly be right, but the lettering should be readable.
- The main wheel wells are painted dark areas, because `[move]` hides the leg doors when the gear is up.
- With reverse on, the upper and lower shells cross: the rear edge lies 40 degrees above the axis seen from the pivot, `[move]` turns it by 62.
- The reheat is drawn as hard concentric discs that burn out to white at night (`flmi%`, `flmo%`, material 65; shader).
- The wing has a dust film from the shader that makes it look greyer than the fuselage in low sun. The photos show no such difference. Shader, not `[paint]`.

## 4. Needs a decision of the owner (`[move]`, `[gauges]` untouched)
- Nose gear doors: split `nd%` into a front part, z -19.4 to -15.6, driven by `doors` (closes again), and a rear part, z -15.6 to -14.6, driven by `swing` as now: `move ndf% R .46 -1.25 0 0 0 1 doors -88d`. Shorten `nwell` or show it with the doors only. The sign and the channel are not tried.
- Reverse: 40d instead of 62d in `move bku%` and `bkd%`, so that the shells meet and do not cross. Real angle unknown.
- Main leg doors `md%`: keep them visible when the gear is up, so that they close the well; then real wells can be cut.
- Ground colour of the gauge picture: `panel 1024 512 2 #33373a` to about `#4d565b`. Only colour, but `functest.sh`-like comparisons treat `[gauges]` as function.
- Layout of the instruments, nose lever on the panel instead of the pedestal: would move gauges and a click zone.

## 5. Planned next
1. Picture of every head direction by day, then night and low sun: nothing else can be judged before that.
2. Rear band of the visor, because it is in view all the time.
3. Picture with nose and visor at each step (key F), inside and outside: the new visor is shorter, the movement was made for the old one.
4. Side windows, engine boxes, belly lamp: one outside round.
5. Sheets photo, before, after; then the remaining list from the top.

## 6. How to work on it
- `cd nativ && python3 tools/shape_concorde.py flugzeuge/concorde.flugzeug` writes the plane file. Never edit that file by hand.
- `shape_concorde.py`: outside, visor, gear, `[move]`. It runs `cockpit_concorde.py` (gauges, plates, click zones, columns, pedals), which runs `flightdeck_concorde.py` (lining, frames, coaming, seats, inside of the visor). `head_concorde.txt`: everything up to `[crash]`, with `[paint]` and `[lights]`.
- `plane_kit.py` and `outside_parts.py` are shared with the Me 262 and the Eurofighter: do not change them. New helpers sit in the Concorde's scripts: `pv`, `pn`, `off`, `band`, `ends` (visor, `i` runs 0 to 20 along the arch), `cheek`, `lug`, `rr2`, `pod`, `onfront`.
- `vs(z)` holds half width, top and lower edge. Its rows and the line `move vis` belong together: the visor slides 1.30 m forward, sinks .20 m and tilts 11.6 degrees around y .37, z -29.35.
- Pictures: `--shot x.bmp ... cx= cy= cz= tx= ty= tz= fov= gear=1` for close-ups outside, `--fly x.bmp type=6 plane=<file> cam=0 lx= ly=` inside. Both take `list=<file>` with one picture per line.
- Checks: `--load <file>`, `--check`, comparison of the lines `eye hot pivot move curve pane` and `[gauges]` with the version before, rays from the head positions, what is visible from `eye` before and after.

### Pitfalls
- **`--fly ... list=`: only the first picture shows the file given with `plane=`; all later ones showed the built-in plane.** Nearly all pictures of the new flight deck were lost this way. Use one start per picture, or build the program with the new file first. `--shot list=` worked.
- `--shot` writes nothing and says nothing if the folder of the picture does not exist.
- Each start needs 2 to 2.5 GB of memory; several at once get killed without a picture.
- A `turned` body needs its first number to grow from row to row.
- Materials 70 and above get open sky light inside the cockpit: outside only.
- White inside the intakes is material 81; its colour is `well` in `[paint]`. The insides of the gear doors of this plane therefore use 82 where 81 was not wanted; the main leg door, belly door and nose doors still use 81 and became whiter.
- `heattint`'s last number (.20) still colours the duct behind the ramps.

## 7. What the photos do not show
- The visor from inside with the nose down, and the frames of the side windows from inside at close range.
- The overhead panel in high resolution.
- The shells certainly in cruise or in reverse; the angle of the shells in reverse.
- The wells with the gear up; the inside of the nose well.
- Exact place, number and size of the aerials, and the cover of the rudder jacks from close.
- The aircraft in low sun, and the reheat at night.
- Depth of the primary nozzle inside the shells: only judged by perspective.
