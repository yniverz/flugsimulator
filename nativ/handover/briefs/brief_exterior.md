# Brief: outside surfaces and reflections (state of git HEAD 44006a3)

Paths relative to `/home/user/flugsimulator/nativ`. `S=<work>/`. `ac:N` = line N of `S/shaders/ac.frag` (the hull shader as the game compiles it). PP = `tools/patches_planes.js`, PJ = `tools/patches.js`, OS = `../quellcode/js/shaders.js` (untouchable).
Marks: **[C]** read in the code or measured, **[P]** proved with a picture or prototype, **[K]** knowledge of the real aircraft, **[R]** checked against a photo or text source, **[E]** estimate, **[U]** unverified.
Read first: `S/brief_windows.md` 1.1 to 2 (patch mechanism, passes), `S/brief_cockpit.md` 4 (source of truth per plane).

## 0. Tools
| Tool | Use |
|---|---|
| `S/ext_build/views.py outdir plane:view[,view]:day,low [key=value]` | exterior close-ups, all in one process. Views `intake nozzle side wing gear glass` (+ `belly` a320, `reheat` ef2000 concorde). `BIN=` other binary, `plane=file` loads a plane file |
| `S/ext_build/nativ` | copy of the repo with one extra line in `core/app.cpp shoot()`: free camera for `--shot` in plane axes: `cx cy cz` (camera) `tx ty tz` (target) `bank`. The stock `--shot` always looks at the origin of the plane, so it cannot look into an engine. Worth taking over into the repo (test code only) |
| `S/ext_proto/` | the prototype of 4.2 (`PROTOTYPE` block at the end of its PP, `a320_proto.flugzeug`) |
| `S/baseline_ext/` | today's pictures; `S/ref_ext/` real photos |

**Trap:** this machine changed its CPU after a restart. The shared Mesa cache in `~/.cache` holds native code of the old one: every `--shot` then dies with "Illegal instruction". Use an own `MESA_SHADER_CACHE_DIR` (views.py does) or a fresh `HOME` (shot.sh does).

## 1. Today's shading, exactly

### 1.1 The light sum (`ac:159-163`) [C]
Inputs per material: albedo `a`, roughness `ro`, metalness `me`, clear coat `coat`, emission `em`. No textures except the lettering and one noise map (`uNoise`).
- `F0 = mix(.04, a, me)`; diffuse `a(1-me)(sun*nl*sh/PI + amb(N)*ai)`; sun highlight `ggx(ro)*F0*2`.
- Reflection, ordinary branch: `re = er * (F0+(1-F0)*fr*(1-ro)) * (1-ro)`, `fr=(1-nv)^5`. The last `(1-ro)` darkens rough metals instead of blurring them.
- `coat>.5` branch: `re = er*(.04+.55fr)*coat*.8` **replaces** the ordinary one, plus a second highlight of roughness .10.
- `gloss` branch, only m 30 32 33 35: `re = mirror * (b+(1-b)(1-nv)^4.2)*min(coat,1.6)*1.12`, with `b=.075` for dark and **`.21` for white paint**; diffuse x .74 for white. Two highlights (.085 and .21).
- `amb(N)`: two colours, from below `uAmbDn` and above `uAmbUp`. **No occlusion of any kind**, neither for ambient nor for reflection. Only the sun has a shadow (`shA`).
- Tone: exposure from the scene (.495 at noon here), ACES, gamma, small S-curve, saturation x1.16 (`final.frag aces()`, `main()`). White paint in the sun lands near white, so wings lose all drawing.

### 1.2 Where the mirror image comes from [C]
| Case | Source `er` |
|---|---|
| own jet, outside view | `mirror()` (`ac:80`): cube map `uEnvC` (384 px a side at "mittel", 512 "hoch", 192 "niedrig"; mip levels by plain `glGenerateMipmap`; world with ground, trees, clouds, no plane, no sun disc) with ground parallax, **plus** 1 to 4 rays per pixel `selfR()` (`ac:65`) against simple bodies |
| own **propeller plane** | no cube map: `refl` stays 0 because of `ac.jet()` in `renderer.cpp:156`. `env(R)` (`ac:46`): blurred sky table above, **one flat colour below the horizon** |
| computer, multiplayer, parked planes (`uAcP.x=-1`, `drawOthers`, `props`) | same shader, `envOn=0`: `env(R)`; gloss materials `envG()` (`ac:48`): sky, clouds, invented fields |
| inside view | `env(R)` |

