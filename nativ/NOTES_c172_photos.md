# Cessna 172 after the photos: notes on an unfinished state

This branch corrects the Cessna (`flugzeuge/c172.flugzeug`) against 28 reference photos. The work was stopped halfway. The file loads and flies, and the scripts reproduce it byte for byte, but the test of the functions has not been run on it and some parts look wrong (listed below). Do not merge it before the checks at the end have passed.

Axes: x right, y up, z to the back, metres. Photos are named by file name (`cessna172_nose_2` = `nose_2` below). Heights of the real aircraft are given in the axes of the game, with the wheels as the common reference.

## 1. State of this branch

### Finished, and right in the pictures looked at (midday, one low sun picture)
- Cabin: wide post between windscreen and door, windscreen glass that goes round the corner to that post, door window with an upright front edge, rear door post at z .54 (was .41), rear side window, bar in the rear window.
- Cabin: beige lining (`plasticcolour`), plain moulded door panels with armrest, map pockets in front of the doors, air outlet in a bulge of the post, two reading lights and a smaller dome light, black carpet, white fuel selector, red fuel shut-off knob, pedals with a grid of raised blocks, knobs on the rim of the trim wheel.
- Nose: separate nose bowl with two large air inlets, white pointed spinner, filter housing under the chin, exhaust pipe on the lower right, white blade tips.
- Wing struts with a fairing at both ends, foot at the lower front corner of the door. Straight main gear legs, wheel fairings with a cut-off tail, dorsal fillet of the fin, two whip antennas, smaller pitot tube, beads on flaps, ailerons and elevators, outlines of door and baggage door, hinges, handle, step, handles in front of the windscreen.
- Hull: the cabin is now boxy (roundness 11 to 12 instead of 3.6), as on the real one. Before this the lining stuck out through the hull at its corners by up to 10 cm.

### Half done or wrong
| Part | What is wrong |
|---|---|
| Landing light | The clear cover (material 84) is drawn opaque: a plain grey patch in the leading edge, the two lamps behind it cannot be seen. Remove the `loft(84, ...)` or find a material one can see through |
| Root of the main gear legs | Behind the leg a crescent of red hull shows inside the fairing: the outline of the fairing was fitted to the old round hull and now cuts into the boxy one. In `tools/outside_c172.py`, block `struts`, function `ft` |
| Foot of the windscreen | At both ends of the glareshield the moulding of the side pane ends in a bright blunt piece |
| Windscreen | A thin dark line runs up the glass where the front pane meets the side pane (two layers overlap, or their edges do) |
| Seats | Material 64 looks like blotchy suede, not like smooth leather; the seams hardly show |
| Headliner | Looks olive rather than beige in the shade at midday |
| Rear seats | A bright strip lies on the top of the rear seat back at midday, from the sun through the rear window; not examined |
| Beads on the flaps | Break up into dots from some distance |
| Upper fairing of the strut | Only seen in two pictures, the joint with the wing is not checked from close by |

### Not tested
- Functions (click zones, switches) in the running game; `--check`; night; low sun from the other sides; parked on the ground; crash into pieces; other quality levels; frame rate.
- `[lights] landing` was moved from x -1.95 to -2.88 to follow the lamps; the light on the runway was not looked at.
- `server/traffic.wasm` was not rebuilt, `make server-check` will fail.

### Tested, on this state or the one just before it
- Loads and flies, 198,541 triangles. File size 942 KB, before 743 KB.
- No ray from five head positions leaves the cabin except through glass (steps of 2 degrees). Done before the moulding at the foot of the windscreen was removed and the air outlet made smaller: repeat it.
- From the pilot's eye no pixel of panel, lamps, levers or yokes is newly covered (four directions). Same remark.
- `nativ/original/original.sha256`: all files unchanged.

## 2. The real aircraft, from the photos

The game's plane is closest to a 172 S (R and S: injected engine, tubular gear legs under a fairing, lamps in the wing, one filter under the chin). Older ones are marked.

