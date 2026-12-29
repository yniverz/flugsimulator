# See-through cockpit windows, seen from outside

What was asked for: looking at an airliner from outside, one sees through the real glass of the cockpit windows into the flight deck (seats, glareshield, panels, window frames) and out on the other side. The pilot's own view must not change.

Design in short: `nativ/PLAN.md`, section 24. This file has the state, how it works, the checks and what is left.

## State

Built for the A320, the 747, Concorde and the Cessna. Me 262, Eurofighter and Bücker have no painted cockpit windows and are not touched.

**The flight deck is the one of the pilot, standing where it stands.** The first version moved, narrowed and bent a copy of it until it met the painted windows. That is gone, together with the two faults it caused (rippled posts and seats, ragged outlines): the flight decks of both airliners now fit their hulls, so nothing has to be fitted. Only two things are still done to the triangles:

- What lies outside the skin (backs of frames, floor edges, never more than a few centimetres near a window) is laid 6 mm under it, or left out if a whole triangle lies outside. Large triangles are divided first, because the hull of the 747 is not convex between the decks.
- The Cessna's cabin is wider than its hull and is drawn at 92 % of its width, as a whole.

Each window has an edge of its own: the outline is found on the skin itself, a black seal follows it, then a smooth reveal that ends at the edge of the cockpit's own glass (material 61, otherwise the `pane` lines). Behind it the frames of the pilot's view begin. Where no glass is found the reveal is 8.5 cm deep. One painted window may have several panes of glass behind it (Concorde's third one has two).

## The 747's painted windows

They lay 10 to 20 cm too high and were bands of equal height. They are polygons now, like those of the A320 (`pane1` to `pane3` in `[paint]`): the corners of the openings in the flight deck (`W` in `tools/flightdeck_b748.py`) moved straight out along the normal of each pane until they meet the hull (4 to 6 cm). `cockpit` went from `-29.3 -29.7 3.72 4.17` to `-29.1 -29.7 3.50 4.08`; the angles in `panes1` and `panes2` are only a fallback. Heights on the hull: windscreen 3.67 to 4.09, second window 3.51 to 4.11, third 3.47 to 4.11. If `W` is changed, work these corners out again.

One line outside `[paint]` had to change as well: `hull H` has `seg=144 ... step=.18` instead of `seg=72 ... step=.35`. The windows lie on the hull, and on facets 35 cm long their straight edges had kinks of several degrees, plain to see from 3 m. 80,788 triangles more; the shape is the same curve. It is a commit of its own.

## How it works

- `core/deck.cpp`, `buildDeck`: once per plane, from the triangles that are there already. Result: the cockpit in one piece without glass and wipers, bodies sorted by size (so a prefix of the mesh is a coarser version); the hull around it as a dark shell with a cap behind the rear wall; the hull triangles that contain windows. `windowAt` is the rule where a window is. **The same rule is in `deckD` (`tools/patches_deck.js`), as paint in the hull shader (`tools/patches_planes.js` for panes as angles, `tools/patches_surface.js` for `pane1` to `pane3`), and with a margin in `glazed()` (`core/cabinlight.cpp`) and `OPEN()` (`tools/patches_planes.js`): change all of them together.**
- Moving parts painted like the hull (doors of the nose gear) are left out: `deckOf` compares the places of the parts with the gear up and down. The dark shell and the missing inside of the hull only count above the floor (`uDk.w`), so gear bays and the lower deck of the 747 look as before.
- The controls stand in their middle position; the cockpit is one mesh and does not follow stick and levers.
- Nothing is drawn when no window faces the camera (following behind the plane) or the cockpit is out of the picture.
- `core/deck_gl.cpp`: when it is drawn, uniforms, shadow map, glass. `Renderer::drawAc` calls it.
- `tools/patches_deck.js`: hole in the hull shader (`uDk`, everything as before while it is 0), program `dko` (flight deck; materials 53 to 58, `letterglow`, `knobcolour`, `floodstrip` as in the pilot's view), program `dkg` (shell and glass).
- No statement in the plane files is needed. The log line `flight deck from outside:` says how far corners stuck out and how deep the glass lies; a plane that fits badly shows there first.
- `TypeGfx::raw`, the triangles of the cockpit, used to be thrown away once its light was known. Now they are kept until the meshes for outside exist too (`Renderer::rawDone`).

Distances, by the width of a cockpit window in the picture:

| | own plane | other and parked planes |
|---|---|---|
| glass from | 12 pixels | 30 pixels |
| fully glass from (in between the painted look fades over) | 24 | 60 |
| shadow map inside, faded in | 40 to 80 | never; the sun is followed back to the pane it shines through |
| with *Flugzeuge mit allen Details* off: glass from | 40 | 90 |
| lowest quality | painted | painted |

At the start of the fade the glass is as opaque, as dark and has the same glint of the sun as the painted window, so the change is not seen (`deck=0` keeps the paint, for comparing). Kept as they were: compared at 40, 37, 32 and 23 m with a field of view of 40 degrees.

Light: for the own plane the light grid of the pilot's view, which is prepared beside the game anyway; before it is there, and for all other planes, daylight from the size of each pane as seen from the place. For other planes no light is ever worked out. At night panel lighting, light strips, dome light as switched, and a little light from the displays. The displays show what the pilot saw last; from outside they are drawn once when the camera comes near. Displays of other planes are dark by day and half as bright at night.

Glass: 72 % passes a pane of an airliner, 88 % in the Cessna. Reflection 8.6 % head-on, rising to everything at grazing angles. Panes given by their corners reflect as flat panes.

## Costs

Counted, not timed on a real graphics card.

| | A320 | 747 | Concorde | Cessna |
|---|---|---|---|---|
| triangles of the flight deck, close | 375,802 | 502,635 | 302,503 | 154,383 |
| shell | 7,766 | 15,469 | 3,392 | 3,792 |
| at 13 to 23 pixels per window | 218,000 to 242,000 | | | |
| details off, close | 214,032 | 272,111 | | |
| video memory | 41 MB | 56 MB | 33 MB | 17 MB |

Draw calls: 4 (shell, flight deck, glass far side, glass near side) and 2 into the shadow map (the Cessna also its other parts), where the flight deck counts a second time. No extra full-screen pass, no new texture. The flight deck is drawn after the hull with a shader without `discard`, so what the hull covers costs no shading. Bodies smaller than 1.5 pixels are left out (3 with details off). Farther away than the limits: one comparison per plane. The meshes are worked out once on a thread of their own, about a second on the test machine; in the browser this happens at once and stalls the picture for that time. Main memory: 40 MB (A320) to 60 MB (747) for somebody who never looks from outside.

A lighter copy (without what cannot be seen from outside) was not made: the pilot's view draws the same triangles, so whoever can fly the plane can also look into it.

## Checks

| Check | Result |
|---|---|
| Pilot's view, program without and with this work, same plane files: A320, 747, Concorde, Cessna; ahead, left, right, up, back; noon and night with flood and dome light (40 pictures of 960 x 540) | every pixel identical |
| Bücker, Me 262, Eurofighter from outside, day and night | every pixel identical |
| Views from outside with a cockpit window in them (A320, 747: from the side, from below with the gear in and out) | differ only at the cockpit windows |
| `functest.sh a320`, `functest.sh b748` (against the file before) | PASSED (929 and 803 lines) |
| `--check` | 54 programs, GL error 0, also in the browser (Chromium, WebGL 2) |
| Browser build | builds; the A320 close up agrees with the native program (on average 1.5 of 255, 0.24 % of the pixels by more than 24) |
| `q=0` | painted; `q=2`, `detail=0`: no faults seen |
| Other people's planes (`other=1`) | A320 by day, low sun, night, 747 by day: no light worked out, no faults seen |
| `surf=0` (as a player sees it): painted first, then the glass within a second | seen for the A320 on the ground; stored light and shading are read at the second start |
| Approach in flight (`film=2`) | no jump at the change from paint to glass |
| `original.sha256`, `--load` of all seven planes | OK |

Not checked: a real graphics card (speed, sample positions at the edges), macOS, Windows, other planes in a real multiplayer flight, crash pieces.

The 747's painted windows also let the sun into the flight deck, so the light in the pilot's view of the 747 changes with the correction of the windows, as intended: before, hull and openings covered each other in part.


## Left to do, most visible first

1. 747: the breaker panel behind the right seat glows as a whole at night, because its paint is lighter than the limit of `letterglow` in the plane file. It does so in the pilot's view too; through the third window it is the brightest thing in a dark flight deck.
2. A320: the dark piece under the outer end of the glareshield, never meant to be seen from in front, shows in the lower outer corner of the windscreen as a flat grey sheet.
3. The wipers are missing from outside (those of the pilot's view lie behind the outer glass and are left out).
4. The third window of the 747 keeps a faint bend at the middle of its rear edge seen from close in front.
5. 747 from below: along the crease between the decks a row of single pixels is a little lighter than the skin; faintly there before, a little stronger now.
6. The 747's windows were compared with one outside photo only, on which they are covered: the width of the posts between them (15 to 20 cm, from the flight deck photos) is not confirmed from outside.
7. Try it on a real graphics card.

Tried and dropped: laying what sticks out deeper under the skin (5 cm) away from the windows. It crumples the windscreen posts of the Cessna and gains nothing.

## How to look at it

Pictures with a free camera in the axes of the plane (x right, y up, z to the rear; one or two game processes at a time, each needs 2 to 2.5 GB):

    build/linux/flugsimulator --shot x.bmp jet=1 wx=heiter hour=12.2 achdg=135 ac=30 agl=160 n=2 q=1 w=960 h=600 gear=0 fov=24 cx=3.2 cy=1.7 cz=-16.6 tx=.8 ty=1.05 tz=-14.4 decklog=1

`list=<file>` takes many pictures in one run, one per line: file name, then the settings; `q`, `detail` and `plane` only count in the first line. `decklog=1` writes pixels, triangles and light of each plane drawn; `dome=0..2`, `flood=0..1`, `integ=0..1` set the lights in the cockpit; `deck=0` keeps the painted windows; `grid=0` leaves the light grid out; `other=1` draws the plane as that of somebody else. The displays are black in `--shot`; for them use `--fly` with the free camera (metres behind, to the right, above; degrees): `scen=0 hour=23 cam=4 back=-12.4 side=3 up=1.5 turn=-54 tilt=-7 secs=.1`.

For the 747 add (.1, 2.8, -15.8) to camera and target. Light used: day `hour=12.2 achdg=135`, low sun `hour=19.5` with `achdg` 245, 284, 320 or 104, dusk `hour=20.4 achdg=245`, night `hour=23 achdg=200`.

Pitfalls: a new patch file has to be listed in the `shaders_gen.h` rule of the Makefile and required in `patches.js` in the right order. The sampler units 13 and 14 are shared with later passes. The shadow map uses layer 3 of the cascades, the same as the pilot's view, which is safe because only one of the two is drawn per picture.
