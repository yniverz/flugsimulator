# 747-8, outside: state and notes for whoever continues

Covers everything seen from outside: `[shape]`, `[paint]`, `[lights]`, the outside part of `[move]`, gear, `[cabin]`. The flight deck (`[cockpit]`, `[gauges]`) was not touched.
Coordinates: plane axes in metres, x right, y up, z to the rear, origin = centre of gravity. "Rel." = relative to the `at` point of an engine: inner (11.93, -2.42, 1.15), outer (21.18, -1.32, 9.76).

**Which 747 this is:** the 747-8 *Intercontinental* (passenger). Evidence: name and header of `flugzeuge/b748.flugzeug`, upper deck with a row of windows from z -26 to -11.6 and a door at z -20.4, five pairs of main deck doors. The freighter (747-8F) has a short hump, no window rows and three upper windows. Photos of the freighter were only used for what both have in common: engines, pylons, landing gear, wing.

## 1. State

Looked at in the game (free camera, runway, landing) by day, in low sun and at night. Everything listed here was seen there unless it says otherwise.

### What is built
| Part | State |
|---|---|
| Engine from behind | fan nozzle and hot nozzle with round valleys and sharp tips, core cowl (material 76, dark at its front inside the duct as in every photo) with its ring of bare metal, plug with vent pipe, fairing of the latches |
| Fan | S-shaped leading edges, all four engines turn the same way, bolts on the hub, white comma only at the point of the cone |
| Reverser | the sleeve slides back 0.62 m and shows cascades. They are parts of their own (`engac%`, `engbc%`), only drawn when it is open |
| Pylons | heat shield ends in a free point below the rising rear edge of the pylon; the dark patch there is gone (no painted corner of the pylon lies inside the shield any more) |
| Wing gear | leg, strut in front (`gwf%`), torque links (`gwl%`), side stay of two links measured from the photo, that goes into the well, door on the leg as a part of its own (`gwd%`) that turns another 31 degrees while the leg swings and so ends flush below the wing (within 10 cm; then the panel `lidw%` takes its place) |
| Well of the wing gear | one opening with a slanting rear edge, roof below the upper skin, ribs, pipes |
| Body gear | swings 96 degrees forwards, ahead of the wing gear (curve `bsw`), stay folds upwards into the well |
| Doors | dark seal around every door. Doors that hang open with the gear out are called `lid...`: they do not keep the shade of the open well when they lie in the skin |
| Bogies | in the air 50 and 7 degrees tail down with the legs extended; before touchdown they follow the height of their own wheels above the ground, on the ground they stay level while the nose is up |
| Flaps, spoilers | upper skin reaches over the front of the flaps, the outer spoilers have their own hinge line, fairings turn down with the flaps |
| Rudder, elevators, ailerons | gaps of 2 to 8 cm (they were 25 cm of black) |
| Leading edge flaps | when they are out: curved panels with a thick round nose (`kna%` to `knc%`); the flat ones (`ka%` to `kc%`) are the closed state |
| Pylon, cowl, belly | joints, round and square covers, louvre towards the fuselage, ovals on the heat shield, covers and vents on the cowls, bay doors and outlets with slats in the fairing, three square plates in front of it, cargo doors on the right. Drawn as narrow strips 1 to 1.6 cm in front of the skin (`outline`, `cover`, `disc` in the script) |
| Tail | exhaust of the auxiliary power unit as an open pipe, white light below it, bare front edge of the fin, rounded top |
| Lights | mirrors with a bulb in the wing root and on the nose leg, domes for the two beacons |

### How the gear was checked
A script put every part of the gear where `[move]` says and compared every corner with the lower and the upper skin of wing, fairing and fuselage: with the gear in nothing comes out by more than 3 cm, and at no moment anything comes through the upper side of the wing. The gear stays visible in its open wells until the doors are shut (`gearup`). Three small groups disappear earlier because they would stand out of the thin rear part of the wing: `gwl%`, `gwr%`, `gwq%` at 94 % of the swing, `gwf%` and `gwd%` at the end of it.

