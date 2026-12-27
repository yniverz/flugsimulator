# A320, outside: state, measurements, open work

Branch `a320-exterior`, begun at 4667346 ("Merge the Eurofighter corrected against photos"). It covers everything seen from outside: `[shape]`, `[paint]`, `[lights]`, `[effects]`, `[move]` of outside parts, contact points, `[cabin]`. `[cockpit]`, `[gauges]` and the engine code are unchanged.

"The photos" are the reference photos of the owner (folder `a320`, names like `a320_main_gear_3`). They are not in the repository and must not be put there.

Axes: x right, y up, z to the back, metres, origin at the centre of gravity. The nose is at z -16.72, the ground at y -3.36 to -3.38 with the plane standing.

## 1. Which A320 this is

A320-200 with CFM56-5B engines and sharklets (A320-214 with sharklets), 37.57 m long. Reasons: the game's plane already had CFM engines (lip, short fan cowl, long bare nozzle), sharklets, the length, wheelbase and track of the A320. The livery NORDHAVEN is fictional and stays.

What each photo may be used for:

| Photo | Aircraft | Use |
|---|---|---|
| `a320_low_sun_1`, `a320_low_sun_2` | A320-232, V2500 engines, wing-tip fences or none | hull, windows, doors, fin, wing height, gear. Not engine, not wing tip |
| `a320_low_sun_3` | A320-211, CFM56, wing-tip fences | everything except the wing tip |
| `a320_engine_intake_1` to `_4`, `a320_engine_nozzle_1`, `_2` | A320, CFM56-5B | engine |
| `a320_engine_intake_5`, `a320_engine_nozzle_3` | A320neo, LEAP-1A | not the engine. `_nozzle_3` shows sharklet root, flap track fairings, window seals well |
| `a320_engine_nozzle_4` | 737-800, CFM56-7 | only heat colours |
| `a320_main_gear_2`, `_3` | A320-212 with an electric taxi unit on the gear (white drum and the many cables between the wheels are the unit, not standard) | leg, stay, door, wheels, bay |
| `a320_main_gear_5` | A318 | wheel close up; the A320 wheel is of the same family but may have another hub cap |
| `a320_wheel_well_1`, `_2` | A319 | wing, engine, gear and belly are the same; the hull is shorter |
| `a320_dusk_1`, `_2`, `_3` | A321neo | window look, wing upper side, markings. Not engine, not length, flaps differ (A321 has double slotted flaps) |

## 2. State

### Finished and checked
Checked means: geometry compared with the photos through solved cameras (section 5), plane file loads and flies with `--load`, script run twice gives the same file, `original.sha256` all OK, no change in `[cockpit]` and `[gauges]`.

- Hull: nose outline from the photos, steeper from the foot of the windscreen, tail cone fuller below (its lower line was up to .4 m too high), outlet of the auxiliary engine larger and lower.
- Wing .43 m higher along the whole span, belly fairing longer and higher to match.
- Fin .6 to .7 m further back, 8.38 m high, round front corner at the top, curved ridge in front. The rudder now reaches down to the tail cone.
- Sharklet with a smooth bend.
- Engine: cowl 2.20 m wide instead of 2.43 m, fan nozzle 1.69 m, bare nozzle longer and narrower, only the vent pipe comes out of it (before: a fat cone), pale ring in front of the fan, short cone with dark cap and grey rear part, pylon with its lower edge along the nozzle, strake.
- Reverser: four doors per engine that turn, instead of a sleeve that slides back.
- Main gear: pivot, leg, stay with two links and lock links that really fold, door on the leg, bay in the wing that the door closes when the gear is up, wheels with grooves and 18 bolts. Only piston and wheels move when the leg is loaded, before that the whole leg went through the wing. Torque links follow.
- Nose gear: drag strut in front (was behind), lights at their real heights, cylinder of the steering, small rear doors with the real size, forward doors with a gap for the strut.
- Inner flap with constant chord of .98 m, so that it lies behind the landing gear. Before it reached through the place where the leg stands.
- Fairings of the flap tracks at their real places, rear part goes down with the flap.
- Doors and windows of the cabin at their real heights and places.