### Measurements
Points were marked in eight photos (`gear_1`, `gear_2`, `gear_3`, `door_open_1`, `wing_strut_3`, `low_sun_1`, `low_sun_2`, `nose_2`) and solved together with the cameras; the wheels of the game were held fixed. Most points fit to 2 to 10 pixels. The result is good to about 5 cm around the cabin and 20 cm or worse at the tail, where the length comes out about 4 % too large. `gear_3` is an older 172. The height over the ground comes out as 2.73 m, the published value as remembered is 2.72 m.

| Point | Real (x, y, z) | Before this branch |
|---|---|---|
| Door window, front edge | z -.18 above, -.23 below | sloped from z -.42 to -.80 |
| Door window, rear edge | z .57 to .61 | .36 |
| Rear side window | z .72 to 1.46 | .46 to 1.30 |
| Windows, height | y .10 to .45 | .40 to .84 |
| Windscreen, lowest front corner on the side | z -.90 | - |
| Post between door window and windscreen | 10 to 12 cm wide | none |
| Foot of the strut | .515, -.63, -.45 | .55, -.42, -.05 |
| Top of the strut | 2.43, .56, -.19 | 2.62, 1.035, .12 |
| Root of the main leg | .51, -.66, .45 | z .30 |
| Joint of cowl and firewall | z -1.07 | -1.06 |
| Tip of the spinner | z -2.50 (weak; `nose_4` gives more, see below) | -2.52 |
| Hinge of the rudder below / top rear corner of the fin | z 5.1 / 6.1, y 1.43 | 4.84 / 5.58, y 1.64 |

**Most important:** the wing, cabin and windows of the game sit .35 to .4 m too high above the wheels and the propeller, and the fuselage is about 1.5 m deep where the real one has about 1.3. The fin is about .2 m too tall. This cannot be corrected without moving the pilot's eye, the panel, the click zones and the physics.

### Nose
- Spinner: long cone with slightly curved sides and a small round point, 1.25 to 1.3 times as long as wide (`nose_4`), about .33 m wide; white (`nose_1`, `nose_3`, `nose_5`, `low_sun_2`), polished (`nose_2`, a 172 R) or in the main colour (`gear_3`). Domed screws in a ring near the rear edge and a second ring further forward.
- Nose bowl: its own part with a joint about 20 cm behind the front. The stripes begin behind that joint (`nose_5`). A collar runs round the spinner.
- Air inlets: about .2 m wide and .23 m high, outer corners very round, inner edge straight beside the spinner (`nose_5`, `nose_1`). Black inside, cylinder fins and the starter ring just visible.
- Filter: R and S a slightly raised rectangular mesh in the middle of the chin (`nose_2`). Older ones a trapezoid housing (`nose_1`, `nose_5`).
- Landing light: older ones in the cowl, one lamp (`nose_1`) or two side by side (`nose_5`). R and S: two lamps behind a clear flush cover in the leading edge of the LEFT wing, just outside the strut (`nose_2`, `low_sun_2`). `wing_landing_light_1` shows an older one much further out.
- Exhaust: one straight pipe on the lower right, about 7 cm thick, 25 cm visible, end cut square, out of an oval hole at about z -1.85 (`nose_2`, `nose_3`, `door_open_1`). An older one has two pipes (`gear_3`).
- Propeller: dark grey to black, white tips, some with one or two narrow stripes beside the white (`nose_2` red, `nose_3` black).
- Upper and lower cowl meet in a straight horizontal joint at the height of the spinner, with seven or eight screws.

### Fuselage, wing, tail
- One-piece windscreen without a bar in the middle. It wraps round to the side and ends at the post in front of the door (`gear_1`, `gear_2`, `windscreen_post_1`). The rear window of an S has a white bar in the middle (`rear_window_1`).
- The sides of the cabin are flat right up to the wing; rounded rivets in rows, hinges of about 13 cm outside at the front edge of the door, handle just below the rear corner of the window.
- Strut: about 13 to 15 cm deep, smooth, white. Below it stands in an oval cup on the lower corner of the fuselage, above in a flared fairing that is longer to the back, with a bolt head on the side (`wing_strut_1`, `wing_strut_2`, `gear_1`). A step plate lies in front of the foot.
- Lower side of the wing: glossy white with clear reflections, round covers with screws, a tie-down ring near the strut. Pitot tube under the left wing inside the strut (`gear_2`, `gear_3`).
- Leading edge near the root: two dark air holes, one round and one longer.
- Flaps, ailerons and elevators have pressed beads every 8 to 10 cm; the rudder is smooth.
- Fin: a long low fillet from the rear window that curves up into the front edge. Red beacon on top, white light at the rear corner.
- Paint: white with narrow stripes or swooshes; in all photos of R and S the belly is white. All glossy.
- Windows from outside: transparent, clear to light grey or slightly brown; the far windows, seats and people are plainly visible. White frame on the door window, otherwise only a narrow dark seal. A bright soft streak of sun on the curved windscreen (`nose_2`, `nose_3`). Against a dark cabin and bright sky they look dark grey, never blue.

