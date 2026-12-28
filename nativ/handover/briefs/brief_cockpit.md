# Brief: cockpit / interior realism (state of git HEAD 44006a3)

All paths relative to `/home/user/flugsimulator/nativ` unless absolute. `S=<work>/`.
Statements were read in the code or measured; what was not checked is marked **(unverified)**.
Source lines are up to 5,000 characters long: use Grep with `-o`, `cut -c`, or python slices.

Rules: never touch `../Flugsimulator.html` or `../quellcode/`. Never change `eye`, `hot`, `pivot`, `move`, `curve`, `lampcell`, `pane`, `wiper`, `[physics]`, `[gauges]`. Units metres, x right, y up, **z to the back** (nose negative).

## 0. Tools made for this project (in S)

| Tool | Use |
|---|---|
| `shot.sh out.png key=value...` | one picture; env `BIN=` other binary, `TIME=` limit |
| `views.sh outdir plane[=file.flugzeug] ...` | the 12 standard views; env `VIEWS="fwd left"`, `JOBS`, `EXTRA="w=1600 h=900"`, `BIN` |
| `sheet.py out.png columns in.png...` | contact sheet |
| `meshinfo.sh [-v] file...` | triangles per part and material, cockpit and outside apart; `-hot` prints eye and click zones; `-obj out.obj [part...]` exports as built, with normals. Compiles current sources of `NATIV=<worktree>/nativ` (43 s once, then 1 s) |
| `pick.py file x y z dx dy dz [n]` | which surfaces a ray meets, in order: finds what is behind a hole, what pokes through |
| `functest.sh plane new.flugzeug [old]` | proof that functions are unchanged (section 8) |
| `dump_patched_shaders.js repo outdir` | the shaders as the game compiles them, readable. Already dumped: `S/shaders/ac.frag`, `ac.vert`, `acD.frag` |
| `baseline/<plane>_<view>.png` | 84 pictures before the work; `experiment_shots/` + `shadow_experiment.patch`: tested shadow fix (section 3) |

## 1. From `[cockpit]` to geometry

`plane.cpp:12 parse()` -> `Stmt{k, a[] words, o[] key=value, r[] number rows}` -> `models.cpp buildPlane()` runs `Shaper` for `[shape]`, then `cockpits.cpp:14 buildCockpit(p, M, quality)`, then `readRig()` for `[move]` and the `move` lines in `[cockpit]`. `renderer_init.cpp:63 Renderer::type()` uploads each part. Vertex = 9 floats: position, normal, u, v, material. Quads and triangles are not indexed. Panel kit: `plate.cpp`. `panels.cpp`, `panel172/glass320/glass747/glassef/gauges.cpp` only draw the *textures* of displays, no geometry.

**In `[cockpit]` everything is positional; `key=value` is ignored. Every statement is one line. `both`/`end` do NOT mirror geometry here** (only `move` lines): write both sides. `#` alone or `# ` starts a comment, `#aabbcc` is a colour (`#rrggbbaa` with alpha). A line may not start with a digit.
Limits: file 4 MB (now 200 to 280 KB), 30 million floats per part, loft R*K <= 60,000, numbers +-20,000.

`mesh NAME` selects a part (created if new; all following geometry goes there). **A part without a `move NAME` line is not drawn.** Static things go in `mesh cabin`.

Geometry (points are `x y z`):

| Statement | Arguments | Normals |
|---|---|---|
| `quad` | 4 points, mat | flat |
| `quaduv` | 4 points, mat, 4x(u v) | flat |
| `tri` | 3 points, mat | flat |
| `sq` | 4 points, mat, 4x(u v), normal for points 1-2, normal for points 3-4 | **given by hand: smooth strips** |
| `loft` | R K, R*K points, mat, flags (1 cap first, 2 cap last, 4 open ring), crease | smooth, see 2 |
| `tube` | N, N points, N radii, mat, seg (3..128), asp (stretch along z), caps 0/1 | smooth |
| `box` | centre, size, mat, 0 or `1 qx qy qz qw` | flat, razor edges |
| `rbox` | centre, size, mat, r, 0 or `1 quat` | smooth superellipsoid, always 36x18 = 1,296 triangles; r = roundness .05 (nearly box) to .5 |

