# See-through cockpit windows, seen from outside

What was asked for: looking at an airliner from outside, one sees through the real glass of the cockpit windows into the flight deck (seats, glareshield, panels, window frames) and out on the other side. Until now the windows were dark paint on the hull. The pilot's view must not change.

Design in short: `nativ/PLAN.md`, section 24. This file has the state, the causes that were found, the measurements and what is left.

## Two observations of the owner

**Why did the view into the flight deck look rippled? It is not the glass.** The glass shader (`FS_DKG` in `tools/patches_deck.js`) lays a tint and a reflection over the picture behind it; it never shifts or bends it, there is no refraction, no lower-resolution copy and no distortion map. The only noise in it tilts the *reflection* by up to about 0.3 degrees. The model of the flight deck itself was bent. The cockpits were built around the pilot's head and do not fit behind the painted windows, so the copy for the outside view is moved until they meet (see below), and three steps of that were wrong:

1. What stuck out of the hull was pressed below the skin with a table of the hull's radius that was read without interpolation, in steps of 3 cm along the hull and 1.5 degrees around it. Straight posts and frames got steps and waves.
2. The corners of each pane were pulled to the corners of its window with weights that fall off with distance around each corner, and everything within 50 cm went along. Straight lines between two corners became wavy, and posts and seats near the windows were bent too.
3. The glass of the cockpit was assigned to the windows triangle by triangle. In the 747 part of the second pane was taken for the third, so the post between them was pulled to the wrong place (17 cm off).

Now the table is interpolated, whole panes are assigned, the pull is bilinear inside a pane (a straight edge stays straight) and ends 31 cm from a window. Seats, panels and consoles are only moved and scaled as a whole. In the close-ups made afterwards (A320 and 747 from two directions, Concorde and Cessna from one or two) posts, seats, belts and frames are straight.

**Why was there a ragged outline inside each opening?** It was the edge and the back of the lining of the cockpit, which was only made to be seen from the pilot's seat and stood a few centimetres inside the opening; the bending above made it worse. It was not the cut in the hull and not depth fighting. Now each window has an edge of its own: its outline is traced on the skin (160 points), a black seal follows it, then a smooth reveal 9 cm deep (half as deep in the Cessna). The lining is moved behind that reveal (`tuck` in `core/deck.cpp`), and what still hangs into an opening right behind the glass, above the sill, is cut off along a plane parallel to the pane (`cut`).

## State

Merge verdict: **not yet; only after the first two checks below have passed.** The code builds and nothing in the pictures from outside spoke against it, but the proof that the pilot's view is unchanged is missing.

Works, looked at in pictures of 960 x 540 on software OpenGL:

- A320 and 747 by day, close up from two directions: clean frames, seals and reveals, straight insides, view out through the far windows.
- A320 with low sun; A320 and 747 at night with the dome light off and on.
- Concorde and Cessna by day, close up. They come with the same mechanism. The Cessna's cabin windows were dark paint before, too.
- Me 262, Eurofighter and Bücker are not touched: they have no painted windows of this kind.

**Not checked:**

