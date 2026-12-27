# 747-8, outside: state and notes for whoever continues

Covers everything seen from outside: `[shape]`, `[paint]`, `[lights]`, the outside part of `[move]`, gear, `[cabin]`. The flight deck (`[cockpit]`, `[gauges]`) was not touched.
Coordinates: plane axes in metres, x right, y up, z to the rear, origin = centre of gravity. "Rel." = relative to the `at` point of an engine: inner (11.93, -2.42, 1.15), outer (21.18, -1.32, 9.76).

**Which 747 this is:** the 747-8 *Intercontinental* (passenger). Evidence: name and header of `flugzeuge/b748.flugzeug`, upper deck with a row of windows from z -26 to -11.6 and a door at z -20.4, five pairs of main deck doors. The freighter (747-8F) has a short hump, no window rows and three upper windows. Photos of the freighter were only used for what both have in common: engines, pylons, landing gear, wing.

## 1. State

Base of the work: "Merge the Eurofighter corrected against photos". The work is a stage, not the end: the biggest differences are corrected, the list in section 4 is open.

### Finished, seen in real pictures of the game (midday only)
| Part | What was done |
|---|---|
| Engine from behind | fan nozzle and hot nozzle with round valleys and sharp tips, fan teeth painted like the cowl (they were a bare metal strip), core cowl with its own metal ring, gap, short hot nozzle, plug with vent pipe, fairing of the latches at the bottom |
| Fan | S-shaped leading edges, direction of the blades and of the rotation the same on all four engines (left ones were mirrored; the blades leaned the wrong way for the rotation), bolts on the hub, white comma only at the point of the cone |
| Pylons | full depth, lower edge rising in a bow to the wing behind the nozzle, heat shield of bare metal |
| Wing gear | leg with clamps, strut in front, folding side stay with lock link, torque links, two-panel door with lip, wheels with slots and tie bolts, opening in the wing |
| Body gear | stay that runs forwards and inwards, two doors that stay open, slanted opening, well with frames and pipes |
| Nose gear | side struts, drag stay with small plate, box with lights, torque links in front, doors beside the leg (from OLDER 747s, see 3) |
| Bogies in the air | wing bogies hang 53 degrees tail down, body bogies 7 degrees, legs extended |
| Belly | four air inlets, landing lights in the wing root, masts |

### Finished, seen only in the quick preview (no light, no paint), not in the game
- Gear in mid-travel (six positions): wing gear swings inwards and slightly rearwards, body gear and nose gear forwards, stays fold, nothing comes through the top of the wing or the fuselage any more.
- Flaps: upper skin of the wing reaches over the front of the flaps, the flaps slide out from below it; rear parts of the track fairings turn down with them. Outer spoilers have their own hinge line (they used to turn into the wing because one straight hinge ran past the kink of the wing).
- Reverser open: rows of cascade vanes between frames.
- Aerials and dome moved to the places seen in the photo.

### May look broken, known
- A dark, blurred patch at the rear tip of each pylon where the heat shield ends (the two pieces lie almost in each other). Script: `pylon()`, last rows of the heat shield loft; end the shield a few cm before the pylon or let it stand clear by more than 1 cm.
- Core cowl (material 82) is a little too white in the sun; the photos show light grey, dirtier to the rear. No better material exists: ask for one or use 85/76.
- The polished pistons (material 80) look black because they mirror the dark underside.
- The upper link of the side stay of the wing gear disappears into the lower side of the wing/flap at about x 3.6 to 3.9 instead of ending at a fitting.
- While the gear swings, the stowed wheels of wing and body gear overlap inside the well (visible for about a second from below). How they are packed in reality is not known.
- Wing gear: the brake hoses end at the fork and do not follow the tilted bogie. The arm that holds the bogie exists twice (`gwr%` level, `gwq%` tilted) and changes over at 0.3 m height.
- Left and right flap: a slot of up to 0.2 m between the upper skin and the flap at full flaps, seen steeply from above. A real slot exists, its size is a guess.

### Untested
Landing and take-off watched from outside with the tilting bogies; crash pieces of the new parts (they load, not watched); low sun and night of all new parts; frame time (see triangles); the browser version.

### Checks
On the commit "747-8: outer spoilers on a hinge of their own ...":
- `--load`: ok, 753,194 triangles, 111 moving parts, after 10 s 249 kt 1009 m: the same flight result as before (before: 594,546 triangles, 95 parts). A320 and Concorde load.
- `--check`: 52 programs compile and link, GL error 0.
- `original.sha256`: all files unchanged.
- Script run twice gives the same file. File size 1.80 MB before, 2.22 MB now.
- Comparison of control lines: only lines of `[move]` for outside parts differ, by design (flaps, spoilers, fans, gear, doors). `[physics]` is unchanged. The second half of that comparison (click zones and switch actions in the running game) had NOT finished when work stopped; no cockpit line was changed, so none is expected to differ, but run it once.

### Merge verdict
Yes, safe to merge. It contains one small change in the engine: `core/models.cpp`, a new channel `air` for `[move]` (height of the wheels above the ground in m, 0 on the ground), documented in `flugzeuge/FORMAT.md`. Other planes do not use it. After merging, `server/traffic.wasm` has to be rebuilt as after every change of a plane file.
`[move]` allows 16 curves for the whole plane; the 747 now uses 13.