Landing (autoland, runway 07, about 5 degrees nose up, 210 ft/min): both bogies touch with the rear wheels first, turn level, no wheel sinks into the runway or floats.

### May look wrong, known
- The stowed wheels of wing and body gear overlap inside the well by about half a metre. From below the wheels of the wing gear cover it. How they are packed in reality is not known.
- The arm that holds the bogie exists twice and changes over at 0.55 m height.
- Polished pistons look black because they mirror the dark underside.
- The beams of the landing lights have no shadows.
- Fuselage behind the wing root in grazing sun: jagged edge of the shadow (shadow map, not the plane).

### Engine changes this plane needs (all documented in FORMAT.md, no other plane uses them)
- `core/models.cpp`: channels `air`, `airbody`, `level`, `gearup`; `core/plane.h`: `NCHAN` 112 (16 stay free for curves; this plane uses 14).
- `core/surface.cpp`: parts called `lid...` only shade themselves.

### Checks
- `--load`: ok, after 10 s 249 kt 1009 m, the same as before the work. Triangles in the file 594,546 before the work, 753,194 in the first stage, 754,270 now, 19,072 of them (cascades) only drawn with the reverser open.
- `--reg747`: every line identical with the plane before the work: autoland 209 ft/min, 139 kt, 4.0 m beside the middle, 679 m behind the threshold; in a thunderstorm 320 ft/min, 133 kt; take-off run 1078 m, 31 s, 159 kt. `[info]`, `[physics]` and `[start]` are unchanged, so the stance is too (5.0 m).
- `functest.sh`: 783 click places and switch actions identical; differing control lines are all outside parts in `[move]`.
- `--check` 52 programs, `original.sha256` unchanged, the script gives the committed file.

After merging, `server/traffic.wasm` has to be rebuilt as after every change of a plane file.

### Added in the last round
- `finishmore .9 1 1` in `[paint]`: exhaust plug blue and violet in front, brown and gold behind (`nozzle_1`, `_3`, `_5`); the metal edges of the fan blades are pieces of their own (`sheath()`), 68 mm wide from root to tip (`intake_fan_1`); the plane no longer mirrors its own wing sharply in the flank. That mirror image was the white patch seen from the front.
- `landingwing` in `[lights]`: the landing lights shine from both wing roots. `landing` on the nose leg is the taxi light: a third as bright, only with the switch TAXI and the gear out. Runway turn-off lights still cast no beam.
- Brake hoses go from the piston to the pin of the bogie and on along the beam, so they follow it.
- `hull H` has 72 points around and segments of 0.35 m again, with `fine=-31.2,-29.2,.10` at the cockpit windows (twice the points around, segments of 0.10 m). 66,778 triangles less than with 144 points everywhere. The row of lighter pixels at the crease between the decks was not found again.
- 1,038,442 triangles (1,061,968 before the round), 451,816 of them outside.

### After the second independent review
- Wipers (`wipo%`), logo lights with covers on the tailplane (`logolight`), cabin doors with joint, sill and handle, edge of the radome (z -34.12), static ports (places from the photo, 0.3 m unsure). The strips lie in the part `holeG`, which throws no shade when the open sky is worked out.
- The thick black outlines of doors, radome and probes on `b747_low_sun_dark_sky_1` are tape: the aircraft is stored. Do not copy them.
- The row of windows began inside the radome: `windowrow` starts at -33.53 now, as many windows in front of the first door as on the photo.
- Bare leading edge and the skin behind it have the same sections along the span; with different ones the white skin came through at the kink.
- `[start]`: trimmed for the final approach (`jetFinalTrim`), 153 kt.
- 1,052,802 triangles (1,038,442 before), 463,762 of them outside.