Panel kit. `plate i ox oy oz  ux uy uz  dx dy dz  w h  ax ay  s  own` defines plate i (o top left, u right, d down, w h in mm, ax ay = place in the 4096 atlas in pixels, s = pixels per mm, own 1 = use the dynamic panel texture); `plate i` alone selects it again. The normal turns itself towards `eye`. After that, millimetres from the top left:

| Statement | Arguments |
|---|---|
| `art N #colour` | once, before any plate: atlas size (4096) and ground colour |
| `paint h #c edge` | painted metal with specks and scratches; `edge` 1 = dark border |
| `fill x y w h #c`, `frame x y w h #c lw`, `line #c w N x y ...`, `circle x y r #fill #stroke lw`, `arc x y r a0 a1 #c lw` (radians from the top), `screw x y r`, `shade x y w h blur` (soft shadow) | only painted |
| `text "S" x y h #c align width` | align 0 centre, 1 left, 2 right; stroke font: **capitals, digits, few signs only** (table in `plate.cpp:7`), no umlauts, no lower case |
| `grille x y r` | loudspeaker, in *atlas pixels*, not mm |
| `face x y w h z mat` | flat piece of the plate; mat 42 shows the art |
| `block x y w h z0 z1 mat top` | box on the plate with a small bevel (7 % of the size, at most 1.2 mm); top 42 = painted |
| `button x y w h z "a" "b" "label" "lamp" ts ls #a #b #rim #face frame` | `lamp` = a `lampcell` name or "" |
| `lamp name x y w h z`, `screen x y w h u0 v0 u1 v1 z` | lit field / display, u v in pixels of the 2048x1024 panel texture |
| `cylinder x y r0 r1 z0 z1 mat seg cap x1 y1` | (x1 y1 = upper centre) |
| `knob x y r z angle mat flags W L markmat` | flags 1 fluted, 2 pointer, 4 grip; 36 or 48 segments fixed |
| `toggle BASEPART x y pos L r wide stick` | base goes to BASEPART, lever to the current mesh |

Functions, do not touch: `eye`, `hot NAME x y z r`, `pivot NAME p axis`, `lampcell NAME x y`, `move`, `curve`, `pane` (4 points right side, mirrored; rain only), `wiper`.

`[shape]` (options are `key=value`, rows on following lines, `both`/`end` do mirror; parser `models.cpp` `Shaper::run`): `hull`, `bulge`, `skin`, `foils`, `wingtip`, `tube`, `lathe`, `rings`, `loft`, `box`, `rbox round=`, `quad uv=`, `wheel`, `fan`, `prop`, `spoilers`, `door`, `uvxy`, `hinge`, `wing`, `fin`. Common options: `at=x,y,z`, `seg=` (max 256; default hull 56, bulge 28, lathe/rings 32, **tube 8**), `crease=` (default .45), `caps=1|2|3` (tube: 0/1), `open=1`. Undocumented: `rings floor=`, `hull soft=`, `lathe chevron=`, `skin thin= nose=`, `foils upright= nose=`, `hinge top=`, `tube asp=`, `bulge round= box= n=`. No `sq`, no `quaduv` there.

**Materials for interiors** (`ac.frag`, `main()`; albedo linear, ro = roughness). All procedural, plain colours:

| Mat | Look | Mat | Look |
|---|---|---|---|
| 3 | black plastic .035, ro .55 | 44 | dark grey plastic, noise, ro .62 |
| 4 | metal .62, ro .32 | 45 | white plastic, glows a little with `integ` |
| 7 | light grey .33 ro .85 | 46 | smooth plastic, colour `[paint] plasticcolour` or blue-grey, ro .38 |
| 8 / 21 | panel texture (lit by itself); 21 = fixed cut-out (Cessna) | 47 | blue fabric |
| 9 | glareshield felt, almost black, ro .95 | 48 | sheepskin with bumped normals |
| 10 | dark blue-grey ro .9 | 49 | carpet |
| 11 | black, yellow where u > .88 | 50 | light lining .33 ro .72 (walls, ceilings) |
| 12 13 14 | lamps red green white, glow at night | 51 | beige fabric |
| 18 | red plastic | 52 | dark lining, ro .58 |
| 19 | grey .13 | 63 / 64 | varnished wood / leather (**not** treated as cabin, see 3) |
| 22 / 43 | display / lamp field, emissive | 61 / 66 | canopy glass (invisible from inside) / HUD glass (only part `hud...`) |
| 40 / 41 | panel paint, colour `[paint] panelcolour` / door grey | 42 | art atlas |

