# See-through windows of the airliners: how it works today, and a design

State: repo at 44006a3, read only. Paths relative to `nativ/`. "PP" = `tools/patches_planes.js`. Lines are very long: use `grep -o`/`cut`.
Marks: [C] read in the code or measured with a tool, [E] estimate, [U] unverified. **Nothing of the new design has been prototyped or rendered.**
Helpers in the scratchpad `<work>/`: `dumpsh.js` (writes the final patched GLSL of all programs to `sh/*.vert|frag`; `sh/ac.frag` is the one to read), `tool/m.cpp` + `tool/m` (triangle counts, hull half widths, cockpit against hull), `shot_win.sh <name> key=value..` (renders a PNG into `baseline_win/`).

## 1. Today's windows

**All windows are paint. There is no hole, no glass and no interior.** [C]

### 1.1 Where the shader comes from
- Program `ac` = `VS_AC` + `FS_AC` (`../quellcode/js/shaders.js:463, 465`), depth-only program `acD` = `VS_AC` + `FS_ACD` (`shaders.js:417`). The original hull branch is `shaders.js:520`.
- `tools/patches.js` exports `apply(name, text)`: a list `R['shaders.js']` of `[needle, replacement]` or `[function]`, applied in order, in memory. **Every needle must occur exactly once in the text as it stands after all earlier patches**, otherwise the build throws `patch for .. does not fit`. Order: patches.js body, `patches_planes.js` (required at patches.js:204), rest of patches.js, `patches_real.js` (:275).
- `make` rule `build/gen/shaders_gen.h` (Makefile:18) runs `tools/pack_shaders.js`: strips `//` comments and `precision` lines, stores each line once, packs. Dependencies are listed there, a **new patch file must be added to that rule and to the `require` chain**.
- The list of programs is matched by regex in the *original* renderer.js. A new program needs an entry in `programs` of patches.js:3 (before the push at :276; the last six must stay last because `gfx.cpp:6` and `renderer_init.cpp:14` compile only `i < P_terrR` at the start). It becomes `P_<name>` in the enum. The new source text (`const VS_X`, `const FS_X`) is appended by a patch, as `FS_HEAT` or `VS_WAKE` are. Start it with `GL_HEAD`: the first line must be `#version 300 es`, the packer checks that.
- One GLSL text serves everything: `core/program.cpp:5` puts `GLSL_HEAD` in front (`core/gl.h:19` `#version 300 es` for the web, `:21` `#version 410 core` natively). Differences go into `#ifdef GL_ES`. New sampler names must be entered in `UNITS` (`program.cpp:4`) or the program stops with "unbekannte Textur".
- Check after a change: `make linux && build/linux/flugsimulator --check` (compiles all programs), the same with `make web` and `node tests/web.js`.

So a change is authored as: new `P('needle','replacement')` near the end of `patches_planes.js`, where the needle is a piece of the text *after* the older patches (take it from `sh/ac.frag`), or by editing the replacement text in PP directly, since those patches are ours. Never touch quellcode/.

### 1.2 Numbers from the plane file
`[paint]` names go to `uG[row]` (`uniform vec4 uG[76]`) through `PN`, `core/plane.cpp:37-43`, `NUG` in `plane.h`; set in `Renderer::beginAc` (`renderer.cpp:88`). An unknown name in `[paint]` is an error (`plane.cpp:66`), **an unknown section is silently ignored** (`plane.cpp:15-23`). Rows used here:

| Statement | uG | Values |
|---|---|---|
| `windows` | 0 | pitch, height y of the middle, half width, half height |
| `windowrow` | 1 | z from, z to, corner radius |
| `upperwindows` | 2 | y, z from, z to, 1 = on (same pitch and size) |
| `doors` | 3 | half width, half height, y of the middle, y of the door window |
| `doorz`, `doorz2` | 4, 5 | six door z, then (5.z, 5.w) = z and y of the upper-deck door; unused = 10000 |
| `tailband`, `stripe`, `titlebox`, `regbox` | 6 to 9 | bands and lettering |
| `cockpit` | 10 | windscreen only in front of z, pivot z for the angle, lower y, upper y |
| `panes1`, `panes2` | 11, 12 | pane limits as angles `atan(|x|, -(z-pivot))`; 12.zw slope of the edges |
| `nose` | 13 | hull discarded in front of z when sitting inside; radome edge |