### Last round
- Joints and rivets of the hull (`skinframes` and following in `[paint]`, FORMAT.md): lap joints .5 m below and above the main deck windows and above and below those of the upper deck as in `b747_low_sun_dark_sky_1`; butt joints at the places of the old `seams`, moved onto frames, and four more from knowledge.
- Type name behind the first door, static ports in a broken red ring, screwed access panels (places from knowledge), plates on the forward cargo door, strips on the radome, drain holes, last letters of the registration on the nose gear doors, registration below the left wing, warnings low on the cowls (`b747_engine_nozzle_2`).
- The airline's name stood in the second door: 0.9 m further forward now.
- Tyre smoke at touchdown, turn-off lights, single white flash: engine, for both airliners.

## 2. Findings of the independent review for the 747
1. "The two body gear legs end in a grey collar on a closed belly; no well, no opening, no door." **Done** (openings, well, doors).
2. "Thrust reverser open shows only a plain light band and a black gap; real ones show cascade grids." **Done**, seen in the game.
3. Not reached by the review: flaps fully out, spoilers, gear in mid-travel, fuselage under the wing: **corrected and seen**. Upper deck windows close up: looked at, no fault found.
4. Renderer, not plane file: edges with single pixel teeth from the contact shadow; single white glowing pixels; cockpit windows opaque from outside; blades of the turning fan break into parallel streaks (still visible); cabin at night evenly bright; outside shading arrives over tens of seconds.

## 3. What the photos show (facts about the real aircraft)
How sure: **m** = measured by laying the plane over the photo with a solved camera (good to about 0.1 to 0.2 m), **s** = seen, estimated.

### Proportions
- `b747_low_sun_dark_sky_1` (747-8I, from front right) and `b747_main_gear_1` (747-8F, right gear): outline, hump, nose, fin, doors, wheel positions, leg positions, wing and flap fairings agree with the plane file within about 0.2 m (m). The outline needs no correction. Wheel stations: 121 inches between wing and body gear, as in the file.
- `b747_engine_pylon_2`: position and diameter of the engines, chord of the wing agree (m).

### Engine GEnx-2B (`b747_engine_intake_fan_1` to `_4`, `b747_engine_nozzle_1` to `_6`, `b747_engine_pylon_1`, `_2`)
- 18 black blades, wide bare metal leading edges about 6 to 8 cm seen from the front, strongly S-shaped. Angle of the leading edge against the tip, positive = trailing: at radius .40 m +7, .58 -1.2, .70 -1.7, .86 -.8, 1.0 +.7, 1.15 +1.3, tip 0 degrees (m, two blades averaged). The leading edges lead clockwise seen from the front, on all engines.
- Cone about .38 m radius at its foot, ring of small bolts (two holes between each pair of pins), dull black. White comma only on some engines (`b747_low_sun_1`), plain black on others (`intake_fan_1`, `_2`, `_3`).
- Intake lining light grey, a thin dark gap, then a beige strip in which the blades run.
- Outlet guide vanes light blue-grey, inlet of the core with S-shaped bare vanes behind the lower third of the blades. Behind the fan duct: yellow-green ring, thin rods between core cowl and sleeve (`nozzle_6`): not modelled.
- Fan nozzle: 18 teeth at 20 degrees, valleys rel. z -4.68, teeth .34 m deep, painted like the cowl up to the edge, inside dark (m). Hot nozzle: about 10 teeth at 36 degrees, .25 m deep (m).
- Core cowl light grey to white, ends rel. z -3.95; ring of bare metal to -3.75 (radius .87 to .80), dark gap, hot nozzle bronze radius .71 at its valleys -3.56 (m). Latches in recessed plates, a black framed notice and a black line on the core cowl.
- Plug: base radius about .49, vent pipe radius .075 ends rel. z -2.0. Colours: blue-violet at its FRONT end, then violet-red (`nozzle_1`, `nozzle_4`, `pylon_1`), gold-brown (`nozzle_3`, `nozzle_5`, `pylon_2`), or grey (`nozzle_2`). Row of rivets where the cone begins.
- Bottom of the cowl: fairing about .65 m wide that stays level and ends in a flat beak at the teeth; three latch lines on it.
- Cowl: panel joints, small oval vent grille at mid height, two more near the top, round drain access low at the front, red and white notice, small mast below.
- Strake on the inboard side at about 145 degrees, large.

