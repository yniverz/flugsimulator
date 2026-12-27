# Outside surfaces: numbers and conventions (frozen; looks are still being tuned)

Branch `a working branch`. Everything below is active in a plane file with `[paint] finish 1 ...` (all seven built-in planes).
Files: `tools/patches_surface.js` (shader), `core/surface.cpp` (open sky per corner). `finish` changes NOTHING about files without it.

## [paint] statements (all optional except finish)
| Statement | Meaning, default |
|---|---|
| `finish 1 DIRT WEAR` | new light and materials. DIRT: factor on brake dust, grease, soot streaks of the materials below (1 if missing). WEAR 0..1: bare metal through paint of m62 (from .01) and m60 (from .3) |
| `heattint AMOUNT SOOT PETALS DUCT` | m72, m77: strength of the heat colours (.8), soot at the edge and inside (.5), number of petals (15); DUCT: grey of m76 as one albedo number (.28) |
| `liner r g b 1` | colour of m70 (dark grey) |
| `well r g b 1` | colour of m81 (light grey) |
| `hubs N` | m78: number of drawn holes (10). `hubs 1`: none, for hubs whose holes are modelled |
| `fabric SPACING DEPTH TAPE FROM` | m60 on level surfaces: cloth sags DEPTH m between ribs SPACING m apart, tapes TAPE m half width, from abs(x) = FROM |
| `joints 1 STRENGTH HALFWIDTH` | as before, third number new: half width of a joint in m (.0022) |
| `glasstint r g b K` | m61 from outside |

## Materials
| m | Use it for | Needs |
|---|---|---|
| 70 | acoustic liner: inside of the intake from lip to fan (also bypass duct outer wall) | ring around z |
| 71 | bare aluminium intake lip, satin, with rivet row 22 mm in front of its REAR end | ring around z, one closed loft: inside, round the front, outside |
| 72 | hot nozzle / core cowl, heat colours run from front (bare) to back (blue), sooty inside | ring around z |
| 73 | exhaust plug, starter bullet in steel, dark sooty metal | ring around z |
| 74 | titanium fan blade (CFM56, EJ200, old engines): bright front edge, dark root | see blades |
| 75 | composite fan blade (GEnx): black, metal front edge | see blades |
| 76 | painted duct without liner (EF2000, Concorde, Me 262 intake), guide vanes, struts | - |
| 77 | nozzle petals (EJ200, Olympus secondary): like 72 with N petals drawn as lines and tones | ring around z |
| 78 / 79 | wheel hub / tyre | see wheels |
| 80 | polished chrome: sliding part of the oleo ONLY | - |
| 81 | wheel well walls, inside of gear doors, structure in primer | - |
| 82 | gear legs, struts, brackets: semi-gloss light grey paint with grease | - |
| 83 | hoses, seals, rubber | - |
| 84 | clear cover of a light (casts no occlusion) | - |
| 85 | bare weathered sheet metal (unpainted cowls, tail cones, rear nacelle of Concorde) | - |
| 86 | soot: deep inside of nozzles and exhaust pipes, end walls | - |
| 87 | scaled/rusty steel: exhaust stubs of piston engines | - |
| 88 | brass (edge of the wooden propeller) | - |
| 89 | reserved, renders plain grey | - |
Old numbers with finish on: 3 dull black, 4 satin metal (no mirror any more), 5 tyre, 12/13 glossy coloured glass, 31 satin grey with wing joints taken from `wing1..4`, 34 bare satin metal (slats, leading edges), 37 dull dark metal, 38 metal blade, 39 spinner, 60/62 matt or gloss from `skintop`.

## Geometry rules
1. **Nothing has to be declared for cavities.** At load the game shoots rays from every corner and works out how much sky it sees. So the geometry must really be closed: an intake needs an end wall or a fan with something dark behind, a pylon must close to the wing, a wheel well needs walls and a roof. Holes let light in.
2. **Normals:** give 70-89 any winding; both sides are lit correctly (the side facing the camera counts). Do not use 0-2, 30-36, 60, 62 for the inside of a duct: these mean "outer skin". (It also works now, but the paint pattern of the skin would appear inside.)
3. **Pieces.** Patterns of 70-73, 77 use the middle (x, y) and the length (z from, to) of the CONNECTED piece of one material inside one part. So: one lathe/loft per piece; left and right engine are separate anyway; do not split a nozzle into several short lathes of the same material that do not touch, each would get the whole range of heat colours. Two touching lathes of the same material count as one. Centre must be the middle of the bounding box: full rings, not half ones.
4. **Blades** (74, 75): all blades of a part (each side) together give the axis, each connected blade gets "how far behind its front edge" from z. So a blade must be connected (shared corner positions between its strips), and the blades must not touch each other or the hub with the same material. Hub/spinner: 39 as before.
5. **Wheels:** axis along x, in a part of their own as today. A tyre (79) and a hub (78) are each connected pieces; middle and radius come from the bounding box. The existing `wheel` statement (5 and 4) is recognised at load and shown as 79 and 78. A new modelled hub: dish, rim and nuts as one or more pieces with the same centre in 78, and `hubs 1`.
6. **Edges** longer than ~1.2 % of the plane's `size` are cut at load for the light (in both triangles, no gaps). Silhouettes are not made rounder: use enough segments (lip 96).
7. Parts named `hole...` and glass (6, 20, 61, 65, 66, 84) throw no occlusion. Parts moved by the gear are computed with the gear down; the hull is computed without them. Flaps, slats, rudders only shade themselves. A moving part that contains 3, 37-39, 70-77 or 86 counts as engine and is shaded by the hull.
8. Sheets thinner than 6 mm are fine; two surfaces closer than 6 mm to each other make each other dark: avoid coplanar doubles.

## Already assigned by me (commits a234cf2, 060af32)
a320, b748: lip 71, inlet 70, core 72, plug 73, blades 74/75, gear 82, pistons 80. c172: exhaust 87. me262: duct 76, bullet and exhaust body 73, nozzle 72, blades 74, gear 82/80. ef2000: ducts 76, outer petals 72 (each petal is its own piece), inner cone 77, deep pipe 86, gear 82/80. concorde: ducts and ramps 76, nozzles 72/77, buckets 72, gear 82/80. bu131: stubs 87. The generators print the same.

## Geometry faults the new light makes visible (for E2/E3)
- a320: lip polygon (32 segments); between the end of the inlet ring (z -4.447) and the black wall behind the fan (z -4.360) there is a slit: the blue inside of the cowl shows between the blade tips. The white front of the pylon stands between the blades. Bypass duct outer wall is 3 (black): 76 or 70 fits, now that it gets dark by itself.
- b748: same slit at the blade tips.
- Separate petals: use 72 (or 85), not 77: 77 draws the petals itself.
- ef2000: the end wall in front of the engines is 3; `reheat` lights up 73, 77 and 86 inside the pipe (orange, only where little sky is seen), so give the inside of the pipe these numbers.
- Free camera now in the repo: `--shot x.bmp ... cx= cy= cz= tx= ty= tz=` (`S/work_surface/views.py` uses it, env BIN).