### 1.3 The paint code (material 30)
- `sh/ac.frag:107-114`; authored in PP:34-41 over shaders.js:520.
- Windows, PP:35-36 (`sh:109`). Runs only where `abs(n0.x)>.35`. For both rows: cell `floor(z/pitch)`, centre `cz=(floor+.5)*pitch` (**grid anchored at z=0, not at the row's start**). Skipped (`gap`) if `|cz-doorz| < doorHalf+halfWidth+.12`. `d` = signed distance to a rounded rectangle in (z,y). `aa=.004+length(fwidth(vL))*.5`, coverage `w=smoothstep(aa,-aa,d)`. Fade for small pictures: `bl=min(1,.18/(2*aa))`, then the row blends to a uniform 30 % grey strip. Colour `vec3(.02,.025,.03)`, roughness .1. Frame line `abs(d-.035)-.006`.
- Night: `em += vec3(1,.80,.52)*w*uNight*.05*step(.25,hash)`, `hash=fract(sin(floor(z/pitch)*12.98+side)*4375.)`: one window in four is dark. At the row's start and end a window can be cut (A320 aft, 747 upper deck front, Concorde aft).
- Doors PP:37 (`sh:110`): outline `abs(d)-.010`, small dark window .09 x .13, never lit.
- Windscreen from outside PP:40 (`sh:113`): three panes per side in (angle, y), near black `vec3(.012,.016,.02)`, roughness .05, coat 2.4. **Opaque.** In the baseline only reflections are visible on it.
- `paintF` PP:9-11 (`sh:59-61`) repeats the windows in simple form for the ray traced self-reflections (engine, wing). It needs no change and keeps showing painted windows, which are lit at night.

### 1.4 Other materials
- 60/62 painted skin (PP:54-65): **no windows at all**. Concorde's hull is material 30 too; only nose, wings and nacelles are 60/62.
- 61 canopy glass (PP:66, `sh:138`): opaque colour, but `COVER(1,.3)` covers one of four samples. Discarded when inside. Not in the depth pass. No sorting needed, but noisy steps of 25 %, solid without MSAA. Concorde's visor glass uses it.
- `COVER(n,k)` PP:74-78: natively `gl_SampleMask[0]=n`, on the web `o.a=k` with `GL_SAMPLE_ALPHA_TO_COVERAGE` (`Renderer::glass`, `renderer.h:31`, on for pass 0 with `inside<=.5`).
- Wreck: with `uAcP.w<1` the shader paints the inside of a material-30 skin with ribs (`sh:157`).

## 2. Render pipeline (`core/renderer.cpp`, `Renderer::render` from :131)

| # | Pass | Line | Notes for windows |
|---|---|---|---|
| 1 | own shadow map `fSA`, 1 map over +-`[view] shadow` m, `acD` | 152 | hull is a closed shell. Texel: A320 2.3 cm, 747 4.5 cm, Concorde 3.7 cm (2048), and the filter radius .0014 is 7 / 13 / 11 cm: **windows would be mush in this map** |
| 2 | world cascades, `drawOthers(S,2,..)` | 153 | |
| 3 | reflection cube `drawEnv` | 116, 156 | contains the world, not the plane |
| 4 | **own plane `drawAc`** into `fMS` (RGBA16F, MSAA 2/4/4 by quality, depth 32F), `GL_LEQUAL`, no blend, **no culling** (both sides of the hull are drawn) | 160 | **drawn first, before ground and sky** |
| 5 | parked planes `props`, others `drawOthers`, houses, cars, ground, trees | 162-164 | |
| 6 | sky at far depth | 166 | |
| 7 | blended things: others' prop discs and flames, light points, own `drawDisc`, `drawGlow` (GL_ONE, ONE_MINUS_SRC_ALPHA, depth write off) | 167-170 | **the place for window glass** |
| 8 | resolve, then if `hiBox` is on: `drawHi` draws the plane alone up to 2x finer into its own MSAA target on alpha 0, `P_hi` pastes it, then its depth with `acD` pass 3 | 172, 78-84 | from 2.3 x `size` on: A320 94 m, 747 175 m, Concorde 142 m |
| 9 | clouds, trails (use resolved depth) | 175 | |
| 10 | cockpit with its own near/far into cleared `fMS`, `inV`=2 for airliners | 178 | |
| 11 | composition, bloom, sun glare, tone curve | 181 ff | the sun's glare tests resolved depth around the sun (`FS_EYE`) |

- There is no transparent pass with sorting. Existing "glass": 61 by coverage, 66 (head-up display) and 65 (flame) by `seeThrough()` names + `drawGlow`, 20 by `drawDisc`.
- A discarded window pixel leaves colour and depth free, so ground and sky drawn later fill it: **no sorting is needed for the hole itself.** In `drawHi` it leaves alpha 0 and `P_hi` pastes the world. [C from code]
- `ac.frag` writes `gl_SampleMask` and uses discard, so there is no early depth test for it: hidden cabin surfaces drawn with it would cost full shading.
- **AI, multiplayer and parked planes use the same meshes and the same shader** (`drawOthers` :107-113 with `uAcP.x=-1`, `props` :229). The only "LOD": below 70 px three kinds of small parts are left out, below .7 px nothing is drawn. Other players' planes can be custom planes.
- Materials/discard inside: `if(in0&&vL.z<uG[13].x) discard`.

**Break-up** (`core/crash.cpp:4-9, 29-31`): on a crash the triangles of all parts from `planeParts(..., false)` that have a CPU copy (`TypeGfx::cpu`, `renderer_init.cpp:65`; parts in `m.skip` have none) are put into pieces by centroid (`take`, first match; jag is a function of position). Physics of the pieces uses only the boxes and masses in `[crash]`; triangles matter only for "does the piece have any" (`p.has`). New interior triangles in `parts` would be sorted to `mid *` / `nose *` etc. and fly along, plus one more VBO copy. **If the cabin is not in `parts`, the crash is bit for bit unchanged** and the wreck shows the painted windows.

## 3. Hull mesh and the options

`hull` in `models.cpp:46-48`: rows, `curve=cubic`, `step=` (a `step=a,b,z0,z1` uses b in the middle), `seg=` points, `hullRing` -> `MB::loft` (`meshbuilder.cpp:6`), smooth normals outwards, u = -9 mark. A320 step .8 / seg 56, 747 1.1 / 72, Concorde .5 / 64. Material-30 triangles: 15,348 / 29,376 / 21,504. Whole outside: 36,760 / 90,466 / 57,420. Cockpit: 171,746 / 158,446 / 135,532. [C, tool/m]

| | (a) real holes in the mesh | **(b) discard in the hull shader + separate cabin mesh** | (c) only alpha to coverage |
|---|---|---|---|
| Edge quality | best, true geometry MSAA | as good as the 4 samples if done by sample mask (below); hard pixels if plain `discard` | same as (b): it is the edge method of (b) on the web |
| Hull mesh | band between the rows has to be rebuilt; T-junctions to the old rings mean cracks (light dots) unless the band is stitched | unchanged | unchanged |
| Shadow map | holes appear by themselves, but blurred to nothing and a possible leak into the cockpit | unchanged = no leak possible | unchanged |
| `hull1..6` reflections | none | none | none |
| Triangles | +20 to 60 per window | 0 for the hull | 0 |
| Distance | needs plugs or a second mesh | one factor in the shader, painted look comes back exactly | dithered |
| Crash | centroids shift, jagged edges differ slightly | none | none |
| Risk | high | **low to medium** | as the only means: 25 % steps, grey windows |

**Take (b), with (c) as its edge method on the web.** The cabin lining is real geometry with real holes, because it is new and separate anyway.

**Cockpit view:** the same hull mesh is drawn around the pilot, cut in front of `nose`. The cabin must not be drawn there and see-through must be off (`uWin=0`): then the cockpit picture stays pixel-identical and no sun can come in from behind. The bulkhead behind the pilot exists in all three (projected area of the rear 40 cm: A320 9.8 m2, 747 12.6, Concorde 7.5, which is about the whole cross-section; exact tightness [U], belongs to the cockpit team).
**Side finding [C]:** `FS_ACD` still has the A320's numbers written in: `if(uIn>.5&&vM>29.5&&vM<30.5&&vL.z<-12.4) discard`. In the 747 (`nose -28`) and Concorde (`-24.35`) the hull between the cockpit and z=-12.4 therefore casts no shadow while sitting inside. If light leaks from behind or above into those cockpits, this is a likely cause. Fix: pass `uG[13].x` as a uniform to `acD`.

## 4. Recommended design

### 4.1 Overview
1. Uniform `uWin` in `ac`, default 0 = exactly today's picture. `uWin.x` = see-through strength of this plane in this pass, `uWin.y` = number of samples (`msN`).
2. Hull shader: where `uWin.x>0`, the window's coverage becomes a hole.
3. New program `cab` (`VS_AC` + new `FS_CAB`), cheap, without discard or sample mask: draws the cabin mesh right **after** the hull. Early depth rejects everything behind the skin, so only window pixels cost anything.
4. New blended draw `drawPanes` at step 7 (and inside `drawHi` next to `drawGlow`): window glass.
5. All of it only in pass 0, `inside<=.5`, not for wrecks.

### 4.2 Hull hole
In PP:35 after `w` and `bl` are known:
```
bool blind = hash < mix(.10,.25,uNight);            // shade down: light grey panel instead of a hole
float K = uWin.x * smoothstep(1.2,2.4, uG[0].z/aa);  // window width in pixels, also for grazing views
hole = max(hole, blind ? 0. : w*step(.001,K));
```
At the end of the branch: `hole>.99` -> `discard`; otherwise a mask with `round((1-hole)*samples)` bits. Better, natively: bit i set if `d + dFdx(d)*ox[i] + dFdy(d)*oy[i] > 0` with the usual 4x pattern; if a driver uses other places the number of samples is still about right. Web: `o.a=1-hole` through the existing `COVER`. Details:
- compute the derivatives before any branch that depends on the pixel; `d` is continuous across cells, `floor(z/pitch)` is not, so never differentiate the cell number.
- the painted colour must be mixed out by the *painted* share only, otherwise dark fringes appear around the holes.
- keep the frame line and the row ends. A cut window at a row's end becomes a cut hole: skip cells that do not fit completely in the *hole* rule and leave them painted (or correct `windowrow` in the files by some cm; that changes the painted look a little).
- door windows stay painted (they are lit by nothing today). Optional later.
- `paintF` stays.

### 4.3 Night and the shades
Today a quarter of the windows is dark at night. A room cannot have single dark windows, so these must be pulled shades: same hash and same `side` as above, so exactly the same windows stay dark at night. By day today's painted windows are all equally dark; with 25 % shades on each side only 56 % of the pairs would be open. Hence the proposal of 10 % by day, 25 % at night (moves with dusk, nobody sees the change). **Decision for the coordinator.** The hash gives A320 32/30 lit of 43 per side, 747 main 79/76 of 102, upper 25/28 of 30, Concorde 42/40 of 53.

### 4.4 Cabin mesh
Do **not** put it into `Model::parts`. Add `MB cabin, panes` to `Model` and `GMesh cabin, panes` to `TypeGfx`, drawn directly by a new `Renderer::drawCabin`. Then `planeParts`, crash, `--selftest` (compares all A320 parts by name with the original), and the cockpit's part named `cabin` are untouched. Build it only when `skinOut` is set (the renderer sets it), so that server, `perf` and the self test do not pay for it.

New optional section, ignored by older versions and absent from existing files. **Without it: today's painted windows.**
```
[cabin]
deck main -12.5 12.9 floor=-.31 ceil=1.85 wall=.10    # z from, to; heights; lining this far inside the skin
seats main -11.0 10.6 pitch=.79 back=1.08 at=-1.17:3,1.17:3   # blocks: middle x : seats
```
Generator (new file `core/cabin.cpp`, about 100 to 150 lines), from `HullDef::at/point` + `L.u` rows 0 to 5:
- **Lining**: the hull's cross-section moved inwards by `wall`, cut off at `floor` and `ceil`; flat floor and ceiling; overhead bins as a bent strip (their lower edge has to stay above the window's upper edge). Bulkheads at both ends. Doors: plain wall.
- **Window cell**: the wall between floor and bins is split per pitch into a rounded hole (16 points) with its surround; a **reveal** (32 triangles) runs from the hull opening to the hole in the lining, the hole about 25 % larger than the outer window. The reveal gives most of the realistic look at an angle and closes the gap between skin and lining. The rules for gaps and rows must be the same as in the shader: put the arithmetic into one C++ function and check it against the GLSL.
- **Seats**: per block one cushion and one back with rounded top and headrests, at most ~110 triangles.
- **Panes**: rounded rectangle, 14 triangles, on the skin but 4 mm inside. Shades: a panel in the reveal, or painted by the hull shader (simpler, recommended).
- Per vertex: u = half width of the hull at the window row at this z (for 4.5), v = distance to the nearest window (for the ambient light), material = wall, floor, ceiling, seat.