### Finished, NOT checked in the running game
State of the pictures from the game: see "Pictures" at the end of this section. The following was only looked at in a simple wire/raster view of the mesh and must be looked at in the game first:
- materials and light on all new parts (above all the bay, the ring in front of the fan with material 81, doors of the reverser, the grey part of the cone with material 76);
- the reverser open, gear in mid travel, flaps fully out with the rear parts of the fairings;
- cabin behind the windows after `deck`, `seats` and `windows` moved up;
- lettering: `titlebox` and `regbox` were moved up and made a little smaller because the windows are higher;
- the emblem on the fin, moved with the fin by eye;
- view from the cockpit and from the cabin side to the wing (the wing is .43 m higher now).

### Half done or suspicious (may look wrong)
1. **Cockpit windows do not match the real ones** and are now the most visible fault. See section 4, number 1. Left alone on purpose: outside paint, sun mask and the lining of the flight deck have to change together.
2. **Doors of the reverser**: the angle of 50 degrees and which edge goes out (the front edge) are knowledge, no photo shows them open.
3. **Side stay**: the upper end sits at (2.92, -.74) instead of the measured (2.78, -.83). With the measured point the links would come through the top of the wing. The links and lock links disappear at 93 % of the swing, in the closing bay.
4. **Small panel at the wing root** (`dq%`): invented, to close the gap between leg door and hull. It appears when the gear starts to move.
5. Closed main doors and the hull of the fairing are both made of flat pieces; a thin line may show between them.
6. At the edge of the opening in the fairing the tyre may touch the side of the fairing for a moment at about half of the swing.
7. The forward nose doors are straight at their rear end; the real ones have a cut-out (section 4, number 9).

### Not tested
`functest.sh` and `--check` were not run on this branch (the plane file changed only outside `[cockpit]`, but a merge should be followed by both). `make server-check` will fail until `server/traffic.wasm` is rebuilt. Crash pieces were moved with the parts but not tried. Flight behaviour: no number of `[physics]` except contact points (`touch`) was changed.

### Pictures
Only two pictures of the new model from the running game were seen, at midday: the whole plane from the right, and the main gear from behind with bay, stay, leg door, pylon and flap track fairings. Both look sound, nothing floats or pokes through. All other views (engine from close, nose, tail, belly, gear up and in mid travel, reverser, flaps, low sun, night) were not seen. An earlier series turned out to show the old plane (see the pitfall in section 6).

## 3. Safe to merge?

No, not before the views of section 2 have been looked at in the game. The file loads, flies and is consistent, and nothing outside the exterior changed, but only two views at midday have been seen with light and materials.

## 4. What still differs from the real aircraft, in order of importance

1. **Cockpit windows** (paint, shader and flight deck together). Real panes, right side, x y z, from three photos, about 3 cm sure:

   | Pane | front top | rear top | rear bottom | front bottom |
   |---|---|---|---|---|
   | 1, windscreen | .03, 1.27, -14.86 | .76, 1.30, -14.47 | .90, .86, -14.83 | .07, .84, -15.25 |
   | 2, sliding window | .86, 1.28, -14.39 | .99, 1.29, -14.08 | 1.32, .785, -14.08 | .97, .88, -14.71 |
   | 3 | 1.11, 1.29, -13.94 | 1.18, 1.29, -13.65, then corner cut off to 1.31, 1.15, -13.50 | 1.52, .775, -13.49 | 1.43, .77, -13.95 |

   The game has the lower edge at 1.03 and the upper edge at 1.70, so its windows are too tall (.67 instead of about .45 m) and the upper edge is .4 m too high. In x and z they agree within 10 cm. In `a320_windows_outside_1` the outlines are: windscreen a slanted four-sided pane with small round corners; sliding window with its lower edge rising to the front and a cut lower front corner; rear pane with a large cut upper rear corner. Black seals about 2 cm wide, a frame of the same colour as the hull with a row of screws around each pane, no dark area around the windows (that is the A320neo family of later years, `a320_dusk_3`).
   - Outside: `[paint] cockpit -12.9 -12.6 1.03 1.70`, `panes1`, `panes2`. The rule in the shader (`tools/patches_planes.js`, functions `OPEN` and the part for material 30; the same in `core/cabinlight.cpp glazed()`) only knows upright edges at fixed angles, so the slanted edges and cut corners need a new rule: polygons in the side view (y, z) for each pane would do.
   - Inside: the lining, `pane` lines and the `eye` (-.53, 1.24, -14.02) belong to the flight deck. With the real windows an eye at 1.24 looks just below the upper edge; the real eye is about 1.05. So the flight deck has to be lowered by about .2 m or its windows and glareshield reshaped. If only the paint is changed, the sun inside is cut off at the wrong height.