### Pylon (`nozzle_3`, `nozzle_4`, `nozzle_5`, `pylon_2`)
- Lower edge falls from the core cowl to about .47 above the engine axis at rel. z -2.3, runs level to about -.65, then a bow up to the wing (m). Heat shield below: grey plate with one (outer) or two (inner engine) light ovals, then two bare metal pieces with heat colours, then a long point; small chain-like drain at its tip.
- Side: rows of rivets, vertical joints, three to five round covers, two square covers, a louvre on the side towards the fuselage.

### Wing gear (`b747_main_gear_1`, `_2`, `_5`, `_6`)
- Tyres 1.32 m, hub flange .34 m radius, about 22 slots, ring of about 18 tie bolts, cap with one long arm. Often blue and white sectors on the flange.
- Leg diameter .36 m, collar to y -4.0, short polished piston. Four thin steel pipes with blue clips down the leg, ending in hoses.
- Side stay: pin on the leg y -3.45, joint (4.26, -2.50, .32), runs on up and inwards to about (3.84, -1.89, .27); lower part dark titanium, upper part grey; lock link from the joint to (5.3, -2.0) with its own joint (m).
- Torque links BEHIND the leg, dark titanium, with a white hydraulic cylinder above them.
- Second strut in front of the leg, .20 m diameter.
- Door on the leg: corners about (5.76,-2.16,.34) (5.82,-2.50,.29) (6.05,-3.20,-1.0) (5.85,-1.88,-1.02); lower panel to (6.42,-3.85,.11) (6.5,-3.88,-.73), lip outwards to x 6.86 (m). Bare foil along its front edge.
- Closed door in the flank of the belly: z .35 to 2.7, y -2.55 to -3.1, four hinges along its upper edge (m).

### Body gear (`b747_main_gear_1`, `_3`, `_4`, `_6`)
- Stay is a broad grey forging with pockets, pin on the leg about (1.8,-3.6,3.0), leaves the belly at about (.8,-2.95,1.5) (m).
- Two doors stay open: inner one hangs from x .4 to about (.86,-4.65), white inside with many rivets, notice "HAZARDOUS AREA", dark plate, rod to the leg; outer one short, about .65 m, from x 2.3.
- Metal box on the front of the leg, .25 by .33 m.
- Older 747s (`b747_wheel_well_older_variant_1`, `_3`) show the same arrangement and the inside of the well: cream paint, frames, brown pipe under the roof, diagonal beam.

### In the air (`b747_low_sun_1`, 747-8F after take-off)
Wing bogies steep with the rear wheels down, body bogies almost in line with the aircraft, inner body doors hanging. Rear parts of the flap fairings turned down. Two square plates and one single one on the belly in front of the gear.

### Nose gear: OLDER 747s only (`b747_nose_gear_older_variant_1` -400, `_2` -200, `_3` -400)
Side struts from the collar up and outwards, one drag stay in front with a small plate, box with two lights and two lights above, torque links with holes in FRONT, steering jacks left and right, two short doors beside the leg that stay open, long front doors closed. `b747_engine_nozzle_2` and `_pylon_2` show the 747-8 nose gear only small and fit this.

### Paint and small parts of the 747-8I (`b747_low_sun_dark_sky_1`)
- Windows of this airline: main deck in front of door 1: 13; upper deck: 10 in front of the door, 16 behind it, a few blanked ones at the rear. Gaps of one to three windows beside the doors (blanked) that the game does not have.
- Two landing lights in each wing root at x 4.2 and 4.85 (m). Leading edge of the wing bare metal from there outwards.
- Aerials on top at z -19.6, 12.7, 21.4; dome centre z 1.8, 2.8 m long, dark; flat bump at about z 10 (m).
- Cargo door in front of the right wing: about z -20.8 to -25.3, y -.3 to -2.5.
- Grey belly begins at y -1.4.