### 4.5 Light in the cabin (`FS_CAB`)
- **Sun, analytic, no shadow map**: L = sun in plane axes. From the point p go to the wall on the sun's side: `t=(sign(L.x)*u-p.x)/L.x`, `q=p+L*t`, sun = window mask(q.z, q.y, side, shades) with an edge of `.004+.0047*t`. Gives sharp, resolution-free sun patches on seats and the opposite wall that turn with the plane. Times `uAcP.y` and one tap of `uShTexA` 15 cm *outside* the window (wing, engine, fin in front of it).
- **Sky**: `amb()` times about .06 to .12, stronger near the windows. Openings are about 6 to 7 % of the wall [E]. The result must stay dark against the outside, as in photos.
- **Bounce**: sunlit share x wall colour x small factor.
- **Night**: today's glow is radiance `vec3(1,.80,.52)*.05*uNight`. Cabin light = `albedo * vec3(1,.80,.52) * k * uNight`, k set so that the mean over a window equals .05 (compare mean values of old and new pictures, view level and from 6 degrees above). Note: at night exposure (18.6) this is .93 of white, so today's windows are flat cream; the interior will have contrast only if seats and floor are clearly darker, and the mean then needs brighter walls.
- `aerial()` like the hull (`uAerial`, `uCurv`).