2. **Markings on cowl and hull** (shader or lettering): on the cowl round the inlet the red warning (person in a red circle, red line, red fan sign), "PIVOTING DOOR KEEP AWAY", outline of the oil door (.30 x .37 m), latches along the lower edge, one square ventilation opening on the left side (`a320_engine_nozzle_2`) and a triangular inlet on top in front of the pylon (`a320_engine_intake_3`, `_4`). On the hull "AIRBUS A320" below the windows behind the front door, static ports, outflow valve behind, red marks at the hoist points. On the wing root red arrows and a red line for the emergency exit (`a320_dusk_2`).
3. **Overwing exits**: two per side, middles at z -2.35 and -1.52, about .51 x 1.02 m, outline around one window each. The paint can only draw doors of one size (`doors`, `doorz`); a second size is needed in the shader.
4. **Lip of the inlet**: four pieces with joints at about 12, 4, 8 o'clock and a patch at 6 o'clock, two rows of rivets on each joint (`a320_engine_intake_2`). Material 71 draws only the ring of rivets.
5. **Lining of the inlet**: smooth and grey with three lengthwise joints and a lighter band at the front seam; sun lit it looks light grey (`a320_engine_intake_1`, `_3`). Material 70 is drawn as perforated: at the distance of the photos no holes are visible.
6. **Pylon**: middle part bare grey-brown titanium with rows of bolts, front hood bare metal, cover plates light grey-blue, round white plate of .25 m (`a320_engine_nozzle_1`, `_2`, `a320_main_gear_1`). Only a plain sheet of material 85 and the round plate are modelled. In the tail part the real lower edge is a sharp V (`a320_main_gear_3`), here it is round.
7. **Belly**: two square outlets of .35 x .30 m for the air conditioning at x plus and minus .95, z about -1.0 to -1.6 with dark inside; two small inlets in the front of the fairing; ventilation slots behind the main doors at x plus and minus .3; NACA inlets; panel joints with rows of screws; a dark seal line where the fairing meets the hull, front edge as two round lobes with a V between them, rear edge as a wave (`a320_wheel_well_1`, `_2`). The fairing here is a plain rounded box.
8. **Slats**: tracks and gaps visible from below when extended, slat end at the root curved, slats bare metal in front and painted behind (`a320_wheel_well_2`, `a320_engine_intake_4`).
9. **Nose gear doors**: forward doors 2.3 m with a cut-out .25 m wide for the strut and the leg at the rear end, hinge arms (three per door), recesses inside; rear doors .57 x .59 m, outer rear corner round, inside white with a red tow limit plate; they stay open. `a320_nose_gear_1`, `_2`, `_3`. The last two letters of the registration stand on the front of the rear door.
10. **Main door**: inside white with recess for the tyre, two diagonal struts and three hinge fittings (`a320_main_gear_4`); three pipes are modelled instead.
11. **Upper door of the leg**: a second small panel hinged to the wing above the leg door (`a320_main_gear_2`). Missing.
12. **Tyres**: tread with four grooves, side wall with lettering; loaded tyre is flattened by about 5 cm at the ground. Missing: lettering and flattening.
13. **Small fairings of the flaps** near the hull and at the kink, on the wing side of the pylon (`a320_dusk_2`, `a320_wheel_well_2`). Missing.
14. **Aerials**: the three on the upper side are at their places (z -11.2, 5.0, 11.3). Missing: flat satellite and GPS plates on top at z about -9, 0 and 2.5, two small drain masts below at z 1.7 and -4.8, blade below at -7.6 is a guess.
15. **Lights**: landing lights sit at the wing root, retractable (modelled at x 2.27, z .30, always closed, not lit); runway turn-off lights on the nose leg. In the game the beam of the landing light starts at the nose (`[lights] landing`), one line only. Logo lights missing.
16. **Flap track fairings**: front part ends in a long thin point far forward; joint line at 36 % is a guess; colour of the rear cap often red or in the airline's colour.
17. **Hydraulic pipes and cables in the wing bay** are only hinted at (`a320_main_gear_1`: retraction cylinder .11 m thick right below the roof, many bundles).
18. **Cabin windows**: pale seal ring of about 2.5 cm around each, shades often half down; at dusk they reflect the sky as strongly as the paint (`a320_dusk_1`). The game's windows look dark at the same light. Shader.
19. Fan blades: real ones are darker, brownish, with a clear kink in the front edge at about 35 % of the span and small bright marks at the ring of shrouds (r .634). The kink is not modelled.
20. Brakes, hoses in the nose bay, structure of the wells: guesses.