### Gear
- Main legs of R and S: straight, tapered, oval, with a flared collar at the fuselage that has a pointed tail, and a step on the leg (`gear_1`, `gear_2`). Older ones: flat bare spring steel (`gear_3`, `door_open_2`, `wing_landing_light_1`).
- Wheel fairings: blunt round nose, highest part in the front half, tail cut off upright at 30 to 40 % of the height, a horizontal joint with a fine line. Nose about .74 m long, .30 m high; main about .85 m and .32 m.
- Without fairings: white hubs, the nose wheel in a fork, brake disc and caliper on the main wheels.

### Cabin (S: `cabin_1`, `panel_1`, `panel_2`; `cabin_headliner_1` has a glass panel, probably an S)
- Lining: moulded plastic, beige to cream, also on ceiling, posts and doors; screws in the same tone. Older ones: `rear_seat_1` cream above, grey vinyl and dark carpet below; `panel_3` tan leather with quilted seams.
- Air outlet: a black ball in a smooth bulge of the front post at about head height.
- Door: plain panel, armrest with a recess to pull, latch in front of it; carpetless. In front of the door a cloth pocket with papers.
- Seats: smooth leather, brown (`panel_1`) or cream (`cabin_1`), piping, separate rounded head rest. `rear_seat_1`: black sides with grey middle, no head rests behind.
- Belts: beige in a beige cabin, otherwise black.
- Ceiling: console with two round turning lights in front, dark see-through sun visors on black arms.
- Glareshield: black, thick, softly rounded roll with a fine grain, comes down at both ends round the panel. Panel: grey, below it a black sub-panel.
- Pedestal of an S: black, trim wheel with round knobs on its rim, microphone, red shut-off knob low on the right, white fuel selector on a flat plate. Floor: black ribbed carpet. The footwell is really dark at midday.
- Pedals: large black pads with 3 by 4 raised blocks and a step at the foot (`panel_1`). Older: other relief (`panel_3`).
- Yokes: U-shaped with thick grips and grey caps, black, with a badge.

## 3. Not corrected yet, most important first
1. **Windows from outside** are opaque navy. They should be see-through. Belongs to the renderer (material 0 in the hull shader). The shader also paints a bar 24 mm wide into the middle of the windscreen (`abs(vL.x)-.012`), which the real one does not have.
2. **Landing light**: see section 1. Before this branch the lamps looked like lettering. Block `light and small parts` in `tools/outside_c172.py`; lamps at x -2.80 and -2.96, z -.38.
3. **Root of the main gear legs**: see section 1. Before this branch the legs ended in flat caps under the belly.
4. **Strut looks lavender** from inside although the sun is behind it. The shade takes too much blue from the sky; a matter of the renderer. The photos show a neutral light grey.
5. **Leather**: needs a smoother look or another material; colour as in `panel_1`. Material 64 belongs to the shader and is used by other planes too.
6. **Foot of the windscreen** and the dark line in the glass: functions `quarter()` and `screen()` in `tools/cabin_c172.py`.
7. **Dark edges against the light lining** show teeth of one pixel at medium and high quality; a matter of the renderer.
8. **Red belly**: comes from the fourth number of `propstripe` (-.36). White would match the photos of R and S. It is the livery of this plane, so the owner should decide.
9. **Yokes** are thinner and simpler than in the photos. They are in the hand-kept part of `[cockpit]`, their places must stay.
10. **Glareshield** looks brownish in the sun, should be black with a fine grain (material 9).
11. **Fittings** below the wing: round covers, tie-down rings, rivets; second ring of screws on the spinner; joint line on the wheel fairings; stripes on the blade tips.
12. **Height of cabin and fin** (section 2): needs a decision, because eye, click zones and physics depend on it.
13. **Wheels**: the nose wheel is still the simple `wheel` statement.