### 4.6 Glass
Both rows of panes, blend `ONE, ONE_MINUS_SRC_ALPHA`, depth write off. `F=.04+.96*pow(1-nv,5)` doubled for two panes; colour = reflected cube map (`envC` when `uEnvM.x>.5`, else `env`) x F + a small sun highlight; alpha = `F + .06` tint. Two layers in the wrong order give no visible error at these alphas [E]. The camera is never inside the cabin, so inner faces are seen only as the far row.
Known small error: clouds are composited later with the depth behind the hole, so they also lie over the glass film.

### 4.7 Distance and cost
- On the CPU per plane: `px = 2*halfWidth / (dist*tan(fov/2)) * h/2`, `uWin.x = smooth(1.5, 3, px)`; 0 means no cabin, no panes, old shader path. `h` = inner height, in `drawHi` times its factor `B.k` (up to 2).
- Between 1.5 and 3 px the **panes fade to the painted look** (alpha to 1, colour as today incl. the night glow), then the hull closes. That is a real blend, better than the 25 % steps of the mask.
- Window widths at 1080 lines, 52 degrees field of view, at the start distance of the orbit camera (14 x `scale`): **A320 52 m 4.9 px, 747 97 m 3.1 px, Concorde 78 m 1.6 px.** Zoomed in completely (30 % of that distance): 16 / 10 / 5 px. So with these limits Concorde is painted at the start distance and opens when zooming in. A lower limit would show it earlier but shimmers. [C numbers, E judgement]
- Quality "niedrig": `uWin=0`. "mittel": without seats beyond ~40 m. The user also allowed a setting; the quality switch may be enough.
- Others and parked planes: same function, they only qualify within some 100 m.