Findings of an independent check of the game's A320 from outside, with their state:

| Finding | State |
|---|---|
| The main leg ends in a flat cylinder top just under the closed lower wing, the side stay ends in the air, no well where they meet the wing | corrected: bay in the wing, pivot fitting, bracket of the stay |
| The rudder is cut off far above the tail cone, landscape shows through the wedge between them | corrected: rudder from y 2.33 |
| The bend of the sharklet is a polygon with 3 to 4 kinks | corrected: smooth curve through 40 sections |
| Reverser open shows only a light band and a black gap, real ones show cascade grids | corrected in another way: the CFM56 on the A320 has no cascades but four doors that turn; "PIVOTING DOOR" stands on the cowl in `a320_engine_nozzle_1` and `_2`. The old hidden cascades were removed. The V2500 variant would have cascades |
| Tyres slightly angular close up | corrected: 80 sides for the main wheels, 64 for the nose wheels |
| Not looked at by that check: flaps fully out, spoilers, gear in mid travel, hull under the wing | gear in mid travel worked over and looked at in the raster view only; the others still open |
| Shader: dark edges with teeth in front of light lining; single white pixels that glow; orange shafts of light from the cabin windows over the skin in low sun; a hard horizontal line on the white hull with a darker lower part; cockpit windows opaque from outside; cabin at night very evenly bright | not done, belongs to the renderer |

## 5. Measurements

The cameras of `a320_low_sun_1` to `_3` were solved together with the outline of the nose from the known wheelbase (12.64 m), track (7.59 m) and length. The new model laid over the photos agrees within about 1 to 3 pixels (1 pixel is 2.2 cm) in hull, fin, tail, engine and gear, also for parts that were not used to solve the cameras.

- Hull 3.95 x 4.14 m. Nose outline and tail cone: the rows of `hull H` are the measured values, sure to about 3 cm above and below, 6 cm in width near the windscreen, where the real hull has flat panes and is up to 10 cm narrower than the ellipse at the height of the windows.
- Edge of the radome at z -15.85 (3 photos, 10 cm).
- Front door: middle z -11.62, sill y 0, 1.92 high, .92 wide with its frame. Rear door: middle z 12.60, the same height. Window in the door at y 1.07. The cabin floor is at the sill, y 0.
- Cabin windows: middle y .99, distance .533, first at about z -10.5, last at 11.2 to 11.6.
- Wing: light at the tip y .59 to .81 depending on the solution, trailing edge at the root y -.86, so the wing had to go up by about .43. In flight the real tip bends up further; the game's wing is rigid.
- Fin: front edge z = 14.4 + .846 (y - 4.1), trailing edge from (2.3, 18.45) to (8.4, 19.97), top y 8.38 (overall height 11.76 m). Rudder from 65 to 70 % of the chord. Ridge begins at z 12.0.
- Tailplane: tip y 1.8 to 1.9, trailing edge at the tip z 19.7 to 20.0: as in the game before.
- Engine, z from the front edge of the blade ring (which lies at -4.23): front of the lip -1.13, seam of the lip -.89 (r 1.02), throat r .795, seam inlet to fan cowl -.12 (r 1.08), widest r 1.10, seam fan cowl to reverser 1.34 (r 1.09), rear edge of the doors 1.96 (r .97), fan nozzle 2.37 (r .846), front of the bare nozzle 2.65 (r .50), its end 3.82 (r .32), vent pipe to 4.01 (r .073). Errors 2 to 4 cm. Fan 36 blades, 1.735 m. Middle of the engine x 5.75, y -1.72, so .56 m above the ground.
- Main gear: tyres 46x17 R20, middles .927 m apart, leg at x 3.80; pin at (3.82, -.65), .8 to .9 in z; cylinder .21 m thick below, .23 above; lower end of the stay 3.62, -1.94; elbow 3.10, -1.25, at 35 to 38 % from the top; upper end 2.78, -.83. The leg leans back by about 5 degrees. Door on the leg 1.1 m wide, in front of the leg. Bay in the wing 1.0 to 1.1 m from front to rear, with the outline of the door.
- With the gear up the wheels lie at x 1.4, between belly skin and cabin floor.
- Nose gear: tyres 30x8.8 R15 at x plus and minus .25, axle .14 m in front of the pivot line, strut from (-2.09, -11.60) to (-1.46, -12.05), taxi and take-off lights at y -1.62, turn-off lights -2.23, cylinder of the steering -2.38 and .66 m wide.
- Flap track fairings: x 4.87, 8.10 and (not seen well) 11.35; .34 m wide, 2.9 m long with the flap in.
- Beacons: on top at z -1.5, below at z about -1.6 (below: 30 cm unsure). Aerials on top at z -11.2 (.42 high), 5.0 (.40), 11.3 (.27).
- `a320_wheel_well_2` gives sideways distances well, but its distances along the plane are not determined: tilt and distance of the camera cannot be told apart.
- Airbus publishes the dimensions in "Aircraft Characteristics A320". It could not be downloaded here; comparing with it would settle the remaining doubts.