New materials need a shader patch (section 3). Free numbers: 23-29, 53-59, 67+ (59 and below 60 count as cabin, 60+ do not).

## 2. Normals and smoothing

- `quad tri box block face button` and `Plate::tog/knob` tops: one flat normal per face (`meshbuilder.cpp:4-5`, `box` line 23). **There is no welding or crease facility between separate statements.** The A320/747 shell (walls, posts, ceiling, mat 50) is made of single quads (`../quellcode/js/cockpit320.js:173-215`, function `shell320`, German comments explain every part): every fold you see there is a real flat facet.
- `MB::loft` (`meshbuilder.cpp:6`): smooth. Vertex normal = sum of the neighbouring face normals (not weighted by area) whose dot product with this face is above `crease`. So `crease` is a **cosine**: .45 = smooth up to 63 degrees, .2 = up to 78, .8 = up to 37, .9 = up to 26. Only inside one loft: two lofts or a loft and its cap that meet show an edge. At an open border the normal is that of the last face only.
- `tube` = loft of circles; kinks in its path are mitred, so with few path points the *outline* stays polygonal although the shading is smooth. `u` flips from the z to the x axis where the path gets steeper than .8 along z, which can twist a bend **(from reading, not seen)**.
- The pixel shader turns the normal to the side of the eye using `dFdx/dFdy` (`if(dot(N,fn)<0.) N=-N`), so either winding is fine and everything is double-sided; but the three normals of one triangle must point to the same side.
- What controls counts: `seg`, K and R of a loft, number of points of a tube. `step= curve=cubic` exist only for `hull` in `[shape]`. The `quality` argument (0 low, 1 medium, 2 high; `Renderer::qi`, menu "Grafik") reaches `buildCockpit` but today only halves the art atlas at 0. **This is the ready hook for a detail setting**: `buildPlane(p, qi)` in `renderer_init.cpp:64`.

Cheapest general fixes, best first:
1. Model: replace runs of `quad` by one `loft` (flag 4, crease .2) with 5 or more rows across each fold and radii of 20 to 60 mm; use `rbox`/`block` instead of `box` where the edge is seen from close; more path points on bows (canopy bows have 14 to 20 points for a half circle: use 60) and seg 24 to 32 for anything thicker than 2 cm.
2. Code: a pass after `buildCockpit` that welds equal positions inside a part + material and averages normals below about 35 to 40 degrees, area-weighted, flipping neighbours to the same side first. Removes shading facets everywhere at no triangle cost, but not polygonal outlines, and it would soften real edges of shallow bevels. Not implemented or tested.
3. Code: raise `seg` in `tube`/`cylinder` by radius when quality >= 1 (156 A320 and 36 747 cylinders have 8 and 14 sides; 747: 175 tubes with 8).

## 3. Light

**Program:** `P_ac` = `VS_AC`/`FS_AC` (readable: `S/shaders/ac.*`), shadow pass `P_acD` = `VS_AC`/`FS_ACD`. The cockpit is one picture of its own: `renderer.cpp:178` clears `fMS`, draws **all parts of the plane** (outside and inside) with near/far from `[view]`, resolves to `ac_`; `P_comp` puts it over the world by alpha. Any hole in the shell therefore shows the landscape.
`uAcP.x`: 0 own plane outside, -1 other planes, 1 small cockpit, 2 airliner cockpit (`inV`, `renderer.cpp:133`: jet and not `dials`/`fighter`; Concorde `liner` counts as airliner). `in0` = inside.

**Sun:** one shadow map `uShTexA` for the whole plane, `shadowMat(lt.dir, aRel, shE, shE*1.7)`, `shE` = `[view] shadow` (`renderer.cpp:136`, drawn in :152). 2,048 points (1,024 at low quality). `shA(rel, r)` takes 12 samples in a disc of `.0009` of the map; depth bias `.0006`, plus `glPolygonOffset(1.5, 2)`:

| Plane | shadow | cm per point | blur radius | constant bias |
|---|---|---|---|---|
| b748 | 46 | 4.5 | 8.3 cm | 9.4 cm |
| concorde | 38 | 3.7 | 6.8 cm | 7.8 cm |
| a320 | 24 | 2.3 | 4.3 cm | 4.9 cm |
| ef2000 | 13 | 1.3 | 2.3 cm | 2.7 cm |
| me262 | 10 | 1.0 | 1.8 cm | 2.0 cm |
| c172 | 7 | .7 | 1.3 cm | 1.4 cm |
| bu131 | 6 | .6 | 1.1 cm | 1.2 cm |