Rays `selfR`: `hull1..6` cones, `hump1..3` upper deck, `belly1,2` box, `wing1..4`, `tail1..3`, `fin1,2`, `sharklet`, engines `engine1,2` with `cowlz cowlr core` and `pylon`, ray skipped beyond `engfar`. Only a320, b748 and concorde fill them (concorde without engines); **me262 and ef2000 have none, so they mirror a world without themselves.** The own engine is left out (`own`), so its inner surfaces look straight **through** the cowl at sky and fields. Night: own lights `ownL`.

Blur: `mirror(..., lod)` gets a constant, not the roughness: **m4 → .5, coat>.5 → 1.5, all others → 3**, cap 6. One texel of a 384 cube is .33° at .5, 1.9° at 3. A surface of ro .32 spreads light over about ±8°, ro .5 over ±20° (levels 6 and 7.4). So "rough" metals are mirrored 10 to 50 times too sharp. `selfR` is always razor sharp.

### 1.3 Materials (`ac:93-143`)
| m | Used for | a / ro / me / coat | Remarks |
|---|---|---|---|
| 0 | Cessna hull | .74 white / .32 / 0 / 1 | stripes `propstripe`, lettering, painted windows (coat 2), cowl inlet = black rectangle, dirt |
| 1, 2 | white, main colour | .32 / 0 / coat 1 | m1 x-stripes `wingband`, ribs; also A320/747 legs |
| 3 | black: slots, engine inside, fan annulus back wall | .035 / .55 | reflects 2 to 17 % |
| 4 | "metal": **intake lip, core nozzle, plug, wheel hubs, pistons, me262 bullet** | .62 / .32 / **1** / 0 | blur level .5 = **a mirror** |
| 5 | tyres | .018 / .9 | |
| 12, 13, 14 | red, green lamp, white lamp glass | .4 / .4, glow at night | no lens |
| 20 | propeller disc | blended | |
| 30 | airliner hull | .74 / .30 / 0 / 1 | gloss; paint code see windows brief 1.3 |
| 31 | wings, tail, belly, fairings, gear doors; ef2000 and concorde: **inside of the intakes, gear legs** | .50 .53 .56 / .42 / 0 / **.6** | faint ribs `fract(x*.42)` |
| 32, 35 | wing tip, fin | gloss | emblem rings |
| 33 | cowling | main colour / .26 / 0 / 1.2 | gloss, seam and stripe `nacelle` |
| 34 | leading edges, slats, Krueger, oleo pistons | .60 .62 .64 / .34 / .6 | blur 3 |
| 36 | spoilers, missiles | .44 / .5 | |
| 37 | **intake duct, all jet nozzles, bucket nozzles, petals** | .13 / .5 / .4 | smooth, one colour, blur 3 |
| 38 | fan | .16 / .3 / .7 | |
| 39 | spinner with spiral | .05 / .35 | from `uvxy` |
| 60 / 62 | painted skin / engine pods | `skintop..` / .62-.32*gloss / 0 / gloss | gloss: bu131 .85, concorde 1, me262 .16, ef2000 .10. Camouflage `skincamo`, `mottle`, crosses, lettering, `skinline` ribs (4th number), `joints` |
| 61 | canopy glass | `env*(F*4)` + grey, covers 1 of 4 samples | reflects the sky table only, no tint, no thickness |
| 63, 64 | varnished wood, leather | noise | |
| 65, 66 | flame, head-up glass | | |

Weathering for m 0-2, 30-36, 60, 62 (`ac:147-156`; PJ:66): uneven gloss, dirt streaks `skr()`, soot from `soot` and `emblem2.w`, oil on the Cessna's belly, waves of the skin with a frame spacing of .533 or .38 m. **m 3, 4, 37, 38, 39, 61 get nothing at all: no dirt, no grain, no seam.**