## 2. Findings of the independent review for the 747
1. "The two body gear legs end in a grey collar on a closed belly; no well, no opening, no door." **Done** (openings, well, doors).
2. "Thrust reverser open shows only a plain light band and a black gap; real ones show cascade grids." **Done in the shape**, seen only in the quick preview, not in the game.
3. Not reached by the review, asked to be checked: flaps fully out and spoilers: **corrected** (see above). Gear in mid-travel: **corrected**. Fuselage under the wing: inlets, doors and panel lines added, otherwise plain. Upper deck windows close up: **not looked at**.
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
1. **Reverser, flaps, gear in mid-travel, low sun and night**: look at them in the game (`shots.py ... flaps=30 rev=1`, `gear=.55`, `:low`, `:night`) before anything else is built.
2. **Dark patch at the pylon tip** (section 1).
3. **Heat colours of the plug**: need a material whose colours run the other way (blue in front, gold behind). `tools/patches_surface.js`, material 73: a term like the one of 72 with `1.-s`, amount small. Affects the A320 plug too; make it optional.
4. **Leading edges of the fan blades**: the bright strip of material 75 is measured along z, so it gets narrow near the tip; in the photos it is equally wide from root to tip.
5. **Belly**: joints, cargo doors front and rear on the right side, belly panels, square plates in front of the gear, access covers. Best as lines in the hull shader, otherwise thin panels in `block('details')`.
6. **Side of the pylon**: round and square covers, louvre, light ovals on the heat shield (small flush discs in `pylon()`).
7. **Cowl**: vent grilles, notices, latch lines, mast (`engine()`, `sleeve()`).
8. **Blanked windows** beside the doors: no statement for it in `[paint]` yet.
9. **Hoses and bogie**: brake hoses that follow the bogie, pressure lines with blue clips, notices, box on the front of the wing gear leg.
10. **Upper end of the side stay**: a fitting in the well; `WTOP` in the script is fitted so that the links can fold, not measured (measured end: 3.84,-1.89,.27).
11. **Nose gear of the 747-8**: no close photo. Taxi and turn-off lights, door shapes, steering jacks to be checked.
12. **Belly beacon** is a plain cylinder with 8 sides; real one a low red dome. `[shape]`, `tube 12` at z 1.5 and at z -7.
13. **Tail**: not compared closely; no photo of the tail cone, APU outlet, stabiliser root. The only rear view (`b747_low_sun_2`) is a 747-400.
14. **Krueger flaps**: now painted like the wing when folded; extended they are flat plates, real ones are curved outboard and have round noses.
15. **Tread and side wall**: about six grooves in the photos, four in the shader; lettering on the side wall.

Stays a guess: size and packing of the wells, angle by which the gear axis is turned (18 degrees; between 10 and 25 fit the photo), path of the folding links, chord share of the flaps (inner .765, outer .705), how far they travel, cascades, everything inside the wing opening.

## 5. Planned order and why
First look (1) because shape errors in moving parts are cheap to fix now while the numbers are fresh; then 2 to 4 because engines are what people look at; then belly and pylon detail (5 to 7), which is the emptiest area left; then the rest.

## 6. How to work on this
- `tools/outside_b748.py flugzeuge/b748.flugzeug` writes all blocks between `# outside NAME` and `# outside NAME end`, in `[shape]` and (gear moves, track moves) in `[move]`. Edit the script, never the blocks. Lines outside the blocks are edited by hand. A new block needs its two marker lines in the plane file first.
- `tools/outside_kit.py` is shared with other planes: do not change existing functions.
- Quick pictures without the game: `python3 tools/preview_b748/preview.py flugzeuge/b748.flugzeug OUT_DIR engine|gear|retract|flaps|details|reverse`. The first run compiles for one to two minutes.
- Real pictures: `python3 tools/preview_b748/shots.py OUT_DIR FILE VIEW[:day|low|night] ...`; views `g1` and `p2` stand where `b747_main_gear_1` and `b747_engine_pylon_2` were taken.
- `tools/preview_b748/photo_camera.py`: solves the camera of a photo from known points. Points must not all lie in one plane; add upper and lower edges of tyres. Results (position; point looked at; roll in radians; focal length in pixels of the photo): `b747_engine_pylon_2` (-39.40,-2.57,24.89; -25.66,-1.78,10.37; -.028; 4969), residual up to 18 px, so only good to about 0.3 m; `b747_main_gear_1` (9.41,-3.76,3.56; -8.78,-3.57,-4.76; .012; 1393), residual below 10 px at most points; `b747_low_sun_dark_sky_1` (171.0,-2.2,-244.8; 159.6,-1.95,-228.4; .014; 11557), residual below 13 px.
- Moves are applied from left to right to the part, so the last one in the line acts first. In a `both` block shapes with `at=` are not mirrored around their point: that keeps the fans alike on both sides.
- `fold()` works out the angles of a two-part stay while the leg swings and prints a line when the links are too short.
- Pitfalls: a loft needs at least three points per ring, also when open; surfaces closer than 6 mm make each other dark; a hinge line must not run across the kink of the wing at x 12.

## 7. Questions for the owner
1. White comma on the cone: both kinds exist; keep it?
2. The aircraft has 0.16 million more triangles outside. Acceptable, or should the wheels and nozzles get simpler?
3. Should the blanked windows of one real airline be copied, or all windows stay as they are?