## 6. How to work on it

- `python3 tools/outside_a320.py flugzeuge/a320.flugzeug` (in `nativ`) writes all blocks between `# outside NAME` and `# outside NAME end`, now also `[move]` lines between `# outside moves`. It reads `wing W`, `hull H`, `fin F`, `wing T` positions and `bulge B` from the file, so change those by hand first, then run it. Never edit inside the blocks.
- The nose, tail, wing, fin, paint, lights and crash lines are edited by hand in the plane file.
- `make -j3 linux`, then `build/linux/flugsimulator --load <file>`. Pictures: `--shot x.bmp list=<file>` with one line per picture (`cx= cy= cz= tx= ty= tz=` free camera, `gear=` 0 to 1, `rev=1`, `flaps=`), option `plane=`.
- **Pitfall:** `plane=` needs an absolute path. With a path that is not found the game silently draws the built-in plane, and before/after pictures look the same.
- `handover/a320_tools/`: the measuring scripts. Set `PHOTOS` to the folder with the A320 photos and `WORK` to an empty folder, run them there.
  - `meshinfo.sh <plane> -obj n.obj` writes the mesh. `clang++ -O2 -std=c++20 ras.cpp -o ras` builds the quick raster view.
  - `nose.py` solves the cameras of the three side photos (2 to 3 minutes, writes `nose.npy`), then `ov.py n.obj out.png low_sun_1` lays the outline of the model over the photo. `tri.py`, `tail.py` read positions. `eng.py` engine, `mg3.py` main gear from behind, `under.py` underside, `stay.py` search for a stay that folds inside the wing, `mv.py` gear in mid travel and reverser (needs `n.obj` and `n.flugzeug` in `WORK`), `crop.py` enlarged piece with ruler. They need numpy, scipy and pillow.
- Doors of the reverser and the cowl share corners every 3 degrees. Keep that, otherwise the edges get teeth.
- `R` in `[move]` is applied from the outside in: leg, then piston, then wheel. `curve` allows 16 names per plane; 10 are used.
- A `cut` box only takes away what was drawn before it in the same part.

## 7. What was planned next, and why in that order

1. Look at every view of section 2 in the game, day, low sun, night: new geometry without a look at its materials is the largest risk.
2. Cockpit windows with the flight deck: the most visible remaining fault and the only one that needs three places to change together.
3. Engine details (joints of the lip, pylon, cone), because the engine is what one sees closest from the ground.
4. Belly, wells, doors.
5. Markings, exits, small parts.

## 8. Questions for the owner

1. Cockpit windows: may the pilot's eye go down by about .2 m so that inside and outside match the real ones?
2. Should the wing be drawn as in flight (tip higher by roughly .5 m) or as on the ground? It is rigid; now it stands between the two.
3. Should the engines stay CFM56 (doors that turn), or would another variant be preferred?