Triangles [E]:

| | windows (both sides) | lining, reveals, panes | seats | sum | outside today |
|---|---|---|---|---|---|
| A320 | 86 | 7,000 | 6,000 | **~13,000** | 36,760 |
| 747 | 204 + 60 | 21,000 | 25,000 to 30,000 | **~50,000** | 90,466 |
| Concorde | 106 | 8,500 | 5,000 | **~13,000** | 57,420 |

Memory 108 bytes per triangle: 747 about 5.4 MB. Frame time on a real graphics card: expected small, **not measured**; measure with `--shot .. bench=60 prof=1`. Program size: some KB.

### 4.8 `acD` pass 3
In `drawHi` the plane's depth is written with `acD`; closed windows there would put hull depth into the holes, so clouds behind the plane would be missing in the windows. Give `acD` the same hole rule for pass 3 only and draw the cabin's depth too. Passes 1 and 2 (shadows) keep the closed hull.

### 4.9 Windscreen from outside (second stage, separable)
Today black and opaque. The real cockpit meshes are in the same `TypeGfx`, so they could be drawn behind discarded panes with `beginAc(inside=2)`. Obstacles, measured with tool/m:
- **A320 and 747: about 27 % / 21 % of the cockpit's vertices lie outside the outer skin** (A320 overhead panel up to y 2.02 at z -13.86, where the skin ends at about 1.8). **The cockpit's windscreen itself stands above the outer skin**: A320 upper edge y 1.765 at z -14.525 where the skin's top is about 1.3; 747 y 4.455 at z -30.7 where it is 4.08. Drawn as they are they would stick out of the nose. Concorde: 5 of 58,085 sampled vertices outside, fits.
- **A320: painted panes do not match the cockpit's**: outside .035-.52 / .56-.93 / .97-1.22 rad, cockpit about .01-.43 / .42-.74 / .77-1.03. The cockpit's posts would stand in the middle of the outer panes. 747 fits well (.035-.62 / .66-1.16 / 1.21-1.74 against .02-.62 / .67-1.30 / 1.36-1.74), Concorde too.
- **Recommended for A320 and 747: a dark proxy** (glare shield, two seat backs with headrests, rear wall, ceiling; ~300 triangles, from a `[cabin]` line), placed inside the outer skin. Moving the outer nose to fit the cockpit would change the outside shape and is a separate decision.
- For Concorde, or later for all: use the real cockpit. Once per plane type make a reduced copy: drop triangles with any corner outside the skin minus 1 cm and very small ones, add a plain dark ceiling, leave out the A320's posts; draw only when a pane is wider than ~15 px. Panes tinted darker than cabin windows (alpha .25 to .35). No sun inside, because the hull is closed in the shadow map: it will look dim, which is right for most photos.
- Material 6/22/43/8 screens would glow at night: nice, but check brightness.
- **The cockpit teams are changing these meshes now: do this last.**