**Why light leaks today** (1-3 proved with pictures):
1. *Bias and blur.* Anything closer than the table's bias behind its occluder is lit: strips along wall/floor joints, the bright triangles beside the A320/747 overhead panel (`a320_lowsun_up`: the lining is 5 cm behind the outer sheet), glow round the instrument board. The slope part of the polygon offset multiplies this on surfaces that graze the sun. Saw-tooth shadow edges (`me262_down`) are the coarse points.
2. *The hull throws no shadow into the cockpit.* `FS_ACD` with `uIn`: discards material 0 for -1.03 < z < 2.3 (Cessna cabin) and **material 30 for z < -12.4** (hard-coded; on the 747 and Concorde that is everything ahead of the wing). Reason: windscreens are only *painted* on the hull, a complete hull would make the cockpit black. So only cockpit geometry stops the sun: every gap or missing wall in it is a leak. Same discards in the visible pass: `FS_AC` m==0 between the two `cabin` numbers, m==30 for z < `[paint] nose` first number (A320 -12.4, 747 -28, Concorde -24.35).
3. *Real gaps*: see section 9 (747 console/wall, Cessna roof/windscreen, A320 floor below the panel, hull not closed there).
4. *Ambient has no occlusion at all*: `amb(N)` times factor. Every inner surface gets the full sky whether it is under a seat or not. Only crude gradients for `cab` surfaces exist.
5. *`cab` test*: airliner: z < -12.5 and m != 30; small: m not 0,1,2, m < 60, z > `cabin` first number + .03, |x| < .62. Materials 60-64 (hull inside, wood, leather) and anything outside |x| .62 are therefore lit like outdoors (bright rims and floors, reflections of the sky at full strength).
6. *Sun rays of the lens* (`FS_FINAL(1)`: `c+=ry/16.*uSC.rgb*mix(1.,.45,ck)`, `ck` = cockpit pixel): light shafts are added to cockpit walls at 45 %. This is the orange vertical band over the side wall in `a320_lowsun_left` and `b748_lowsun_left`. Lower .45 to about .05 **(value untested)**. `glare()` also keeps part of itself on cockpit pixels.
Single-sided walls are not a cause: nothing is culled in either pass.
`sunV` (`Renderer::sunVis`) is one number for the whole plane (mountains, clouds).

**Tested fix for 1:** inside, a box of 4 m round the eye with the old depth, and a bias that scales with the box: `S/shadow_experiment.patch` (2 lines). Compare `S/experiment_shots/*_BASE.png` and `*_EXP.png`: shadows sharp, saw teeth gone, overhead triangle almost gone, floor joint of the Cessna and glow in the Concorde gone. It then shows real slits in the 747 wall (thin sun lines) which must be closed in the model, and the A320 floor strip below the panel stays (missing wall, cause 2). Open points before it can go in: the terrain and other shaders use the same map for the shadow of the plane on the ground (`shA(vRel,.028)`, `shB`), which now ends 4 m from the eye, and wings beyond 4 m lose their own shadows. A second map needs a texture unit (`program.cpp:4 UNITS`; browser: 16 per shader stage, 32 in all, crowded).

**Other light:** `amb` of `[view]`= `uAcP.w` (.62 to .74). `cab` ambient is made grey-warm, x3.0 (airliner) or x2.1, brighter for normals that look to the front/up. Then height gradients written for the A320 cockpit; `[paint] cabin a b y z`: a b = z range of the hidden hull (small planes), y z = shift to the A320's place. **The 747 has no `cabin` line: with y = 3.9 all these gradients are off and the flood light (`uCk.y`, needs vL.y < 1.02 without shift) never shines there; that is why `b748_night` is black except lettering.** The line `cabin -99 -99 -2.69 16.14` in its `[paint]` cures the gradients (**tested**, floor and pedestal become properly dark: `S/experiment_shots/b748_cabin_line_before_after.png`); at night nothing changes, because the flood term uses `vL` without the shift and needs a shader change.
Night: `uCk` (`beginAc`, `renderer.cpp:86`) = `integ` lettering, `flood`, `dome` lights: no position, no shadow. Displays: `panelLight`.

