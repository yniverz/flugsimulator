# Wings that bend: A320 and 747-8

The wings droop on the ground, bow upwards in flight and swing with gusts, manoeuvres, touchdown and taxiing. Only for the eye: nothing in the physics reads it. Statements for the plane file: `[flex]` in `flugzeuge/FORMAT.md`. A plane without the section is drawn exactly as before.

## How it works

- `core/flex.h`, `core/flex.cpp`: one damped spring per wing. Its state is the height of the wing tip against the unloaded wing. It is pulled up by the lift of that wing, down by the weight that hangs on it (wing, engine, fuel) times the load factor there.
- The load comes from the physics: `Jet::forces` adds up the normal force of the six strips of each wing, weighed with how far the wing bends at that strip, and the lift of the ailerons. So bank, roll rate, gusts, spoilers, flaps (they move the lift inwards: the wing bends less on approach) and both sides separately are in it without further rules. The load factor of the plane and its angular acceleration in roll act on the weight. These sums are only written, never read by the flight: `--load`, `--regplane 1` and `--reg747` are identical line by line.
- Shape along the wing: `flexShape`, a tapered beam fixed at x0. Its slope is 0 at x0, so there is no kink. x0 lies just outside the leg of the main gear (A320 4.1 m, 747 5.9 m): hull, fairing, gear, bays, doors and landing lights in the root do not move at all. In reality the wing there bends too, by 2 to 4 cm.
- Every section along the flight direction keeps its form; it is moved, turned by the slope and, because the wing is swept, turned nose down (`sweep`): the outer wing of the 747 loses about 4 degrees at 1 g. The tip also moves inwards by the arc.
- Drawing: `tools/patches_flex.js`, in the vertex shader after the parts have been moved, so flaps, slats, spoilers, ailerons, tracks, winglets, wires and the shadow maps follow in one place. `flexPoint` does the same sum for lamps, trails, vortices and hot air. **Change both together.**
- Engines with pylon, fan and reverser stay rigid: `flexHang` gives them one matrix that agrees with the wing at the pylon, plus a small nod on a spring of its own. For that the pylons are parts of their own now (`pyl%`; `pya%`, `pyb%`), written by `outside_a320.py` and `outside_b748.py`.
- Paint, baked shading and mirror image use the place on the unbent plane (`vL`, `vP`). The baked share of open sky belongs to a corner of the mesh and moves with it, so no patch can slide over the wing. It is worked out in the shape of the file; bending changes it by next to nothing, because it depends on the near surroundings, which bend along. The real shadow comes from the shadow map, which is drawn bent.
- The mirror image of the wing in the hull is that of the unbent wing (`wing1` to `wing4` in `[paint]`), blurred anyway.
- Which side of a face is seen is found from the bent place (`vRel` in the hull shader): with the unbent one the wing would be lit from the wrong side at flat angles.
- The fault of the earlier bent flight deck cannot come back: that was a copy of the cockpit pressed into the hull. Here nothing inside x0 is touched, and nothing of `[cockpit]`.
- Other people's planes and those of the computer: `flexFollow` takes the load factor from their path; parked ones droop. Nothing is sent over the net.
- In a crash the wreck is made from the unbent shape, as before.
- Joints and waves of the pavement: the physics takes a runway as perfectly even, so taxiing would leave the wing dead still. `rough` in `flex.cpp` adds .05 g with the speed, only for the wings.

## Figures

Height of the tip against the shape in the file, which was measured from ground photos. "Measured" means here: camera of the photo solved, tip height left free.