1. **Pilot's view identical to before: no result.** Only the old picture of the first pair was finished. The inside pictures have to be compared for the A320, 747, Concorde and Cessna, two directions each, with a program built from the commit this branch was last merged with. Nothing in the pilot's drawing path was changed on purpose; the hull shader got a branch that is off there (`uDk.x` = 0), the seal lines run only when it is on.
2. **Click zones and switches of the A320 and 747: the function comparison was not run.**
3. The change from glass to painted windows at distance: designed to be unseen, not compared in pictures (`t1` to `t4`).
4. The last correction (the lit front wall of the passenger cabin showed as a bright strip behind the A320's left seat at night) is built but no picture was made of it.
5. The faint light of the displays on the seats at night: seen only in some of the pictures, too weak to judge.
6. 747 with low sun and after the last changes from the front, side and above; *Alle Details* off; the light grid taken over from the pilot's view (`grid=1`); other planes in the picture; thread start in a real flight; real graphics card; browser.

Passed: `original.sha256` complete; all 54 shader programs compiled with GL error 0 (`--check`, on the first saved state; the later versions were only run for pictures, without shader errors).

## How it works

- `core/deck.cpp`, `buildDeck`: once per plane, from the triangles that are there already. Result: the cockpit in one piece without glass, bodies sorted by size (so a prefix of the mesh is a coarser version); the hull around it as a dark shell with a cap behind the rear wall; the hull triangles that contain windows. `windowAt` is the rule where a window is. **The same rule is in `deckD` in `tools/patches_deck.js` and as paint in the hull shader (`tools/patches_planes.js`): change all three together.**
- How the cockpit is fitted: shift in y and z, scale in width (0.75 to 1), and scale in height only when the panes are more than a third higher than the windows. Values: A320 0.51 m to the rear; 747 width 0.83, height 0.78, 0.05 m to the rear; Cessna width 0.92, 0.03 m to the rear; Concorde 0.02 m. Behind the pilots' heads the shift fades out, so that the rear wall stays where it is and does not stand in the passenger cabin.
- `core/deck_gl.cpp`: when it is drawn, uniforms, shadow map, glass. `Renderer::drawAc` calls it.
- `tools/patches_deck.js`: hole and seal in the hull shader (`uDk`, everything as before while it is 0), program `dko` (flight deck), program `dkg` (shell and glass).
- No statement in the plane files is needed or used. It takes `cockpit`, `panes1`, `panes2`, `nose` (jets) or `window1a` ... `rearpane`, `cabin` (Cessna) from `[paint]`, `eye`, the cockpit's glass (material 61, otherwise the `pane` lines), so it follows when the planes are remodelled. If somebody moves the painted windows and the cockpit closer together, less is bent. The best cure for the 0.51 m of the A320 and the squeezed 747 would be hull and cockpit that fit.

Distances, by the width of a cockpit window in the picture:

| | own plane | other and parked planes |
|---|---|---|
| glass from | 12 pixels | 30 pixels |
| fully glass from (in between the painted look fades over) | 24 | 60 |
| shadow map inside, faded in | 40 to 80 | never; the sun is followed back to the pane it shines through |
| with *Flugzeuge mit allen Details* off: glass from | 40 | 90 |
| lowest quality | painted | painted |

At 1080 lines and a 40 degree view 12 pixels are roughly 100 m from an A320. Closer than that the meshes are worked out on a thread of their own (0.5 to 1.6 s on the loaded test machine) and the glass fades in within a second; in the browser this happens at once and will stall the picture for that time.

Light: the grid of the pilot's view if it exists already for the own plane, otherwise computed from the size of each pane as seen from the place; the grid is never computed for the outside view. At night panel lighting, light strip, dome light as switched, and a little light from the displays. The displays show what the pilot saw last; from outside they are drawn once when the camera comes near. Displays of other planes are dark by day and half as bright at night.

Glass: 72 % passes a pane of an airliner, 88 % in the Cessna. Reflection 8.6 % head-on, rising to everything at grazing angles. Panes of airliners reflect as nearly flat panes, not with the round hull.

## Costs

Counted, not timed on a real graphics card. Per picture near the plane: A320 329,000 triangles for the flight deck at 268 pixels and more, 307,000 at 126; 747 298,000 at 81; plus 4,000 for the shell, 61 to 1,700 (twice) for the glass. Draw calls: 4 (shell, flight deck, glass far side, glass near side) and 2 to 3 into the shadow map (the Cessna also draws its other parts there). Bodies smaller than 1.5 pixels are left out (3 with less detail). No extra full-screen pass, no new texture. The flight deck is drawn after the hull with a shader without `discard`, so what the hull covers costs no shading. Farther away than the limits: one comparison per plane, nothing drawn. Memory: the triangles of the cockpit stay in main memory until both the grid and this mesh exist.

## Rejected

- Drawing the pilot's cockpit as it is behind holes: it sticks up to 0.6 m out of the A320's nose.
- Reusing the big hull shader for the inside: it writes the sample mask and discards, so every hidden layer would be shaded.
- A stencil or a second picture for the windows: more passes, and the frame buffer has no stencil.
- Statements in the plane files for the fit: the planes are being remodelled at the same time.

## From the photos

Only the overview of these was compared, no measurements were taken. `a320_windows_outside_1`: closed windows are dark, slightly blue-green; light papers on the glareshield and a curtain are clearly visible, an open window is nearly black; frames are light metal with rows of fasteners; the rear side window has cut corners and is not a plain quadrilateral as in the game. `concorde_flightdeck_windows_outside_1` and `_2`: through an open window the panels are easy to read, closed panes are almost black. `concorde_visor_outside_1`, `_2`: dark glass, light frames. `cessna172_door_open_*`: cabin windows clear, seats visible.

## Left to do, in this order

0. The unchecked items 1 and 2 above, before anything is merged.
1. After the A320 and the 747 have been remodelled: look at close-ups again (views below) and check the log line `flight deck from outside:` for the fit.
2. Compare the picture just before and just after the change to painted windows (views `t1` to `t4` below).
3. Try it on a real graphics card, in the browser (`make web`, `node tests/web.js`) and with other players' planes.
4. The cut-off corners of the A320's rear side window: a change of the paint rule in three places (see above).
5. The frame painted around the windows is dark grey and 5 cm wide; on real A320s it is light metal.
6. White dashes a pixel wide on the inner edge of a reveal (seen once in Concorde's side window): lining that touches the reveal in full sun.
7. Docs: section 24 of `PLAN.md` was written before the reveals; the numbers here are the newer ones.

## How to work on it

Build `cd nativ && make -j2 linux`, `build/linux/flugsimulator --check` compiles all shader programs. Pictures with a free camera in the axes of the plane (x right, y up, z to the rear; one game process at a time, each needs 2 to 2.5 GB):

    build/linux/flugsimulator --shot x.bmp jet=1 wx=heiter hour=12.2 achdg=135 ac=30 agl=160 n=2 q=1 w=960 h=540 gear=0 fov=22 cx=2.9 cy=1.7 cz=-15.8 tx=.8 ty=1.35 tz=-14 decklog=1

`list=<file>` takes many pictures in one run, one per line: file name, then the settings. `decklog=1` writes pixels, triangles and light of each plane drawn, `dome=0..2` switches the dome light. With `--fly`, `grid=1` draws one picture from the pilot's eye first, so that the light grid exists. Light used: day `hour=12.2 achdg=135`, low sun `hour=19.4 achdg=245`, night `hour=23 achdg=200`.

| View | A320 (jet=1): cx cy cz, tx ty tz, fov | 747 (jet=2) |
|---|---|---|
| near | 2.9 1.7 -15.8, .8 1.35 -14, 22 | 3 4.1 -32.3, .9 3.92 -30.4, 20 |
| nearside | 4.4 1.6 -13.9, 1 1.33 -13.7, 20 | 4.6 4.2 -30.4, 1 3.9 -30.1, 20 |
| quarter | 4.2 2.3 -19.5, .3 1.15 -14, 30 | 4.6 4.9 -36.5, .3 3.75 -30.2, 30 |
| front | .5 1.7 -24, 0 1 -14, 26 | .6 4.5 -41, 0 3.4 -30, 26 |
| through and out | 4 1.75 -15.6, -.4 1.2 -14.2, 26 | 4.2 4.35 -31.9, -.4 3.75 -30.4, 26 |
| t1 to t4 (distance), fov 40 | 37 9 -52; 29 7 -44; 20 5 -34; 13 4 -27, all to 0 1 -14 | 27 11 -58; 21 9 -51; 14 7 -44; 9 6 -39, all to 0 3.8 -30 |

Pitfalls: a new patch file has to be listed in the `shaders_gen.h` rule of the Makefile and required in `patches.js` in the right order. The sampler units 13 and 14 are shared with later passes. The shadow map uses layer 3 of the cascades, the same as the pilot's view, which is safe because only one of the two is drawn per picture.

## Questions for the owner

- Should the flight deck be a little brighter by day than physics says, so that more can be seen? It is now roughly as dark as on the photos.
- Is it fine that the Cessna and Concorde have it too? They came without extra work.