## 4. Not yet corrected, in priority order
5. **Small things on belly and cowl**: latch lines of the cowl, drain mast. Place of the rear cargo door, the bulk door and the covers below is by what is known of the type, not measured; the front cargo door is measured (`b747_low_sun_dark_sky_1`: z -23.45 to -20.75, y -2.4 to -.2).
8. **Blanked windows** beside the doors: no statement for it in `[paint]` yet.
9. **Small parts of the gear**: pressure lines with blue clips, notices, box on the front of the wing gear leg.
11. **Nose gear of the 747-8**: no close photo. Taxi and turn-off lights, door shapes, steering jacks to be checked.
13. **Tail**: not compared closely; no photo of the tail cone, APU outlet, stabiliser root. The only rear view (`b747_low_sun_2`) is a 747-400.
15. **Tread and side wall**: about six grooves in the photos, four in the shader; lettering on the side wall.

16. **Rear edge of the third cockpit window** (`pane3`): bends by at most 12 mm in its middle (worked out from the skin). The painted panes are straight in the chart angle / height, not on the curved skin; a corner more does not help because it would have to point inwards. Needs the panes in their own plane in shader, `glazed()`, `OPEN()` and `windowAt` together. The same rule makes 30 mm at the upper and 44 mm at the lower edge of the windscreen.
17. **Panel lines at a grazing angle**: the joints of the hull no longer do (they are worked out in the shader); the strips 1 to 1.6 cm wide of doors, covers and fairing still can from far away.

Stays a guess: size and packing of the wells, angle by which the gear axis is turned (18 degrees; between 10 and 25 fit the photo), path of the folding links, chord share of the flaps (inner .765, outer .705), how far they travel, cascades, everything inside the wing opening.

## 5. How to work on this
- `tools/outside_b748.py flugzeuge/b748.flugzeug` writes all blocks between `# outside NAME` and `# outside NAME end`, in `[shape]` and (gear moves, track moves) in `[move]`. Edit the script, never the blocks. Lines outside the blocks are edited by hand. A new block needs its two marker lines in the plane file first.
- `tools/outside_kit.py` is shared with other planes: do not change existing functions.
- `--fly list=`: only the first line may carry `plane=`, the following ones `type=7`; otherwise they show the built-in plane.
- Quick pictures without the game: `python3 tools/preview_b748/preview.py flugzeuge/b748.flugzeug OUT_DIR engine|gear|retract|flaps|details|reverse`. The first run compiles for one to two minutes.
- Real pictures: `python3 tools/preview_b748/shots.py OUT_DIR FILE VIEW[:day|low|night] ...`; views `g1` and `p2` stand where `b747_main_gear_1` and `b747_engine_pylon_2` were taken.
- `tools/preview_b748/photo_camera.py`: solves the camera of a photo from known points. Points must not all lie in one plane; add upper and lower edges of tyres. Results (position; point looked at; roll in radians; focal length in pixels of the photo): `b747_engine_pylon_2` (-39.40,-2.57,24.89; -25.66,-1.78,10.37; -.028; 4969), residual up to 18 px, so only good to about 0.3 m; `b747_main_gear_1` (9.41,-3.76,3.56; -8.78,-3.57,-4.76; .012; 1393), residual below 10 px at most points; `b747_low_sun_dark_sky_1` (171.0,-2.2,-244.8; 159.6,-1.95,-228.4; .014; 11557), residual below 13 px.
- Moves are applied from left to right to the part, so the last one in the line acts first. In a `both` block shapes with `at=` are not mirrored around their point: that keeps the fans alike on both sides.
- `fold()` works out the angles of a two-part stay while the leg swings and prints a line when the links are too short.
- Pitfalls: a loft needs at least three points per ring, also when open; surfaces closer than 6 mm make each other dark; a hinge line must not run across the kink of the wing at x 12.

## 6. Questions for the owner
1. White comma on the cone: both kinds exist; keep it?
2. Should the blanked windows of one real airline be copied, or all windows stay as they are?