| | A320 | 747-8 | Source |
|---|---|---|---|
| parked, fuel of the start | -.07 m | 0 | A320: photos `a320_low_sun_1` to `_3` give .59 to .81 for the light at the tip, the file has .77. 747: `b747_low_sun_dark_sky_1` agrees with the file within .2 m |
| cruise, 1 g | +.9 m | +2.3 m | 747: measured on `b747_low_sun_1` (747-8F just after take-off, flaps out) +1.9 m, on `b747_low_sun_2` (747-400 on approach) +1.3 m, each good to about .3 to .4 m; the game has +1.4 m on approach. A pilots' forum names 7 to 10 ft from ground to flight for the 747, not an official figure. A320: no photo in flight; ESTIMATE, scaled from the 747 by span squared over thickness |
| 2.5 g | +2.2 m | +5.2 m | worked out from the line above. For the 747 it leads to 7 to 9 m at the breaking load, depending on the weight; 26 ft is what is told of the test. ESTIMATE |
| weight of wing and engines at 1 g | .12 m | .40 m | ESTIMATE from a beam with chord to the power of 1.6 as mass and the engines at their place |
| fuel, per ton in the wing | .02 m | .010 m | ESTIMATE, same beam. The 747-400 is known to grow by about half a metre in span with full tanks because its wings droop: same order |
| first bending, empty tanks | 2.2 Hz | 1.2 Hz | ESTIMATE from general knowledge (large four-engined planes about 1 Hz, narrow bodies about 2 Hz), and it fits stiffness and mass of the beam. With fuel slower: A320 1.9 Hz, 747 1.1 Hz at the start, .8 Hz with full wings |
| damping | .03 + air | .03 + air | structure 2 to 3 % is usual; air about .1 at approach and cruise. The beam gives up to .25 for the air; less was taken because then two or three swings remain after touchdown, as films show. ESTIMATE |
| engines nod | .3 deg per g, 3.2 Hz | .3 to .35 deg per g, 2 to 2.2 Hz | GUESS |

What the game makes of it (`handover/tools/flexsim.sh 1` or `2`, no picture needed): see the table it prints.

## Fuel later

One input per wing: `ac.flex.tank[0]` (left) and `[1]` (right), kg. While they are not a number, `flexFuel` works it out: the fuel on board, half of it in each wing, up to what the wing tanks hold (third number of `fuel`: A320 12,500 kg, 747-8 129,000 kg; the rest lies in the hull). Whoever builds tanks only has to write the two values; droop and frequency follow.

## Test options

- `--shot` and `--fly`: `nz=<g>` holds the wings in the shape of this load factor, `bend=<m>` holds the tips at this height, `flex=0` switches bending off. `--shot` alone shows 1 g, `stand=1` the plane on the ground.
- `--fly`: `rx= ry= rz= sx= sy= sz= rfov=` a camera that flies along (place and target in the axes of the plane), `film=<n> few=1` draws only every nth picture, `flexlog=1` writes tip heights and load.
- `--fly scen=3 land=1`: somebody sets flaps and gear on the automatic approach; touchdown of the A320 about 251 s, of the 747 about 229 s after the start.

## Checks

| Check | Result |
|---|---|
| `--load`, `--regplane 1`, `--reg747` | identical with the program and files before, but for the number of moving parts (98 to 100, 112 to 116: pylons) |
| Cessna, Buecker, Me 262, Eurofighter, Concorde: cockpit and outside, day and night, 20 pictures | every pixel identical |
| A320 and 747 with `flex=0`, the same 8 pictures | identical, but for 4 pixels of the A320 by 1 of 255 (its pylon is a part of its own now) |
| `functest.sh` | 929 and 803 click places and switch actions identical; control lines: only the new `move pyl%`, `move pya%`, `move pyb%` |
| `--check` | 54 programs, GL error 0; the browser version builds and draws the bent A320 |
| Frame time outside, software drawing | A320 and 747 within 5 % of the program before in either direction, as much as two runs of the same program differ |
| Seen in the game | parked, touchdown and three seconds after, turbulence, cruise from a cabin window, bank with 2 g held, flaps, spoilers, reversers, gear half way, low sun, night with lamps, `other=1`, `q=0`, `detail=0`. From the flight decks the wing cannot be seen |

## Open, in order

1. The A320 has no photo in flight to measure against; its figures are scaled from the 747. A photo from the front or behind in level flight would settle it.
2. Frequencies, damping and the nod of the engines are estimates.
3. The mirror image of the wing in the hull stays that of the unbent wing.
4. The wing does not bend inside x0; the real one does by a few centimetres.
5. Not tried: a real graphics card, a multiplayer flight (planes of others were only looked at in still pictures), a crash with bent wings (the wreck starts from the unbent shape, so the tips jump at that moment).
6. `server/traffic.wasm` has to be rebuilt (the plane files and `physics.cpp` changed; the toolchain was missing).