### 4.10 Files
| File | Change |
|---|---|
| `tools/patches_planes.js` | hole in material 30, `uWin`; hole in `FS_ACD`; new `VS/FS_CAB`, `FS_PANE` (or one program with a mode) |
| `tools/patches.js:3` | new programs, before the last six |
| `core/cabin.cpp` (new; `CORE` is a wildcard over `core/*.cpp`, but `SRVSRC` in the Makefile lists files by hand, so a call from `models.cpp` has to be linked there too) | generator |
| `core/models.h/.cpp`, `core/renderer_init.cpp:63` | `Model::cabin/panes`, `TypeGfx` meshes. `Shaper` keeps its `HullDef`s, the generator needs them |
| `core/renderer.h/.cpp` | `uWin`, `drawCabin`, `drawPanes`; calls at :160/:170, in `drawHi`, `drawOthers`, `props` |
| `core/program.cpp` | only if new sampler names |
| `flugzeuge/{a320,b748,concorde}.flugzeug`, `FORMAT.md` | `[cabin]` |
| `tools/head_a320.txt`, `tools/head_concorde.txt`, `tools/shape_b748.py` | the same text, otherwise the next generator run removes it |
| `../server/traffic.wasm`, `traffic.src` | **`make server` is needed**: `server-check` in CI compares sums over `models.cpp/.h`, `plane.cpp`, all plane files |