### 1.4 Normals, coordinates [C]
Vertex: position, normal, u, v, material. No tangents. Procedural patterns use `vL` (plane axes, after the part's movement: **spins with the fan**, turns with a flap). Engine axes: `vL - uG[18 or 19]`, only for a320, b748, concorde (`engine1`). `loft` leaves v = 0: **v is free on every loft** (for baked occlusion, 4.4). Derivatives give a face normal. Relief is done by tilting `N` (`gN`).
**Normal rule, cause of the worst error:** `MB::loft` (`meshbuilder.cpp:10-11`, `skinOut`) marks closed lofts of m <=2, 4, 30-36, 60, 62 with u = -9 and points normals *away from the middle of the rings*. The shader (`ac:91`, `fc()`) then never flips them but bends them to grazing. **For the inside of a duct "outside" is wrong:** the normal points into the wall, is bent to `N·V≈0`, Fresnel goes to 1 → perfect mirror of the wrong half of the world.

### 1.5 `[paint]`
Names → rows `PN` in `plane.cpp:37-44`, 76 rows, only **75 free**; `NUG` in `plane.h:11`. An unknown `[paint]` name is an error, so files with new statements do not load in older versions (custom planes in multiplayer).

## 2. What is wrong today
Pictures `S/baseline_ext/<plane>_<view>_<day|low>.png`.

Sun at noon from the front or rear right (`_day`) and 7 to 9 degrees high (`_low`). The rapid blur of the landscape in some pictures is the motion blur of the test, not a fault of the plane. The low set has the views that differ most, not all of them.

**Common to all**
- *Wheels*: hub = one flat round mirror; at noon it shows a yellow field (`*_gear_day`). Tyre: black polygon without tread or side wall lettering. The most toy-like part after the engines.
- *Legs*: smooth pipes, one flat board as strut door; no hoses, links, piston chrome. *Wells*: black patches (ef2000, concorde) or none visible.
- *Undersides* of wings: broad milky green mirror of the fields (white/grey paint far too reflective), on the a320 with map-like contours, probably the jump between the two formulas of m31 (4.4 no. 3) **[U]**, and razor-sharp grey polygons = the simplified hull and belly from `selfR`.
- *Upper wings*: empty white boards, near the end of the tone scale; joints hardly visible, no walkways, no bare leading edge, no soot, flap gaps show grass. The sun glint itself (small, soft) is good.
- *Glass of airliners and Cessna*: flat dark blue-black surface, hardly any reflection at noon.

**a320** `intake_day`: lip = chrome ring with a recognisable tree and fields, polygonal outline (32 sides, stepped inner edge); duct smooth grey with a bright mirror sweep in the shade at the upper right; blades show green and brown fields and blue sky **through** the cowl; upper blades against a light background, the front of the pylon (body, m31, z -4.75; `pick.py`) sticks out in front of the back wall (z -4.35) as a white box between the blades; no guide vanes, no joints. `nozzle_day`: core cowl and plug reflect a complete landscape with horizon and clouds; hard seam where they meet; no heat colour, duct flat black. `gear_day`: cowl from close shows a sharp fields picture with contrast (dark paint may, but softer). `side`: wing and engine mirrored in the white fuselage as a sharp pale shape. `belly`: as "undersides".
**b748** same engine faults, worse because larger; 54 sides hold up better; chevrons present but same mirror as the core, no strip in another colour; blade tips jagged. `glass`: windscreen flat, frames thin white lines, nose without radome edge or probes. `gear`: gear doors plain boards, bogie beams missing in the view.
**me262** `intake`: starter bullet is chrome with a blue sky (should be painted or dull steel, with a pull handle); duct mirrors blue at the bottom; intake edge has no metal ring. `nozzle`: pipe smooth and lit evenly deep inside, "Zwiebel" smooth plastic grey, no soot, no gap or struts. Skin: gloss sheen on the hull looks like satin plastic, camouflage edges are ragged cut-outs instead of sprayed haze; no joints, filler lines, wear. `glass`: canopy nearly invisible, frames green pipes, few details inside.
**ef2000** `intake`: **bright blue sky with a cloud inside the intake**: it is the roof of the duct (m31, checked with `pick.py`: first hit z -4.96 to -4.51, normal pointing up), cause 3; razor-thin lip, no depth. `nozzle`: petals are painted stripes, outer end jagged, inside smooth grey, back wall flat; `low`: back wall evenly lit like a lampshade. `reheat`: visible stacked glass shells and rings, purple. Skin: tone and mattness good; joints too thick, too regular, evenly spaced grid that crosses everything ("wire mesh"). `glass`: canopy ok, tint none.
**concorde** `intake`, `gear`: inside of the intake is as pale blue as the outside, no depth, black rectangle as end; ramps are boards; nacelle side with a scalloped bright border. `nozzle`: bucket smooth beige-grey plastic, no ribs or heat colours, inside blue mirror sweep. `reheat`: rings as above. `wing_day`: pure white area without drawing. `glass`: visor a cage of white bent rods, windscreen dark.
**c172** `intake`: cowl openings = one black band painted across the nose behind the spinner, spike of the window frame at the front post; blades flat dark; no air filter, exhaust pipe or landing light in the view; belly clean red. No fields or horizon in the paint (cause 7). `glass`: opaque navy panes. Wheel fairings are cut open with a jagged edge and no inside.
**bu131** `intake`, `nozzle`: colour and wood grain convincing; exhaust stubs bright chrome beads (should be brown-grey steel); front cowl plate mirrors violet; tie rods stepped. `wing`: rib shadows faint stripes instead of sagging fabric; no tapes, stitching. In low sun (`wing_low`) the ribs read best. `gear`: hub a light disc.

## 3. How it looks in reality
Sources: `S/ref_ext/` = nine photos from www.airbus.com and www.boeing.com (A321neo at the stand, A321 from below, 747-8: roll-out, first flights, delivery, green in the hall), English Wikipedia text (`S/ref_txt/`). upload.wikimedia.org was refused by the network rules when I tried once; I fetched no Wikimedia picture. A librarian person collects into `S/ref/` (state when I finished: `S/ref/exterior_airliner/`, the same Airbus/Boeing photos with crops and colour values in `INDEX.md`, looked at; nothing for the other five planes or from inside an engine). **There is no photo behind the Bü 131, Me 262, Eurofighter, Concorde and Cessna parts: knowledge only, check against `S/ref/` before modelling.**

R below = seen in a photo of `S/ref_ext` / `S/ref/exterior_airliner` or read in a text; these are clean, new aircraft and prove nothing about dirt.

| Part | Reality | Mark |
|---|---|---|
| Intake lip | bare aluminium, **satin**: one broad soft gradient from sky to ground, no recognisable picture; rows of rivets/fasteners behind it, dull erosion at the front; clear edge to the painted cowl, .3 to .5 m deep | R (`a321_easa.jpg`, `b_May-1-2012..`) |
| Inlet inside | matt, grey to near black, **no reflection**; sun edge falls in as a sharp shade line; perforated liner (holes ~1 to 1.5 mm every 3 to 5 mm) reads from 2 m on as an even grey; 2 to 3 lengthwise joints; darker with depth; some engines a coloured abradable band around the fan (LEAP: green) | R photo and "perforate face sheet, honeycomb"; hole sizes K |
| Fan | CFM56: 36 titanium blades with mid-span shrouds, dull satin grey, dark towards the root, narrow bright leading edges. GEnx: 18 swept black composite blades with metal leading edge (steel per Wikipedia) | blade number and material GEnx R, rest K |
| Behind the fan | guide vanes, then darkness; never a smooth back wall | K |
| Spinner | black or dark grey satin, white spiral or comma; CFM56-5: elliptic/conical grey | K (elliptic form of later CFM56 R) |
| Cowling | coloured gloss paint: soft but visible sky/ground band, weak at right angles; panel joints, latches along the bottom line, vents, small stencils, strake (chine) on the inboard side, brown streaks from drains | R |
| Bypass duct, core | duct inside grey, matt. Core cowl and nozzle: titanium/nickel alloy, **dull**, straw to brown to violet-blue by heat, uneven, sooty edge. Plug brown-violet, darker, matt | R (`b_Seahawks-747-8F.jpg`: violet-brown plug, satin grey nozzle), tints as oxide colours R (straw 205 °C, brown 260, blue 310+; steel) |
| Chevrons 747-8 | on fan and core nozzle, metal strip lighter than the cowl | R |
| White airliner paint | polyurethane gloss, refraction 1.5: **4 % at right angles**, 20 % at 73°. In photos the side of the fuselage is plain white with a soft darker belly; a picture of the ground is seen only below, at flat angles. Sun highlight small and sharp | R (all photos) |
| Dark paint (fin, cowl) | same 4 %, but visible because the ground is dark | R |
| Joints | thin (3 to 8 mm), low contrast, irregular: skin laps, door frames, service panels, radome edge; rivets hardly visible beyond 5 m; red/grey stencil marks | R (`a321_easa.jpg`) |
| Wing above | grey (not white), lighter/darker panels, tank covers, walkway lines, dark seals along slats, flaps, spoilers; soot behind engines; slats bare or light | K, underside grey with fairings R (`a321.jpg`) |
| Leading edges | bright satin metal on slats/fin/tail, brushed along the span | K |
| Gear | legs grey-white paint, chromed piston (mirror, only ~20 cm), black hoses, orange/red parts, placards; rims grey/white paint with holes and nut ring, brake dust brown; tyres dark grey with grooves and scuffed tread | R (nose gear `a321_easa.jpg`), K |
| Wheel wells | white or green-yellow primer, pipes, frames, dark corners | K |
| Cockpit glass | dark, cool grey-green, soft sky reflection, black/metal frame; crew seats visible | R |
| Concorde | very reflective white (Wikipedia: "highly reflective white paint", to keep it cool) but still paint; rectangular intakes with sharp metal lips, two ramps, dark grey inside; nozzles: rough brown-grey heat-stained metal, sooty inside, buckets with ribs; rear nacelle bare metal | text R, rest K |
| Eurofighter | very matt grey (ro ~.6 to .7), panel lines fine, sealed, partly darker by retouching; intake edges and inside with absorbing coat, dark; canopy faint gold-brown tint; nozzle: petals grey-brown to blue-violet with overlaps, inside pale ceramic with soot | "RAM on intake edges and interior" R text; nozzle convergent-divergent R; rest K |
| Me 262 | matt, chalky, brushed-on mottling, filler lines, bare worn metal at edges/steps; pods partly bare; intake ring; bullet with pull handle of the Riedel starter; "Zwiebel" exhaust body, aluminium-coated mild steel: pale grey, scaled, brown | starter, Zwiebel, aluminium-coated steel R text; rest K |
| Cessna | gloss white, rows of rivets, overlapping sheets, two cowl openings with cylinders/baffles behind, air filter, landing light, exhaust pipe with grey-brown belly streak; blades grey or bare in front, matt black behind, coloured tips; spinner painted or polished | K |
| Bü 131 | doped fabric: silk gloss, sags between ribs, tapes and stitching on each rib; sheet metal in front; Hirth inverted inline engine with cooling slots; varnished wooden propeller with brass edge | fabric/steel/wood build and engine R text; rest K |
| Canopies | a sharp sky/sun reflection at flat angles, nearly invisible at right angles, thick edge, frame seals | K |
| Lights | clear or coloured glass covers with a small reflector and bulb behind | K |

## 4. Proposal

### 4.1 Causes, by weight
1. **Blur not taken from roughness** (1.2): metal mirrors, m4 worst. One expression in `ac:160`.
2. **No occlusion in cavities**: ducts, nozzles, fans, wells get the full sky and mirror the world through their own walls.
3. **Outward normals inside ducts** (1.4): ef2000 and concorde intakes.
4. **White paint reflects 23.5 % at right angles instead of 4 %** (5.9 times; at 60° .28 against .07) and loses a quarter of its own light: bellies and wings look like glass or chrome.
5. One flat colour without any detail on m 3 4 37 38: no liner, heat tint, soot, joint, grain.
6. The geometry of hubs, legs, intakes is too plain for any shading (flat disc as wheel hub, black wall behind the fan).
7. Propeller planes without surroundings; me262/ef2000 without own bodies.

### 4.2 What the prototype showed
Prototype = 4.4 no. 1, 3, 5 + first versions of m 70 to 74, a320 only, about 25 lines, compiles on all 48 programs. `S/ext_build/out/sh_proto.png` (left today, right prototype), single pictures `S/ext_proto/out/`. **[P]**
- Inlet: mirror sweep and landscape on the blades gone, duct falls into darkness, sun edge stays. This removes the owner's complaint.
- Lip: satin, no picture. My noise is too coarse and strong (cloudy marble): use a third of it, stretched along the ring. The polygon outline becomes the most visible fault: geometry.
- Core: brown to violet heat colours, plug dark. Reads as hot metal at once; a little too dark in the shade.
- White fuselage: the sharp mirrored wing is gone, side reads as paint. Blue paint did not change visibly.
- The wheel hub is no longer a mirror, but a plain disc.
- Not cured: sharp `selfR` shapes and contours below the wing (m31), white pylon box behind the blades, fully lit blades in low sun (correct sun, but guide vanes and shrouds are missing). Perforation at 12 mm spacing (too coarse on purpose) is only just visible at 4 m; no moving picture was tested.

### 4.3 Compatibility
The rules for custom files: old numbers keep their look unless the file opts in. Proposal:
- new `[paint] finish 1 DIRT WEAR` (row 75, ask the cockpit-light work whether it took it; otherwise 76): 1 = new light sum (roughness blur, true Fresnel, occlusion) for all materials of this file. All seven built-in files get it. **Decision for the lead:** causes 1 to 4 are errors, not style; switching them on for everybody would be simpler (about 5 lines less branching) but changes custom planes.
- raise `NUG` to 88 (uniforms today about 125 of at least 224 vectors in WebGL 2 [E]). New rows: `inlet1 x y z r`, `inlet2`, `outlet1 x y z r`, `outlet2` (mouths for the occlusion, x mirrored), `heat z0 z1 tint soot`, `glasstint r g b a`.
- new material numbers **70 to 89** (free per cockpit brief; block them for the exterior). They must be >= 60, otherwise the cockpit code treats them as cabin (`cab`, `ac:159`).

| New m | For | Recipe |
|---|---|---|
| 70 | acoustic liner | a .10 to .14, ro .75, me 0; holes by `fwidth`-faded pattern in engine axes, 2-3 joints |
| 71 | bare aluminium lip, slats, leading edges | a .78, me 1, ro .38 to .55 (noise), grain by stretching noise along the ring/span; rivet row |
| 72 | hot nozzle | a from straw over brown to violet-grey along z + noise, me 1, ro .45 to .65, soot at the edge |
| 73 | plug, bullet, sooty steel | a .05 to .12, me .3, ro .7 |
| 74 / 75 | titanium / composite fan blade | 74: a .30, me 1, ro .42, dark root; 75: a .03, ro .45, coat 0, bright metal strip at the leading edge (needs u across the blade) |
| 76 | fan duct / intake duct painted | a .35, ro .65 (ef2000 darker), always inside: no outward mark |
| 77 | nozzle petals | 72 with lengthwise joints by angle, ro .6, per petal another tone |
| 78 | hub: painted rim with holes, bolts, brake dust | needs uv from `wheel` |
| 79 | tyre with grooves and scuffed tread | ro .9, uv |
| 80 | polished chrome (oleo) | me 1, ro .12: the only true mirror |
| 81 | wheel well primer | a yellow-green .25 .28 .10 or white, ro .8, occlusion |
| 82 | matt military paint | as 60, ro .68, coat 0, finer joints |
| 83 | doped fabric | as 60, sag between ribs as normals (period = `skinline` 4th number), tape strips, weave only below 1.5 mm/pixel |
| 84 | light cover | clear glass, coloured body inside |

Instead of 82/83 one can extend 60 by new `[paint]` values; then no geometry line changes. Recommended for 82 and 83: `joints` gets a third and fourth number (line width, spacing), `skinline` stays, `fabric depth` new.

### 4.4 Reflection that can be afforded
1. **Blur from roughness**: `lod = clamp(log2(uEnvM.z*ro*ro*1.27),0,7)`; above 7 fade to `amb(R)`. Free. Cap `min(l,6.)` in `mirror()` to 7. Plain mip averaging is good enough at these sizes; a proper filter pass over six faces, levels 3 to 7, is about .3 M texture reads per frame and can come later [E].
2. **Reflectance**: replace `(F0+(1-F0)*fr*(1-ro))*(1-ro)` by the usual two-term approximation (Karis, "mobile" form), 6 multiplications. Rough metal gets blurred and stays bright.
3. **Clear coat**: `b=.045` for all colours, exponent 5, diffuse x .96. If the lead fears that the planes lose their shine: .06. Smoothly mix by `coat` instead of the hard `coat>.5` (m31 lies at .6 x noise .7-1.3, so it jumps from pixel to pixel between two formulas [C]).
4. **Rays `selfR` only where sharp**: for ro > .35 one ray instead of four and colour faded towards the average; for liner, tyres, matt paint none. This *saves* time and pays for the rest.
5. **Occlusion in cavities**, analytic: for a point at depth d behind a round mouth of radius R: `cav = 1-d/sqrt(d²+R²)`; both `amb` and `er` times `cav`, and the missing part replaced by `(1-cav)*a*.3*light at the mouth` (one bounce) so that it does not turn black. Two mouths (inlet, outlet) and the nearer one counts. Rectangular Concorde intakes: R = .75.
6. **Occlusion elsewhere**, baked: per vertex 32 rays at load in `Renderer::type()` (`renderer_init.cpp:63`, client only, physics and server untouched), stored in the free v of lofts. Helps wells, legs, pylons, fairings, canards, missiles, cockpit tubs. .1 to .5 s per plane with a tree [E]; long quads need subdivision. Second stage.
7. **Horizon and ground for propeller planes**: call `drawEnv` for them as well (`renderer.cpp:156`, `refl = 1`, no rays). Costs what a jet costs today (one face per frame). Others and parked planes: let `env()` take the ground colour of `envG`.
8. Brushed metal: no true anisotropy needed; spread the highlight by using two ro values from the grain noise, and tilt N across the grain by .02 to .05.
9. Fan above about 25 % N1: fade the blades to a rotating-disc average (as m20). Today single frozen blades flicker [U: judged from code, not seen moving].

**Cost** [E, no real graphics card here]: 1 to 3, 5: below 3 % of the plane's pixels; 4: minus 10 to 30 % on wings and engines; 7: the propeller planes gain the cost of one cube face per frame. Measured once with software drawing: pass "3 aircraft" 3165 and 3501 ms today, 3894 ms prototype (one run). The first pair differs by the same factor as the whole frame (1.23 against 1.24), which points to the load of the machine: **no usable difference, cost not settled.** Measure on a real card with `--shot .. bench=60 prof=1`.

**No shimmer:** every pattern gets a pixel width `f=fwidth(coordinate)` and fades to its *average colour* between .35 and 1.1 periods per pixel; relief that fades must raise `ro` instead (as `gR` does); never put `floor/fract` into a derivative (compute it before); angle patterns: `fwidth` of the angle jumps at ±PI, use `r*angle` and `max(fwidth, ...)` or two half circles; keep line contrast below 15 % when the line is under 2 pixels (as `joints` does: `min(1.,.010/aa)`). There is no temporal smoothing for planes, only 4 samples and, from 94/142/175 m on, `drawHi`.

### 4.5 Geometry, per plane
| Plane | Change | Source |
|---|---|---|
| all | `wheel` (`meshbuilder.cpp:25`): hub is a flat m4 disc of 14 sides, tyre 20 sides. New option `wheel ... hub=N` (new code path): dished rim, bolt ring, brake, uv; tyre 48 sides | C++ and files; additive |
| a320 | lip seg 32 → 96 and 8 rows (kinks visible); liner from the lip to the fan; 36 blades with 5 rows and twist, shroud ring; back wall m3 → guide vanes + dark cone; fan duct inner wall; core/plug new m; pylon closed around the core; hinge brackets, gear hoses, well walls | file |
| b748 | seg 54 → 96, core nozzle inside, chevron strip, 18 blades with metal edge, gear beams, body gear doors | file |
| me262 | intake ring edge, bullet in paint/steel with handle opening, plug m73, blades/struts behind the bullet, petals ring of the nozzle, wheel covers | `tools/shape_me262.py:64-66` |
| ef2000 | intake: ducts as 76, taper to a dark fan face, thicker lip with radius, splitter plate; nozzle inside with petals; pylons, gear details | `tools/shape_ef2000.py:35-46, 97-105` |
| concorde | intake duct as 76, ramps with joints and side walls, dark end further back; bucket ribs; wing underside; visor frames are bent rods with kinks | `tools/shape_concorde.py:84-95` |
| c172 | real cowl openings with depth (today a black rectangle painted across the nose), carburettor intake, exhaust pipe, spinner back plate, propeller 24+ sections with `m11` front/back, open bottom of wheel fairings, strut ends | file |
| bu131 | rib sag and tapes (shader), cowling slots, exhaust stubs, brass edge, rigging fittings | `tools/shape_bu131.py` |
Exact plane-file line numbers of every engine part: see `grep -n "part eng\|part fan\|lathe" flugzeuge/<plane>.flugzeug`.

### 4.6 Lines an implementer touches, conflicts
Program `ac` only (and `acD` if a new glass number appears). Never `quellcode/`; as patches appended in a **new file `tools/patches_surface.js`**, required last from PJ (one line next to `patches_planes.js`, PJ:204) and added to the Makefile rule at :18.

| Place | Why | Who else |
|---|---|---|
| `ac:160`, one 2,700-character line: `F0`, `AM`, `re`, `mirror(...)`, gloss | causes 1, 2, 4 | the **cockpit-light work** patches the same line (`AM`, `ai`, `cab`) |
| `ac:80 mirror()`, `ac:46 env()` | blur cap, ground | nobody known |
| `ac:91` normal rule, `meshbuilder.cpp:10` list of outer skins | new numbers that are outer skins (71, 72, 80, 82, 83) must be added; 70, 74-77 must not | nobody known |
| `ac:147-149` list of weathered materials, `gloss` and `eng` lists | new numbers | nobody known |
| new `else if(m==7x)` before `m==63` | materials | windows work works in **m==30** (`ac:107-114`) and sample mask; no overlap in text |
| `plane.cpp PN`, `plane.h NUG`, `renderer.cpp:88` (NUG is used, no edit), `:156` propeller planes | statements, cube map | windows (own uniform `uWin`), light work (`renderer.cpp`) |
| `a320/b748/c172.flugzeug [shape]`, `[paint]` | geometry | cockpit modellers edit `[cockpit]` of the same files: other sections, merges cleanly if nobody regenerates |
| `head_a320.txt`, `head_concorde.txt`, `shape_b748.py` | copies of `[paint]` | windows work |

A patch needle must occur once in the text *after* all earlier patches: after merging the light and windows branches, dump the shader again (`node S/dump_patched_shaders.js <repo> <dir>`) and take needles from there. **So the exterior shader work starts after both are merged**; geometry can start now.

### 4.7 Split
1. **E1, shader and engine** (one person, first, short): 4.4 items 1-5 and 7, statements, materials 70-81, FORMAT.md, all seven `[paint]` blocks. Delivers a frozen list of numbers after the first commit.
2. **E2, airliners** (a320, b748; then c172): `[shape]` of these files + `wheel` option.
3. **E3, generated planes** (concorde, ef2000, me262, bu131): the Python shape scripts and heads.
E2 and E3 can model with the old numbers and swap them in at the end. Baked occlusion, fabric, glass, wells, fan blur: E1's second round. `make server` once at the end (plane files are in its fingerprint).

### 4.8 Order by effect
1 blur from roughness · 2 cavity occlusion · 3 liner/lip/core/plug materials in a320 and b748 · 4 clear coat 4 % · 5 right normals in the ef2000/concorde intakes · 6 wheel hubs and tyres · 7 wing top: grey, joints, walkways, soot · 8 nozzles ef2000/concorde (tint, petals, soot) · 9 Cessna and Bücker surroundings + cowl openings · 10 baked occlusion for wells, legs, pylons · then military matt and finer joints, glass (61) with cube map and tint, fan blur, fabric, lights.

### 4.9 Checks
Old look for files without `finish`: compare pictures of a custom copy bit by bit. `--check`, `--load`, `tests/web.js` (WebGL 2: 9 texture units used of 16 in this program [C, counted]), pictures at 8, 50, 200 m and in motion for shimmer, night with own lights, crash (`uAcP.w<1` paints burnt material over all), other planes, cockpit view with the own wing in sight.

## 5. Not verified
- Frame time on a real graphics card, all cost numbers marked [E]. The WebGL build was not run (no Emscripten); uniform count estimated.
- Shimmer in motion, fan at high speed, night, rain, overcast, snow: not looked at. Baseline low sun only for part of the views.
- Cause of the contours under the a320 wing and of the scalloped border on Concorde's nacelle: suspected, not proved.
- Look of Me 262, Bü 131, Eurofighter, Concorde, Cessna: knowledge only, no photo. Hole sizes, rivet spacing, colours of nozzles likewise. Which CFM/IAE version the a320 shows is not stated in the file; 36 blades fit the CFM56-5B.
- Whether row `uG[75]` or numbers 70+ are taken by the unfinished branches of other people. (I once listed their changed file names with `git diff --stat`, not the contents: the light branch touches `patches_planes.js`, `program.cpp`, `renderer.*`, `renderer_init.cpp`, `cockpits.cpp`, `FORMAT.md`; the cabin branch has its own `tools/patches_cabin.js`.)
- Exact values of albedo and roughness in 4.3 are starting points to be tuned against pictures.
