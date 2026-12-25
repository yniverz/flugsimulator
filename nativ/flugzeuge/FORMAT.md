# Plane files for the flight simulator (`.flugzeug`)

A plane is one text file (UTF-8). It holds data only, no program code. The three built-in planes are made of exactly these files:
`c172.flugzeug`, `a320.flugzeug`, `b748.flugzeug`. The easiest way to a new plane is to copy the most similar one and change it.

**Loading:** drop the file on the game window, or use "Flugzeug laden …" in the menu. The game keeps a copy in
`~/Library/Application Support/Flugsimulator/Flugzeuge` (Windows: `%APPDATA%\Flugsimulator\Flugzeuge`, Linux: `~/.config/flugsimulator/Flugzeuge`). A folder `Flugzeuge` next to the game is read as well.
To remove a plane, delete its file there. "Vorlagen sichern …" (or `Flugsimulator --export <folder>`) writes the three built-in planes as files.
If something is wrong in a file, the game names the line. A name that exists already is replaced by the new version.

## Rules

- One statement per line: `keyword value value option=value`. Texts with spaces go in "quotes". `# ` starts a comment.
- Lines that begin with a number belong to the statement above them (tables).
- `[name]` starts a section. Units: metres, kilograms, newtons, degrees; speeds in knots or m/s as noted.
- Axes: x to the right, y up, z to the **back**; the origin is the centre of gravity. The nose therefore has a negative z.
- `both` ... `end` runs the lines in between twice, for the left and the right side. x is mirrored, `%` in a name becomes `L` or `R`, `12/13` means 12 on the left and 13 on the right.

## Sections

| Section | Contents |
|---|---|
| `[info]` | `id`, `name`, `type propeller` or `jet`, `displays analog`, `airbus` or `boeing` |
| `[physics]` | masses, wing, tail, engines, gear, flaps, limits. Every line in the built-in files is commented. Up to 5 `wheel`, 12 `touch`, 8 flap steps, 4 `engines`. `yoke 1` flies conventionally, `yoke 0` with Airbus fly-by-wire |
| `[start]` | speed, attitude and thrust for the flights of the menu |
| `[lights]`, `[effects]` | landing light, wing tips, tail, beacons; exhausts, contrails, vortices, smoke |
| `[view]`, `[sound]` | camera distance (`scale`), `size` in metres, size of the shadow map; pitch of the fan and its hum |
| `[paint]` | colours, lettering, windows, doors, stripes; `hull1..6`, `wing1..4`, `cowlz`... are simplified bodies for the reflections (leave them out: no reflections of the plane in itself) |
| `[crash]` | pieces the plane breaks into (`part`), and which triangles belong to which piece (`take`, first match wins) |
| `[shape]` | the outside, see below |
| `[move]` | which part moves with what |
| `[cockpit]` | the inside, see below; optional |

## Shapes (`[shape]`)

`part NAME` starts a part; everything after it belongs to it. The number after a shape is its material.

| Statement | Meaning |
|---|---|
| `hull NAME mat` + rows `z halfwidth top bottom middle [roundness] [lobe halfwidth, lobe middle, top of the lower lobe]` | fuselage; with a lobe the cross-section is two ellipses joined by straight walls that touch both (747: upper deck); `curve=cubic` smooth, `step=` length of the segments, `seg=` points around |
| `wing NAME` / `fin NAME` + rows `position height/x leading-edge chord thickness camber twist` | only defines a surface |
| `skin SURFACE from to pieces chord-from chord-to mat` | builds a piece of it; flaps are simply `.7` to `1` |
| `hinge NAME SURFACE from to chord` | hinge line for `[move]` |
| `spoilers`, `wingtip`, `foils`, `bulge`, `door` | spoiler panels, bent-up tips, free wing sections, belly fairing, gear doors that follow the hull |
| `tube`, `lathe`, `rings`, `loft`, `box`, `rbox`, `wheel`, `quad`, `fan`, `prop` | general shapes; `at=x,y,z` moves them |

Materials: 0 propeller-plane hull, 1 white, 2 main colour, 3 black, 4 metal, 5 tyre, 12 red light, 13 green light, 14 lamp, 20 propeller disc,
30 jet hull with windows, 31 grey, 32 wing tip, 33 engine cowling, 34 bright leading edge, 35 fin, 36 spoiler, 37 intake, 38 fan blades, 39 spinner.

## Movement (`[move]`)

`move PART` followed by any of these, applied from left to right:

- `T x y z CHANNEL factor` shifts, `R x y z ax ay az CHANNEL factor` turns around an axis through a point
- `H HINGE CHANNEL factor` turns around a hinge; a factor ending in `d` is in degrees
- `? CHANNEL limit` shows the part only above, `! CHANNEL limit` only below a value
- `curve NAME CHANNEL x y x y ...` makes a new channel from a table

Channels: `one flap flapdeg flapstep ailL ailR ele rud brake ground rspL rspR rev` (surfaces, spoilers, reverser), `swing doors stay` (gear leg, bay doors, strut door),
`comp0..4 wheel0..4 steer` (gear travel, wheels, nose wheel), `prop`, and for the cockpit `stickx sticky yokep yoker throttle lever trim trimi park gearlv key ndmode ndrange land nav beacon strobe wing nose dome belts smoke selspd selhdg selalt wipe tiller` and more (list `CN` in `core/models.cpp`).

A part that has no `move` line is not drawn.

## Cockpit (`[cockpit]`)

Written by a script, one line per knob, label or box (`plate` = a panel in millimetres, then `text`, `button`, `knob`, `toggle`, `screen` ...).
`eye` is the head of the pilot, `hot NAME x y z radius` makes something clickable, `pane` describes the windscreen for rain, `wiper` the wipers.
Without this section the plane can only be flown from outside. To get started, copy the whole section of a similar plane and move `eye` and the plane's nose so that they fit.

`tools/cockpit_b748.js` shows how the cockpit of the 747 was made.