### 4.11 Draw order in one line
hull (holes) -> cabin (early depth) -> other opaque things -> ground -> sky -> lights, disc, flame -> **panes** -> resolve.

## 5. Per plane

Half widths of the skin [C, tool/m]. Floor = lower door edge in the paint (`y middle - half height`), which matches the real layout. The last column gives the steepest view at which both windows of a pair line up at all: `atan(2*halfheight / cabin width)`.

| | A320 | 747 main deck | 747 upper deck | Concorde |
|---|---|---|---|---|
| pitch, y, half w x h, radius | .533, .80, .115 x .165, .08 | .508, .99, .137 x .194, .10 | same, y 3.64 | .506, .77, .056 x .086, .045 |
| row z | -11.35 .. 10.95 | -34 .. 24.3 | -26.2 .. -9.7 | -19.6 .. 9.9 |
| windows per side | 43 | 102 | 30 | 53 |
| doors z | -12.25, 12.1 | -26.2, -12.8, -1, 10.6, 25.1 | -20.43 (y 3.66) | -20.9, -6.35, 7.3 |
| door half w x h, y | .41 x .93, .62 | .56 x .965, .97 | same size | .37 x .80, .55 |
| skin half width at window | 1.935 (1.906 front, 1.874 aft) | 3.24 (1.34 at -34, 2.81 at 24.3) | 2.06 to 2.225 | 1.375 (1.33 front) |
| skin half width near the floor | 1.84 | 3.12 | 2.74 | 1.30 |
| skin top / bottom | 2.47 / -1.67 | 4.05 / -2.77 | 5.09 | 1.95 / -1.35 |
| floor y | -.31 | .005 | 2.695 | -.25 |
| window middle above floor | 1.11 | .985 | .945 | 1.02 |
| ceiling y (proposal) | 1.85 | 2.45 (upper floor above it) | 4.75 | 1.65 |
| lining inside the skin | .10 | .16 | .12 | .10 |
| cabin z | -12.5 .. 12.9 | -33.9 .. 26 | -28.2 .. -8.5 | -22.6 .. 10.4 |
| seats | 3-3, pitch .79 | 3-4-3, .81 | 2-2 (or 3-3), .9 | 2-2, .97 |
| both windows in line up to | +-4.9 deg | **+-3.4 deg** | +-5.0 deg | **+-3.6 deg** |

- Cockpit rear ends: A320 z -12.59, 747 -28.38, Concorde -22.70. The cabin has to begin behind them.
- 747 nose: the main deck goes below the cockpit to z -34, where the skin is 1.34 m wide and its top lies below the ceiling: the generator must cut the ceiling at the skin (`min`).
- 747 upper deck: walls lean inwards; reveals must follow the skin's normal.
- **Seat backs matter.** A back of 1.10 m covers the A320 window's lower half (it spans .945 to 1.275 above the floor), nearly all of the 747's (.79 to 1.18) and Concorde's completely (.93 to 1.11). In a view from the side one looks through the gaps between the rows; at a few degrees to the side ten seats in a row close them. For the wanted effect make the backs lower than real (A320 1.05, 747 and Concorde ~.92) and align all blocks of a row.
- Wheel wells and the wing's centre lie below these floors [C from the rows, E for all gear parts].