**Changing a shader:** the text lives in `../quellcode/js/shaders.js` (untouchable). Patches are applied in memory: `tools/patches.js` (general), required from it `tools/patches_planes.js` (planes, `P(needle, replacement)`), `tools/patches_real.js`. A patch is `[needle, replacement]`; the needle must occur exactly once in the text *as left by the patches before it*, otherwise the build stops with "patch for ... does not fit". Append at the end of the function in `patches_planes.js`. `make linux` runs `tools/pack_shaders.js` (rule `build/gen/shaders_gen.h`) because it depends on these files, then recompiles; comments are stripped, `#ifdef` works, GLSL must also be valid for WebGL 2 (`#ifdef GL_ES`). New uniforms: `u4(u["uName"], ...)` in `beginAc`. `[paint]` numbers arrive as `uG[0..75]` (names: `PN` in `plane.cpp:44`; 75 is free, `NUG`). Check: `xvfb-run -a build/linux/flugsimulator --check` (3 s, compiles all 48 programs).

## 4. Where each plane comes from

Regenerated in a copy and compared byte by byte:

| Plane | Source of `[shape]` | Source of `[cockpit]` | Command (in nativ/) | Result |
|---|---|---|---|---|
| bu131 | `tools/shape_bu131.py` | same file, from line 82 | `python3 tools/shape_bu131.py flugzeuge/bu131.flugzeug` | identical |
| me262 | `tools/shape_me262.py` | same file, from line 82 | `python3 tools/shape_me262.py flugzeuge/me262.flugzeug` | identical |
| ef2000 | `tools/shape_ef2000.py` | `tools/cockpit_ef2000.py` (exec'd) | `python3 tools/shape_ef2000.py flugzeuge/ef2000.flugzeug` | identical |
| concorde | `tools/shape_concorde.py` | `tools/cockpit_concorde.py` (exec'd) | `python3 tools/shape_concorde.py flugzeuge/concorde.flugzeug` | identical |
| b748 | the `.flugzeug` file (once `tools/shape_b748.py`) | the file (once `tools/cockpit_b748.js`, uses the A320 kit) | do **not** regenerate | shape, move, cockpit identical after `fms_keys.py`; **physics would be lost** (5 blocks differ, edited by hand) |
| a320, c172 | the `.flugzeug` file | the file (once `tools/make_planes.js` from the original) | do **not** regenerate | shape, move, cockpit identical after `fms_keys.py`; `[paint]` and `flare` would be lost |

The first four: change the Python script (helpers `tools/plane_kit.py`: `Hull`, `Opening`, `Panel`, `c_loft c_tube c_box c_rbox c_quad`, `tube loft slab quad` for `[shape]`), text and numbers up to `[crash]` in `tools/head_<plane>.txt`, then run the command and commit both. The other three: edit the text file, or write a script that replaces blocks between comment marks. Nice names of the A320 parts: read the comments in `../quellcode/js/cockpit320.js`; the 747: `tools/cockpit_b748.js`. The 747 cockpit = A320 coordinates moved to the upper deck (eye (-.55, 1.24, -14.02) -> (-.55, 3.93, -30.16)).
`tools/fms_keys.py flugzeuge` adds click zones, changes nothing today (checked).

**Side effect:** plane files, `cockpits.cpp`, `meshbuilder.cpp`, `models.*`, `plane.*` are part of the fingerprint of `../server/traffic.wasm`: after any change `make server-check` fails and so does the CI (`.github/workflows/release.yml`). It needs `make server` (clang with wasi-libc, not installed here; Ubuntu packages `wasi-libc libc++-18-dev-wasm32 libclang-rt-18-dev-wasm32`; first is offered by apt, build untested). Do it once at the end.

## 5. Cockpit and outside

- Inside view: parts of `[move]` **and** `[cockpit]` are drawn (`planeParts(p, ac, true)`), outside view only those of `[move]`. A `?`/`!` in a move line hides a part by a channel; there is no channel for "camera is inside". What separates: the section (`Move::inside`), and the material discards above; material 61 (canopy glass) is skipped inside; `prop` is skipped inside above 450 rpm; parts called `flm`/`hud` are drawn as light on top.
- So from outside **nothing of `[cockpit]` is ever visible**. Cessna, A320, 747, Concorde have painted dark windows on a closed hull (m 0 and 30: `uG[0..12]`, `uG[48..57]`). Bü 131, Me 262, Eurofighter have real openings; what is seen there (tub, seat, second panel, rim, bows, glass) lies in `[shape]` part `body` and is seen from inside as well. A change of their seat or tub must therefore be good from both sides.
- See-through passenger windows need: discard inside the window outline in `FS_AC` m==30 (`uG[0..5]`: function already computes `w` and `d` there), the same in `FS_ACD` (else the cabin stays dark), and an inner shell + seats in `[shape]` (hull is one skin; behind it you would see the far skin's inside, lit wrongly). The other planes in the air (`drawOthers`) use the same shader.

## 6. Pictures

`--shot` cannot show a cockpit (fixed outside views). Use **`--fly`**; `S/shot.sh` wraps it:

`S/shot.sh out.png type=1 hour=19.5 lx=-1.25 ly=-.15`

- `type=` 0 c172, 1 a320, 2 b748, 3 bu131, 4 me262, 5 ef2000, 6 concorde. `plane=<file>` imports a file at runtime, no rebuild needed; keep `type=` of the same plane.
- `cam=` 0 cockpit, 1 chase, 2 orbit, 3 fly-by, 5 tower.
- `lx` radians, **plus = left**, game allows +-2.6; `ly` radians, plus = up, +-1.3 (6.5 degrees down are added). `zoom=` 0..1 closer (fov 64 -> 28 degrees), negative wider.
- `scen=2` in the air (heading 15), 1 final, 0 runway, 8 parked. `wx=0` clear (fastest) .. 6. `press=KeyL,...` keys, `flaps`: use `press=KeyF`.
- Sun (heading 15 in scen 2): `hour=13` sun 58 degrees high, behind right; `hour=19.5` 9 degrees high, exactly from the left; `hour=7` 10 degrees high from the right (azimuth 77); 20.5 below the horizon; `hour=23` night.
- One process = one picture. Time per picture, machine otherwise idle: 960x540 clouds q=1 21 s; **`wx=0` 11 s**; `q=0` 10 s (but coarser shadow map: not for judging); 480x270 12 s. 8 s are start-up. With other jobs running 30 to 60 s. The default of `--fly`, `secs=3`, draws 180 frames: always give `secs=.01` (1 frame).
- Memory about 1.1 GB per process. At most 2 at a time per job, 4 cores for all.

## 7. Triangles (now, `meshinfo.sh`)

| Plane | outside | cockpit | click zones |
|---|---|---|---|
| c172 | 18,022 | 113,212 | 16 |
| a320 | 36,760 | 171,746 | 116 |
| b748 | 90,466 | 158,446 | 135 |
| bu131 | 26,423 | 12,668 | 3 |
| me262 | 26,488 | 23,764 | 5 |
| ef2000 | 36,537 | 36,856 | 21 |
| concorde | 57,420 | 135,532 | 27 |

`--load` prints only the sum. The cockpit is drawn twice per frame (shadow, picture). Most triangles sit in tiny black knobs (m3) and `rbox`, not in the shell. Everything is also packed as text in the program: file size counts, prefer one loft with exact points over many small statements.

## 8. Tests (Linux, times measured on the busy machine)

| Command | Time | Guards | Hurt by looks? |
|---|---|---|---|
| `build/linux/flugsimulator --load flugzeuge/*.flugzeug` (no screen needed) | 3 s | files parse, build, fly 10 s | no |
| `S/functest.sh <plane> <new file>` | 1.5 min | control lines, click places in 3 looks, every switch action (`--fly hot=1`) against git HEAD | no; a moved `hot` is found (checked) |
| `xvfb-run -a <bin> --check` | 3 s | shaders compile | no |
| `... --apkeys` / `--rates` / `--reg` | 31 / 56 / 22 s | autopilot keys, rates, landings | no |
| `make perf && build/perf` | 16 + 23 s | physics: "0 of 157 outside the tolerance" | no |
| `make route && build/route 1` | 20 + 19 s | flight computer | no |
| `make server-check` | 1 s | fingerprint | **yes, always fails after a change of a plane file** (section 4) |
| `make tests` (needs macOS paths; by hand: `--dump d; node tests/reference.js .. d; --selftest d; node tests/compare.js d`) | 40 s | numbers against the original, also cockpit sums of c172 and a320 | yes. **Already broken at HEAD: 539 problems**, because two click zones were added to the Cessna. No use here |

Modeller, per change: `--load`, look at own pictures (12 views), `functest.sh`. If C++ or shaders changed also `--check`, `--reg`, `--apkeys`. Look at the plane from outside too (`cam=2`) when `[shape]` changed.
A new worktree needs a full `make -j4 linux` (about 2.5 minutes of CPU).

## 9. Defects seen in the baseline

General: no contact shadows (seats, knobs, panels float), walls one flat colour without joints, rivets, screws, piping; no windscreen glass at all (no reflection, no tint, no edge); harness straps are loose black bars; night is nearly black apart from texts.

**c172** `up`: the underside of the wing (m1, bright green-white patch, upper right) comes through the ceiling (ceiling only 1 cm below the wing at x -.18 and lower behind); thin line of sky between windscreen frame and ceiling between the two sun visors, also in `lowsun_up`; ceiling and left roof corner are two or three flat facets. `fwd`/`left`: windscreen posts and sills flat boards with razor edges; ledge ends in a step at the left end of the glareshield. `right`: door is one flat board, handle, winder and loudspeaker are flat black shapes, dark seam line. `lowsun_down`: sunlit strip along the left wall/floor joint. `left`/`right`: wing strut is a blunt open box that ends below the wing. `behind`: post with a loose black belt in the view, rear shelf empty.
**a320** `left`, `behind`, `up`: side wall, posts and ceiling are flat quads, visible folds at every corner (vertical crease under the window post, star of facets at the rear ceiling corner); triangular bright gussets left and right of the overhead panel, sunlit in `lowsun_up` (leak); overhead panel is a plain slab. `right`: harness straps stand off the seat; tray table boards; side console a plain box. `down`: floor bright under the right half of the panel and in low sun a lit strip along the whole panel foot (leak, no wall there); pedals barely visible, no foot well. `lowsun_left`: orange ray band across the wall. `behind`: back wall blank, second seat pad a dark board. `fwd`: left end of the glareshield is a cut-off sausage with a visible open end (x 0-20, y 440).
**b748** as the A320, plus: `left`, `right`, `behind`: **open gap between side console and wall, landscape visible** (x 80-200, y 510 in `left`; beside the grey bag in `right`); `fwd`: left lower side wall is a big pale empty surface that cuts into the panel, a spike sticks out below the glareshield end; whole cockpit too bright and even low down (no gradients, see 3); wall behind the seat is a cut-out board with rows of dots; `night` black.
**concorde** `fwd`, `left`, `right`: window posts are bent pipes of 5 to 8 straight pieces with visible kinks (also the bow of the visor and its white frame); posts are bare rods, no frames, glass or sealing; coarse dotted shadow pattern on console and on the end of the instrument board; `down`: white-grey blotches of sun on the floor (blur of the shadow map); underside of panel open, no foot well; `up`: joint of posts and overhead panel is a knot of tubes that miss each other; overhead panel has a pale plain side; `behind`: wall/ceiling two shades with a hard line, plain bulkhead arch.
**bu131** `fwd`: leather rim of the cockpit is a polygon, open black slit between panel top and rim (x 440-520, y 360), gap right of the rim at (620, 395); windscreen frame of straight rods with no glass seen; wing centre section boxy with a bright edge. `down`: side walls flat cloth, tubes black, levers on two floating black boards, seat a flat square, no harness, no cables. `behind`: headrest and turtle deck visibly faceted (about 12 pieces). 
**me262** `down`: **the wing skin (m60, pale blue) runs through the cockpit as a floor above the seat**; only a brown bow-tie of the seat cushion comes out of it (`pick.py` proves m60 at y -.266, cushion at -.273, real floor -.445). Saw-tooth sun edges on both consoles. `fwd`: canopy bow is a polygon of about 14 pieces, two more posts are plain rods, no armoured glass; hood over the panel has a corner on both sides. `behind`: seat back is a plain dark board with a brown rectangle. Rims are green pipes.
**ef2000** `fwd`, `behind`, `left`: canopy bow is a polygon of about 16 pieces, rear bow too; bows are bare pipes, pointed where they meet in the side views; HUD glass has only two wires. `down`: slit between right console and side wall shows a bright blue surface below; seat is a flat carpet slab without cushions, harness, sides; right side wall white hull edge without lining; floor almost empty; consoles hold sparse keys on blank plates.
Not looked at: other sun directions, rain, night with dome light, extreme head angles, real graphics cards.
