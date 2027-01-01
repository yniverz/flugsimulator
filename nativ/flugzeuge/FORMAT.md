# Plane files for the flight simulator (`.flugzeug`)

A plane is one text file (UTF-8). It holds data only, no program code. The seven built-in planes are made of exactly these files:
`c172.flugzeug`, `a320.flugzeug`, `b748.flugzeug`, `bu131.flugzeug` (biplane), `me262.flugzeug` (early jet fighter), `ef2000.flugzeug` (supersonic delta with foreplanes), `concorde.flugzeug` (supersonic airliner without a tailplane). The easiest way to a new plane is to copy the most similar one and change it.

**Loading:** drop the file on the game window, or use "Laden …" in the menu under "Optionen". The game keeps a copy in
`~/Library/Application Support/Flugsimulator/Flugzeuge` (Windows: `%APPDATA%\Flugsimulator\Flugzeuge`, Linux: `~/.config/flugsimulator/Flugzeuge`). A folder `Flugzeuge` next to the game is read as well.
To remove a plane, delete its file there. "Vorlagen sichern …" (or `Flugsimulator --export <folder>`) writes the built-in planes as files.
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
| `[info]` | `id`, `name`, `type propeller` or `jet`, `displays analog` (the Cessna's panel), `dials` (own round gauges, see below), `liner` (the same in an airliner: its light and the height calls), `airbus`, `boeing` or `fighter` (head-up display and three screens). This also decides about the flight computer: `airbus` and `boeing` follow a route with course, height and speed, `analog`, `fighter` and `liner` only with the course, `dials` have none; `flaps nose`: the flap lever moves nose and visor, the game calls it "Nase" |
| `[physics]` | masses, wing, tail, engines, gear, flaps, limits. Every line in the built-in files is commented. Up to 5 `wheel`, 12 `touch`, 8 flap steps (`flaps 0` alone: a plane without flaps), 4 `engines`. A `wheel ... steer` behind the centre of gravity is a tailwheel, `ridePitch` is the attitude the plane then stands in. `brakelo` and `brakemed`: how hard the autobrake slows down in m/s2; planes with `displays airbus` or `boeing` are braked to a full stop and held, also when a take-off is broken off above 72 kt (then with all there is in the upper position), the others only down to 8 m/s after a landing. A jet with `revk 0`, `brakemed 0`, `sbl 0` and `sbd 0` has no reverser, autobrake or airbrakes; Q and E then trim. `yoke 1` flies conventionally, `yoke 0` with Airbus fly-by-wire |
| `[start]` | speed, attitude and thrust for the flights of the menu |
| `[lights]`, `[effects]` | landing light, wing tips, tail, up to two red `beacon` lines (without one the plane has none), `landingwing x y z`: landing lights in both wing roots (x of the right one), each with a beam of its own; `landing` on the nose leg is then only the taxi light, and the switch of the turn-off lights lets two broad beams shine from there to the left and right; `strobe none`: no white flashes at the wing tips (every plane has them otherwise; `displays boeing` flashes once, all others twice in quick succession; the beacons of `airbus` and `boeing` run on a clock of their own); exhausts, contrails, vortices, smoke. Airliners (`displays airbus` or `boeing`) smoke at the main wheels when they touch down |
| `[view]`, `[sound]` | camera distance (`scale`), `size` in metres, size of the shadow map; pitch of the fan and its hum, real loudness in dBA; `horn 0`: no stall warning |
| `[guns]` | guns: type, rounds, place of the barrels, reflector sight, see below; optional: without it the plane is unarmed |
| `[gauges]` | the instrument panel for `displays dials`, see below |
| `[paint]` | colours, lettering, windows, doors, stripes; `hull1..6`, `wing1..4`, `cowlz`... are simplified bodies for the reflections (leave them out: no reflections of the plane in itself) |
| `[cabin]` | the cabin behind the windows of `[paint]`, see below; optional: without it the windows are only painted |
| `[pilots]` | who sits in the seats, see below; optional: without it they are empty. Only seen from outside |
| `[crash]` | pieces the plane breaks into (`part`), and which triangles belong to which piece (`take`, first match wins) |
| `[shape]` | the outside, see below |
| `[move]` | which part moves with what |
| `[flex]` | how the wings bend under their load, see below; optional: without it they are rigid |
| `[cockpit]` | the inside, see below; optional |

## Shapes (`[shape]`)

`part NAME` starts a part; everything after it belongs to it. The number after a shape is its material.

| Statement | Meaning |
|---|---|
| `hull NAME mat` + rows `z halfwidth top bottom middle [roundness] [lobe halfwidth, lobe middle, top of the lower lobe]` | fuselage; with a lobe the cross-section is two ellipses joined by straight walls that touch both (747: upper deck); `curve=cubic` smooth, `step=` length of the segments (`step=a,b,z,z`: b for the rows between the two z), `seg=` points around, `fine=z,z,length` this part with twice the points around and segments of this length (cockpit windows) |
| `wing NAME` / `fin NAME` + rows `position height/x leading-edge chord thickness camber twist` | only defines a surface |
| `skin SURFACE from to pieces chord-from chord-to mat` | builds a piece of it; flaps are simply `.7` to `1` |
| `hinge NAME SURFACE from to chord` | hinge line for `[move]` |
| `spoilers`, `wingtip`, `foils`, `bulge`, `door` | spoiler panels, bent-up tips, free wing sections, belly fairing, gear doors that follow the hull |
| `tube`, `lathe`, `rings`, `loft`, `box`, `rbox`, `wheel`, `quad`, `fan`, `prop` | general shapes; `at=x,y,z` moves them |
| `cut x x y y z z` | takes everything inside this box (from, to) out of the part, as far as it has been drawn up to this line: an opening for a wheel well or an air inlet. Give it walls behind, otherwise one looks into the empty hull |

Options for all of these shapes: `axis=x` or `axis=y` turns the shape from the z axis to another one around the point of `at` (a `lathe` with `axis=x` is a wheel: its rows are then x and radius, x counts to the outside on both sides of the plane), `around=n,first,step` draws it n times around that axis, beginning at the angle `first`, `step` degrees apart (evenly round if missing).
`lathe ... chevron=depth,teeth` cuts teeth into the last row; with a third number the teeth begin at that z and grow to the rear, over as many rows as there are, also those of the rim and the inside. `prop MATERIAL radius z blades metal=1` makes the blades of a fixed metal propeller, with a thick root, a flat back and a round tip.

Materials: 0 propeller-plane hull, 1 white, 2 main colour, 3 black, 4 metal, 5 tyre, 12 red light, 13 green light, 14 lamp, 20 propeller disc,
30 jet hull with windows, 31 grey, 32 wing tip, 33 engine cowling, 34 bright leading edge, 35 fin, 36 spoiler, 37 intake, 38 fan blades, 39 spinner,
60 painted skin (hull, wings and fin alike), 61 canopy glass, 62 painted skin of engine pods, 63 varnished wood, 64 leather, 65 flame of the reheat (only in parts called `flm...`), 66 glass of the head-up display (only in the cockpit part `hud`).

Cockpit windows of an airliner (material 30): `cockpit z middle lower upper` with `panes1` and `panes2` (panes as angles from the nose, upright edges), or with their real shape: `pane1`, `pane2`, `pane3` with three to six corners `x y z` each, on the right side, in order around the pane, no corner pointing inwards. The glass is then flat, has round corners, a black seal, a bare rim (the second and third pane) and screws in its frame. `cockpit` is needed for both, its first number has to lie behind the last pane; versions of the game that do not know `pane1` refuse the file.

Wider gaps in the row of windows: `windowgap1 z width z width` and `windowgap2 z width z width` in `[paint]` push all windows of `windowrow` behind each place z back by that width (up to four gaps, from front to rear; z between two windows, measured where the windows then really stand). `windowrow` keeps its numbers as if all windows stood evenly, so its end lies further forward than the last window. The see-through windows, the lining behind them and the rows of seats follow. For the exits over the wing, which have a spacing of their own.

Material 60 takes its look from `[paint]`: `skintop r g b gloss`, `skinlow r g b height` (lower colour and where it begins), `skincamo r g b 1` (second colour in splinters),
`skinnose r g b z` (colour in front of z), `skinline height slope halfwidth ribs`, `skinlow2 height distance` (the same height for material 62; from which distance from the centre on a level surface counts as wing; for a biplane the height between the wings and how far back the lettering below the lower wing sits),
`mottle strength width`, `crosshull z y size`, `crosswing x z size core` (Balkenkreuz), `reghull` and `regwing` (field for the lettering: from, to, from, to) and `letters r g b` (fourth number 1 in jets).
`crosshull` and `crosswing` with the fourth number 2: cross of the Bundeswehr. `finflag z height width height` (black, red and gold on the fin), `joints 1 strength` (joints of the skin), `flame z length share` (where the reheat flame begins, how long it is, how much of that with the lowest stage).
Colours are linear light, not the numbers of a colour picker: a picker value of 128 is about .22.

### Surfaces outside (`finish`)

`finish 1 dirt wear` in `[paint]` switches a plane to the newer light and materials; without it everything looks as described above. Reflections get blurred by the roughness of a surface, paint reflects as paint does (4 % from the front), and the game works out by itself how much sky each corner sees, so intakes, nozzles and wheel wells are dark inside. `dirt` is a factor (1 if missing), `wear` from 0 to 1 lets bare metal through painted skin.
All of this is optional:

| Line | Meaning |
|---|---|
| `heattint amount soot petals duct` | materials 72 and 77: strength of the heat colours (.8), soot at the edge and inside (.5), number of petals (15); last number: grey of material 76 (.28) |
| `liner r g b 1`, `well r g b 1` | colours of materials 70 and 81 |
| `hubs n` | holes drawn on wheel hubs (10); 1: none |
| `fabric spacing depth tape from` | cloth over ribs on the level surfaces of material 60, all in m: distance of the ribs, how deep the cloth sags, half width of the tapes, where it begins |
| `joints 1 strength halfwidth` | the third number, half the width of a joint in m, only counts with `finish` (.0022) |
| `glasstint r g b share` | tint of the canopy (material 61) from outside |
| `finishmore heat edges soft` | heat: material 73 (exhaust cone) in heat colours that run the other way than those of 72, blue and violet in front, brown and gold behind, 0 to 1. edges 1: the bare front edges of the fan blades (75) are pieces of their own in material 74, the painted ones are left out. soft 0 to 1: paint seen straight on does not mirror wing and engines of the plane sharply. A fourth number 1: the cone of the fan (39) carries a long white spiral that goes a little more than once round and ends in a cut, as on the CFM56, instead of the short comma. All 0 without the line |
| `logolight x y z POWER` | logo lights: a lamp at this place in the right half of the tailplane and one mirrored on the left shine up on the fin at night, as long as the navigation lights are on (POWER about 30). A cover of material 84 at the same place glows |
| `skinframes pitch z rivets strength` | switches on joints and rows of rivets of a hull with material 30: distance of the frames in m, z of one of them, distance of the rivets in a row (.03), strength (about 1). With it `seams` is not drawn. A row of rivets on every frame shows from less than about 10 m, joints from about 50 m; further away they fade, at flat angles too, and never break up into dots. Nothing is drawn on doors, inside the flight deck or without `finish` |
| `skinrows z pitch butt radius` | in front of z the rows of rivets lie this far apart, every third one double (nose); strength of the butt joints against that of the lap joints (1); radius in m on which the rivets around the hull are counted |
| `skinfairing z z y r` | between these two z nothing is drawn further than r from the middle of the hull, which lies at the height y: a belly fairing of the same material. The rivets around the hull are counted around y too, so give it also without a fairing (`0 0 y 0`) |
| `skinbutt1` to `skinbutt3` | up to twelve butt joints around the hull, four z in each line: a fine line with two rows of rivets on either side; 0 is left out |
| `skinlap1` to `skinlap10` | lap joints along the hull: height at the front, z from, z to, height at the rear; a fine line with three rows of rivets above it |
| `signal r g b 1` | colour of material 89, paint of warnings and markings (red). Without the line 89 is plain grey |

Materials for it: 70 perforated lining of an intake, 71 bare metal lip of an intake, 72 hot nozzle (from the cool front to the hot end), 73 exhaust cone, 74 metal and 75 composite fan blades, 76 painted duct, 77 nozzle made of petals, 78 wheel hub, 79 tyre (4 and 5 of `wheel` become these by themselves), 80 chrome of a shock strut, 81 wheel well, 82 painted gear leg, 83 rubber, 84 clear cover of a light, 85 bare weathered sheet metal, 86 soot, 87 scaled steel, 88 brass.
The patterns of 70 to 79 follow the connected piece of one material they are on: its middle is the axis, its front and rear end are where the heat colours begin and end. So a nozzle should be one `lathe`, not several.
Straight wires and rods with a radius of up to 12 mm (at least 15 cm long and 25 times as long as thick, one connected shape) are found by the game itself: from further away they get as wide as about 1.5 pixels and fade instead of flickering. A wire that sags has to be made of straight pieces that do not touch if it is to be treated like this. The blades (74, 75) of parts whose name begins with `fan` are blurred when the fan turns, from medium quality on.

## Cabin (`[cabin]`)

Makes the windows of a hull with material 30 see-through: from near by the game cuts them out of the hull and shows a simple cabin behind them, so that one can look through to the other side. Where the windows sit and how large they are is taken from `windows`, `windowrow`, `upperwindows` and `doors` in `[paint]`; a window that is cut off at the end of a row stays painted. Versions of the game that do not know the section ignore it.
The cabin is only seen from outside. It is no part of the plane: it does not break off in a crash and does not appear in the cockpit, in shadows or in reflections. Far away and in the lowest quality the windows are painted as before.

| Statement | Meaning |
|---|---|
| `colour r g b` | the seats |
| `deck main from to` / `deck upper from to` | a cabin from z to z behind the windows of `windowrow` or `upperwindows`; `floor=` and `ceil=` heights, `wall=` thickness of the wall between hull and lining, `bins=` depth of the lockers above the windows (0: none), `centre=` half width of the lockers in the middle (0: none, and only where the plane is wide enough) |
| `seats DECK from to` | rows of seats; `at=x,n,x,n,...` blocks across the cabin: middle and number of seats, `width=` of one seat, `every=` one row per so many windows, `shift=` where a row stands, counted in windows from the middle between two windows, `back=` height of the backs above the floor. Seats that would stand in the wall are left out |

Real backs are about 1.1 m high and hide most of a window; a little lower ones let more light through. One can only see out on the other side while the eye is level with the windows, within 3 to 5 degrees.

## Guns (`[guns]`)

Everything about a gun follows from these numbers: rate and rhythm of fire, recoil, flight and drop of the shells, what a hit does, size of flash and smoke, pitch and loudness of the sound. Nothing has to be programmed for a new plane. Versions of the game that do not know the section ignore it.

```
[guns]
cannon "M61A1"                    # a type of gun; the lines after it belong to it
round 20 .100 1035 .010 1         # calibre mm, mass of the shell kg, muzzle velocity m/s, explosive kg, drag
rate 6000 .4 6                    # rounds a minute, seconds until full speed, number of turning barrels
powder .038                       # propellant kg
spread 4                          # mrad
tracer 6 1.5 1 .30 .06            # every sixth round, burns 1.5 s, colour
barrel -.45 .55 -4.6 511 0 -1 out=-.25,.10
aim 600
```

| Statement | Meaning |
|---|---|
| `cannon "NAME"` | begins a type of gun, four at most. Guns of the same name share their sound |
| `round MM KG M/S EXPLOSIVE DRAG` | one shell. Explosive in kg (0: solid shot, which may bounce off at a flat angle), drag against that of a usual aircraft shell (1; slender ones .7 to .9) |
| `rate RPM SPOOL BARRELS` | rounds a minute of one gun; seconds until the mechanism runs at full speed (.02; Gatling guns .3 to .5); barrels that turn (1: none) |
| `powder KG FLASH SMOKE` | propellant of one round: with the shell it gives the recoil, alone the size of the sound. The other two are factors for flash and smoke (1) |
| `spread MRAD` | two thirds of the shells fly within this angle around the aim |
| `tracer N SECONDS r g b` | every Nth round glows, for so long, in this colour. Without the line: none. The player can have every shell glow instead, or none; a plane without the line then uses 2 s and orange |
| `cases x y z vx vy vz` | spent cases leave the plane here (right side; for barrels on the left mirrored) with this speed in m/s. Without the line they stay inside |
| `barrel x y z ROUNDS AZIMUTH ELEVATION out=dx,dy phase=` | one barrel of the type above it, eight at most: muzzle, rounds of this barrel, direction in degrees to the right and up. `out`: how far the hull pushes the smoke aside while the plane flies past it, in m: without it smoke of a gun in the nose drifts through the inside of the hull. `phase` 0 to 1: when its first shot comes, so that several guns do not fire at the same moment |
| `aim M` | distance the sight is set for |
| `sight x y z W H TILT RING r g b` | reflector sight in the cockpit: middle of its glass, half width and half height, how far its upper edge leans to the pilot in degrees, radius of the ring in mils (50: a wing of 10 m fills it at 100 m), colour. The game draws only the light, the housing and the glass belong into `[cockpit]`. While the guns are ready the head moves behind it |

Planes with `displays fighter` have a computing sight in the head-up display by themselves: cross, line of fire, ring on the target with its distance, point of impact on the ground.
Shift + space makes the guns ready, space fires. They are locked on the ground and, in jets, while the gear is out. On the ground with the parking brake set they are loaded again after 6 seconds. `make guns && build/guns` prints rate, recoil, flight and effect of all built-in guns.

## Pilots (`[pilots]`)

Simple figures in the seats, for the look from outside: under a canopy or in the open they are drawn as they are, behind painted cockpit windows as a part of the flight deck. The view from the seat, the light in it, reflections and the pieces after a crash know nothing of them. They do not move. Versions of the game that do not know the section ignore it.

`pilot x y z WORDS option=value`, one line each, six at most. `x y z` is the point in the middle of the seat where the upper side of the pan meets the front of the back rest. All other places are counted from there: x to the right of the pilot, y up, z to the back.

| Option | Meaning |
|---|---|
| `lean` | lean of the back in degrees (12) |
| `eye` | height of the eyes above the pan in m (.77); the length of the back follows from it |
| `left=x,y,z` `right=x,y,z` | the hands; without it they lie on the thighs. Elbows and knees find their place by themselves, what is out of reach is moved closer |
| `feet=x,y,z` | the right heel (.12,-.30,-.70); the left foot stands beside it at -x |
| `turn` `look` | the whole pilot, or only the head, turned to the right, in degrees |
| `shirt` `trousers` `hair` `skin` `cap` `tie` `scarf` `belts` | colours as `#rrggbb` |

Words: `headset`, `glasses`, `hood` (close cap of leather or cloth), `goggles` (over the eyes, with `up` on the forehead), `helmet` (hard, with a dark visor), `mask` (oxygen, with its hose), `gloves`, `shortsleeves`, `tie` (with epaulettes), `scarf`, `harness`.

## Movement (`[move]`)

`move PART` followed by any of these, applied from left to right:

- `T x y z CHANNEL factor` shifts, `R x y z ax ay az CHANNEL factor` turns around an axis through a point
- `S x y z sx sy sz CHANNEL factor` changes the size around a point: at 1 by these factors
- `H HINGE CHANNEL factor` turns around a hinge; a factor ending in `d` is in degrees
- `? CHANNEL limit` shows the part only above, `! CHANNEL limit` only below a value
- `curve NAME CHANNEL x y x y ...` makes a new channel from a table (at most 32 of them)

Channels: `one flap flapdeg flapstep ailL ailR ele rud brake ground rspL rspR rev` (surfaces, spoilers, reverser), `swing doors stay` (gear leg, bay doors, strut door),
`pedal`, `comp0..4 wheel0..4 steer` (gear travel, wheels, nose wheel), `prop`, `ab abinv` (reheat, and 1 minus it), `alpha` (angle of attack in degrees), `canard elevonL elevonR`, `air airbody` (height above the ground in m of the lowest wheel of the outer main gear, lines 2 and 3 of `wheel`, and of the inner one, lines 4 and 5; 0 on the ground: bogies that hang tilted in the air), `level` (pitch of the plane in radians while the main wheels are at the ground: turned back by it a bogie stays level on the ground), `gearup` (1 when the gear is in and all its doors are shut: until then it can be seen in its well), `landout` (retractable landing lights: goes from 0 to 1 in six seconds after they are switched on), `trigger` (1 while the guns fire: a door in front of the muzzle), `gunspin` (angle of turning barrels in radians), `gunarm` (1: guns ready, for a switch in the cockpit; `hot gunarm x y z radius` makes it clickable), `rev revinv` (also the brake parachute), and for the cockpit `stickx sticky yokep yoker throttle lever trim trimi park gearlv key ndmode ndrange land nav beacon strobe wing nose dome belts smoke selspd selhdg selalt wipe tiller` and more (list `CN` in `core/models.cpp`).

A part that has no `move` line is not drawn. A part whose name begins with `wipo` is not drawn for the pilot: wipers seen from outside, next to those of `wiper` in `[cockpit]` (channel `wipe`). A part whose name begins with `hole` throws no shade when the game works out how much sky each corner sees: for thin strips and lettering in front of the skin, which would otherwise leave dark smears on the skin around them. A part whose name begins with `lid` only throws shade on itself: for gear doors that hang open while the gear is out and lie flush in the skin when it is in.

## Wings that bend (`[flex]`)

Only for the eye: flight, wheels, contact points and crash know nothing of it. Each wing is a damped spring that is pulled up by the lift the physics works out for it and down by what hangs on it; the shape is that of a tapered beam fixed at the root. All heights are those of the wing tip in m. Numbers and where they come from: `handover/wing_flex.md`.

| Statement | Meaning |
|---|---|
| `wing x0 x1 y slope [z]` | needed: the wing bends from x0 (inside it, where hull and gear are, nothing moves) to the tip x1. y and slope: line along the wing the sections turn around, its height at the centre and its rise per m. What lies behind z never moves (tailplane) |
| `sweep share z slope` | swept wings twist when they bend: share is about sin times cos of the sweep; z and slope: the elastic axis (about 40 % of the chord), its z at the centre and its shift per m |
| `lift up mass` | how far the tip rises when the wings carry this mass in kg in cruise |
| `own down` | how far it sinks under the weight of wing, engines and pylons |
| `fuel down share tanks` | how far it sinks per ton of fuel in this wing; share of that ton that swings with it, against the swinging mass of the empty wing; what the tanks of both wings hold together in kg |
| `rest up` | height of the tip against the shape in the file when the plane is parked with the fuel of `fuel0` (0 if missing) |
| `swing hz damping air` | swings per second without fuel; damping as share of the critical one: of the structure, and what the air adds per 100 kg/(m2 s) of density times speed |
| `ailerons x` | where the ailerons lift (.8 of x1 if missing) |
| `engine x y z nod hz PART ...` | these parts (`%` for both sides) stay rigid, hang at this point (right side) and move with it; they nod by so many degrees per g and at full thrust, so many times per second. Engine, pylon, reverser and fan belong in one line. Up to four lines |
| `still PART ...` | parts that never move with the wing: the legs, wheels and doors of the gear |

Everything else outside follows by its place: flaps, slats, spoilers, ailerons, winglets, lamps, trails. Where the shape changes over a short way it needs corners there; pieces longer than about a metre are cut by the game when the plane is near (`finish`).

## Cockpit (`[cockpit]`)

Written by a script, one line per knob, label or box (`plate` = a panel in millimetres, then `text`, `button`, `knob`, `toggle`, `screen` ...).
`eye` is the head of the pilot, `hot NAME x y z radius` makes something clickable (`tools/fms_keys.py` worked these places out from the painted buttons for the flight computer: `mcFPLN`, `mcDIR`, `mcPROG`, `mcPERF`, `mcARR`, `mcEXEC`, `mcL0` to `mcR5`, `lnav`, `vnav`, `flch`, `hdgsel`, `hdghold`, `apnav`; `gear` and `flaps` are levers that work both ways, `gearup`, `geardn`, `flapup` and `flapdn` push buttons that do only the one thing), `pane` describes the windscreen for rain, `wiper U V SWEEP R0 R1` the wipers (hub on the pane, measured from its first corner; angle in radians; the blade reaches from R0 to R1).
`screwcolour #LIGHT #DARK` before the first drawing: colours of the heads drawn by `screw` (bluish grey without the line). Material 23 with `quaduv` shows a piece of the display picture like 22, but as a painted card that is lit by the room and, at night, by the lamps of the lettering: the card of a standby compass.
Without this section the plane can only be flown from outside. To get started, copy the whole section of a similar plane and move `eye` and the plane's nose so that they fit.

`tools/cockpit_a320.py`, `tools/panels_b748.py` and `tools/flightdeck_b748.py` show how the cockpits of the two airliners are made.
Lamps: `lampcell NAME X Y` gives a lamp a cell of 64 x 32 in the display picture, `lamp NAME x y w h z` or the last text of `button` shows it. What a name means and what it shows in the lamp test is in `lamps()` of `core/glass320.cpp` and `core/glass747.cpp`. In the 747, names with `o` are amber lights that burn while the engines stand still, those with `x` amber lights that only burn in the lamp test.

For round shapes without many faces:

- `smooth DEGREES` ... `smooth 0`: everything drawn between the two (`quad`, `tri`, `box`, `block`, lofts next to each other ...) gets common normals where faces of the same material and part touch in exactly the same points at less than this angle. 35 to 45 rounds the folds of a lining and keeps real edges. A face must end in the same points as its neighbour, a point in the middle of an edge does not count. The outline stays as it is.
- `fbox CENTRE SIZE material radius steps 0` (or `1` and a quaternion): box with rounded edges and corners, radius in metres, 1 to 12 steps per quarter circle (3 are enough for small parts), 16 * steps^2 + 16 * steps + 12 triangles.
- `bow N points radii material segments asp caps steps`: like `tube`, but the path is a smooth curve through the points with that many steps between two of them.

Twice the same thing: `mark`, then what is to be drawn, then `again X Y Z 0`: everything drawn since `mark` once more, shifted by X, Y, Z. `again X Y Z 1` mirrors it at the middle of the plane as well and puts the copy of a part whose name ends in `R` into the part of the same name with `L`. Several `again` lines may follow one `mark`. `pivot`, `hot` and `pane` are not repeated.

Light inside. The game works out once per plane, by sending rays through the finished plane, how much sky and ground reach every place in the cockpit (`core/cabinlight.cpp`), and draws a shadow map of its own for it. For that

- the hull keeps the sun out everywhere except in its windows: the painted ones of an airliner (`cockpit`, `panes1`, `panes2`) and of the Cessna (`window1a` ... `rearpane`), each with about 10 cm to spare, or real openings in skins of material 60. The edge of the light comes from the frames modelled in the cockpit, so these have to reach over the edge of the window in the hull.
- material 61 anywhere (also in `[cockpit]`) is glass. From inside it shows faint reflections and a little dust and lets light through. If the cockpit has none, the `pane` lines are used. One layer is enough, inside the frame.
- parts of the shell have to overlap: a slit shows as a line of sun.
- `floodstrip x y z x y z` (from, to) in `[cockpit]` is the strip under the glareshield that the flood light knob switches: it shines forward and down on the instrument board and is blocked by what stands before it. A second `floodstrip` line shines, without shadows, only on what is less than about 15 cm from it and not above it: the lamps over an autopilot panel. Without the line an airliner has a strip 37 cm below and 38 cm ahead of `eye`, as wide as 1.9 m: too far from a board that stands more than about 60 cm ahead of the eye; small planes have none and take the light of the ceiling lamp.
- `floodspot x y z x y z DEGREES` (place, point it looks at, half angle of its cone) is one lamp without shadows that the same knob switches: the light in the overhead panel over the aisle stand. Without the line there is none.
- `screenlight x y z x y z X Y Z STRENGTH` (from, to, the direction the displays face, strength around .1) is the row of displays on the instrument board as a lamp: at night it throws a faint bluish light on what is near and in front of it. Not dimmed by a knob, without shadows.
- In `[paint]`: `floodlamp r g b 1` colour of the lamps of `floodstrip` and `floodspot` (without the line a warm white). `screenlamp r g b GAIN`: displays at night. r g b is the light that the dark parts of a liquid crystal display let through, seen straight on (a fifth of it from the side; windows that only show digits have none), GAIN how much brighter displays and small lamps are than without the line (small lamps also by day, twice).

Colours inside. `panelcolour r g b 1`, `plasticcolour r g b 1` and `knobcolour r g b 1` in `[paint]` set materials 40, 46 and 45 (knobs; without the line white-grey and glowing with the lettering). `letterglow a b` sets from which brightness on what is drawn on the panels is lit from behind by the knob for the lettering: nothing below a, all of it from b on (brightness of the darkest of the three colour channels, 0 to 1; without the line about .46 to .74); with an optional third number above 0 the lit drawing shines in its own colour, stronger than painted (pale green lines glow green, pale orange rims amber), as far as this share says, the rest is the amber of the lamps; with this number the brightness is also taken from a sharper copy of the drawing, so thin letters keep their light when they are small in the picture. An optional fourth number is a height in the art picture (0 top, 1 bottom) below which nothing is lit: room for white placards. Give a just above the paint of the panels, then small letters keep their light when they are only a pixel wide. `letterlamp r g b GAIN` is the colour of the lamps behind the lettering and how bright they are at night with the knob fully up (1: as without the line); they then get dimmer faster than the knob turns, like filaments. With this line the brightness for `letterglow` is that of the strongest colour channel, so orange and green lines are lit as well and red paint is not, clearly coloured lines shine in their own colour and the rest in that of the lamps, and the third number of `letterglow` is no share any more but the left edge (0 to 1, above 0) of the part of the picture that stays dark below the fourth. `inside1 r g b SURFACE` to `inside6 r g b SURFACE` set the materials 53 to 58, which are free for the cockpit of the plane (59 next to them is fixed: a pale knob lit from inside, blue-white, dimmed with the lettering): SURFACE is 1 painted plastic, 2 grained leather, 3 cloth, 4 cloth with light pinstripes from front to back (every 12.5 mm across), 5 carpet, 6 matt paint with a fine grain (0.68 rough, plastic is 0.46). Without such a line the material is plain grey.

Seen from outside. Near by, the painted cockpit windows of a hull with material 30 (`cockpit` with `pane1` to `pane3` or `panes1`, `panes2`) or 0 (`window1a` ... `rearpane`) are cut out of the hull, and this cockpit is seen behind real glass, where it stands. There is no statement for it, but the two have to agree: the openings of the cockpit (its glass, material 61, otherwise the `pane` lines) belong right behind the painted windows, at most about 10 cm inside the skin; between skin and glass the game builds a seal and a reveal. What stands outside the skin is laid under it. Nobody sees the backs of the frames, but everything in front of the instrument board can be seen from outside. Parts called `wip...` (wipers) are left out. Canopies made of material 61 in `[shape]` are not touched.

## Round gauges (`[gauges]`)

With `displays dials` or `liner` the panel is drawn from this section, in millimetres from its top left corner. It lies in the panel texture, which the cockpit shows with material 8 (`quaduv`: u = x * scale / 2048, v = y * scale / 1024).

| Statement | Meaning |
|---|---|
| `panel width height scale #colour` | first line; scale is pixels per millimetre |
| `area x y w h #colour round= edge=`, `text "..." x y size #colour`, `screw x y r` | background |
| `dial "title" "unit" x y r from to angle angle step minor label` | scale of a gauge, angles from the top clockwise; a long mark every `minor` steps, a number every `label`; `per=` divides the numbers, `ring=1` for a full circle, `map=value,angle,...` for an uneven scale, `size=`, `ty=`, `uy=`, `ink=` |
| `arc from to #colour width` | coloured band on the dial above; twice the same value: a mark |
| `hand VALUE length width #colour` | pointer of the dial above; `times=`, `wrap=1`, `range=from,to,angle,angle` for a scale of its own |
| `horizon`, `turnbank`, `compass`, `beacon` + `x y r` | artificial horizon, turn needle with ball, compass, homing indicator (runway and glide path) |
| `lamp VALUE limit x y r #colour "TEXT"` | on above the limit, with `below=1` below it |
| `counter VALUE x y w h digits= times=` | number wheel |

Values: `ias` (km/h) `alt` (m) `vsi` (m/s) `rpm rpm1 rpm2 egt1 egt2 fuel` (kg) `fuelpct flow oilt oilp flaps gear hour min sec trim hdg turn slip load loc glide dist` (km) `throttle park ground lowfuel one`, and for jets `mach alpha` (degrees) `radio` (ft above ground) `cg` (% of the chord `c`, 53.5 without pumped fuel) `tat` (total temperature, °C) `vmo` (kt) `n1a n1b n1c n1d` (%) `reheat reverse` (0 to 1) `mass` (t) `selspd selmach selhdg selalt` (values of the autopilot) `ap athr ils`.

`tools/outside_a320.py`, `tools/outside_b748.py` and `tools/outside_c172.py` (with `tools/outside_kit.py`) write the engines, the landing gear and the wheel wells between the lines `# outside NAME` and `# outside NAME end` of those three files; the rest of the files is edited by hand.
`tools/shape_bu131.py` and `tools/shape_me262.py` wrote the biplane and the jet fighter; `tools/plane_kit.py` has the parts they share, among them hulls with real cockpit openings.

## Engines, fuel and limits in `[physics]`

| Line | Meaning |
|---|---|
| `ceil` | highest altitude in ft that the autopilot accepts; 41000 (jets) or 14000 if missing |
| `T0` | static thrust of one engine at sea level in N |
| `lapse1 a`, `lapse2 b` | thrust over Mach number M: `1 - a M + b M^2` |
| `lapsen` | thrust over air pressure: `(p / p0) ^ lapsen` |
| `thin` | extra loss of old engines in very thin air, 0 to 1 |
| `ff0` | kg of fuel per hour one engine needs to turn itself, at sea level |
| `tsfc`, `tsfcm` | kg of fuel per hour and kN of thrust, grows with `1 + tsfcm M` |
| `ff`, `ffidle` | propeller engines: kg per kWh, and kg per hour just to keep turning |

A jet without `tsfc` is an older file: it keeps the old engine formula (`ff0`, `ff1`, thrust over air density).
### At the stall

All of these may be left out.

| Line | Meaning |
|---|---|
| `stall` (propeller), `astall` (jets, per flap step) | angle of attack in degrees at which half of the lift is gone |
| `tear` | over how many degrees the flow tears off: 1.3 abrupt, 3 gentle. A gentle wing begins earlier, so `stall` has to be fitted again |
| `hold` | propeller planes: extra lift that stays after the stall, 0 to about .5. More makes the plane tamer; it fades when the plane turns around its own axis, so it can still spin |
| `drop` | by how many degrees the two halves of the wing differ at most, .5 if missing. The difference changes all the time, so the plane drops sometimes the left wing, sometimes the right one |
| `warn` | how long before the stall the warning comes, in degrees: propeller planes below the stall (3.4 if missing), jets with `yoke 1` below `amax` (1.5 if missing) |

`horn 0` only silences the horn. Buffet comes by itself with every plane.

### Supersonic planes and fighters

| Line | Meaning |
|---|---|
| `mach`, `wave`, `clm`, `acm` | up to 12 Mach numbers, and for each: extra drag, factor for the lift slope, how far the lift moves back in m. Replaces the simple rise of drag of `mdd` and `mdk` |
| `vort` | extra lift of the vortex above a delta wing |
| `T0ab`, `abgate`, `abrate` | static thrust of one engine with full reheat in N, position of the lever where it begins, how fast it builds up per second |
| `trdry`, `kdry`, `tr`, `kab` | thrust follows the total pressure in front of the engine until the air is hotter than this ratio to 288 K, then it falls with this factor; without and with reheat |
| `tsfcab` | like `tsfc`, with full reheat |
| `law 1`, `nzmax`, `nzmin` | control law of a fighter: the stick demands load factor and roll rate; `amax` is the highest angle of attack. Needs foreplanes: `xt` below 0 |
| `elp`, `elz`, `cana` | moment and loss of lift of the elevons per radian; how far the foreplanes turn into the wind by themselves |
| `chute` | brake parachute, drag area in m2 (key S on the ground) |
| `tdry`, `twet` | another way to describe the engine: for each Mach number of `mach` thrust over `T0` and air pressure (`lapsen` as its exponent), and by which factor reheat raises it. Replaces `trdry`, `kdry`, `tr`, `kab`; `revk` works with it. `T0ab` still has to be above 0 |
| `ablo`, `abhi` | the autothrust lights the reheat only between these Mach numbers |
| `cg`, `cgrate` | for each Mach number how far pumped fuel moves the centre of gravity back in m, and how fast in m/s |
| `vmoft`, `vmokt` | up to 8 heights in ft and the speed limit there in kt, instead of the single `vmo` |
| `vs` | usual rate of climb and descent of the autopilot in m/s |

### Planes without a tailplane

The elevons are written as a tail (`st`, `xt`, `clt`, `tau`) with `cana 1`, which then does not feel the angle of attack.

| Line | Meaning |
|---|---|
| `gel`, `geh` | how much more the wing lifts close to the ground (.06 if missing), its height there in m. With `gel` the autopilot also keeps the nose below `tailstrike` when it lands |
| `retard` | height in m at which the autothrust closes the levers for landing (9 if missing) |
| `soft` | share of the elevons that the column moves in the air; on the ground all of it |
| `pusher` | angle of attack from which the column pushes forward by itself |

In `[start]`: `finalPit` attitude of a jet at the beginning of the final approach, `jetTrim` its trim when a flight begins in the air, `jetFinalTrim` the same for the final approach if it needs another one (planes with `yoke 1` keep the trim they begin with), `finalVs` rate of climb in m/s at the beginning of the final approach (-4 if missing; 3 degrees are `-.052` times the speed), `autoPit` attitude on the way to the ILS.
In `[paint]`, `cabin from to down front`: the last two numbers used to move the light of an airliner's cockpit; the game now works it out from `eye` and the shape of the cockpit.

`make perf && build/perf` shows how to check numbers: `SET="cd0=.008 e=.8" build/perf a320` flies with other ones without changing the file.

## Reference: the remaining words of the airliners

Everything `a320.flugzeug` and `b748.flugzeug` use and the text above does not explain. Lengths in m, areas in m2, masses in kg, moments of inertia in kg m2, angles in degrees, speeds in kt unless stated.

### `[physics]`

| Words | Meaning |
|---|---|
| `S b c AR e` | wing: area, span, mean chord, aspect ratio, efficiency for the induced drag |
| `emptyMass crew fuelMax fuel0` | empty mass (with passengers and freight), crew, fuel at most, fuel at the start |
| `Ixx Iyy Izz` | moments of inertia: roll, pitch, yaw |
| `flaps`, `flapnames`, `flapRate`, `vfe` | flap steps in degrees, their names on the lever, degrees per second, highest speed for each |
| `amax cls man dcl dcd astall` | one number per flap step: highest angle of attack the computer or the warning allows, highest lift coefficient, speed the autopilot flies at `mref`, more lift, more drag, angle at which the flow is torn off by half |
| `hgt rideY` | height of the reference point with the wheels just touching, and resting on its gear |
| `penMax penNl fnMax vnMax` | gear: longest travel, how much it stiffens, strongest force in N, fastest touchdown in m/s |
| `gMax gMin vmax vmo mmo` | load factors and speed at which it breaks, highest permitted speed and Mach number |
| `wheelR steerMax steerHi steerV` | radius of the wheels; nose wheel: angle at taxiing speed, share left when fast, the two speeds in m/s between which it changes |
| `hullAgl` | below this height in m the contact points (`touch`) are looked at |
| `mref gdot toflap landflap` | mass the speeds are given for, best speed without flaps, flap angle that still counts as take-off, and from which on as landing |
| `inc lift wash flapspan cmw cmf wx wz` | wing: incidence at the root, lift slope per radian, twist to the tip, share of the span with flaps, nose-down moment of the section and of the flaps, place of the lift behind and below the centre of gravity |
| `cd0 cdp cdgear mdd mdk` | drag coefficients of the wing and of the rest, of the gear; Mach number from which drag rises, and how steeply |
| `spl sbl sbd spd` | lift lost by the ground spoilers (share) and by the airbrakes; drag of the airbrakes and of the ground spoilers |
| `st xt clt tau it tz` | tailplane: area, distance behind the centre of gravity, lift slope, effect of the elevator, incidence, height (negative: above) |
| `epsk epsl` | downwash of the wing at the tail per lift coefficient (rad), length after which it arrives there |
| `xf zf sf clf tauf` | fin: distance behind, height, area, lift slope, effect of the rudder |
| `eleup eledn elerate` | elevator: up, down, degrees per second |
| `ailk aildamp ailrate rollrate adverse` | ailerons: rolling moment, damping in roll, travel per second (share), roll rate asked for by the full stick, yaw against the turn |
| `rudmax rudv` | rudder: largest angle, speed up to which all of it is available |
| `cma cnb clb clbl cyb dampq dampr dragy dragz` | hull: pitching moment per angle of attack (destabilising), yaw and roll into the wind, roll that grows with the lift, side force; damping of pitch and yaw; drag area sideways and from below |
| `tailstrike geartime` | attitude at which the tail touches; seconds the gear needs |
| `idle idleair idleapp n1max spool ram` | engine: fan speed in % at idle on the ground, in the air, more with flaps out, at most; percent per second it speeds up; loss of thrust with the Mach number at idle |
| `thrustarm revk revn1 fanrate` | how far the thrust acts below the centre of gravity; thrust of the reverser as a share, fan speed with it; how fast the fan is seen to turn |
| `sbfull` | 1: the airbrakes may be used with full flaps |
| `vsel vclimb mcruise vle vlo vrot` | autopilot: highest speed that can be chosen, climb, Mach number of the cruise; limits with the gear out and while it moves; rotation |
| `fuellow flare` | fuel at which the warning comes; height in m at which the autopilot begins to flare |

### `[start]`, `[lights]`, `[effects]`, `[sound]`, `[view]`, `[crash]`

| Words | Meaning |
|---|---|
| `cruiseV cruisePit cruiseThr cruiseN1 cruiseAlt` | start in cruise: speed in m/s, attitude, throttle (0 to 1), fan speed in %, height in ft |
| `airV airPit airThr airN1`, `autoV` | start in the air, on the way to the ILS (speeds in m/s) |
| `finalV finalFlaps finalThr finalN1` | start on the final approach: speed in kt (3 % are added), flap step, throttle, fan speed |
| `toFlaps vr` | flap step on the runway, rotation speed shown in the hints |
| `power` | brightness of all lights |
| `exhaust`, `nozzle` | middle of a hot jet (up to four), radius of its nozzle: heat haze |
| `contrail`, `contrailwidth` | where a contrail begins, how wide |
| `flapvortex`, `tipvortex`, `vortexspan` | where vortices become visible with flaps out and in, distance of the two big ones behind the plane |
| `fan buzz low` | sound: blade frequency at full power in Hz, rotation in Hz, pitch of the jet against that of the A320 (1) |
| `cockpit outside wind` | real loudness in dBA: engines at take-off power without reheat in the cockpit and outside (75 m from a jet, 18 m from a propeller), wind in the cockpit at 250 kt (propeller: 100 kt). Left out: 74, 100, 73 for jets, 93, 100, 80 for propellers. The game measures its own noise and sets it to these levels; 120 dB, the threshold of pain, is the loudest the loudspeaker can play, everything above is cut off |
| `wall` | how many dB the cockpit keeps out (thunder, guns of others); 0 for an open one |
| `front` | jets: how many dB the fan, loudest to the front (about 50 degrees from the nose), is below the jet, loudest to the rear (120 to 150 degrees). High: old engines without a big fan. Left out: 8. `outside` holds for the loudest direction |
| `fans` | air conditioning and cooling of the instruments in the cockpit in dBA; left out: none |
| `rattle` | loose parts: how many dB more (or, negative, less) it rattles and creaks than in an A320 when the plane shakes |
| `volume` | loudness of the engines with *Realistische Lautstärke* switched off, A320: 1. Without `cockpit` and `outside` also with it switched on |
| `near far ambient debris` | nearest and furthest distance drawn of the plane seen from the pilot's seat, share of the sky's light in the cockpit, size of the pieces of the wreck and its smoke |
| `shatter` | speed in m/s at an impact from which the plane breaks into all its pieces |

### `[paint]`

| Words | Meaning |
|---|---|
| `colour`, `colour2`, `title`, `registration` | both colours of the airline, lettering on the hull, registration |
| `titlebox`, `regbox` | where they stand: z from, to, height from, to |
| `doorz`, `doorz2` | z of the first four main doors; of the fifth and sixth (10000: none), then z and height of the middle of the door of the upper deck |
| `tailband`, `stripe` | grey below this height; coloured tail: height, z and slope of its front edge; stripe of the second colour in front of it, from, to |
| `emblem`, `emblem2` | rings on the fin: middle z, height, radii; white ring: radii, height above which the sharklet has the second colour, z from which soot of the auxiliary power unit lies on the tail |
| `nacelle` | joint of the cowl and coloured stripe, z measured from `engine1`, half width of the stripe |
| `engine1`, `engine2` | reference points of the inner and the outer engine; last number of the first: distance from the middle of the hull beyond which the second counts |
| `hull1` to `hull6`, `hump1` to `hump3` | simplified bodies for the reflections: z, height, radius |
| `belly1 belly2`, `wing1` to `wing4`, `tail1` to `tail3`, `fin1 fin2`, `sharklet`, `cowlz cowlr`, `core`, `pylon`, `engfar` | the same for belly fairing, wing (slope, height, half thickness; x from, kink, to; front edge, sweep, chords; x), tailplane, fin, winglet, cowl (z and radii of four rings), core, pylon; beyond `engfar` m the engines are left out |
| `inside2` to `inside5` | as `inside1` |

### `[shape]` and `[cockpit]`

| Words | Meaning |
|---|---|
| `uvxy` | everything of this part drawn so far gets x and y as its place in the pattern (spiral of the fan's cone) |
| `mesh NAME` | what follows in the cockpit belongs to this part |
| `sq` | square with a normal for each side: four points, material, four places in the art picture, two normals; written by the scripts |
| `fill x y w h #colour`, `grille x y r` | rectangle, loudspeaker holes on a `plate` |
| `cylinder x y r r z z material segments caps x y` | round body on a `plate`: middle, radius below and above, from and to in front of it, middle of its upper end |