## 6. Baseline pictures
`baseline_win/`, 1200 x 760, quality 1 (inner size 1020 x 646), gear up, `x=-14 z=9 agl=140`. 47 to 107 s each.

| File | Seen |
|---|---|
| `a320_day.png` | side at 12 m: equal, flat, near black rounded rectangles with a faint frame line; no depth, no glint, no variation. At this size they look like stickers. Ground and wing mirrored in the lower hull |
| `a320_low.png` | hour 19.6, sun 7.8 deg high behind the plane (hidden by it): bright sky above, hull in shade, **windows stay black though the sky behind is bright**: the case the user means |
| `a320_night.png` | 22.5 h: about 3 of 4 windows evenly cream, sharp edged, no inside; mirrored on wing and engine |
| `b748_day/low/night.png` | camera between the engines; upper row 13 windows in view, main row partly behind the wing; same flat look. Door outlines and door windows visible, unlit at night |
| `concorde_day/low/night.png` | tiny windows, about 8 px wide at 12 m; door windows look larger than the cabin windows; reflections on the wing at night |
| `a320_chase.png` | orbit distance 52 m, sun directly beside the hull: **glare and bloom wash out the whole middle of the plane**; windows hardly visible |
| `a320_nose.png` | three-quarter view: windscreen black and opaque with frames, a weak reflection; the window row foreshortened towards the tail |

## 7. Risks, by weight
1. **The effect is seen less often than expected.** The orbit camera starts 5.6 to 6 deg above the level of the main windows (747 upper deck 4.4); the windows line up only within 3.4 to 5 deg. At the start view one sees dark cabin and the far wall, not the sky (at most a sliver at the 747's upper deck). The player has to lower the view by ~3 to 6 deg (or be beside the plane in a turn, tower or free camera). That is physically right; tell the user. Changing the camera would change function.
2. With the sun right behind the plane the existing glare hides the windows (`a320_chase.png`). The best picture is with the sun 15 to 40 deg to the side.
3. Shimmer: windows of 2 to 5 px with sky/seat/sky inside, 4 samples, no temporal smoothing for planes. Mitigation: 4.7, few and low-contrast details inside, `hiBox` (2x finer) begins only at 94 m and beyond; starting it earlier is possible but costs.
4. Edges on drivers with other sample positions; the web version has only 4 steps from alpha. With 2 samples ("niedrig") see-through is off.
5. Web + `drawHi`: alpha-to-coverage also writes the reduced alpha into the colour buffer, so `P_hi` gets too little alpha at window edges (canopy glass has this today). At most a thin bright or dark line.
6. Night mean brightness must be calibrated, otherwise the distance fade shows a step.
7. Two copies of the window rule (GLSL and C++). A test that compares hole centres is cheap.
8. 747 far view through 6.5 m of cabin: even done right often dark. Expect the A320 and the upper deck to look best, Concorde the least.
9. The windscreen (4.9) for A320/747.

## 8. Suggested order of work
1. `uWin` + hole + `cab` with lining, no seats, A320 only; look at level and 3 deg views, day, low sun, night. Decide on seats' height. 2. Panes and fade, `drawHi`, `acD` pass 3. 3. Generator for 747 and Concorde, seats, sun patches. 4. Others and parked planes, web, quality. 5. Windscreen.
Checks: with `uWin=0` all pictures identical to before (cockpit views, shadows, wrecks); `--check`, `--load`, `make tests` on the Mac, `make server && make server-check`, `tests/web.js`.

## 9. Not verified
No prototype, so looks, shimmer, frame time and triangle sums are estimates. The web build was not run (no Emscripten here). Sample mask behaviour on Apple, NVIDIA, AMD, Intel. Real cabin dimensions come from memory, not from a source. The A320 pane angles were taken from the `pane` lines with the outer pivot (z -12.6), good to about .05 rad.