From an independent review of the state before this branch, and what became of it: a white spike stood in the glass where the front post should be (gone in the picture from the front left, look from the right too); the strut was cut off square without a fitting (there is a fairing now); the footwell is dark at midday (still, and it agrees with `panel_1`).

### Black dot
- Seen earlier in outside pictures after 26 cockpit pictures had been drawn in one process; it could not be reproduced later.
- During this work it appeared once in a COCKPIT picture of the plane before this branch: 960 x 540, medium quality, the ninth picture of one process (`--fly` with a list; `scen=2 cam=0 wx=0 hour=13 lx=-2.4 ly=.6`), a black spot of 2 x 2 to 3 x 2 pixels at x 24 to 25, y 389 to 390 from the top left, over the lower side of the wing. It is not in any other picture of that process that was kept, nor in the same view of the new plane.

## 4. What was planned next
1. Gear root, landing light, foot of the windscreen: small faults of new parts, quick to repair, and they catch the eye.
2. Repeat the ray test and the visibility test, then the test of the functions: they decide whether the branch can be merged.
3. Pictures at night, with low sun from both sides and on the ground, because the new openings let light in at other places.
4. Leather and headliner colour, judged in those pictures.
5. Small fittings outside, last, because they show least.

## 5. Working on this plane
All in `nativ/`:

    python3 tools/cabin_c172.py flugzeuge/c172.flugzeug
    python3 tools/outside_c172.py flugzeuge/c172.flugzeug
    build/linux/flugsimulator --load flugzeuge/c172.flugzeug

- `tools/cabin_c172.py` writes between `# cabin` and `# cabin end` in `[cockpit]`. `tools/outside_c172.py` writes the blocks `# outside NAME`: cowl, struts, light and small parts, cabin outside, dorsal fin, corrugations, propeller, nose gear, main gear. Everything else is edited by hand: the rows of `hull H`, `[paint]`, `[lights]`, the wing and tail surfaces.
- `tools/outside_kit.py` is shared with other planes: do not change what is in it.
- After a change of `hull H` run `outside_c172.py` again: strips, fairings and the nose bowl are placed on the hull it reads from the file.
- The painted windows (`window1a` to `rearpane`) decide where the sun comes in and what is seen from outside, the windows of the cabin script what is seen from inside. Change both together. The post in front of the door is a white plate on the hull (block `cabin outside`), because the shader knows only two windows on each side.
- `plasticcolour` needs a fourth number 1, otherwise the lining turns blue.
- Parts of `[shape]` are drawn inside too; only the hull itself (material 0) is hidden there. Whatever is put on the hull must lie outside the lining (half width .548).
- A `loft` needs at least three points in a row; use `quad` for flat pieces. An error in a statement only shows with `--load`.
- Do not draw more than about five cockpit pictures in one process: memory grows with each.

Checks before merging: `--load`; click zones and switch actions old against new (`--fly` with `hot=1`); `xvfb-run -a build/linux/flugsimulator --check`; rays from several head positions; visibility from the eye; `shasum -a 256 -c nativ/original/original.sha256` from the root; both scripts twice with the same result.

Must not change: `[physics]`, `[move]`, `[gauges]`, `[crash]`, `eye`, `hot`, `pivot`, `pane`.

## 6. What the photos do not show
- Door panel straight on: its lower half, the exact place of armrest and latch.
- Baggage area and shelf: the bay with a low floor and the wall behind it are guesses.
- Rear half of the ceiling console: loudspeaker and dome light are guesses.
- Inside of the cowl, outlet of the cooling air, lower side of the fuselage.
- Top of the wing from close by: tank caps, walkway.
- The panel with the instruments of the game's plane; its mixture of dials and a small map unit matches none of the photos.
- Exact variant of `door_open_1`, `door_open_3`, `nose_4`, `wing_strut_2`, `trim_wheel_1`, `rear_seat_1`: judged from their look or not at all.
