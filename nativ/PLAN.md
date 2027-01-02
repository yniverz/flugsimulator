# Native Flight Simulator: Plan

Goal: rewrite the browser game as two standalone programs, **one for macOS and one for Windows**, from one shared C++ game core.
No browser, no web engine, no JavaScript engine, no runtime packages. Each program about 1.4 MB. **Since 2026-12-25 the old hard limit of 1,474,560 bytes is a target: the user allows more where it is needed, but wants it as small as possible.** `make` prints the size and a note above the old limit.

Status: plan written 2026-12-24, published on GitHub 2026-12-25. Progress: see the table in section 7 and the notes in section 11.

## 1. Rules

1. **The original is read-only.** Never edit `Flugsimulator.html` or anything in `quellcode/`. Everything new goes in `nativ/`.
   - Proof: `shasum -a 256 -c nativ/original/original.sha256`, run from the workspace root after every phase. Every line must say OK.
   - Safety copy: `nativ/original/original.zip`.
2. The user decided: option 2 (true rewrite), Mac **and** Windows, two separate programs.
3. In-game text stays German, word for word as in the original.
4. Same look, same physics, same keys. No new features and no "improvements" during the port.
5. Installing anything (Windows compiler, Wine) needs the user's OK first: name, source, size.
6. Windows counts as "working" only after a run on a real Windows PC. Until then say "built, not tested on Windows".

## 2. What was tested before planning (facts)

| Question | Result |
|---|---|
| Does macOS 27.3 still offer OpenGL? | Yes: Apple M4 Max, OpenGL 4.1, GLSL 4.10 |
| Do the existing shaders work there? | **All 37 programs compile and link, 0 errors.** Only the first line changes to `#version 410 core` |
| Limits | 16 texture units per stage (enough, all link), 80 combined (game uses 29), MSAA 4×, textures 16384 |
| Shader text, fully expanded | 196 KB; 40 KB compressed (xz) |
| 3D models baked as data? | **No.** 1.33 MB (A320) + 0.84 MB (Cessna) compressed. The model-building code must be ported |
| Empty C++ program (vector, map, function) | 34 KB |
| JavaScript to port | about 528 KB without shaders, about 3,000 very dense lines |
| Windows compiler on this Mac | None (no mingw, zig, Wine). Homebrew is present |

Not tested yet: whether the shaders give the same *picture* natively, any Windows graphics driver, final size.

Repeat the shader test (from the workspace root):
`mkdir -p /tmp/sh && node nativ/tools/dump_shaders.js "$PWD" /tmp/sh && clang -O2 -o /tmp/glc nativ/tools/gl_check.c -framework OpenGL && /tmp/glc /tmp/sh`

## 3. Architecture

```
nativ/
  PLAN.md            this file; keep the progress table up to date
  original/          safety copy and fingerprints
  tools/             shader export, packing, comparison tests
  core/              shared game code (C++20), no system headers
  platform/mac/      window, input, sound output, text, speech, gamepad (Objective-C++)
  platform/win/      the same for Windows (Win32)
  platform/web/      the same for the browser (Emscripten), see section 11
  tests/             number and image comparisons with the original
  build/             output (can be deleted)
```

**Language:** C++20, `-Os -flto -fno-exceptions -fno-rtti -ffp-contract=off`, dead code stripped. All game maths in `double`, like JavaScript, so results can be compared number by number.

**Graphics:** OpenGL 4.1 core on both systems.
**Shaders:** a build script runs the original JS files in Node, exports the finished shader text, removes duplicates and comments, compresses it and embeds it. They are never copied by hand. Decompression: own small inflate routine.

**2D drawing** (cockpit displays, map, menu, HUD, labels): own small canvas class `Ctx2D` in the core with the same method names as the browser (`beginPath`, `arc`, `fill`, `clip`, `setLineDash`, ...), so drawing code can be carried over almost line by line and looks the same on both systems. Needed: paths, arcs, ellipses, quadratic curves, strokes with caps/joins/dashes, clipping, transforms, linear/radial gradients, image drawing, soft shadow, alpha. Only the outlines of letters come from the system (Core Text / GDI or DirectWrite).

**Platform layer:** one small header, `platform.h`:
window + GL context + vsync, pixel scale, mouse/keyboard/wheel/drag, fullscreen, clock, audio callback, glyph outlines and widths, speech, gamepad, load/save settings, fatal error box.

| | macOS | Windows |
|---|---|---|
| Window, GL | Cocoa, NSOpenGLContext | Win32, WGL (4.1 core), own GL loader |
| Sound | AudioToolbox | WASAPI |
| Text outlines | Core Text | GDI `GetGlyphOutline` or DirectWrite |
| Speech | AVFAudio | SAPI |
| Gamepad | GameController | XInput (loaded at runtime) |
| Settings | `~/Library/Application Support/Flugsimulator` | `%APPDATA%\Flugsimulator` |
| Result | `Flugsimulator.app` (arm64) | `Flugsimulator.exe` (x86-64), a single file |

An Intel-Mac version would be a separate build, because a combined one doubles the size.

## 4. What has to be ported

Read each original file fully right before porting it.

| Original | KB | Goes to | Notes |
|---|---|---|---|
| math.js | 5 | core/math | vectors, quaternions, matrices, `table`, seeded `rng` |
| physics.js | 20 | core/physics | Cessna, weather, autopilot; 240 Hz steps |
| a320.js | 18 | core/a320 | fly-by-wire, engines, autothrust, ILS, autoland |
| world.js | 35 | core/world | towns, roads, airports, obstacles; exports `LAYOUT_GLSL` |
| traffic.js | 46 | core/traffic | lanes, junctions, routing, bridges, car meshes; 4 shaders |
| aircraft.js, a320model.js | 31 | core/models | mesh builder, airfoils, both planes, moving parts |
| cockpit172.js, cockpit320.js | 92 | core/cockpits | 3D cockpits, click zones, large label texture |
| instruments.js, glass.js | 79 | core/displays | Cessna gauges, PFD/ND/ECAM; uses `Ctx2D` |
| flora.js | 10 | core/flora | tree atlas |
| crash.js | 28 | core/crash | break-up, debris, fire, particles |
| trails.js, skywrite.js | 33 | core/trails | contrails, vapour, smoke, smiley autopilot, air shimmer |
| renderer.js | 71 | core/renderer | all passes, reflections, distant-plane anti-aliasing |
| shaders.js + others | 114 | automatic | exported, not rewritten |
| audio.js | 16 | core/audio | see below |
| main.js | 61 | core/game | cameras, input, scenarios, loop |
| index.html | 16 | core/ui | menu, HUD, help, free camera, smoke and end panels |

**Sound:** own mini mixer replacing Web Audio: 9 oscillator set-ups (incl. one custom waveform), 6 filters, looping noise, gains with ramps, compressor, and the exact two-tap Doppler delay line with instant switch on camera cuts.

**Interface:** drawn with `Ctx2D` into a texture, redrawn only on change. Buttons, sliders, check boxes, dropdown, colour dots, keyboard focus. Fonts: Avenir Next / DIN Alternate on Mac, Segoe UI / Bahnschrift on Windows, like the original CSS.

## 5. Known traps

- Turn on `GL_PROGRAM_POINT_SIZE` and `GL_TEXTURE_CUBE_MAP_SEAMLESS`; browsers do this automatically.
- OpenGL 4.1 lacks `glTexStorage*` and `glInvalidateFramebuffer`: allocate every mip level by hand, set `TEXTURE_MAX_LEVEL`, skip invalidate.
- JavaScript `%`, `Math.round`, `| 0`, `>>>`, `Math.sign(0)`, sort order, `undefined`/`NaN` fallbacks (`??`, `||`) differ from C++. Write tested helpers.
- The order of `Math.random()`/`rng` calls must stay identical, also inside argument lists (C++ does not fix argument order!).
- Dijkstra needs double precision; float made distant nodes unreachable.
- World building reads the height map back from the GPU, so tiny differences between drivers are possible. Compare game logic with the *same* height map fed into both versions.
- Renderer field names clashed before (`trS`). Use separate structs.
- Never read a texture that is attached to the current framebuffer (reflection cube, depth); the original already avoids this.
- Windows drivers (NVIDIA, AMD, Intel) are stricter or different with GLSL than Apple. Keep a readable error box with the shader log.
- Windows number format, high-DPI scaling, and two-GPU laptops (`NvOptimusEnablement`, `AmdPowerXpressRequestHighPerformance`).
- Mac: sign ad hoc. Others will see an "unknown developer" warning; Windows shows SmartScreen.
- Do not use executable packers such as UPX: virus scanners often flag them.

## 6. Size budget (estimate, checked after every phase)

| Part | KB |
|---|---|
| Game code, compiled | 550 to 850 |
| Shaders, compressed | 40 to 60 |
| Platform layer, decompression | 50 to 120 |
| Icon, bundle files, signature | 20 to 40 |
| **Total** | **about 660 to 1,070** (limit 1,440) |

If it gets tight: `-Oz`, fewer templates, own small containers, compressed text tables.

## 7. Phases

Each phase ends with something that can be checked. Mac first; the Windows layer starts early so that nothing Mac-only creeps into the core.

| # | Phase | Done when | State |
|---|---|---|---|
| 0 | Build system, shader export and packing, unpacking, size check, original check | An empty window opens, all 37 programs compile inside the app | **done** |
| 1 | math, physics, a320, weather | Flight runs match the original number by number | **done** |
| 2 | world, height map generation, towns, roads | Same height map in: same buildings, roads, runways | **done** |
| 3 | Renderer I: terrain, sky, clouds, trees, buildings, shadows | Fixed views match browser screenshots | **done** |
| 4 | Models and both planes from outside, reflections, lights | Image comparison, day and night | **done** |
| 5 | Game loop, all five cameras, keyboard, mouse; **first flyable version** | Take off, fly, land | **done** |
| 6 | `Ctx2D`, displays, 3D cockpits, clickable switches | Cockpit comparison, all switches work | **done** |
| 7 | Menu, HUD, help, panels, map, settings | Playable from start to end without the browser version | **done** |
| 8 | Traffic, bridges, crash, trails, smiley, shimmer | Traffic numbers as in the original, crash runs through | **done** |
| 9 | Sound, Doppler, speech, gamepad | Doppler within about 2 Hz of theory, as in the original | **done** |
| 10 | Mac finish: icon, bundle, signature, speed, full test | All checks from section 8, ≤ 1.4 MB | **done** |
| 11 | Windows version: install compiler (**ask first**), build, `.exe` | Builds without errors, ≤ 1.4 MB | open |
| 12 | Test on a real Windows PC with the user, fix what turns up | Runs there, all checks passed | open |

## 8. How it is checked

- **Numbers:** run the original JS in Node and the C++ core with the same inputs and seeds, compare the results. Target: difference below 1e-9 for pure maths, below 1e-6 after long runs.
- **Flights:** the existing test pilot `reg()` in `nativ/tools/browser_test_helper.js` (three Cessna landings, two A320 autolands incl. thunderstorm) as a native test too.
- **Images:** same view in the browser and native, side by side and as a difference image. A hidden command-line option `--shot` renders fixed scenes to files.
- **Speed:** frame time at least as good as in the browser (original: about 4 to 10 ms in the small test window).
- **Independence:** list the linked libraries. Only system libraries and the graphics driver are allowed.
- **Size:** the build fails above 1,474,560 bytes.

Browser reference: build the test page only in the scratchpad, never in the workspace root's original files. `browser_test_build.sh` writes into the original folder's parent and must be adapted before use.

## 9. Effort and risks

- A large port: writing is the smaller part, building, comparing and fixing take far longer, over many rounds.
- Biggest risks: (1) Windows graphics drivers, untestable here; (2) small behaviour differences in 3,000 dense lines, hence the number comparisons; (3) Apple has marked OpenGL as outdated and could remove it one day. Then only the graphics layer would have to move to Metal.
- After the port there are two versions. Changes to the browser game do not reach the native ones automatically, except shaders.

## 10. Next step after a break

1. Read this file.
2. Check the original: `shasum -a 256 -c nativ/original/original.sha256`.
3. Start phase 0 and update the table in section 7 after every phase.

## 11. Progress notes

Build and test (in `nativ/`): `make mac`, `make check` (original untouched, shaders, libraries, size), `make tests` (numbers against the original, needs Node).
Command line of the program: `--check`, `--dump <dir>` (writes maps), `--selftest <dir>`.

- **Phase 0:** 37 programs embedded as 42 KB (every distinct source line stored once, then deflate). Window, menu, keyboard, mouse, settings folder.
- **Phase 1:** all flight runs (Cessna free, wind, take-off, autopilot, stall; A320 free, take-off, autopilot, autoland) match to better than 1e-11.
- **Phase 2:** the graphics card builds the map in about 0.5 s; towns, streets, buildings, lamps, airports, navigation identical to the original on the same height map.
- Physics fields of the A320 live in the base struct `Aircraft`, so displays and sound can use one type. JavaScript `null`/`undefined` numbers are `NIL` (NaN), test with `nil(x)`.
- **Phases 3 and 4:** `renderer.cpp`, `renderer_init.cpp`, `mapgen.cpp`, `atmo.cpp`, `models.cpp`, `meshbuilder.cpp`. 17 fixed views (`tests/views.txt`) deviate from the browser by 0.01 to 0.5 of 255 on average (night 1.5: light points are rasterised slightly differently, looks the same). Still missing in the pictures: bridges, cars, lettering on the aircraft and runway numbers (text needs phase 6; placeholders in `later.cpp`).
- **Phase 5:** `game.cpp`. All scenarios, keys, five cameras, mouse, landing card and crash result texts. The five test landings (`--reg`) agree with the browser within 1 to 3 ft/min and 0.4 m, both autolands exactly. Until the menu exists: arrow keys choose, W weather, Enter starts, all texts in the window title (`title()` in `app.cpp`, remove in phase 7).
- **From phase 8, already done:** `crash.cpp`, `trails.cpp` (contrails, vapour, smoke, smiley, telephoto air). Not compared numerically yet, only by eye: smiley plan and flight, `Trails::at`, `airPath`.

Tests: `make check`; `make tests`; `<app> --reg`; `tests/shot.sh out.png key=value..` (fixed view); `tests/fly.sh out.png type= scen= cam= skip= secs= keys= press=` (real flight); `<app> --keys 125,36` (real key events in the window).
Picture comparison: `node tests/ref_server.js <dir>/ref 8765`, open `http://localhost:8765/` in the browser pane, run `await shotRef((await (await fetch('/views')).text()).trim().split('\n'))`, then `tests/images.sh <dir>`. Run independent tests in parallel, but not the speed measurements.

Learned: never index past a struct member (`(&v.x)[i]`), the optimiser breaks it; use `v[i]`. JavaScript evaluates arguments left to right, C++ does not: pull every random call into its own variable first.




- **Phase 6:** `canvas.*` (own 2D canvas, glyph outlines from the platform via `platGlyph`), `plate.*` (panel kit, stroke font), `cockpits.cpp`, `panel172.cpp`, `glass320.cpp`, `panels.cpp`. Both 3D cockpits are **recorded, not retyped**: `tools/pack_cockpits.js` runs the original builders in Node and stores their 3,986 calls as 46 KB of data; `cockpits.cpp` replays them. Displays are hand-ported.
  Checked: 13 flights against the browser (`tests/flights.txt`; A320 0.07 to 0.2, Cessna up to 1.0 of 255), cockpit meshes and click zones numerically, 760 switch actions identical. Drawing the displays costs 3 to 4.5 ms, 30 times a second (possible improvement in phase 10).
  Browser side: `tests/ref_server.js` + `tests/ref_page.js`; in the page `await flyRef((await (await fetch('/flights')).text()).trim().split('\n'))`, natively `tests/flights.sh <dir>`.

- **Phase 8, rest:** `traffic.*`, `traffic_gl.cpp`. Road network, bridges, car models and far traffic are numerically identical to the original. Simulated cars are identical for the first 10 s, then individual cars diverge through rounding (chaotic, totals stay the same); `tests/compare.js` allows 2 % for `cars`. `later.cpp` is gone. Pictures with cars compared (`tests/views_cars.txt`, `shotRef(lines, true)`): 0.02 to 0.3 of 255, single cars in the same places.

- **Phase 7:** `core/ui.cpp`. Every panel is a small canvas and texture ("layer") that is redrawn only when its key string changes; coordinates are absolute window points. Positions were measured in the browser (text lines and boxes of every panel). Mouse and keys go to `Ui::event` first, then to `Game::event`. Added beyond the original: Enter starts the flight in the menu, arrow and page keys scroll. The game pauses when the window is hidden.
  Tests: `tests/fly.sh out.png ui=1 menu=1|2 wheel= help=1 end=1 card=1 scale=2`, and the real window with a script: `tests/window.sh <dir> 36,m400:300,p` (number = macOS key code, m click, r right click, h hover, d drag, w wheel, p picture; it never saves the user's settings).
  Cost at Retina size: display 1.3 ms per frame, menu 14 ms per redraw while scrolling (phase 10).

- **Phase 9:** `core/sound.cpp`: small sound engine with the rules of WebAudio (parameter automation, filters, compressor, two-tap delay for Doppler) and the wiring of `audio.js`. Compared with the browser in memory (`<app> --sound file`, `await soundRef()` in the reference page, `node tests/sounddiff.js original native`): 99 % the same waveform, loudness within 0.4 dB. The explosion's low sine starts with another phase in the browser, inaudible. Loudspeaker path and voice (Daniel) checked in the real window, silently. The gamepad (`GameController`) is written but **untested, no pad here**; plain USB joysticks are not covered by it.
- **Phase 10:** displays 3 to 3.5 ms per drawing (before 4 to 4.5), menu redraw 6.5 ms at Retina size (before 14, stored letters), icon (`tools/icon.swift`, files in `platform/icon` and `platform/mac/icon.icns`), signed locally. Full test 2026-12-25: 17 views and 13 flights with traffic 0.01 to 1.4 of 255, numbers, five landings, window scripts including crash and restart. 1,061,697 bytes (72 %).

- **Single file (user's wish 2026-12-25):** `make single` builds `build/Flugsimulator`, one plain executable with info file and icon embedded (1,020,608 bytes), tested alone in an empty folder. Apple Silicon only, like the `.app`.

- **Changes that exist only in the native version (user's wishes, 2026-12-25).** The original stays untouched: `tools/patches.js` holds text patches that are applied in memory when shaders and cockpits are packed (and in `tests/reference.js`, so the number comparison stays valid). Pictures therefore no longer match the browser exactly (clouds, A320 shape, contrails).
  - A320 speed: selection up to 350 kt, above 29,000 ft as Mach number up to .82; managed 250 kt, above 10,000 ft 300 kt, in cruise Mach .78. The FCU shows the speed being held, a dot marks "managed". Display has a column for true airspeed.
  - Cockpit: side wall, shelf and cupboard closed, black gap behind the door. Wheel on cockpit controls: pushing up increases (`Event::up`).
  - Doppler only from the movement of the aircraft (`Sound::route`, `lag`); check with `--sound <x>ride|free|pass<y>` and `tests/pitch.js`.
  - Wipers start by themselves in rain (`Game::tick`, `cockpits.cpp`, `glass()` in the comp shader), 1.3 s per stroke, 0.8 s in thunderstorms (rates estimated, no source found). No rain above the clouds.
  - Wing 42 cm further forward, engine inlet 11.19 m behind the nose, after Airbus Aircraft Characteristics A320 (May 2023), figure 2-2-0-991-004-A01.
  - Surface imperfections of both aircraft (last entry of `R['shaders.js']`): uneven gloss, skin waviness between frames, scratches, grime along the airflow, soot, oil.
  - Heat shimmer behind the engines (`Renderer::heat`, program `heat`): eddies of fixed size classes blended by jet width, never `time / width` (that made the pattern ever finer the longer the game ran). Only within about 700 m. Test late with `time=1900`, off with `noheat=1`.
  - Contrails: as wide as the engine at once, fade in over 75 m, wide after 200 m, slowly afterwards, soft edges. Dirt streaks: `skr()` in `tools/patches.js`, layers of unrelated size, never a texture scale above 1 (repeats every tile).
  - Long lenses (cinematic camera, zoomed free camera): deep blue sky and blue haze (`uSk`, `uVe.w`) in clear weather with the sun up, program `lens` for soft detail, sharpening halos, coarse colour and noise. The grain has a fixed size and hangs on the centre of the picture, never on the zoom. All effects 20 % weaker at the user's wish (2026-12-25).
  - Turning the camera with the mouse (`turn` in `Game::event`): slow movement turns half a point of picture per point of mouse, fast movement (from 700 points per second) at the old speed; no smoothing (user's wish: exact, no gliding). `main.mm` takes the movement from the position (fractions of a point), not from the rounded `deltaX`. Check: `--fly x.bmp cam=2 drag=1 rate=20`.
  - Steering with the mouse (M) holds the pointer in the window (`platHold`, `holdMouse` in `app.cpp`): the system's pointer is hidden and only its movement counts, the game moves and draws one of its own (`Game::ptr`), so switches and panels can still be clicked. Free in menus, in the free camera and after a crash, and again where the drawn one was (not in the browser). Another window in front frees it, a click into the picture takes it back. In the browser Esc belongs to the pointer lock and the page never sees it, so `webFreed` passes it on.
  - Explosion shake (`jolt` in `Game::tick`): only cameras close to the blast, full strength up to 150 m, none from 400 m on, weaker when zoomed in, never for the cinematic camera (user's wish).
  - FPS counter top right (hidden with U like the rest of the display). The sway of the cinematic camera rests while the flight is paused.
  - Clouds: warped and rotated layers, tops of different height; `Renderer::cloudN` must stay equal to `cloudCov` in the shader.
  - Smooth edges: samples of a pixel are averaged by visible brightness (`rsv`), FXAA on the finished picture (`fxaa`), stripes on the aircraft with `bnd()`, four points per pixel at field borders, thin ground lines with `cvL()` (exact covered share; the old formula gave zero to a line between two rows, so it broke into dashes). The same for patterns inside of lines (stop line, dashes, zebra): never `step(fract())` on the ground. Check spot: `tests/shot.sh x.png q=2 w=2400 h=1520 x=-15.03 z=8.30 agl=30 hdg=196 pitch=-9 fov=40`. Dark fillings in the rudder slots (part `plug`).
  - Outline of the aircraft: the original stores normals either way round and turns them per pixel, which goes wrong in slivers at the outline (light dots along the lower edge of engine and hull). `skinOut` (set by the renderer, not by the self test) makes `MB::loft` point outer skins outwards and marks them with u = -9; the shader (`fc()` in `tools/patches.js`) then keeps every normal facing the eye, `vN` is `centroid`, reflections are capped at 1 and their blur is limited at the edge. The closed gear doors take the normals of the hull (16 mm proud, their edges caught the sun). Check spots: `tests/shot.sh x.png q=2 w=1600 h=1000 jet=1 gear=0 x=-14 z=9 agl=400 hdg=20 pitch=-3 ac=60 achdg=300 hour=19.3 fov=22` and `x=4 z=2 agl=900 hdg=100 pitch=-3 ac=45 achdg=20 hour=19.6 fov=30`.
  - Horizon from high up: the sky table is split exactly at the true horizon (`uAmbUp.w` = dip, set in `render` and `drawEnv`), `FS_SKY` draws the sea behind the edge of the map (+-164 km), haze over the ground (`hzc`) takes the light on the way to the ground when the sun is low, from 500 to 2,600 m of height on. By day the haze is the old one. Check: `tests/shot.sh x.png q=2 w=1600 h=660 jet=1 gear=0 x=-10 z=5 alt=11500 hdg=62 pitch=-14 ac=60 achdg=70 fov=50 hour=5.2`; mountain across the horizon: `alt=2000 pitch=-4 hour=5.4`.
  - Round earth on a flat map: positions, physics and heights are flat, only the shaders lower everything by d²/2R. Code that asks where something is *seen* has to do the same with `bent()` (`renderer.h`): aim of the tower, spectator and free camera, name tags, `hiBox`. `sightClear` and `fcFocus` walk over the flat map and bend the line of sight instead. Without that an A320 26 km from the tower was out of the picture. Checked against a sphere: sight over the sea ends within 0.1 km of the theory (100 m to 100 m: 71 km). Still flat: exhaust shimmer, propeller disc and reheat flame of planes many kilometres away, cloud mask around aircraft.
  - Stars (`stars` in `FS_SKY`, uniform `uSt`): one fixed set of 28,000 stars for every zoom (user's wish: no levels by zoom, no limit by hand), counts N = 10^(m/2+.7), each exactly one pixel, only the brightest have a small halo. `Renderer::starExp` is the exposure: moon and twilight close it down, so faint stars sink into the black by themselves. FXAA skips single points and `lens` keeps them, otherwise they grow into crosses or vanish when zooming. Random positions, no constellations, no Milky Way (the moon is always up at night). Check: a star keeps its brightness from fov 20 to 1.2.
  - Exhaust (`FS_HEAT`): the pattern is thrown anew all the time (`uTm` counts the pictures, rests in a pause); the three larger sizes swing to and fro from picture to picture, because pure chance also contains slow swings that look like bobbing at 5 to 8 Hz, four sizes down to a few pixels, every ray spread along its bend and a little to all sides, so the view is matte. Mean of the pattern must stay zero (`-.55`). Tint hardly visible (`tint` in `Renderer::heat`, .045), user's wish.
  - Speed: a vertex attribute divisor of 1024 makes Apple's driver about 20 times slower, that hit the trees on "Hoch". Every tile is stored twice with 512 now: 30 -> 10 ms per frame. Measure passes with `tests/shot.sh x.png bench=30 prof=1 q=2`, and only while the user is not playing.

**Linux (user's wish, 2026-12-25):** `platform/linux/main.cpp` (X11, GLX, FreeType, ALSA through `dlopen`, `/dev/input/js0`), `make linux`. `core/gl_load.h` loads the OpenGL functions through `platGL()` and is meant for Windows as well (Windows needs `glcorearb.h` from Khronos). Tested with Mesa llvmpipe under Xvfb: shaders, all test options, `--selftest` against the original, the menu in a window. NOT tested: real graphics cards, sound, gamepad, file dialogs, full screen, speech. Tests without a screen: `xvfb-run -a build/linux/flugsimulator --shot x.bmp ...`.

**Fixed 2026-12-25:** crash about a second after the start when the mouse moved while loading. `Ui::g` was only set in the first drawn frame, but the main loop delivers waiting events before that; `appInit` sets it now. A new platform layer may call `appEvent` at any time after `appInit`.

**Runs without its file (user's wish, 2026-12-25):** the stick with the game can be pulled out while playing. `holdInMemory` in each platform layer: Linux starts again from a copy in memory (`memfd`), so the drive can even be unmounted; Windows (`VirtualLock`) and macOS (`mlock`) load every page of the program and lock it, but the drive counts as in use until the game ends. The game must never read from its own file or folder after the start. Tested on Linux by unmounting the drive during loading; not tested on Windows and macOS.

**Air traffic (2026-12-25), `core/airtraffic.*`:** up to 13 planes (menu "Verkehr": 0, 4, 8, 13). Not the full physics but a point with air mass, wind, bank and climb, attitude from the lift data of the plane file, and paths on the ground.
- Phases: Park, Push, TaxiOut, Hold, LineUp, Takeoff, Climb, Route, Final, Rollout, TaxiIn; Cruise for airliners passing high above; Lost after a collision with the player; Away while out of the world.
- Queue: `Bot::by` is the plane somebody waits for on the ground. Only planes that wait for each other in a circle (`jammed`) may pass, and only the one they wait for. Before, a plane with somebody waiting behind it took that for a jam, ignored everybody for 40 s and drove into the one at the holding point.
- Rules: Nordhaven's taxiway is one-way (against the landing direction), everybody leaves the runway at +396 m or at the end; the small airports have one movement at a time; Steinalm is landed from the south-east and left to the south-east because of the mountains; landing slots are 100 s apart; the player counts as traffic (runway blocked: no slot, go-around). Runway 07 is always used, whatever the wind.
- Visits (user's wish, 2026-12-26: nobody flies for 30 hours without a break): every plane of the computer has a job (`AirTraffic::job`) and is gone afterwards (`away`, `comeBack`). Airliners come from outside, land, are turned around and leave the map (`leave` looks for a direction without mountains; phase Cruise, also for light planes). Light planes fly 0 to 2 times between the airfields, then leave the map or are put into the hangar. Numbers 2 (Nordhaven) and 5 (Inselfeld) are flying schools (`Bot::school`): 4 to 7 circuits, touch and go except for the last, then 10 to 20 minutes off. Planes appear or vanish on a stand only while no player is within 2.5 km (`alone`); otherwise they stay and fly again after a while. Who has circled for 20 minutes in all gives up and leaves the map.
- Each visit has another callsign: `Bot::visit`, 4 bits in the last byte of the flags in message A, one more says that the plane is leaving. Older games ignore both and show the first callsign. `callOf` in `server/radar.js` has to count like `Bot::call`.
- Focus: `Game::foc` / `sub()`; the chosen plane becomes `Scene::ac`, so reflections, telephoto detail, heat and sound go to it; the player's own plane is then drawn through `Scene::others`.
- Test: `--ai <level> <hours>` flies the traffic alone and reports conflicts, stuck planes, ground clearance, touchdowns and the collision test; level 13 = level 3 with the player on the runway every 15 minutes, 33 = for 12 of 15 minutes, so that a queue builds up (in it nobody may be TOO CLOSE). It also prints how far the times of the tower were off. 12 hours take about 14 s. Result: no conflicts, nobody stuck. `--fly ... ai=3 foc=<plane>` or `click=<plane>` for pictures.
- Long lines: never put a `//` comment in the middle of one, it swallows the rest (happened twice, once without a compiler error).

**Frame limiter (2026-12-25):** `Game::pace`, menu "Bilder pro Sekunde höchstens" (unlimited, 30, 60, 120), `platSleep` on each system, last 1.5 ms by waiting actively. The automatic resolution ignores the time spent waiting.

**Multiplayer (2026-12-25), `core/net.*`, `platform/*/net.*`, `server/server.js`:** user's decisions: WebSocket server the user hosts, **one shared world for everybody on the server (no rooms)**, plane files are shared through the server.
- The server (Node, no packages) passes on the states of the players, flies the planes of the computer, keeps weather, time and traffic level, stores plane files in memory (SHA-256 as the key, 4 MB each, 64 MB in all, least recently used out first). Limits on size and number of messages per player.
- Binary messages, first byte is the kind; list in `Game::netMessage` and `message()` of the server. `PROTO` on both sides has to be raised when the format changes; both refuse another version with a readable text.
- Own plane 15 times a second as `NState` (56 bytes: time, place, attitude, speed, acceleration, rotation, flaps, gear, engines, surfaces, lights, smoke). `Track` carries the last state on to the present (acceleration for at most 0.5 s, 2 s in all) and lets corrections fade within about 0.2 s. The correction has to be taken at one and the same moment; compared with the previous picture everything lagged by 60 ms.
- Password (optional): after H the server sends C with a random number, the game answers P with SHA-256(number, line break, password). One try per connection, a wrong one is answered after 1 s, at most 50 connections that have not joined. The game in the browser adds the field `web` to H; with `WEB_JOIN=1` the server then asks for no password. `APP_JOIN=1` does the same for games without that field.
- Clock: message Q/R, the offset with the shortest round trip counts.
- Traffic (on the server, user's wish; before that one player's game flew it for all): the server flies the planes of the computer all the time, also without players, and is the only truth. `server/traffic.wasm` is `core/airtraffic.cpp` compiled by `make server` (`platform/server/traffic.cpp`, WebAssembly, so the server still needs only Node); `server/traffic.js` loads it, steps it 30 times a second and sends message A ten times a second. The land comes from `server/heights.bin` (`--heights`, highest point in cells of 160 m, airports exactly even; the game corrects the height on the ground by the few centimetres of its own land). Formats shared by both sides: `core/wire.*`. **After every change of the traffic run `make server`**; `make server-check` (also on GitHub) notices when it was forgotten. `node server/tools/test_traffic.js 24` flies a day in 50 s. `PROTO` 3: games with 2 still work on the new server, games with 3 refuse an old server. `AirTraffic::adopt` is only used when the connection ends and the game goes on alone.
- Autopilot values belong to the pilot: K (`resume`) and O (`athr`) never overwrite heading, height or speed. Only shift + K (`engage`) takes the present heading and height, only shift + O gives the speed back to the plane. `holdCourse` (menu while online) takes the present ones on purpose. Before anything is set: heading at the start, propeller planes at least 1,500 ft above the airfield. Test: `--apkeys`.
- Autopilot: `up` / `dn` are the highest rates of climb and descent chosen by the pilot (keys ö / ä, with shift the descent, or the wheel over the V/S knob), for one flight. `NIL` is the standard, and then every flight is the same as before to the last digit. Steeper than usual only while the speed allows it (`step`). Not on the glide slope. Test: `--rates`.
- `ft über Grund` in the strip on top is always shown; a dash above 2,500 ft was taken for an error.
- Shimmer (`airPath`): counts from the real height of the camera above the ground. It used to assume 1.75 m everywhere, so the view from the tower (32 m) shimmered four times too much over the runway.
- Waiting for the approach: a plane without a landing time holds above the glide path and is never sent down in front of one on its approach (near misses at Nordhaven, found with `test_traffic.js 24 16`); who has circled for more than 7 minutes (`Bot::held`) is next.
- The radar page updates the server (`server/update.js`, `server/supervisor.js`); the workflow packs `Flugsimulator-Server.json.gz` for it, and `server/**` starts a release now.
- Crash of version 20 when reconnecting: another amount of traffic recreates the planes, and the trails in the sky still pointed to the deleted ones. `AirTraffic::gone` now tells the trails before a plane is deleted. Test: `--net ... cycle=4 draw=20` connects and disconnects again and again, best under AddressSanitizer.
- Found by flying for days: planes in a queue of three at the runway drove through each other (now only when they wait in a circle), and an airliner could catch up with a Cessna on final (now it goes around).
- Collisions: each computer judges its own plane; who notices one tells the other (message K). Counts only after both have been apart since the start. K overtakes the states on the server (sent on at once, states every 50 ms), so the other plane can still seem far away. If it seems farther than 1.5 times the sizes, K waits up to 3 s for the state with the crash and counts when its place of impact is where the own plane was at that time (`Net::wasNear`). Without that a claim is ignored. Before, such a K was lost: always after a jump, and in normal flight when closing speed times delay is above the limit and only one side noticed (500 m/s and 80 ms each way: 70 to 80 m, limit 35 m for two Cessnas).
- Start beside somebody else (`startFlight`): the first flight with a plane builds its meshes, 0.7 s and more in which nothing is read from the network. That comes first now, then `netCatchUp` reads what has arrived and puts everybody where they are at this moment, then the place is chosen, in the air with 150 m to all sides and 300 m along the course. An answer to the clock question that waited meanwhile is thrown away (it made the clock wrong by half of the time, 90 m at 174 m/s). When two begin before one knows of the other (same moment, or the browser, where nothing arrives while the game is busy), `netMakeRoom` lets the one with the higher number begin again beside the other. Before, two 747 half a second apart started 80 m behind each other and collided in 1 of 3 runs.
- The flight goes on behind the menu (autopilot when in the air); no holding, no slow motion for others.
- Foreign plane files go through the same checks as imported ones, are marked `Plane::old` and never appear in the own menu or folder.
- Connection: NSURLSessionWebSocketTask, WinHTTP, own client on Linux (OpenSSL loaded at run time only for wss). An address without `wss://` means wss, except for localhost, numbers and .local: ws with port 8747 (`netUrl`).
- Tests: `node tests/net.js build/linux/flugsimulator 36 [delay ms] [server restart after s]` starts the server and four players without a window. Result: others are drawn within 0.2 m of the truth (median), also with 80 ms uneven delay. `--net <address> name=.. type=.. scen=.. secs=..` is one such player, `shot=<bmp>` stores a picture. `node tests/crash.js build/linux/flugsimulator [seconds] [delay ms] [m/s]`: head-on collisions without a jump, and a made-up player with true and false claims. `--ai 23 12`: traffic changes hands every five minutes. Tested with 2,200 damaged messages under AddressSanitizer and 21,000 against the server.
- Time (`Net::tick`): the others are placed at the time of the picture, which goes on by the same `dt` as the own plane; differences from the clock of the server fade in. Before, the clock was read anew in the middle of each picture, cut to whole milliseconds, and corrected in jumps: at 174 m/s the others trembled by 9 cm (95 %) with single jumps of 1.1 m, now 0.2 cm and about 1 cm. What is sent is the plane as the own picture shows it (`prevPos` to `pos`), not after the last whole step. Test: `node tests/smooth.js build/linux/flugsimulator 22 [delay ms]` (`--net` with `trace=1`).
- Planes of the computer: the server stamps its messages with the time of the last step, not of sending. The two timers (33 and 100 ms) drifted against each other, every 4.5 s the planes hopped by up to 6 m.
- Steps of the server: `AirTraffic::step` cuts the time into equal parts. With parts of 1/30 s and a rest, a timer of 34 ms left .7 ms at the end, the speed on the ground (place by time) came out a third too low, and the others jumped by up to 7 m on the runway, ten times a second. `test_traffic.js` compares sent speeds with the way.
- Wheels of planes from the server: first the plane is put on the ground that this game shows (`settle`: a mass on a spring, so it sinks in at the touchdown), then `Track::wheels` finds how far each wheel is pressed in. The other way round they were inside the hull or hung in the air.
- Blur of fast flight in the cockpit (`uMB` in `FS_COMP`): `moveU` gives the shader the movement of the nearest eight other planes. Before, they were taken for things that stand on the ground, and a plane flying alongside was smeared by the whole own speed.
- macOS part: written and syntax-checked against stand-in headers on Linux only.

**Updates (2026-12-25), `core/update.*`, `.github/workflows/release.yml`:** the version is the number of commits (`build/gen/version.h`). Every push builds all three systems on GitHub; on main the result becomes the release `v<number>` with `version.txt` (version, then name, size and SHA-256 of each file). In the game, menu *Version*: nothing is contacted before the button is pressed; loads, checks size and hash, puts the file in the place of the running program, offers the restart. macOS app: as a whole through `ditto` and `replaceItemAtURL`; Windows: the running file is renamed to `.alt` and deleted at the next start; Linux: `curl`, path of the file in `FLUGSIMULATOR_EXE`, because the program runs from a copy in memory. Trust: HTTPS and the GitHub account, no signature of its own. Test: `--update <address of a folder/>`.

**Watching others (2026-12-25)**
- Crashes of other players: only the impact travels (last `NState`: place, speed, attitude, rotation, kind, fuel); fire, explosion and debris come from an own `Wreck` in `Game::wrecks` (at most 4, 600 particles each, 3 minutes). A camera that follows the plane stays for 14 s. In the cockpit the particles need the projection of the world (`setUbo(F, 16)`) and are cut out where the cockpit is (`uAcT`).
- Name tags (Y, on German keyboards Y and Z both work) in every camera. Players always; planes of the computer in the air within 15 km, farther after a movement of the mouse outside, on the ground only within 500 m. In the cockpit `Renderer::probeCockpit` reads single pixels of the cockpit picture through a buffer a few frames later, so tags disappear behind posts and panels without waiting for the graphics card.
- Camera 5 "Vom Tower" (C, Shift+4): closest tower, same telephoto logic as camera 3. Steinalm and Inselfeld got a small tower (native version only, left out of the comparison with the original).
- Way of a plane of the computer (Shift+Y, button "Weg"): `AirTraffic::route`, `Renderer::drawRoute`; faint where hills or houses are in front. Players who do not fly the traffic get the routes one by one behind the traffic message. On the ground exact; in the air it leaves out holding and the exact curve of turns (`--ai` prints how far planes are from the line of 40 s before: median 12 m on the way, more while turning).
- Callsigns: `Bot::call`, fixed for each number and visit, invented airlines and registrations; the same list is `CALL` in `server/radar.js`. A click on a line of the tower's list is the same as a click on the plane.
- Tower (Enter, Shift+Enter asks for a slot): `AirTraffic::tower` runs twice a second where the traffic is flown. It lists all movements with their time (`board`: fixed ones first, then the others in the order in which they can be there, `gap`: 100 s between two landings, 75 s otherwise, 140 s after a light plane at Nordhaven, because it rolls almost to the end, and more at the small airports, where the planes of the computer move one at a time) and gives a player the first free time that can be reached (`slots`). `held` keeps it free: planes of the computer neither start nor come in then. Lapses 75 s (landing) or 60 s (start) after its time. In multiplayer the wish is one byte behind the own state, list and slots follow the traffic message, so the server knows nothing of it. Airport: the closest, or chosen in the panel. Test `--tower 24`: about 160 slots used, nobody in the way, all unused ones lapsed, traffic goes on. The estimates follow the real progress (way left, speed, time since the last start), and a time once told is kept (`told`) and runs down until it is clearly wrong; computed anew as "now + constant" it stood still for half of the push-back. `--tower` prints how often times stand still or jump and how wrong they were. The times are estimates; `eta` follows the way with the speeds of Route and Final (flaps, height, wind) and is also what `mayLand` and `mayGo` use; with fixed 84 and 35 m/s jets came 30 s and light planes 100 s later than shown. If the speeds in `tick` change, change `eta` too.
- R asks first; alone the flight rests meanwhile. After a crash R restarts at once.
- Sound when changing the plane: `Sound::change` runs a second set of parts ahead for the new plane, including the sound still travelling through the air, and exchanges them in one step. `--sound switch.raw` prints loudness and brightness after each change.

**Next steps**
1. **Phase 11, Windows: done 2026-12-25, runs on the user's Windows PC.** `platform/win/main.cpp`, `make win` (cross-compiled on Linux with clang, lld and mingw-w64), 1589760 bytes = 107 % of the old limit with updater, routes and crashes of others, see "Size on Windows" below.
   - Win32 window, WGL 4.1, scan codes to e.code names, GDI outlines (Arial, Segoe UI, Bahnschrift), WASAPI, SAPI, XInput, `%APPDATA%\Flugsimulator`, UTF-8 and per-monitor DPI through `app.manifest`. No console window (user's wish); test options answer in the console the program was started from.
   - Tested in Wine 9 with Mesa llvmpipe: shaders, `--selftest` against the original, `--reg747`, 40 damaged plane files, picture against the Linux build, menu, flight, mouse, keys, full screen, saved settings, folders and plane files with umlauts. The user confirmed that it works on Windows; which parts were tried is not known in detail (gamepad, speech, several screens).
   - Wine here needs an environment without `TMP`: `env -i HOME=... PATH=/usr/bin:/bin DISPLAY=... WINEPREFIX=... /usr/lib/wine/wine64 build/win/Flugsimulator.exe ...`
   - Size on Windows: `-Oz` instead of `-Os` saves 264 KB for 2 to 6 % more computing time; own `__verbose_terminate_handler` saves 50 KB. `tools/pack.js` and `core/unpack.cpp` (own text packer: ten contexts, mixing, arithmetic coding) replaced DEFLATE and save 54 KB on every system for about 0.3 to 0.6 s at the start. Still possible: no unwind tables (40 KB, but useless crash reports).
2. **Phase 12:** test on a real Windows PC together with the user.
3. **AI traffic (user's wish, 2026-12-25): first version done,** see below. Ideas left: sound of planes that are not in focus, radio, traffic symbols on the navigation display, planes from files as traffic, wind-dependent runway, pushing tug.
4. **Multiplayer (user's wish, 2026-12-25): first version done,** see above. Ideas left: chat, list of players on the map, saving the world of the server over a restart.

- **Browser version from the C++ code (user's wish, 2026-12-26).** `make web` compiles the same core with Emscripten into one page, `build/web/Flugsimulator-Browser.html`; `platform/web/` is its system layer. Section 1 still holds for the original, which stays frozen.
  - WebGL 2 is OpenGL ES 3.0. Differences: `core/gl.h` (first line of the shaders `GLSL_HEAD`, small substitutes), `#ifdef GL_ES` in the shader patches, `#ifdef __EMSCRIPTEN__` or `WEB` in the core. No textures with several samples: the picture is resolved by `glBlitFramebuffer` (plain average instead of weighted by brightness). No `gl_SampleMask`: the glass of the planes uses alpha to coverage (`Renderer::glass`).
  - Nothing may wait, the page has one thread. The frame limiter leaves out pictures (`Game::pace`). Only while loading `platPresent` hands over to the page, with Asyncify for the few functions named in `WASYNC` in the Makefile; a new function between `webMain` and `progress` has to be added there.
  - Text: the browser draws each letter large, `platGlyph` follows its outline (marching squares). Sound: pieces of 10 ms lined up ahead of time, the lead grows after a gap. Files: IndexedDB. Settings are read before the game starts.
  - The game server hands the page out (`server/game.js`) and marks it with `<meta name="flug-server" content=".">`; then the page writes the server's address into the settings before the start. With `WEB_JOIN=1` the mark also has `data-join`, and the game connects at once (`appJoin`).
  - Checked in Chromium with a software renderer: `node tests/web.js <dir> <native program>` (needs Playwright). Six views at 640 x 400, low quality: on average 1.3 to 4.8 of 255 away from the Linux program, only at edges and light points. CPU time of the game in the A320 cockpit at 1600 x 900: 8.9 ms per picture. **Not tested: real graphics cards, Firefox, Safari, gamepad, how it sounds.**

## 12. Planes as files, Boeing 747-8 (user's wish, 2026-12-25)

User's decisions: 747-**8** (passenger); importable format = **own readable text files** (no .glb). All three planes stay built in *and* exist as importable files. If the program gets close to 1.4 MB, planes may move out into import-only files (first the 747, then the A320, the Cessna stays as long as it fits); realism must not suffer from the limit.
Backup of the state before: scratchpad `before747/` (sources and game).

Design:
- `flugzeuge/c172.flugzeug`, `a320.flugzeug`, `b748.flugzeug` are the source of truth. `tools/pack_planes.js` deflates them into `build/gen/planes_gen.h`; the game reads built-in and imported planes with the same loader (`core/plane.*`). Files contain data only, never code.
- Sections: `[info]`, `[physics]`, `[start]`, `[shape]`, `[move]` (part -> translations/rotations driven by named channels), `[paint]` (numbers for the hull shader), `[lights]`, `[engines]`, `[sound]`, `[crash]`, `[cockpit]` (the recorded calls as text lines; displays chosen from `analog`, `airbus`, `boeing`).
- `Aircraft` = propeller model, `Jet` (was `A320`) = jet model; both take every number from the file. Control law `fbw` or `yoke`.
- Import: drop a file on the window, menu button, or folder `~/Library/Application Support/Flugsimulator/Flugzeuge` and `Flugzeuge` next to the program.
- Order: format and loader, Cessna and A320 as files (`make tests` must still match), import and menu, then 747.
747-8 figures (Boeing D6-58326-3 rev. E, January 2026, https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-8_Rev_E.pdf; its drawings are pictures, so text extraction finds only the captions: use `pdfimages`): length 76.25 m, span 68.40 m, tail span 21.99 m, hull width 6.50 m, nose to nose gear 7.74 m, wheelbase 29.66 m, wing and body gear 3.07 m apart in length, tracks 10.99 and 3.83 m, engines 11.93 and 21.18 m from the centre with inlets 27.25 and 35.86 m behind the nose, doors 9.5 / 22.9 / 34.7 / 46.3 / 60.8 m, pilot's eye 5.54 m behind the nose and 8.71 m up (half a degree nose-down), OEW 220,128 kg, MTOW 447,695 kg, MLW 312,071 kg. Read off the drawings (about +-5 cm): hull outline, wing and tail plan, cross-section (circles of 3.25 and 2.43 m radius, centres .80 and 2.66 m above the main deck floor, straight walls between them).
Contradictions in the document: table 2.3.2 gives 9.44-9.84 m for the top of the upper deck, but side view and cross-section both give about 10.1 m (used). The text puts 23.11 m at the front of the belly fairing, all drawings show it at about 20.9 m (used). The wing tip is 6.5-6.8 m above ground in the table; the model has 7.4 m as in the side view, because it does not bend and is mostly seen flying. Nacelles: 3.20 m in the text, about 3.4 m in the drawings (used: 3.37 m).
Other sources (EASA TCDS IM.A.196, Boeing approach-speed list 2026, Boeing AERO Q3 2010, FlightGlobal, Wikipedia): wing 554 m2, sweep 37.5 deg, 4 x GEnx-2B67 296 kN, fan 2.66 m with 18 blades, VMO/MMO 365/.90, cruise .855, approach 153 kt, cabin windows 273 x 388 mm. Only from flash cards: flap limits 285/265/245/235/210/185, gear 270.

**State 2026-12-25: finished.** 1,259,937 bytes as .app (85 %), 1,235,344 as single file, so all three planes stay built in.

| Where | What |
|---|---|
| `flugzeuge/*.flugzeug` | the planes, source of truth, format in `flugzeuge/FORMAT.md`. `tools/pack_planes.js` packs them |
| `core/plane.h`, `plane.cpp` | parser, numbers of the physics (`PROP_NUM`, `JET_NUM`), look, crash pieces, list `PLANES` |
| `core/models.cpp` | `[shape]` -> meshes (`Shaper`), `[move]` -> matrices (`readRig`, `planeParts`), channels (`CN`, `channels`) |
| `core/cockpits.cpp` | `[cockpit]` -> panels and controls |
| `core/physics.cpp` | `Aircraft` (propeller), `Jet`; `yoke 1` = conventional controls, the autopilot uses the same inner loops as the Airbus |
| `core/glass747.cpp` | Boeing displays; `TerrMap` is shared with `glass320.cpp` |
| `tools/patches_planes.js` | hull shader reads places and colours from `uG[60]`; names in `core/plane.cpp` (`PN`) |
| `tools/make_planes.js`, `record_cockpit.js`, `head_*.txt` | wrote the Cessna and A320 files once from the original |
| `tools/cockpit_a320.py` | writes only the lines between `# lining` and `# lining end` in the cockpit of the A320 (window frames and their glass (material 61), walls, ceiling, consoles, seats, glareshield, trim): `python3 tools/cockpit_a320.py flugzeuge/a320.flugzeug`. The rest of that file is edited by hand |
| `tools/cockpit_b748.js`, `shape_b748.py` | wrote the 747 file: `node tools/cockpit_b748.js .. ck.txt; python3 tools/shape_b748.py flugzeuge/b748.flugzeug ck.txt` |
| `tools/flightdeck_b748.py` | writes the flight deck of the 747 (lining, window frames, panes, glareshield, consoles, columns, pedals, seats, rear wall) between the marks `# deck begin` and `# deck end` of the plane file, nothing else: `python3 tools/flightdeck_b748.py flugzeuge/b748.flugzeug` |
| `tools/cabin_c172.py` | writes the cabin of the Cessna (lining, windows with glass, doors, glareshield, floor, pedals, seats, baggage area) between the marks `# cabin` and `# cabin end` of the plane file, nothing else: `python3 tools/cabin_c172.py flugzeuge/c172.flugzeug` |

Tests: `--load <files>` checks plane files, `--export <dir>` writes the built-in ones, `--fly x.bmp plane=<file>` flies one, `--shot x.bmp jet=2 flaps= sb= n1= gear=`, `--reg747` (747 only: landings, take-off, cruise, held keys). `make tests` compares Cessna and A320 with the original as before (engine meshes with tolerance: normals now follow the stretched shape). 240 damaged files went through a build with address and undefined-behaviour checks without a crash.
Known results: 747 autoland 216 ft/min calm, 324 in a thunderstorm; over 8 gust patterns 227 on average, 323 at worst (`flare 24`, `push .05`). Take-off 1,058 m at 289 t, cruise Mach .857, 10.1 t/h.
Imported planes: `Game::importPlane`, copies in the settings folder `Flugzeuge/`; nothing is deleted while the game runs, an older version of the same file only disappears from the menu.

## 13. Bücker Bü 131 and Messerschmitt Me 262 (user's wish, 2026-12-25)

The user asked for an old biplane and a German fighter jet of our choice. Me 262 instead of a Eurofighter: purely German design, subsonic, so the jet model fits; the Eurofighter would need supersonic drag, afterburners and its own control laws.
Both are built in (numbers 3 and 4; the order of the first three stays, saved settings store the number).

| Where | What |
|---|---|
| `tools/shape_bu131.py`, `shape_me262.py` | write the plane files: `python3 tools/shape_bu131.py flugzeuge/bu131.flugzeug`. `head_*.txt` hold the numbers up to `[crash]`: change those and run the script, not the `.flugzeug` file |
| `tools/outside_bu131.py` | read by `shape_bu131.py`: cowling, skins, struts, wires, propeller and gear of the Bücker. No drawing or photo was at hand; the hinges must stay on the lines of `hinge` |
| `tools/cockpit_me262.py` | read by `shape_me262.py`: cockpit of the Me 262 (frames, hood, consoles, seat, floor, controls). Fits around the bars and above the wing skin of the outside, which it leaves alone |
| `tools/plane_kit.py` | hulls with real cockpit openings (one skin whose cross-section stays open at the top), panel with bezels, tubes, plates |
| `core/gauges.cpp` | `displays dials`: round gauges from `[gauges]`, checked when the file is loaded |
| `tools/patches_planes.js` | materials 60 to 64 (painted skin with camouflage and lettering, canopy glass, engine pods, wood, leather), `uG` has 72 rows now. Glass covers one of four samples (`gl_SampleMask`), so it needs no sorting; without multisampling it looks solid |
| `Plane::dials()` | an old plane: no voices, no automatic full thrust at the stall, light of the small cockpit |

Changes for all planes: tailwheel (`wheel` with `steer` behind the centre of gravity, `ridePitch`), planes without flaps, `horn 0`, jets without reverser, autobrake and airbrakes, the stall warning of propeller planes follows the numbers of the file (Cessna unchanged).
Figures: Bü 131 span 7.40 m, length 6.62 m, 13.5 m2, 11 degrees sweep, 380/670 kg, 105 hp, 183 km/h, climb 2.8 m/s. Me 262 span 12.5 m, length 10.6 m, 21.7 m2, 3,795 kg empty (used: 4,050 kg with guns and armour), 6,473 kg loaded, 2 x 8.8 kN, about 870 km/h, 1,200 m/min, approach 230 to 250 km/h, limit Mach .84 to .86. They come from search results (Wikipedia, airpages.ru, Wendel's notes and others), the pages themselves were blocked here. Outlines are drawn by eye, not measured as with the 747. Not modelled: nose heaviness of the Me 262 near its Mach limit, flame-outs when the throttle is moved too fast, guns.
Test: `--regplane 3` and `--regplane 4` fly the flights of `--reg` with one of them.
Checked on 2026-12-25 on Linux (software renderer): numbers against the original, `--reg` and `--reg747` unchanged, 800 damaged plane files under the address and undefined-behaviour sanitizers, multiplayer with both planes, crashes, smiley. Windows program built (1,595,904 bytes, about 100 KB more), neither it nor the Mac version has been run with the new planes.

## 14. Flight physics checked against documents (user's wish, 2026-12-25)

`make perf && build/perf` flies all planes over flat ground and compares its figures with documents (and since section 21 checks how each plane stalls); GitHub runs it with every change. `build/perf --top` climbs to the highest altitude on the autopilot.

| Plane | Sources |
|---|---|
| Cessna 172S | Pilot's Operating Handbook 172SPHUS (befa.org): speeds, climb, cruise table, stall, glide, take-off, landing. Speeds there are indicated; near the stall the indicator shows about 5 to 8 kt less than the real figure |
| A320-214 | EASA.A.064 issue 63 (limits, weights); Airbus, Getting to grips with fuel economy (holding fuel FL100 over weight, 250/300/.78, optimum level); OpenAP of TU Delft (mean climb rates of real flights, engine data of ICAO); Fenix Simulations (cruise fuel and N1 at FL350, 65 t); Wikipedia (field lengths of Airbus) |
| 747-8 | Boeing D6-58326-3 rev. E: payload-range chart (fuel per mile over weight, read off by eye, about 2 %), runway charts; Wikipedia (43,100 ft) |
| Bü 131 B | Wikipedia after Bridgeman 1946 and others: times to height, speeds; Hirth HM 504: power, rpm, consumption |
| Me 262 A-1 | US Pilot's Handbook of 1945 (zenoswarbirdvideos.com): stall, runway, speeds, weights; Wikipedia: climb, ceiling, range; Deutsches Museum: consumption of the Jumo 004 |

What was wrong before: no stratosphere, Mach number with the speed of sound at sea level, airspeed indicator without compressibility, propeller planes burned a thousandth of their fuel, Cessna engine 12 % too weak, A320 35 to 50 % too thirsty, Me 262 climbed three times too well at 9,000 m, Bücker had a ceiling of 2,500 m, altitude knob ended at 39,000 ft for all planes.
Engines: thrust follows the corrected fan speed and the pressure, fuel follows thrust (`Jet::forces`). Propellers windmill when the engine stops. Wings break at 1.5 times the certified load.
Fitted by an optimiser within physical limits: drag, wing efficiency, thrust over Mach number and pressure, propeller curves, stall angle. Taken from documents and not fitted: areas, weights, power, limits.
Estimates without a document: roll rates (except A320), moments of inertia, tail sizes, stall speeds of the A320 and 747 without flaps, landing distance of the Me 262 (the game needs 850 m from 15 m, the handbook asks for a runway of 1,140 to 1,330 m).
Not modelled: mixture lever, icing, engine limits over time, step climbs by themselves (a full 747 reaches about 34,800 ft and higher only after burning fuel).

## 15. Clouds, wakes in clouds, distant trees, tower camera (user's wish, 2026-12-26)
- **Streaks and halo around aircraft in clouds.** The cloud pass stopped at the aircraft, so its outline moved through the averaged frames and left smears, and the coarse cloud picture gave it a pale edge. Now the clouds do not
  see aircraft at all (`isPl`, spheres from `Renderer::wakeU`); `nearC` in the comp shader adds what lies between camera and aircraft, and at the outline the pixel is split by the share the aircraft covers.
- **Blue fringe between trees and the clouds behind them** (2026-12-31). The cloud pass stopped at the tree, so the points of the coarse cloud picture that hit a leaf held no cloud, and a pixel half leaf, half sky counted as tree and got none at all. Finer clouds alone left two thirds of it. Now:
  `FS_SKY` writes 1024 into the alpha value, all others at most 1: after the samples are averaged it is the share of the sky in the pixel, also in WebGL (`FS_HI` and the marks of the fan in `FS_RSV` respect it). What lies in front of all clouds no longer stops the rays (`enter`, `before`); they go as far as what is seen next to it (`behind` in the cloud pass), up to the sky or a mountain. `behind` in the comp shader gives the cloud to the share of the sky only.
  Pitfall: the middle of a point of the cloud picture often lies exactly between two pixels. Both passes must take the depth of the same one (`pixOf`), otherwise single rows of cloud appear over distant mountains. Not changed: a camera inside of the cloud layer, and the edge between something close and a mountain that has clouds in front of it.
  Checked in software OpenGL, `--shot x.bmp x=-10 z=4 agl=7 wx=wolkig hour=11 hdg=162.6 pitch=10.2 fov=7`: blue pixels where the same view without trees shows cloud 799 before, 14 now. The views of `tests/views.txt` are the same but for single pixels at such edges. Cloud pass 3 % (town) to 20 % (a tree fills the picture) slower; not measured on a graphics card.
- **Wakes in clouds** (`core/wake.cpp`). Two vortices, b0 = pi/4 b apart, circulation m g n / (rho V b0), sink rate circulation / (2 pi b0). In those units the flow is the same for every aircraft, so it is computed once while loading (0.4 s):
  16 vortices per half of the wing, elliptical lift, rolling up by themselves; the table says for each place and age (128 steps up to 4.5) where the air came from. A map seen from above (900 m and 7 km, chain 9 of `Trails`) gives
  height of the path, distance to the side, age and b0; `dens()` reads the cloud at the origin of the air. Checked: a flat cloud top gets a trench with a curl on both sides, then a sinking mushroom with a narrow slit above it.
  Published figures that fit: less than a wingspan apart, some hundred feet per minute, level-off 150 to 270 m lower (Wikipedia, Wake turbulence); exhaust heat and mixing evaporate droplets (Wikipedia, Contrail, Distrails).
  *Estimates*: share of the droplets that evaporates (jet 0.8, propeller 0.2 in the middle), small eddies, how long it stays (40 to 260 s, less in turbulence). *Not modelled*: ground effect, wakes in steep climbs above 50 degrees, wakes that push other aircraft around.
- Clouds near the camera have a crisper edge (`gain`), shorter steps and some shade in hollows. Every ray is shifted by a random part of a step, otherwise rings appear (see the next point). Cost: clouds 10 % slower, with a wake in view 35 to 60 %.
- **Lines in the clouds** (2026-12-26, two attempts). In empty air a step is 1.7 times as long (1.5 in a wake), but the random shift at the start of the ray covered less than that. The rest was left out by all pixels and frames at the same distances: contour lines on the clouds, big ribs around a wake.
  First attempt (version 44), wrong: steps at the same distances for all pixels, the sample anywhere within its step. Nothing is left out, but how deep the first sample lies in a cloud then depends on where in the step the cloud begins, and that repeats with every step: ribs across distant towers, clearest from above in thunderstorms.
  Now the whole ray is shifted by a random part of its first step, in its full length, and the samples follow at full steps. The depth is then random everywhere. Short steps in a wake undo the shift (all rays leave it at nearly the same place), so a ray is shifted anew when it leaves one (`loose` in the march); without that there were arcs and blotches behind the wake.
  Checked against a picture with steps 8 times as fine. Not the cause: the light (48 instead of 5 samples left the lines in), the limit on short steps in a wake, the weight of the first sample.
- **A square around the wake** (2026-12-26), seen where a wake comes out of a cloud. Three causes, found by comparing with the same picture without a wake (`nowake=1`), contrast 12 times:
  A ray that left the wake was shifted by leaving out a random stretch. Inside a cloud that is a gap: one looked deeper and saw a dark frame. Now it takes one step of random length that counts like any other (`sh` in the march). This was the main cause.
  The steps jumped from short to long at the edge of a box, and long steps find a cloud a little darker. Now they grow evenly into the step outside (`wkStep`).
  The table faded to zero only in a narrow strip along its sides, and at the top, 1.6 above the flight path, it was cut off where the air had still moved by up to 0.35. Now it fades wide and round, in the same shape as the steps.
  No arcs behind the wake (see the point above), curls unchanged, cost of the cloud pass the same or slightly less.
- **Fire and smoke of a crash showed through clouds** (2026-12-26). Particles are drawn over the finished picture and knew nothing of the clouds. `clearTo()` in the vertex shader of the particles now looks along the line from the camera to each corner (8 to 48 samples, shifted per particle) and dims the particle by what lies in between. *Not modelled*: a fire does not light up the cloud around it.
- **Rain** falls only where a cloud is above (`rainAt`, `cloudAt` = coarse part of the shader's density, must stay equal to it). Before, it stopped 100 m above the *possible* top of the layer, in thunderstorms more than 1000 m above the clouds in the picture. Above the rain clouds the light is no longer dimmed.
- **Pale planes in front of dark clouds at dawn** (2027-01-01). Through a long lens there is haze in the air (`uVe`, `airPath`). It lay on the ground, on planes and on contrails, but not on clouds: a plane 6 km away took on the colour of the bright sky, the cloud far behind it stayed dark, and the plane looked like a pale shape cut out of paper. In reality nothing can be darker than the haze in front of it, and the further away, the more haze. Now `veil()` gives clouds the same haze at their own distance, in the cloud pass and in `nearC`. (The fade by zoom that stood here is gone, see the next point.)
  Checked in software OpenGL with the new options `tele=1 zoom=` of `--shot`: `--shot x.bmp jet=1 gear=0 ac=6000 pitch=5 achdg=260 agl=5 x=-10 z=4 hdg=60 fov=.6 tele=1 zoom=40 wx=bedeckt hour=5.7`. Views without a long lens: not one pixel differs (two views). *Simplified*: the haze has the brightness of the free sky, also below a closed cloud layer, where less light arrives. *Not changed*: cirrus gets no such haze.
- **Haze that came with the zoom** (2027-01-01). In the free camera the picture suddenly went pale between zoom 8 and 12, and only while the plane was more than 900 m away: the haze of the long lens was faded in there. Zooming brings no air into the way, so haze must never depend on the zoom, on the camera or on the distance of the plane. In rain and mist it was also counted twice (20 % instead of 56 % of the contrast left at 2 km), and it was reckoned as if the camera stood on the ground: from 10 km up a zoomed view showed nothing but haze.
  Now `airHaze()` gives the haze that clean air has and the weather in the game lacks, from the weather alone, and `uVe` brings it into every view, cockpit included, with the height of the camera above the land around. It is never taken away: what rain, mist and storms have of their own (`Haze::own`, into `uHaze.x`) is made smaller by it, so that both together are as thick at the ground as the weather says. Shimmer and blur (`airPath`) no longer have a threshold, they grow with the magnification by themselves; the lens (softness, grain) starts from nothing at zoom 4.
  *Must stay as it is*: planes high up or far away, seen from the tower and from the ground, were tuned by the user. First with the 1800 m high layer of old: those views did not change, but in clear weather the mountains 40 km away nearly vanished from every normal view. Now the layer is thinner and 4000 m high (`AIR_H`, the same number in `tools/patches.js`), with the same haze up to 9000 m. High planes: no visible difference. 9 km away at 6 degrees: the plane has slightly more contrast. Under a closed cloud layer and in rain the long views are clearer than before, on purpose.
  *Order of the weathers* (found in the review): first nothing was added in mist at all. Its own layer is only 420 m high, so above it the air was clearer than on a clear day. Clouds and mist now have more haze higher up too. Visibility along a level line in km, at 0 / 600 / 1000 / 2000 / 3000 m: clear 101 / 120 / 135 / 177 / 231, fair 69 / 82 / 92 / 121 / 157, cloudy 56 / 68 / 76 / 100 / 131, overcast 44 / 53 / 60 / 80 / 104, mist 10 / 28 / 42 / 73 / 97, storm 27 / 36 / 43 / 63 / 89, rain 14 / 19 / 24 / 40 / 62. The weather of the menu counts from sea level, so the order also holds over mountains. Live weather has a measured visibility: there the clean air never has more haze than that, at the ground the pictures for 350 m, 5, 20 and 60 km are the same as before all this. *Old, not changed*: a faint line at the sea horizon above mist.
  *The far sea*: beyond the ground mesh the sky shader draws it, without depth, so it got no haze and a hard band stood at the horizon from 5 km up. The composition now works out where the ray meets the sea (`seaP`).
  Cost: nothing measurable in normal views, about 10 % at zoom 7, where shimmer and lens did not run before. *Not changed*: the deep blue sky of long lenses (`skyK`) still grows with the zoom.
- **Distant trees**: of each block of four one stays, chosen at random. Before it was always the same corner, which made rows.
- **Ground missing in the tower view**: `World::bounds` gave the tiles of level 6, half outside the map, the height of the sea. A zoomed view from Steinalm that did not reach down to sea level lost all ground (12 of 237 random views, now 0 of 248). Also the near plane looked for ground only up to 2.2 km (11 of 9000 views).
- Test options: `--fly` with `alt= x= z= hdg=` (start in the air), `back= up= side= turn= tilt=` (free camera), `nowake=1`, `prof=1`, `tops=1` (cloud tops and rain along the path), `--fly x list=<file>` (one picture per line, the world is built once).
- **Open: a grid on thin cloud edges** (postponed at the user's wish). The points where a ray looks into the cloud are up to 170 m apart and start shifted by `ign()`; one hit makes a thin wisp nearly opaque, so the pattern of `ign()` shows until enough frames are averaged. Version 34 has it too.
  Tried and taken out again: when a ray enters a cloud, go back one step and go on with 0.3 of the step, growing by 1.45 inside; ask for the light again only after the view has lost a quarter; mix 0.6 of the 3x3 mean into the new frame in FS_CTAA. The grid was gone. Cloud pass at 640x360 in software: version 34 about 50 ms, now 57 to 88, with the fix 64 to 98 (one unexplained outlier of 399), its first form without growing steps 100 to 141.

## 16. Eurofighter Typhoon (user's wish, 2026-12-26)

The user asked for a Eurofighter of the current generation and for what was missing for it (chapter 13): supersonic drag, reheat, own control laws. Built in as number 5, `id ef2000`. Model: single seat as built today (Tranche 4, German colours, serial of the 34+xx batch, no badge of a squadron; the first German one flew in July 2026). Outside there is no visible difference to a late Tranche 3.

| Where | What |
|---|---|
| `tools/shape_ef2000.py`, `interior_ef2000.py`, `cockpit_ef2000.py`, `head_ef2000.txt` | write the plane file: `python3 tools/shape_ef2000.py flugzeuge/ef2000.flugzeug`. `interior_ef2000.py`: canopy, sills, tub, seat and glareshield, seen from inside and through the glass from outside; `cockpit_ef2000.py`: panels, controls and what only the pilot sees. The wing is built from own lofts, because slats and flaperons have the same depth along the whole span |
| `Jet::fighter` | control law: load factor and roll rate, limits of +9/-3 g and 25 degrees, unstable plane (the moment of the air is measured and cancelled, `aeroM`), rolls around the flight path |
| `Jet::forces` | tables over Mach number (`mach`, `wave`, `clm`, `acm`), thrust after Mattingly, reheat (`ab`), parachute (`chuteOn`, shown through `rev`) |
| `casOf`, `tasFrom` | shock in front of the pitot tube above Mach 1; below nothing changed |
| `core/glassef.cpp` | head-up display and three screens. The HUD lies exactly on the world: glass .38 m wide, .71 m in front of the eye; if eye or glass move in the plane file, `FX`, `HX`, `HY` have to follow |
| `Renderer::drawGlow` | parts `flm...` and `hud...` are left out of the normal drawing and added on top |
| `Sound::travel`, `bang` | nothing is heard before the shock arrives, then a double bang; time checked against theory (0.01 s) for Mach 1.2 to 2 |
| network | no new format: jets send the reheat in the byte of the propeller speed |

Sources: Wikipedia (Eurofighter Typhoon after Jane's, Brassey's and others; Eurojet EJ200 after the Rolls-Royce data sheet): 15.96 x 10.95 x 5.28 m, 51.2 m2, 53 degrees, 11,000 / 16,000 / 23,500 kg, 4,500 kg of fuel, 2 x 60 / 90 kN, 21 to 23 and 47 to 49 g/kNs, Mach 2.0 (design; the Austrian army names 2,495 km/h), 1,530 km/h at sea level, Mach 1.5 without reheat, 315 m/s, +9/-3 g, less than 8 s from brakes off to lift-off; skybrary: 300 m take-off run, 700 m for landing. `build/perf ef2000` compares 10 of them.
Estimates: outline (drawings were not reachable from here), inertia, drag polar, stall and approach speeds (140 kt at 13.5 t), roll rate, gear limit 290 kt, size of the parachute, autobrake (a help of the game). The flight without reheat is fitted to the maker's Mach 1.5; an evaluation in Singapore measured 1.21 with weapons.
Not modelled: missiles (dummies; the gun came later, section 30), radar, helmet display, arrester hook, refuelling, low speed recovery on its own, fuel tanks outside.
Tests: `--regplane 5`, `--shot x.bmp jet=5 ab=1 n1=100 alpha= sb= rev=1`.

## 17. The real world (user's wish, 2026-12-26)

Offline and on servers without a map nothing changes: the invented world, made by the program itself. A server started with `--map <file>.karte` gives out a piece of the real world, and the game streams it as tiles. Users decide in the menu whether tiles are kept on the disk (off by default; 500 MB, 1 or 2 GB).

**Data** (`server/map/`, Python, only for building a map): Copernicus GLO-30 heights, ESA WorldCover 2021, Overture Maps (roads, railways, water, buildings, airport surfaces), OurAirports. All free, see the credits in `sources.py`; the game shows them in the menu, the radar page too. Photon is only a search for names and holds no terrain or roads, so the world cannot be made from it.

**Flat map:** Lambert's conformal conic projection of EPSG:4839, x east, z south, metres, the same in `map/geo.py` and `place.js`. Distances are right to about 0.1 %. North of the map differs from true north by up to 4 degrees at the edges; all headings in the game are those of the map.

**File** `<name>.karte`: `FLUGKARTE1\n`, u64 place and u32 length of the index, tiles, index (gzip JSON). The id is made from the contents, so a tile never changes under its address `/map/<id>/<key>`.

| Key | Contents |
|---|---|
| `n_x_z` | 10.24 km, 512 x 512: heights in 1/8 m, shares of forest, fields, houses, bare ground, water and road |
| `f_x_z`, `o` | the same for 81.92 km in 1/2 m, and the whole map every 640 m |
| `v_x_z` | 5.12 km: roads, railways and streams as lines, aprons as triangles, buildings as boxes |
| `airports`, `ground` | text: runways and towers; net of taxiways and stands |

**In the game:** `realworld.*` (tiles, heights, surroundings), `real_gl.cpp` (textures that wrap around the plane, roads painted from above, buildings), `real.cpp` (entering and leaving, starts), `tilestore.*`, `inflate.*`. Physics count in metres of the whole map with double precision. The renderer has a movable origin (`World::org`, multiples of 81,920 m), so nothing trembles far from the middle. Shaders are variants made by `tools/patches_real.js`.

**Protocol:** no new version. The game adds `karte1` to its greeting, the server adds id, name, credits and "can search places" to message `I`. `T`: planes of the computer nearby. `O`: search for a place and its answer. Older games are refused by servers with a map, with an explanation.

**Planes of the computer:** `server/flights.js`, not `airtraffic.cpp`: that one knows only three airports and their fixed taxiways. Stand, push-back, taxi, take-off, route, approach, back to a stand; one plane at a time on a runway, 85 s or more between two landings. Nobody stays for ever here either (`job`): jets leave the map after one or two landings, light planes go into the hangar after a few flights or leave the map when its edge is closer than 60 km, flying schools fly circuits at the smaller airfields, one school at each. After the start of the server new jets come from outside, light planes from a stand with no player within 3 km. Times on the runways, for players too: `server/tower.js`, see section 29.

**On the ground and landing:** `Path` in `flights.js` is steered, not drawn: no turn tighter than `r` of the type, the nose wheel needs some metres, speed by the curve ahead, a loop where the way leads straight back; push-back is an arc driven backwards (`Path.push`). Heights on the ground come from the near tiles around each airfield (`landOf`), the same as in the game. What is sent is always the height of the reference point, in the air and on the ground (`h` and `lift`). Before, it was the height of the wheels in the air, so planes sank 3 to 5 m into the runway before they "landed". Landing: flare from `flare` metres, every touchdown with another sink rate (`sink`), then spoilers, nose down slowly, reversers and brakes. Not modelled: wind across, so no crab. `test_flights.js` reports turns above 30 (light planes 35) degrees a second and jumps.

**Who gets how much traffic (user's wish, 2026-12-26):** `server/busy.js`, real movements by ICAO code; `pull` and `choose` in `flights.js` share the planes out by it. Before, only small, medium and large counted: Frankfurt had 1 jet movement in 1.5 hours, Ramstein 7. Now about 20 an hour at Frankfurt with traffic 2 or 3 (in reality 52 on average), a fifth to a quarter of all. The 747 goes by the square of the number, so mostly to the hubs. Military airfields get no airliners. Within 25 km of a player four times as much and a little extra, within 70 km twice. Nobody flies to an airfield without a free stand of the right size; before, such planes vanished on the runway. Jets stay 20 to 70 minutes and are not counted while they are parked, so there are more planes in all (about 210 instead of 155 with traffic 3). `RULES`: Frankfurt never lands on 18/36 and only starts on 18. Runways are not used from both ends at once. In a queue only those who wait for each other in a circle may pass, as in `airtraffic.cpp`.

**In the browser:** the same code, no variants of the shaders.

- WebGL 2 promises 32 texture units, 16 of them for each kind of shader. One unit holds one texture of each kind (plain, array, 3D, cube) at the same time, so the seven of the real world share units whose other user has a different kind and is never read by the same program (`program.h`); nothing is bound again in between. The ground needs 15 in the fragment shader, the trees 7 in the vertex shader: **one more texture for the ground is possible, not two.**
- The clang of Emscripten 3.1.6 (Ubuntu) translates wrongly with `-msimd128`: its SLP pass moved the reads of `MapView::zoom` behind the write, so the wheel zoomed to the middle of the map, only in the browser. The pass is off (`-fno-slp-vectorize`, and for the linker `-vectorize-slp=false`).
- Smooth reading of 32-bit numbers (heights of the far level and the overview) is an extension in WebGL. Without it `glFloatLinear` switches to 16 bits: distant heights in steps of up to 2 m.
- `platFetch` uses `fetch` with `no-store`, otherwise the browser itself would keep the tiles on the disk. Tiles allow every origin and the page may load from every server, because the player can type in another one than the one that handed out the page.
- Checked in Chromium with a software renderer, map `muenchen`, 640 x 400, low quality: eight places and a flight, on average 1.8 to 4.4 of 255 away from the Linux program outside, 4 to 9 in cockpits (letters on the screen, clouds), only at edges, letters, points of light and clouds. Nothing on the ground is missing. A flight of 205 s that loads tiles and moves the origin: game without drawing 9.4 ms per picture (native 5.5), 99.9 % below 29 ms, longest 64 ms; one tile at most 19 ms. Memory of the program 370 MB with low, 530 MB with high quality. Central Munich: about 1,440 calls to WebGL per picture. **Not tested: real graphics cards, Firefox, Safari.**

**Tests:** `node tests/web.js <dir> <native program> real=<address>` compares places in the browser with the native program and reports every use of a texture unit above 31. `build/linux/flugsimulator --real <address> views=<file> out=<folder>` renders places and flies starts (options in `app.cpp`), `MAP=<file> node tests/net.js <program>`, `node server/tools/test_flights.js <map> [hours] [level]`, `node server/tools/test_radar.js`. Damaged maps and damaged messages were tried against a build with address and undefined behaviour checks.

**Known limits**

- Roads and railways lie on the ground: no bridges or tunnels. Heights come from a 30 m grid, so steep ridges are rounder than in reality.
- Trees and roofs are removed from the heights by calculation; a few metres of error remain, mostly in dense forest.
- Buildings are boxes with the real outline, size and, where known, height; roofs and fronts are invented. That includes airport terminals.
- An ILS is assumed at medium and large airfields with a hard runway longer than 1,700 m, whether or not there is one in reality.
- Runways, taxiways and stands are as complete as OpenStreetMap; small fields often have no taxiways, there planes park next to the runway.
- Planes of the computer sometimes pass each other closer on the ground than real ones would (about 5 close calls per hour of full traffic around Munich, 4 to 8 over all of Germany, most at the hubs, 1 with traffic 2).
- Land below sea level is raised to 0.8 m by the builder, because the game takes height 0 for the sea in about 30 places (`jsMax(height, 0)`) and some shaders. Open-cast mines such as Hambach are therefore much too shallow. The file format could hold down to -512 m.
- The sun stands as in the invented world, not by date and latitude.
- The version for the browser does not keep tiles on the disk: `platLoad` and `platSave` know only text and have to answer at once, which IndexedDB cannot do with this much data.
- The place search was tested with a stand-in that answers as Photon's documentation describes, not with a real Photon server.

## 18. Menu with a map, planned flights (user's wish, 2026-12-26)

The user wants a menu that does not have the world loaded behind it, with a detailed choice of the start on a map and a full flight plan; in flight only a settings window. Planes that fly a plan by themselves followed as a change of its own, section 22.

| Where | What |
|---|---|
| `core/flightplan.*` | airfields of both worlds in one list (`NavData`), start (`Begin`), fixes and destination (`FlightPlan`), the route worked out from them (`routeOf`: height, speed, course, time at each point, climb and descent, ground below), which point is next (`routeNext`, turns early). Knows neither game nor drawing: **a flight computer should start here** |
| `core/start.cpp` | menu -> world -> flight and back: `Game::go`, `build`, `realWait`, `toMenu`, `plannedStart` |
| `core/mapview.*` | the land of the map: the invented world is sketched once at 40 m per point (`mapSketch`, same shaders as the world), the real one comes from overview and tiles of the server |
| `core/menu.cpp`, `painter.h` | the page, the settings in flight (`dMenu`) |
| `core/minimap.cpp` | the map in flight, section 32 |

- `Game::Menu` means: no world is drawn or moved. Before the first flight `Game::W` is null and `built` false. After a flight the world stays in memory (the next start is quick), but rests, and so does the sound.
- `Game::rw` exists as soon as a server with a map is connected, first only with overview, airfields and tiles for the map. It is in use for flying only when `W == rw.get()`. Whatever arrives from the net before there is a world is made up for in `meet`.
- `appFrame` returns false when nothing was drawn; then nothing is shown and the function has rested. `Ui::stale` decides: input, a change in the texts it watches, a new tile. New things in the menu that change by themselves have to be added there.
- In the browser the world cannot be built inside the main loop: `webLoad` is a call of its own from the page (Asyncify).
- Starts in the air: `settle` flies the plane alone for a minute of simulated time (about 0.1 s) to find attitude, power and trim. The ready flights (`SCEN`) still use their old numbers, the tests depend on them.
- `fluege.txt` in the settings folder: the plans of both worlds and the stored ones, readable.
- Painting pictures for the map during a flight must give texture units back (`KeepTex`): many are bound only once.
- Heights, speeds and times of a route: see section 22.
- Not there: taxiways on the map, names of towns (the tiles have none; the search finds them when the server has Photon), moving a stored flight between the worlds.

Tests: `--starts` (all planes, all kinds of start, plans), `--menu <out.bmp> do=...` (the page without a window, see `app.cpp`; prints how busy it is at rest).

## 19. Watching without a plane (user's wish, 2026-12-26)

`core/watch.cpp`, page *Zuschauen* of the menu (`tabWatch`), list in flight (`Ui::dList`). `Game::watch` is set by the button of the page and stays until the next flight.

- The own `Aircraft` stays hidden and is not computed: `watchTick` runs in the place of `simulate`. It is put where the watched plane is (or in front of the free camera), so map, tower, tiles of the real world and the message to the server need nothing of their own. There is no cockpit camera, because only states travel, not displays.
- `watchList` is the one list for menu, flight and Tab. `Opt::show` is the filter. `wish` is whom the user chose; when that player is not flying, the camera looks at somebody else (`stray`) and goes back as soon as they fly. A plane of the computer that has left is forgotten, its number belongs to another visit later.
- Nobody there: free camera (`idle`), until somebody flies or the user moves it.
- Before the world is built, or while the real one is not loaded, `Net::sky` holds the planes of the computer from the messages A and T, for the list and the map of the menu. Over the real world that is so in the menu also after a flight.
- Map of the menu while connected (`dPlanes`, a layer of its own above `dMap`, drawn again when somebody has moved by a point): players red, planes of the computer blue. A click there opens the page and chooses, a click in the list moves the map there. From far away parked planes of the computer are dots without a click, so the airfield can still be clicked.
- Server: no new protocol. A spectator sends its state with `gone` set. Over the real world it does so twice a second, and `flights.js` then picks the 40 planes around that place (`views`). Who has said nothing for two seconds is in the menu and gets all planes (at most 255) once a second; with an older server the list is any 40 of the map. Spectators do not count as traffic, so planes on a stand may appear or vanish in front of them.
- Test: `node tests/watch.js <program>` (server, two pilots, three spectators; about a minute). `--net` knows `watch=1 who=<name> show=<filter>`; the page and the list can be tried with `--menu ... do=m:tab5,go,!Tab`.

## 20. Concorde (user's wish, 2026-12-26)

Built in as number 6, `id concorde`, in the colours of the invented airline.

| Where | What |
|---|---|
| `tools/shape_concorde.py`, `cockpit_concorde.py`, `head_concorde.txt` | write the plane file: `python3 tools/shape_concorde.py flugzeuge/concorde.flugzeug`. It also prints the wing area of the outline (358.1 m2, published 358.25) |
| `tools/flightdeck_concorde.py` | lining, window frames, glass and seats. `REAR_EDGE` follows the slanted end of `panes2` in `[paint]`: where an opening reaches past the painted window one sees out, but no light comes in |
| `flaps nose` (`Plane::droop`) | no flaps: the lever has four places, visor up, visor down, nose 5 degrees, nose 12.5 degrees. So network, displays and autopilot need nothing new |
| `displays liner` | round gauges from `[gauges]` with light and height calls of an airliner. Both pilots see the same part of the picture, the flight engineer another one |
| `Jet::forces` | `tdry`, `twet`: thrust over Mach number as a table; `cg`, `cgrate`: fuel is pumped aft while the lift moves back; `gel`: ground effect of a slender delta |
| `Jet::control` | `soft`, `pusher`: column in the air, stick pusher |
| `AutoflightA` | reheat only between Mach .93 and 1.7, limit speed by height, levers closed late when landing |
| `fitSpeed` in `flightplan.cpp` | the lowest speed the menu allows rises with the height: above 50,000 ft only close to Mach 2 |
| `--shot` | now takes `plane=<file>` and `list=<file>` like `--fly` |

Sources: Wikipedia (Concorde; Olympus 593 after Jane's): 61.66 x 25.6 x 12.2 m, 358.25 m2, 78,700 / 111,130 / 185,070 kg, 95,680 kg of fuel, 4 x 139.4 / 169.2 kN, 33.8 and 39 g/kNs, Mach 2.04, 60,000 ft, 5,000 ft/min, lift over drag 4.35 / 9.27 / 11.47 / 7.14, 199 kt rotation, 3,600 m of runway, reheat between Mach .95 and 1.7. The comments in the Concorde model of JSBSim quote the type certificate FAA A45EU, the case study of Rech and Leyman, W. H. Mason, ALPA and others: place of the root chord, 18.7 and 18.2 m to the gears, centres of gravity and lift over Mach number, travel of elevons and nose, 45 s for a take-off, 162 kt at 275,000 lb, 10 min from Mach .95 to 1.7. Only these facts were used, nothing of the model itself. `build/perf concorde` compares 19 figures.
Fitted: drag and lift over Mach number, thrust between the published points. Two published figures do not quite fit each other: 20,500 kg/h in cruise means 122 t at lift over drag 7.14 and 33.8 g/kNs.
Estimates: outline between the published stations (no drawing was reachable from here), limit speeds by height (from memory of the flight manual: 395 / 400 / 530 kt), stick pusher from 15.5 degrees, roll rates, size of the ground effect, sizes of elevon effects. The take-off run is 24 % shorter than the certified distance times 1.15, which also covers a failed engine; the climb at 250 kt is 18 % slower than the published 5,000 ft/min.
Not modelled: engine intakes (ramps are drawn, do not move), heating and the growing hull, reverse thrust in flight, failed engines, fuel in single tanks, inertial navigation. Panels with keys at the flight engineer's place are only for looking.
Tests: `--regplane 6`, `--shot x.bmp jet=6 flaps=19.5 ab=1 n1=100 rev=1`.

## 21. Stall, spin and buffet (user's wish, 2026-12-26)

Before, the speed of the stall was right, but not what followed: the Cessna rolled past 120 degrees within 4 s without any rudder, the Me 262 and the 747 warned about 1 kt before the stall, nothing shook, and the ailerons of the jets worked as if nothing had happened.

- **Lift** (`liftCurve`, `Jet::forces`): `tear`, `hold`, `drop`, `warn` in the plane files, see `FORMAT.md`. Where the flow tears off, the lift moves back (`CPS`), so the nose drops. Turning around its own axis (20 to 60 degrees per second) takes `hold` away and keeps the wing torn off: that is the spin. The fin works in air from below as well and hull and wings brake the turning (`CNF`), otherwise the Bücker went into a flat spin that nothing could stop.
- **Ailerons of the jets** lose up to three quarters of their effect in torn-off flow and pull the nose to the wrong side.
- **Warning**: one place, `Aircraft::aWarn()`, for horn, text and the pitch limit marks of the 747.
- **Buffet**: `Aircraft::buffet` shakes the cameras attached to the plane (`Game::tick`) and rumbles (`Sound::source`). The other cameras do not shake.
- **Me 262**: stalled at 191 instead of 202 km/h when flown by hand. The old test had not noticed, because it slowed down on the autopilot, which keeps away from the stall. Planes with a yoke are now flown by hand there. `astall` and `amax` lowered.
- **Tests**: `stalls()` in `tests/perf.cpp`: warning and buffet before the stall, bank after 4 s with the stick held back (mean of 8 tries at different times: single tries differ a lot), recovery, spin to both sides. The A320 and the Eurofighter must not stall with the stick fully back. The Concorde must be kept below 24 degrees by its stick pusher.

Limits of these tests are judgement, not documents: no measured spin data was found. The Cessna is meant to be tame and to need the rudder for a spin, the Bücker a little less tame, the Me 262 to warn by shaking and to drop a wing only mildly.
Not modelled: full rudder held at the highest angle of attack still throws the A320 out of control; the fly-by-wire does not stop it. No stick shaker of its own for the 747, it uses the horn.
`traffic.wasm` contains `physics.cpp` and was built again.

## 22. Flight computer (user's wish, 2026-12-26)

The user wants to plan a route over radio beacons and the autopilot to fly it as in a real airliner, with everything the cockpit needs for it, on servers and on the flight radar. Planning itself may stay in the menu.

| Where | What |
|---|---|
| `core/flightplan.*` | the plan becomes a route: `addDeparture` (straight on behind the runway), `addArrival` (downwind, base, centre line at 12 NM, final at 8 NM; propeller planes 4.5 and 3), `layRoute` (distances), `layHeights` (heights, speeds, times). Radio beacons: `NavAid` |
| `core/fms.*` | the computer of the plane: which point is next, course (`steer`), height (`height`), speed (`speed`), what a copilot would set (`window`), changes on the way (`direct`, `insert`, `erase`, `runway`, `limit`). Knows neither game nor drawing |
| `Navigator` in `physics.h` | how the autopilot asks it, 240 times a second: `Autopilot::nav`, `vnav`, `fms`. `airtraffic` and the server never have one |
| `core/flightdeck.cpp` | keys, knobs, line keys, copilot, messages, the plan for the server |
| `core/routemap.cpp` | route, beacons, T/C and T/D on the navigation displays of all planes |
| `glass320.cpp`, `glass747.cpp` (`pages`) | MCDU: F-PLN, DIR, LAT REV, ARRIVAL, PROG, PERF; CDU: LEGS, DEP/ARR, PROG, VNAV. The rows are the same as in `Game::fmsAct`, change both |
| `tools/fms_keys.py` | made the painted buttons of the plane files clickable (harmless to run again) |

**As in reality**

- The height in the window of the autopilot is never flown through, whatever the plan says. In the A320 and the 747 somebody has to set a lower height before the way down, otherwise the plane stays up ("DECELERATE", "RESET MCP ALT"). The help *Copilot stellt die Höhen ein* does it, and arms the ILS; it is on at first.
- Heights to be kept: exactly, at least, at most. Climbing they hold until abeam of the point.
- 250 kt below 10,000 ft, with a flatter piece of the way down in front of it and in front of the approach to slow down. The 747 needs longer pieces (`heavyJet`).
- Without an ILS the autopilot leads down to 200 ft above the ground and switches itself off.
- After the last point of a route without a destination it keeps heading and height.
- By hand along the route: only the bars of the flight director move.
- Cessna, Eurofighter and Concorde follow the course only; the Concorde had inertial navigation for nine points at a time that did just that. That the Eurofighter can do this much is an assumption, its real modes are not public. Me 262 and Bü 131 have no computer.

**The autopilot of the airliners gone over (user's question, same day).** Before, the autothrust held the speed in every climb and the rate of climb was capped; a plane that was too slow could be told to sink. Now, when no rate is chosen: thrust for climb or idle (`Autopilot::thr`), and the pitch holds the speed. `tot` is climb and acceleration together; at least 30 % of it stays with the climb while it speeds up. It goes down in a climb only within about 4 kt of the lowest speed. With a rate chosen by the pilot (V/S) the autothrust holds the speed as before and the climb becomes flatter when the thrust is not enough. Changes of the vertical path are limited to 0.14 g (since section 33: 0.08 g). The Cessna still protects itself from a stall, which the simple autopilots of real ones do not; kept on purpose. Eurofighter and Me 262 are as they were.

**Cost index and speed on the way down (user's wish, 2027-01-01).** `Pace` in `flightplan.h` (speed chosen for climb and cruise, cost index, speed on the way down) belongs to the plan and to `Fms`; set in the menu under *Route*, on the way under *Flugplan*, shown on PERF and VNAV. Only for the A320 and the 747 (`econPlane`), the others leave height and speed to the pilot. Left alone, everything is flown as before.

- A chosen speed goes before the cost index in climb and cruise, a chosen speed for the way down goes before it there. 250 kt below 10,000 ft stays, so nothing changes on routes below that.
- A320: climb and descent speeds from Airbus, "Getting to grips with the cost index" (1998), tables 6 and 15, in kg/min. The fuel flow of the game leads to the same Mach numbers within about .005.
- 747: in 100 lb/h. Mach number: the cheapest one with the fuel flow of the game. **Climb and descent are estimates**, no table was found.
- Way down: the faster the steeper (`steeper`, measured in idle from 220 to 330 kt with both planes), and a longer flat piece above 10,000 ft to slow down (`slowBand`). When it goes down slower than it cruises, it slows down before the way down begins (`Fms::speed`).
- `build/route 1 pace` flies all of it and prints time and fuel.

**Different from reality:** the wind does not change the speeds of the cost index, neither does the weight. A new height counts as soon as it is set, without pushing the knob (pushing starts the way down at once). No holding pattern, no go-around, no wind in the calculated times, no airways, SIDs or STARs. Beacons do not have to be received: position is always exact. The way in ignores mountains except for choosing the lower side for the downwind; the menu warns when the route comes close to the ground.

**Protocol:** no new version. `D`: flight plan, from a game to the server (`Game::planText`, checked in `server/plan.js`) and on to the others with the number of the player in front; empty: none. `N`: radio beacons of the real world, from `server/navaids.txt`. Older games and servers ignore both.

**Tests:** `make route && build/route [plane] [flight] [v]` flies whole routes in seconds without a world: storm, heights, no ILS, changes on the way, circuit, no copilot and so on. `--route [plane]` does it in the game with keys and knobs. `make panels && build/panels <plane> <out.bmp> page=FPLN` draws the displays without a graphics card. `node server/tools/test_radar.js`. `--net ... flight=<file>`: a player with a plan. `--real`: `to=`, `via=` in the file of views.

## 23. Planes with less detail (user's wish, 2026-12-27)

The user's decision: realism first and no limits, but whatever might cost a slower computer much gets a setting; on is the full detail. *Optionen → Flugzeuge mit allen Details* (`Opt::detail`, in `einstellungen.txt` as `detail=`), on at first. Like the quality it is read when the world is built (`Renderer::init`, `Renderer::full`), so it takes effect after a restart: meshes, light and occlusion are worked out once. The texts and the restart line are in `Ui::secGraphics`.

What off changes. With it on, not one pixel is different from before:

| Where | Off |
|---|---|
| `surface.cpp` | edges are cut only from 3 times the length on (engines and wheel wells: 2.5 times), 48 instead of 96 rays per corner; in the browser 4 instead of 6 ms of them per picture |
| shadow maps of the own plane | drawn with the meshes as they are in the file: the finer cuts change no shadow |
| light in the cockpit | the light grid of the lowest quality, no contact shadows, so the whole cockpit is drawn once less per picture (`qi` is 0 only while the cockpit is drawn; `cabin_gl.cpp` knows nothing of the setting) |
| cockpits | knobs and cushions (`knob`, `rbox`) with half as many sides: closed bodies, so no gap can open. Only in `[cockpit]`: what breaks in a crash stays the same |
| cabin behind the windows | only when a window is at least 6 pixels wide (on: 1.5), further away the painted windows |
| other planes | the finer meshes only from 500 pixels on (on: 160) |
| flight deck seen from outside | only when a cockpit window is at least 40 pixels wide (on: 12), other planes 90 (on: 30); bodies below 3 pixels are left out (on: 1.5) |

Click zones, gauges, moving parts, physics and the plane files know nothing of it. It does not depend on the quality: *Niedrig* leaves the finer meshes on, *Hoch* can be used without them. *Niedrig* already has the coarse light, no contact shadows and only painted cabin windows.

Tests: `detail=0` with `--fly`, `--shot` and `--menu`. Triangles and rays were counted with software OpenGL; what it saves on real graphics cards is not measured.

## 24. Looking into the cockpit from outside (user's wish, 2026-12-27)

The painted cockpit windows of the A320, the 747, Concorde and the Cessna are see-through from near by: the hull has holes there, behind them stands the cockpit of the pilot's view where it is, and one can see out on the other side. The canopies of the Me 262 and the Eurofighter were clear before and stay as they are.

- `core/deck.cpp` works out the meshes once per plane, on a thread of its own when somebody first comes close (in the browser at once): the cockpit in one piece without glass and tiny parts, bodies sorted by size; the hull around it as a dark shell; the triangles of the hull that have windows; a seal and a reveal from the skin to the glass of the cockpit around each window. No statement in the plane files is needed. Nothing is bent to fit: painted windows and cockpit have to agree in the plane file (`pane1` to `pane3`). Only what lies outside the skin is laid under it, and the Cessna's cabin is drawn at 92 % of its width. The pilot's view does not know any of this.
- `core/deck_gl.cpp` decides when and how much is drawn, `tools/patches_deck.js` has the shaders: `dko` (cockpit; without discard, so the hull in front saves the shading) and `dkg` (shell and glass). `uDk` in the hull shader cuts the holes; at 0 the old picture comes out.
- When: a window at least 12 pixels wide for the own plane, 30 for others and parked ones, never in the lowest quality, and only when a window faces the camera. From there to twice the width the glass changes from the painted look to real glass, and within a second after the meshes are ready.
- Light: daylight through the panes, from the light grid of the pilot's view for the own plane, for others from the size of each pane as seen from the place; for them no light is ever computed. From 40 pixels on the own plane gets the shadow map of the cockpit (layer 3 of the cascades, unused from outside); below that and for other planes the sun is followed back to the pane it comes through. At night the panel lights, the light strips and the dome light as they are switched. The displays show what the pilot saw last; those of other planes are the ones of the own plane of the same type or the start picture, half as bright and only at night.
- Glass: 72 % of the light goes through a pane of an airliner, 88 % in the Cessna; the sky is mirrored on flat panes instead of the round hull.

Tests: `--shot` with `cx=` ... and `decklog=1` writes pixels, triangles and light for each plane drawn; `deck=0` keeps the painted windows. State, checks, costs: `handover/cockpit_windows_from_outside.md`.

## 25. Cirrus at its real height, free camera up to 100,000 ft (user's wish, 2026-12-27)

**Before:** the cirrus was a picture in the sky shader that always stayed 8 km above the camera (18 km up for an A320, 25 km for the Concorde). Nobody could reach it or look down on it.

**Now** (`GL_CIR` in `tools/patches.js`): a layer between 8.7 and 10.3 km. Averages for 45 degrees north: 9.5 km high, 1.5 km thick (Wikipedia, Cirrus cloud). In it lies a streaky sheet of about 900 m that is higher in one place and lower in another; the streaks hang back below.

- One function `cirrus()`, called in two places: `FS_SKY` for the empty sky, `FS_COMP` for what lies in front of the ground, the low clouds and aircraft. `ciUp()` decides which of the two a ray of the empty sky belongs to and has to be the same in both.
- In and near the layer 11 steps that grow with the distance, from more than 700 m away one look. In between both are drawn and faded into each other, so nothing jumps while climbing. (First the number of steps went down gradually: that gave parallel ripples near the horizon from 7.5 to 8.7 km, clearest above a thunderstorm at high quality.) No random shift of the steps: the sky is not averaged over frames, it would show as grain. Instead the noise is averaged over the whole length of a step.
- Sun, moon and stars shine through it, so it comes last in `FS_SKY`.
- Weather: also above *Bedeckt*, *Regen* and *Gewitter* now (`WX` in `game.cpp`, `WXT` in `app.cpp`), to be seen from above the low clouds.
- Cost (sky and composition), software renderer at 544 x 340: from the ground 3 ms more, in the layer 45 ms more, from 17 km 1 ms more. Not measured on a graphics card.

*Not modelled:* shadow of the cirrus on the ground, contrails behind cirrus stay at full strength, humidity of the contrails does not know the layer, anvils (the storm clouds still end at 5.2 km), halo.

**Free camera:** up to 30,480 m instead of 14,000 (`Game::fcCam`). Sky table and light were worked out for at most 12 km, now 31: the sky gets darker further up, also for the Concorde. *Open:* low clouds are only drawn up to about 60 km away, from that high one sees where they end.

Test pictures: `--shot x list=<file>` with `alt=5000`, `8000`, `9500`, `11000`, `17000`, `30480`; for jumps a row of pictures every 100 m, differences from one to the next.

## 26. Real weather on servers (user's wish, 2026-12-31)

The user's decision: only servers have it, switched on with an option, and not one kind of weather per place but the weather map: clouds, wind and thunderstorms where they are in reality. Operation and sources: `server/README.md#real-weather`.

| Where | What |
|---|---|
| `server/live-worker.js` | a thread of its own: fetches model and radar, makes the grid (2 km cells, 11 values each, wind for every 16 km) |
| `server/decode.js` | GRIB2 with CCSDS compression, radar pictures out of HDF5. Checked against ecCodes and h5py: no difference |
| `server/wxgrid.js` | the grid, message `V`, declination and time of the highest sun, closest kind of weather for older games |
| `server/live.js` | gives every player 128 x 128 cells around the place, again after 30 km or with new data; clock; wind for the planes of the computer |
| `core/wxmap.*` | reads message `V`, fades from one map to the next in 40 s, says what is at a place |
| `tools/patches_weather.js` | the cloud shaders ask the map for cover, base and top. The map lies above the picture of the sky in the same texture, because many shaders are at the limit of 16 textures |
| `Renderer::wxTick`, `skyAt` | `env` becomes the weather at the camera (light, rain, haze); clouds elsewhere come from the map |

- **Without a map nothing changes:** `uWm.z` is 0. Pictures of clear, cloudy, overcast and thunderstorm before and after: not one pixel differs.
- **Cover** in the presets is a value for the noise, not a share of the sky: 0.5 covers 6 %. `coverOf()` in `wxmap.cpp` turns a real share into that value (counted over 100 x 100 km).
- **Protocol:** no new version. A game says `wetter1` as the fifth field of `H`; only then it gets `V`. `V` from a game: where it is going to start.
- **Weather and time separately** (user's wish, 2026-12-31): `--live-weather`, `--live-time`, `--live` is both. The clock is in `server/server.js`. Fields 15 to 18 of `I`, only on such servers: 1 when the time is real, otherwise 0; with 1 also latitude, declination and time of the highest sun, because without a map nothing else tells the game the date. Without field 15 (older server) real weather means real time: `Game::realTime()`.
- **Empty air** between the lowest base and the highest top is skipped (`wxGap`). The steps in between are counted without looking, so a ray comes out where it would be without the skip and keeps its random shift.
- **Layers and a diagonal grid in the clouds of the real weather** (2027-01-01), on towers whose top rises by kilometres from one cell to the next. Two causes, found with the weather of that night and by changing one thing at a time:
  The skip took the top at the place of the ray for a plane. Next to a rising top it ended deep inside the cloud, at a depth that depended on the heights and no longer on chance: ribs, and the pattern of `ign()` as a grid. Now `WxMap::picture` also stores the lowest base and the highest top of all cells up to two away, and no skip is longer than one cell.
  **Not a cause you can see:** graphics cards know only 256 places between two cells when they filter, that is 8 m, and 10 to 20 m in the height of a steep top. Reading the four cells and interpolating in the shader made the whole picture two to three times slower on an M4 Max (6.3 -> 17 ms with real weather, 6 -> 12 ms in the preset "Wolkig", which has no map at all), so it is not done. With the other two causes fixed, 12 views of the steepest tops showed no terraces and differed from the exact reading by about 2 of 256 brightness steps at most (averaged over 7 x 7 pixels, 99.9 % of each picture).
  The first step of every ray was shifted, but the next one still had the length from before the shift. Close to the camera steps grow by 1.17 each, so a strip at every step was looked at by no ray: faint lines at fixed distances, also without real weather when the camera is between base and top. Now the shift is spread like the steps grow.
  Cost of the cloud pass in software: the same without a map, with one the same or up to 23 % less. On a graphics card (M4 Max): no difference to before that can be measured.
- The satellite picture of cloud tops (`satellite/clouds/CTH`) was tried and left out: hardly any tops below 3 km on a day full of low clouds, and 20 minutes old. The model uses satellite and radar itself.
- Visibility from humidity: medians of 213 stations of one single hour (31 December 2026, 12 UTC). Worth checking again in summer.
- *Open:* rain curtains seen from far away, snowflakes, real air pressure (QNH) and temperature, moon.

Tests: `node server/tools/test_live.js`, with `--net` against the stations; `--shot x wxmap=<file>` draws a stored message `V` (without its first byte).

## 27. Air in clouds, wakes in contrails, wrecks in the air and other findings (user's list, 2026-12-31)

| Wish | What was wrong, what changed |
|---|---|
| Zoom further in the cockpit | wheel up to 7 degrees instead of 28 (`Game::camera`, `z > 1`); from 28 degrees on `zoomK` rises, so distant land gets its detail |
| Screens covered by the panel | A320: the lower edge of the main panel hid the top 12 mm of both MCDUs, title line included. 747-8: the same for CDUs, by the board, the plates of brake pressure and GPWS, of the standby instrument and of the gear lever. The edges end higher up now, the plates moved (`tools/cockpit_a320.py`, `tools/panels_b748.py`). Check from the eye by sending rays to each `quaduv ... 22`. Still partly hidden from the left seat, as from the real one: the right ND of the A320 behind the middle panel |
| Hull glitches far away | the depth buffer of the whole picture cannot tell skin and cabin apart from some kilometres away when the near plane is close. `drawHi` has a depth range of its own now, and up to four other planes get the same treatment (`pickFar`, `drawFar`, `blurZ`). Windows are only cut open where the depth allows it. Views with more than 1.8 times zoom use `nearTele` |
| Plane in a cloud | `nearC`: the number of steps changed with the distance, so part of the plane had another brightness, with a hard edge. Steps are continuous now, and the more cloud there is in front, the more it takes the colour of the cloud around, so the plane vanishes completely |
| Matt patches on the hull | the dark area in the user's picture was not dirt but wing and engine, mirrored in the paint after sunset. `finishmore` of the A320 mirrors them softly now, like the 747-8. Dirt takes less of the reflection away as well |
| Dark patch on the hull above the wing (1 January 2027) | not dirt and no mirror image: `aOp` keeps the open sky of a corner as a round cone, but beside a wing it is none. Flat reflections along the hull counted as covered and got the dark `fill` instead of the sky, on the 747-8 and the A320, depending on the light. Paint now uses the cone only in gaps (share of the sky below .35, fading out to .60); wing, engines and tail are traced exactly by `selfR` anyway. Compared with photos of five 747s on Wikimedia Commons, none has such a patch |

**Air in clouds** (`Game::cloudAir`, `Weather::cl`, `Weather::step`). The game asks `Renderer::cloudAt` where the clouds are; physics, server and tests know nothing of it and get the same numbers as before. Cumulus: rising in the core, sinking in a shell around it, rough, thermals below the base. Overcast and rain: weak. Thunderstorm: strong, in cells of a few kilometres. The turbulence is averaged over the plane, so a 747 does not feel the small eddies, and it rolls the plane by the rule of MIL-F-8785C. The wings bend by themselves (`flex.cpp`). It does not depend on the slider for turbulence.
The strengths are estimates, no measured tables were reachable. Result, 100 s each: Cessna in *Wolkig* 0.6 to 1.3 g, A320 in *Gewitter* 0.3 to 1.8 g with 2 m of movement at the wing tips, 747-8 up to 4 m, Eurofighter -0.4 to 2.3 g. The storm landings of `--regplane 1` and `2` still work; a steady updraft below the whole deck, as first tried, let the A320 fly into the ground.
*Not modelled:* planes of the computer do not shake in clouds, icing, lightning strikes, sound of the turbulence.

**Contrails and wakes** (`WakeFlow` and `Trails::crossed` in `wake.cpp`). The exhaust follows the same rolled-up vortices that dig through the clouds: three threads per engine that wind up and sink; later or from far away they are one trail as before. A plane that flies past a trail (its own after 6 s, those of others at once, smoke too) takes hold of it: the trail gets more points there, narrows, winds up and is carried down, 44 m by an A320.

**Break-up in the air** (`Wreck::airOn`). Before, each piece was braked as if it flew broadside at sea level: the hull of an A320 from cruise with about 5 g. Now the air acts on each part along its three axes, with the density at that height. The A320 from 34,000 ft: after 5 s the hull is 33 m behind the place where the whole plane would be and 131 m below, in the end it gets about 4 km along the course; outer wing and tail stay far behind. (Lockerbie: nose 4 km from the town.) So the pieces do leave the path of the flight, but not at once.

Tests: `--fly` with `flexlog=1` (also air and roughness), `burst=<s>` (break-up), `cross=<s>` with `crossd=`, `crossy=` (across the own trail), `ice=1.1` (trails that stay); `--shot` with `ac=6000 fov=.6 agl=30` and `other=1` for the hull far away.

## 28. Pilots, seen from outside (user's wish, 2026-12-31)

Simple figures sit in all seven planes: one in the Cessna, the Bü 131 (rear seat, as its weight says), the Me 262 and the Eurofighter, two in the A320 and the 747-8, two and the flight engineer in the Concorde.

| Where | What |
|---|---|
| `[pilots]` in the plane files | seat, posture, hands, clothes; format in `flugzeuge/FORMAT.md`. For the planes that a script writes it stands in `tools/head_*.txt` too |
| `core/pilots.cpp` | builds the figures, about 7,000 triangles each. One material, 90: colour packed into u (5 bits per channel), how dark it is down in the cockpit into v (+2: glossy) |
| `Renderer::type` | keeps them apart from the parts of the plane, so own view, light grid, shading, crash and server do not know them |
| `Renderer::drawAc` | draws them under a canopy or in the open (`TypeGfx::menM`), also into the shadow maps |
| `Renderer::deckOf` | behind painted windows they are a body of the flight deck (section 24) and come and go with it: not in the lowest quality, not from far away |

The places were measured from the meshes: section through each seat beside the eye. In the airliners the pilots sit about 10 to 20 cm in front of the back rest, because the seats stand further back than the eye of the pilot's view.

*Not modelled:* they do not move (stick, head, breathing). Parked airliners have a crew as well, because a type has one flight deck for all.

## 29. Tower over the real world (user's wish, 2026-12-31)

The invented world had it alone and on servers (`AirTraffic::tower`), the real one did not: its planes are flown by `server/flights.js`, which knew only distances between two landings.

| File | |
|---|---|
| `server/tower.js` | order at an airfield (`order`, `place`), slots of the players (`request`, `serve`), what the planes of the computer have to ask (`held`, `given`, `apart`, `behind`), message `Z` |
| `core/tower.cpp` | choice of the airfield, wish to the server, answers, German texts. The lists are the same as in the invented world (`air->board`, `air->slots`), but `atcAp`, `ask.ap` and `RwyMove::ap` count through `RealWorld::fields` |
| `server/tools/test_tower.js` | eight players who fly in and roll out, on made-up airfields (also on GitHub) or on a map |

**Protocol:** no new version. `Z` in both directions as text, fields in the comments of `tower.js`. The byte behind the own state is 0 over the real world. Older servers do not answer; the game says so after 8 s.

- `gap(a, b)` is the only place with distances. Two kinds of relation between runways (`related`): 2 the same or crossing, everything counts; 1 parallel and closer than 760 m, only the wake counts. `slotFor` in `flights.js` uses it too, so the planes of the computer now also keep 2 minutes behind a 747.
- Sources: wake categories and times for landing as in the English Wikipedia (which gives ICAO Doc 4444), read in December 2026. **From memory, not looked up:** 2 minutes for take-offs, the 760 m, 1.5 minutes for heavy behind heavy at take-off. Runway occupancy (65 to 85 s) as before in `flights.js`.
- On final approach the place in the air counts, not the time agreed on. A start that is ready and has to wait never loses its slot. `ends` remembers the direction (`dir`) while the wind is weak; before, light planes and jets could get opposite directions in a calm.
- A plane of the computer goes around when a player is less than 35 s in front (`behind`), a player when the runway is not free 14 s before it.
- The runway a player needs is guessed from the weight (`towerSend`).
- Jams that only long runs with several `SEED`s showed, all of them fixed: "line up" has to stand until it is taken back (otherwise the crossing runway is given away meanwhile); a plane of the computer that waits for its runway while it stands on a crossing one goes first; `jammed` also knows planes that wait for a runway on which the other one stands; starts go in the order in which they were due (`due`), otherwise somebody who is not served at once goes to the end of the queue again and again.
- Results: on the map `muenchen` 3 hours with 8 players: about 50 movements of players among 440, 0 to 3 sent around, nobody too close; 20 players at Munich alone: 70 in two hours, nobody waited more than 15 minutes longer than told. Planes of the computer without players: go-arounds 19 in two hours before, 21 now (mean of four runs), most of them at Starnberg-Landstetten.
- In the game: `--real` with `atc=<s>` (and `wind=`) in the file of views writes down what the tower says.
- *Not there:* taxi routes, vectors and heights from approach control, departure routes, spoken radio, night closures, slots of Eurocontrol with their window of 15 minutes.

## 30. Guns (user's wish, 2026-12-31)

The user wants to shoot as in real fighters, as realistic as possible in look, smoke and sound, and so that later planes only need numbers. Armed are the planes that really are: Eurofighter and Me 262.

| Where | What |
|---|---|
| `[guns]` in the plane files, `FORMAT.md` | everything about a gun; no code knows a plane by name |
| `core/guns.*` | mechanism (rate, spool, rounds), recoil on the plane, flight and hits of every shell, smoke, sparks, dust, cases, computing sight. No OpenGL |
| `core/guns_gl.cpp`, `tools/patches_guns.js` | drawing: one buffer of rectangles over the finished picture, program `gun`; light of the reflector sight, program `revi` |
| `core/gunnery.cpp` | trigger and safety, targets, damage, shooting down, other players, shaking |
| `core/sound.cpp` (`makeGun`, `Sound::guns`) | sound made once per type of gun from calibre, charge and speed, played shot by shot |

- **Shells** are points with drag over the Mach number, wind and gravity, 120 steps a second or more. They start with the speed and rotation of the muzzle. Hits on planes: way of the shell against the boxes of `[crash]`, both moving.
- **Smoke** stays in the air and the plane flies past it. Each shot leaves a cloud and a thin streak back to the shot before. `out` pushes it around the hull; without it the smoke of a nose gun went through the inside of the plane and came out at the tail.
- Stretched clouds of smoke close to the camera reach through its near plane and were cut off there in a straight line: they fade out just before it (`uRes.z` in `FS_GUN`).
- **Flash**: lives about 10 ms, but every shot is in one picture at least, so it flickers with the rhythm of the gun. At night it lights the plane and the ground with the light of the fires (`uFire`). The shader of the own plane counts that light only when `ambIn` is below 1 (`lit` in `Renderer::render`). `uCrash.w` has to stay 0, otherwise trees near the camera vanish. A flash points to its plane: `GunFire::only` forgets those of planes that are gone, again right before drawing, because a player can leave after `step`.
- **Tracers** are as long as they fly during the exposure, against the moving camera, and never thinner than a pixel. Which shells glow is a setting (`Opt::tracers`, `Tracers` in `core/guns.h`, user's wish of 2027-01-01 for flights at night): as in the plane file, every one, none. It counts from the next shot on, without loading again. The others see the choice of the one who fires: bits 2 and 3 of the byte with the trigger in message `S`; games without the setting pass over them and show the mix of the plane file.
- **Sound**: a shot is placed at its exact moment on a clock that follows the loudspeaker slowly. Placed from picture to picture the rhythm stumbled. Outside it goes through the delay line of the plane (Doppler, distance), in the cockpit a second sound comes through the airframe. Shells faster than sound crack when they go past the camera.
- **Computing sight** (`GunFire::sight`): shells that were never fired fly along all the time; the line through them is where real ones would be now, whatever the plane has done meanwhile. At the distance of the target it is the point to lay on it. Diving at the ground: the place of impact. The line is as wide as the wings of the target at each distance.
- **Reflector sight** of the Me 262 (Revi 16 B): ring and cross stand at infinity and are seen only as far as the glass allows. The eye of the plane file looks over it, so the head moves behind it while the guns are ready (`Game::lean`).
- **Damage**: energy of the impact plus 5 MJ per kg of explosive, against 5 kJ times the mass to the power of 0.6. Fits what Wikipedia tells of the MK 108: one hit for a fighter (here 2 for a Me 262), four for a heavy bomber. The rest is an estimate, and it does not matter which part was hit. From a quarter on the plane trails smoke, at 1 it breaks up (`Wreck`).
- **Planes of the computer**: the one who shoots counts the damage. On a server the fall is reported like a collision (`K` 1), so every server knows it already. The others see the break-up when a plane begins to fall within 5 km of a player who has just fired. Over the real world the server simply takes it away: there only the one who fired sees the wreck.
- **Other players**: only when both have switched on *Luftkampf mit anderen Spielern* (`Opt::fight`, off at first: nobody is to be shot down on an open server without wanting it). The one who shoots sends the energy of the hits (`K` with 16 or more, in steps of 25 kJ), the game of the one who is hit works out the damage. No new version of the protocol: two bytes behind the wish for the tower in message `S` (trigger pulled, fight wanted; damage). Older games and servers pass over them; an old game that gets such a `K` takes it for a collision only when the planes nearly touch. The server does not check hits, a changed game could cheat.

Sources: Rheinmetall, brochure BK 27 (260 g, 1,025 m/s, recoil 28 kN undamped); Wikipedia (Mauser BK-27: 1,700 rounds a minute, Eurofighter 150 rounds, starboard wing root; MK 108: 330 g with 85 g of explosive, 650 rounds a minute, 500 m/s after L.Dv. 4000/10 of June 1944, others say 540).
Estimates: explosive and drag of the 27 mm shell, propellant, spread, tracers (whether today's belts have any is not known), 100 rounds for the upper and 80 for the lower guns of the Me 262 (from memory), strength of flash and smoke, all of the sound.
Not modelled: jams, wear, heat of the barrels, engines that fail after hits, damage to single parts, cars and houses that break, marks on the ground.

Tests: `make guns && build/guns` (rate, recoil, ballistics, sight, hits; 1 s), `node tests/duel.js <program>` (server and six players: shot down, not shot down, plane of the computer; a minute), `--sound <x>guns.raw` (loudness and rhythm), `--fly` with `fire=1` (`fire=-1`: only ready), `dive=<degrees>`, `prey=<m>` with `ai=3` (behind a plane of the computer, firing). `tracers=` 0 as in the plane file, 1 every shot, 2 none, also with `--net`.

## 31. Back to the start by itself after a crash (user's wish, 2027-01-01)

Setting `Opt::respawn`, off by default: *Hilfen*, *Nach einem Absturz sofort neu starten*. `Game::crashTick` begins the flight again 0.35 s after the crash, whatever brought the plane down, with the camera, zoom and map from before. The reason stands in the message, because the page about the crash never appears. A menu that is open online stays open.

Why not in the same moment: the server keeps only the newest state of each player and passes it on every 50 ms. A new flight right behind the crash would overwrite it, and the others would see neither wreck nor message.

Test: `node tests/respawn.js <program>` (server, four players; about a minute). `--net` knows `respawn=1`.

## 32. Map in flight (user's wish, 2027-01-01)

`core/minimap.cpp`, one drawing for both sizes (`Game::map` 1 small, 2 large). Before, the large one was a fixed picture of the whole world and only the small one followed the plane.

- **Two kinds** (`Opt::mapNd`): the land of the menu's map, or a navigation display on black. The second uses `drawRoute` of the displays in the cockpit, so the route looks the same there. Around it: compass, chosen course (magenta), direction over the ground (green), the way of the next 30 seconds, the arc where the chosen height is reached, traffic as diamonds with the difference in height in hundreds of feet, the ILS within 15 NM, modes and values of the autopilot.
- **Direction** (`Opt::mapUp`): `Mini::rot` is the course on top. All signs go through `Ui::miniP`, the pictures of the land are turned in the shader of the interface (`uA`, `uP`; nothing else may leave them changed). A turned map asks for the tiles of a square 1.41 times as large.
- **Moved by hand** (`miFree`): place and direction stay, only the planes move, until *Zurück zum Flugzeug*. The wheel then keeps the place under the mouse.
- **Settings**: cogwheel on the map, `Opt::mapSh` holds the seven marks (`MapShow`). Stored as `mapNd`, `mapUp`, `mapSh`.
- The mouse over an airfield, a beacon or a plane shows details, a click on a plane lets the camera follow it, as in the list of the tower.
- Letters give way to each other (`Room`): own plane, route, players, planes of the computer, runway numbers, airfields, beacons. A player always has a name.
- Speed on an M4 Max at 2880 x 1800: the interface takes 1.5 ms per picture with the small and 1.9 ms with the large map (before 1.4 for both).

Test: `--menu <out.bmp> do=go,=3,!KeyN,mi:set,mi:v1,mi:u1,...` (buttons by name, `@x:y:x2:y2` drags).

## 33. Autopilot and autothrust as calm as real ones (user's question, 2027-01-01)

The user saw big, quick movements of the thrust and the wheel of the 747 jumping. Measured with `make calm && build/calm [plane] [v]`, usual air (turbulence .15):

| 747-8 | before | now |
|---|---|---|
| wheel on the approach, on average | 106 degrees/s, 1,200 changes of direction a minute | 5 degrees/s, 26 |
| thrust lever in level flight | 42 to 60 %, 1.9 %/s on average | 49 to 54 %, .26 %/s |
| 300 ft higher: lever goes up to | 94 % | 64 % |
| roll rate in a turn | 4.9 degrees/s | 3.1 degrees/s |

**What was wrong**

- The computers got the roll rate against the air, with the gusts in it, instead of the one a gyro measures (`Jet::forces` -> `control`). The ailerons ran at their highest speed all the time, in flight by hand as well. This was nearly all of the jumping.
- The autothrust followed the raw airspeed and its change, so every gust moved the levers.
- Each change of height, even 300 ft, took full climb thrust.
- The yaw damper was too weak on the approach: the nose swung with a period of about 15 s and the heading hold followed with the ailerons. Stronger only on the autopilot; by hand as before.
- In a climb the Concorde kept its reheat beyond Mach 1.7 (`abhi` was ignored), so it reached Mach 2 too early.

**As in reality now** (`AutoflightA`)

| What | Source |
|---|---|
| `sense`: speed from the inertial system, the wind in it learned over 10 s | Boeing, US 3,955,071 and 4,189,119 (filter with 10 s, speed changes of about 1 kt/s, 10 to 15 s to reach the speed) |
| levers 2.3 degrees/s, faster only below the lowest speed; the servo could do 13 | Boeing, US 4,912,642 |
| levers close with 2 to 3.5 degrees/s in the flare, faster when the plane is fast | Boeing, US 6,186,447 |
| roll rate of 3 degrees/s, beginning and ending softly | Honeywell, US 5,023,796 (2 to 3 degrees/s) |
| path changes with .08 g, more only when the speed is far off | Sperry, US 4,377,848 (.05 g, which nobody notices, up to .10 g) |
| small change of height (`lc`): Boeing in two minutes, Airbus with 1,000 ft/min below 1,200 ft, the autothrust holds the speed | pilots quoting the manuals (PPRuNe); the manuals themselves were not at hand. At least 500 ft/min: our choice |
| no lasting oscillation, no excessive changes of power | EASA, AMC No. 1 to CS 25.1329 |

The thrust also follows the path (`path`): when the nose goes up, thrust comes before speed is lost; when there is too much speed, that pays for the climb. In the flare thrust only goes down. `routeNext` begins turns earlier, because airliners roll in more slowly.

**Estimates:** gains of the loops, .08 g, how fast levers begin to move. No document with the figures of the 747-8 or the A320 was found. The patents describe what the makers of these systems do, not what is set in one type.
**Left as it was:** the strength of the turbulence, which shakes a 747 as much as a small plane outside of clouds. In rough air on the approach the 747 therefore still needs full wheel now and then. The Eurofighter stays quicker on purpose.

Landings in 24 gust patterns each, 747: usual air 161 ft/min on average, 249 at most, 785 m behind the threshold (before 135, 235, 792); storm with 20 kt 247 and 627 ft/min, at most 19 m beside the centre line (before 265, 828 and once 476 m).
`tests/calm.cpp` has limits and GitHub runs it. The version before fails 18 of them.

## 34. Turns at waypoints, landings of the autopilot in storms, wet runways (user's reports, 2027-01-01)

The user saw three things in the 747: after a waypoint it turned the other way first, in heavy weather the autopilot let it hover to the end of the runway, and the distance to stop looked odd.

**What was wrong**

- Since section 33 airliners roll in and out slowly, but the steering did not know it. After a turn of 30 degrees the 747 went on turning for 6 degrees and banked 17 degrees to the other side to come back (4 before section 33). `Fms::steer` now takes into account how far the plane still turns during the next 2 s.
- Points close together: turns begin up to 7 NM early, on a leg of 6 NM that is before the leg itself. `routeNext` went on to the leg after next at once, and the plane turned up to 36 degrees away from the line on the display. Two turns that do not fit into a leg now share it. A plane that already flies on the next leg, because it caught the localizer early, goes on to it. Not when the next leg leads back (turn of more than 120 degrees): that one lies beside the present leg, and the turning point would be left out.
- Turns of more than about 110 degrees began too late, because the way ahead was limited to 70 s of flight. Now 110 s.
- On the localizer the same slow rolling let the plane swing wider and wider close to the runway; some landings in a storm ended beside it. Same cure with 3 s, and the correction no longer grows as much close to the runway (1.8 instead of 2.6).
- In the flare the nose of the 747, the Concorde and the Eurofighter could only be pushed down with .05 g, so after a gust they hardly came down again. Now .15 g above 12 m, .06 g below 3 m. The 747 and the Concorde also flare to .7 m/s instead of .55, with a softer hand (`k` 1.5 instead of 2).
- The levers stopped on their way to idle when a gust lifted the plane above 9 m again. Once they close they now go on closing.

| 747-8, 24 gust patterns each | touches down behind the threshold, average / most | ft/min, average / most |
|---|---|---|
| usual air, before | 764 / 891 m | 178 / 287 |
| now | 602 / 657 m | 213 / 305 |
| rain, 12 kt, before | 808 / 1,100 m | 178 / 313 |
| now | 619 / 858 m | 271 / 423 |
| storm, 20 kt across, before | 1,024 / 1,668 m | 282 / 451 |
| now | 667 / 1,010 m | 312 / 690 |
| storm, 15 kt from behind, before | 1,088 / 1,511 m | 279 / 540 |
| now | 701 / 954 m | 300 / 588 |

Shorter, but firmer: a flare that waits for a soft touch is the same one that floats. With wind and turbulence at their most (30 kt, 1) the 747 no longer floats to the end, but about one landing in eight still ends beside the runway; nobody lands with the autopilot in such weather (747-400: 25 kt of head wind, after Wikipedia).

**Distance to stop:** autobrake 2 was right (1.6 m/s2, the 747-400 has 5 ft/s2), autobrake 4 was too strong: 2.3 instead of 2.7 m/s2 (7.5 ft/s2). Both figures come from pilots on PPRuNe, not from Boeing. Without wind the 747 now needs 1,615 m with 2 and 1,155 m with 4.
**Wet runways** (`Weather::wet`, `wetGrip`): rain made no difference. Brakes and side grip now follow 14 CFR 25.109(d)(2), grooved runway, tyres with 200 psi, .8 for the anti-skid. At 140 kt full brakes hold with .20 instead of .55. The autobrake hardly notices, it asks for less than that. Estimates: the same curve for all planes, also light ones with soft tyres, and for the side grip. The planes of the computer brake as on a dry runway.

**Tests:** `make landing && build/landing [plane] [v]` and `make turns && build/turns`, both with limits; GitHub runs them. The version before breaks 32 of them.

## 35. Real loudness (user's wish, 2027-01-01)

The user noticed that warnings in the cockpit became quieter when the engines got loud. The whole mix ran through the compressor of the browser version. No exceptions for warnings were wanted, but one real scale: the loudest sound is where ears begin to hurt, everything else lies below it as in reality, and what is louder is cut off as by a real microphone.

- **Scale** (`core/sound.cpp`): full scale is 120 dB SPL, the threshold of pain (a choice since section 41, 100 dB if nothing is chosen). `amp(dB)` gives the amplitude. No compressor: nothing makes anything else quieter. The sum is cut off at full scale, then comes the volume of the menu. With the engines off the cockpit is therefore really quiet, the player turns up the computer once.
- **Planes**: `cockpit`, `outside`, `wind`, `wall` in `[sound]` of the plane file, in dBA. `Sound::level` runs the engine unheard for 0.7 s when a plane is heard for the first time, measures it like the ear (`Weight`, A-weighting) and sets it to these levels. `volume` is only read for older files.
- **Everything else** has a factor `K_...` with the level it leads to. Levels fall by 6 dB for twice the distance without a lowest level, closest 15 m for jets and 4 m for propellers. Wind grows with the dynamic pressure and no longer stops growing at 240 kt. Thunder, guns and wrecks of others are muffled in the cockpit.
- **Voice**: does not run through the mixer, so its volume is set for 84 dB, assuming that the voices of all systems are about as loud as Daniel on the Mac (-21 dB RMS, measured).
- **Test**: `<app> --sound <x>levels` prints the level of every sound for every plane, without cutting off, and fails when a plane or the chime is not as loud as it should be.

| | dBA | Source |
|---|---|---|
| A320, 747-400, Concorde, flight deck, whole flights | 74, 74 to 79, 74 to 78 | Lower and Bagshaw, Internoise 96 |
| Cessna 172: take-off run, climb, cruise | 94, 89, 83 to 92 | table in a study of sailplane noise, measurements of owners |
| A320 passing 400 ft above | 96 | ANP database |
| Warnings | 15 to 25 dB above what the noise hides, below 90 | Patterson, CAA Paper 82017 |
| Fast jets, cockpit | 95 to 110, up to 120 dB fast and low | NATO, press |

**Estimates:** everything about the Me 262, the Bücker and the 747-8 outside, the Eurofighter from the F-16 and F-35, horn, rain, tyres, flaps, thunder, crashes, guns beyond the GAU-8. **Missing:** fans and air conditioning of airliners, which in reality keep a flight deck at some 55 to 60 dBA with the engines off.
`tests/sounddiff.js` no longer matches the original since then, on purpose: loudness differs, the noises themselves are the same.

## 36. Clouds with a shape of their own (user's wish, 2027-01-01)

**The user's findings:** the clouds of the real weather are based on real data but do not look real; from above they look like cotton candy, the same everywhere, without a big order.

**Why:** all kinds of cloud came out of one noise with a threshold. A rain front 6 to 7 km thick with an even top was drawn as thousands of equal heaps of 4 km. The largest pattern (97 km) counted for 16 %. And the cells of the weather model (2 km, cover nearly always 0 or 1) were taken for the shapes of clouds: tents and pillars between two cells.

**Now** the weather says what a region is like, and the game makes clouds of that kind there:

| Step | Where |
|---|---|
| 1. Regions: share of the sky, base, top, kind (1 a sheet, 0 heaps, -1 a thunderstorm), smoothed over 8 to 30 km | `WxMap::regions`; without real weather the kind of weather in the menu, the same everywhere |
| 2. Order (512 x 512 points, 250 m): wide clearings, rows along the wind, groups; fewer heaps over water, more over hills; how far inside a sheet a place is | `FS_CFLD` in `tools/patches_clouds.js` |
| 3. Shapes (2048 x 2048 points, 62.5 m; upper clouds 1024 x 1024): each heap is made of domes of four sizes, sheets have waves and thin out towards their edge | `FS_CSHP` |
| 4. Into the texture of the sky, with how much a point stands out above its surroundings (dark creases) | `FS_CFIN` |
| 5. The cloud shader looks the shape up. The noise only moves it to and fro, differently at each height, and eats at the edge | `densN` |

- `Renderer::cloudTick` (`core/cloudmap.cpp`) makes a new map after 3 km of flight, 400 m of wind or new weather, in 14 slices, one for each picture. All at once it takes 3 to 6 ms (M4 Max); `--shot ... regen=1 bench=30` measures it.
- The program reads the middle 64 km back (`shapeAt`): turbulence, rain, sun on the plane and the view from the tower use the same clouds as the picture. `--shot ... covtest=1` prints them.
- **Two cloud programs** (`cloud`, `cloudn`): with both formulas in one shader the cloud pass took 10 to 25 times as long, also where only one of them was used. `SHON` decides when the shader is compiled.
- `shapes=0` with `--shot` shows the clouds of before.

**Compared with a picture of Landsat 8** (Madagascar, 20 January 2015, NASA Earth Observatory), areas of 23 x 18 km, counted by brightness, one scene only:

| | Landsat | before | now |
|---|---|---|---|
| clouds | 150 to 160 | 32 to 54 | 133 to 199 |
| share of the five largest | 51 to 57 % | 75 to 93 % | 53 to 87 % |

Now: four places at four times of the life of the clouds, counted again at the end.

(First version; the numbers of today are further down, "From close up".) **Speed** (M4 Max, 1600 x 1000, high, nine views, three runs each in turn with the version before, median): six views the same or up to 0.5 ms faster, rain +0.3 ms (6.6 -> 6.9), edge of a front from above +0.4 ms (3.7 -> 4.1), below a thick front +1.1 ms (6.8 -> 7.9). Not measured: other graphics cards, browsers.
**Memory of the graphics card:** about 100 MB more.

**Simplified:** one top and one base for each place and layer, so no overhangs larger than what the noise makes.  A gap or an edge can be some kilometres away from where it is in reality. The edge of a very thick sheet can still show faint vertical lines from below.

### Thunderstorms (2027-01-01)

Model: the photo of a cumulonimbus over Africa from the space station (NASA Earth Observatory, 10 March 2008): a smooth, flat anvil, a bubbling dome where the rising air breaks through it, towers at the edge, darkness below.

- **Where:** real weather: where radar and model see them (`storm` of the map). Menu: one in most fields of 34 km, 6.5 to 12 km in radius (`menuStorm`), between them a broken deck; before, the whole sky was one closed cloud.
- **Body** (`FS_CFLD`, second output): one mountain with towers of different height, domes sit on its slopes. Domes that each fell down to the base on their own looked like pillars.
- **Anvil** (`anvils`): what is carried up spreads at the top and drifts 15 to 50 km with the wind up there. It is part of the map for the upper clouds, so it can hang over the lower one.
- **Large displacement** of the shape by the noise, up to 1.9 km, depends on the height only. Bound to the storm itself it began at its edge and made a wall there.
- **Rain** below the base down to the ground, in streaks, seen from far away (`densN`). Only thunderstorms have it. Rays then begin at the ground.
- **Menu:** lightning comes out of a tower, turbulence and heavy rain are where the storm is (`skyAt`, `rainAt`, `lightning`). Flight into one: up to 11 m/s rising, 6 m/s of turbulence.
- **Speed** (M4 Max, 1600 x 1000, high, before -> now): menu from the ground 7.6 -> 8.2 ms, from 9 km 5.9 -> 5.7, invented summer storm 6.4 -> 7.4, below it in the rain 7.8 -> 10.1.

**Not tested with real data:** there was no thunderstorm in Germany on this day; the pictures of the map come from an invented message `V`. **Simplified:** storms do not split.

### Clouds live (2027-01-01)

- **Life** (`life()` in `tools/patches_clouds.js`): everything comes, grows and fades, then something else begins in its cell. Groups 25 to 43 minutes, single domes 7 to 18, towers on a storm 22, storms of the menu 90 (`menuStorm`). NASA gives 5 to 40 minutes for fair weather clouds. The storms of the real weather follow radar and model. Young domes come from below, and the noise wells up with 0.9 m/s.
- A new map every 1.6 s, still in slices. From one to the next the picture changes by 1.55 of 255 on average (fair weather, standing camera); the same moment drawn twice differs by 1.32. The regions are only worked out again when the weather changes.
- **The same clouds for all players:** until now every game counted the way of the wind from its own start, so nobody saw the clouds of the others. Message `X` of the server (after every `Q`): its time, way of the wind to the east and south, clock of the clouds. Games older than this ignore it, newer ones on an older server go on by themselves. Two games on one server: less than 1 m off; the clock fades in, at the start up to 60 s off for about half a minute.
- **Sky at the camera** (`envCam`, `skyTick`): overcast, rain and thunderstorm of the menu made the sky grey everywhere, also above the clouds. Now 40 places within 9 km say how much of it is covered above the camera.
- `--shot ... ct=600`: the clouds ten minutes later.

### From close up, land, low quality (2027-01-01)

- **Surface of a cloud:** a ray came to rest anywhere in the first 100 m of a cloud, so from close up everything was a blur. Now the place where the cloud begins is halved in (three times on high quality, two on medium, one on low), and from there on the steps are short and grow. `hs` and `te_` in the loop of the cloud shader.
- **Light:** at the surface more sun arrives, everything burned out to white. Less sun (0.7), light that was scattered many times gets less deep into the cloud, less light of the sky (0.74), darker creases in sheets.
- A third displacement of the shape with eddies of 7 to 25 m: the 62 m between two points of the map showed as flat walls on heaps some hundred metres away. The dark creases are looked up at the displaced place too, otherwise they are stripes down the sides.
- **No heaps within a narrow strip at the edge of a thick sheet:** its base is kilometres higher, and between two points of the map that made a wall. The fine noise decides where the edge of a sheet is, no longer how thick it is.
- **Water and hills over every map:** the program works out how well heaps grow on the grid of the weather, over the real world from the overview of the whole map (`RealWorld::coarse`). Lake Constance stays clear, heaps stand along its shores.
- **Low quality** has a map of half the size in each direction (`shapeHalf`, `SHQ`): about 25 MB instead of 100.
- **Rain** is an even grey and no longer lit like a cloud: below a storm 12.1 -> 8.5 ms.
- **Anvils** are worked out on a grid of half the size: 10 ms in one picture every three seconds were a stutter, now 1.5 ms with the menu storm, 2.7 with a weather map.
- A game that connected again could keep the regions of the weather before; fixed.

**Speed** (M4 Max, 1600 x 1000, version before all of this -> now):

| View | low | medium | high |
|---|---|---|---|
| fair weather from 600 m | 5.0 -> 5.7 | 8.4 -> 8.6 | 8.2 -> 8.7 |
| below a thick front | 3.2 -> 4.4 | 5.2 -> 7.7 | 7.8 -> 9.9 |
| storm of the menu, ground | 5.0 -> 5.6 | 7.6 -> 7.9 | 8.2 -> 9.2 |
| storm of the menu, 9 km | 3.7 -> 4.2 | 5.0 -> 6.2 | 6.1 -> 7.5 |
| storm of the weather map | 3.4 -> 4.6 | 5.0 -> 7.1 | 6.4 -> 8.2 |
| in the rain below it | 4.5 -> 4.9 | 6.7 -> 7.3 | 7.1 -> 8.5 |

### After the user's first flight (2027-01-01)

| Seen | Cause | Now |
|---|---|---|
| The same place looks different some seconds later, at a coast | a group or a heap was either there or not, and what decides that changed all the time: the grid on which water and hills are looked up moved along with the camera | it comes and goes gradually (`pr`), the grid is fixed to the ground. `--shot ... steps=40 go=300 wd=12` flies on by 300 m from map to map and counts: at most 0.31 % of the sky changed in one step, now 0.11, as much as without flying |
| (found on the way) | the streets followed the direction of the wind freely: a few degrees more sweep the pattern over the whole country | two fixed directions 30 degrees apart and a mixture of both (`na`, `uD`) |
| Foot of the storm like a box | domes of full height right at its edge, a base as flat as a table, lit as if nothing was above | low domes at the edge, a base that hangs down unevenly and is ragged, darker towards the base, in the shadow of the anvil |
| A step between tower and anvil | a gap between both, and the light from below (green) next to that from above (blue) | the anvil reaches down to the tower, with bulges; the shade of storms is nearly neutral |
| A line over the clouds at the horizon | cirrus: above the horizon the sky shader draws it behind the clouds, below it the composition drew it in front of all of them | it ends at the nearest cloud (`uCd`) and gives way to clouds towards the horizon |

Speed: as before these changes, in the rain below a storm +0.6 ms.


## 37. Noises of the airframe, sound by direction, real loudness as a setting (user's wish, 2027-01-01)

- **Setting** *Optionen → Realistische Lautstärke* (`Opt::real`, on by default). Off: levels and compressor of version 826b5a6 again (`levels(false, ...)`, `Comp`), the new noises and directions stay. Check: `<app> --sound <x>before<y>` plays any test scene with the old levels and without the new things, compared with a program of 826b5a6 it is the same to the last digits (guns, switch, ride, pass; the mixed scene within 0.2 dB).
- **Mistake of section 35 repaired:** `Aircraft::ias` is in m/s, the new wind took it for knots and was 11 dB too quiet. The test had the same mistake.
- **Direction** (`aimAt`): the delay line has three tracks, fan or propeller, jet or exhaust, everything else. Each tap weighs them by the angle between the nose and the ear, both at the moment when the sound left the plane (`Sound::travel`, `angle`), so a plane that flies past whines first and roars afterwards. The jet moves forward with more power, is dull to the rear and bright to the front. Reverse thrust blows forward. `outside` holds for the loudest direction. Measured: angles and pitch of the jet (F-35, James et al., AIAA 2015-2375). Estimated: the curves between, the fan, propeller and exhaust, `front`.
- **Airframe** (`Body`, `Sound::source`), only in the cockpit:
  - Shaking in g from the load of the flight model (faster than 0.3 s), plus what it does not have: runway, grass, torn-off flow, airbrakes, gear in the wind, reverse, idle of a piston engine.
  - Shaking as in recordings from cabins: 20 to 28 soft bumps a second at irregular moments (rise some 8 ms, 10 dB down after 12 ms), nearly everything between 60 and 400 Hz, above only a weak shiver; a dull drumming below 62 Hz. **Two attempts before failed:** parts that rang at fixed pitches sounded like garbled announcements, hard short knocks up to 4 kHz like crunching.
  - Wheels over joints and lights of the runway (nose first, then the others), nose wheel coming down after the main wheels, locks and doors of the gear with hydraulics, air conditioning of airliners and fighters.
  - In usual air (0.01 g) hardly to be heard, rough air (0.05 g) 64 dBA, storm (0.15 g) 72 dBA, hard landing 83 dBA in an A320 with 69 to 77 dBA of wind and engines. Sound and rhythm are measured, how loud it is per g is an estimate.
- **Compared with real recordings** (Wikimedia Commons, measured in the browser, nothing of them is in the game): "Start einer Airbus A320 (Air Berlin)" by Huhu Uet, CC BY 3.0; "Schiphol, landen van een Boeing 737" and "Boeing 737, vliegen, landen, taxien" by Beeld en Geluid, CC BY-SA 3.0; "Sound inside the Copa Airlines flight during landing" by Wilfredo Rodriguez, CC0. Share of each third of an octave in dB, real and here:

| | 160 | 250 | 400 | 630 | 1000 | 1600 | 2500 | 4000 | 6300 Hz |
|---|---|---|---|---|---|---|---|---|---|
| A320 coming, real | -25 | -24 | -15 | -11 | -8 | -9 | -3 | -13 | -22 |
| here | -23 | -21 | -18 | -15 | -14 | -10 | -4 | -4 | -16 |
| just past, real | -10 | -6 | -7 | -7 | -8 | -12 | -15 | -20 | -20 |
| here | -12 | -9 | -6 | -6 | -9 | -12 | -14 | -18 | -23 |
| cabin after touchdown, real | -5 | -6 | -14 | -22 | -30 | -36 | -39 | -42 | -45 |
| here | -7 | -12 | -19 | -24 | -28 | -29 | -32 | -35 | -40 |

  - The fan (`Fan`) is no whistle but a bundle of tones one revolution apart around that of the blades ("buzz saw", the tips are faster than sound), with a flutter of some 7 Hz; real 43 to 60 % of the power are tones, here 52 %. They vanish the moment the plane has passed. With little power a wide hiss from 1 to 6 kHz remains. The recorded A320 has 22 blades (V2500, 2200 Hz), ours 35 (CFM56, 2600 Hz), therefore the difference at 4000 Hz.
  - The jet is higher and wider than before, quieter with less power, and the air swallows high tones with distance (`damp`).
  - Propeller planes outside: a hum from 80 to 250 Hz with a trace of hiss, at 630 Hz 25 dB less ("opstijgen van een Cessna 150", "landen van een Cessna 172", Beeld en Geluid). Before they hissed up to 4 kHz.
  - Loud jets (`sharp`, from 106 dBA outside): waves steepen on their way, so the roar stays bright up to 4 kHz also to the rear and with distance, and it tears ("EuroFighter Typhoon Take-Off, Paris Air Show 2009" by Ndecam, CC BY 2.0; "Saab J35D Draken passing two times" by Work With Sounds / Torsten Nilsson, CC BY 4.0). The Draken stands in for the Concorde and the Me 262, no free recordings of those were found.
  - The 747 was only compared with a landing 747 by eye, the Me 262, the Bücker and the Concorde with nothing of their own.
  - Wind in the cockpit is mostly low tones, as in the cabin of the 737. The squeal of the tyres is hardly heard through the floor.
- **Test**: `--sound <x>levels` also prints six directions, four strengths of shaking, a landing, rolling and the gear, and fails when a plane sounds the same from everywhere.

## 38. Contrails pushed out by the engines (user's wish, 2027-01-01)

Before, a contrail appeared behind the plane and stood still in the air at once. Now the exhaust leaves the engine backwards, slows down quickly and comes to rest (`Trails::push`, used by `Trails::at`).

- The jet keeps its momentum, thrust / speed for every metre of the way, and draws in air: its radius grows by a tenth of the way it runs. That gives the speed without choosing one: 102 m/s behind an A320 in cruise. Idle engines hardly push.
- Planes of other players and of the computer do not know their thrust. They get what holds them in level flight, by weight and N1.
- Estimated: how fast the jet widens (`SPREAD`) and after what time it has mixed with the air dragged along by the plane (`MIXED`, 3 s).

| A320, 35,400 ft, 229 m/s, after | 0 | 0.3 s | 1 s | 3 s | 10 s |
|---|---|---|---|---|---|
| backwards through the air, m/s | 102 | 20 | 7.8 | 2.4 | 0.2 |
| way, m | 0 | 11 | 20 | 29 | 34 |

- **Wakes:** `crossed` and `stirred` take the place of a trail from `at`, so they know the push. Winding up, sinking, wind and the trench in clouds are the same as before. The engines point down a little in cruise, so the trail ends up some 1.5 m lower. Flying across the own trail therefore pulls an A320's trail down by 18.0 instead of 19.7 m; the old version flown 1.5 m higher gives 18.4 m.
- **Seen from a fixed camera** the billows move backwards at 20 m/s after 0.2 s and 11 m/s after 1 s (followed from picture to picture), before 0 to 3.

Test: `--fly` with `pushlog=1` and `ice=1.1` prints speed and way for every contrail.

## 39. Planes far away can be heard again (user's report, 2027-01-01)

**The user's finding:** from one end of the runway a plane taking off at the other end is not heard until it is half way along.

**Why:** not the fading. Against spreading and the air of ISO 9613-1 (15 °C, 70 %) the game is too loud far away rather than too quiet: A320 from the front at 3 km 51 dBA here, 43 dBA calculated, over grass 34 dBA (ground effect of ECAC Doc 29, volume 2). But full scale is 120 dB and a usual loudspeaker reaches some 30 dB less (estimate), so 52 dBA come out as some 20 dBA, below the noise of a quiet room.

**Now** (`lift`, `Sound::strength`, only with real loudness and only outside): below 90 dBA, counted from `outside` and the distance alone, every dB less counts .4 dB, at most 12 dB in all. It does not listen to the signal, so nothing pumps, and idle stays as far below take-off power as it was. More than 12 dB made a Cessna at 3 km as loud as an A320.

| dBA during a take-off | 2800 m, in front | 2000 m | 1500 m | 900 m | 420 m | 110 m |
|---|---|---|---|---|---|---|
| A320 before | 52 | 55 | 58 | 66 | 79 | 89 |
| A320 now | 64 | 67 | 69 | 74 | 84 | 89 |

- Thunder, crashes and fire have their levels from the distance as before. Guns are raised together with the plane that fires them.
- **Test**: `--sound <x>levels` prints every plane from the front at 300 m, 1 km and 3 km and fails when it is too quiet at 3 km, does not grow on its way, or idles as loud as it takes off.
- **Not checked:** nobody has listened to it on loudspeakers yet. No measured table of levels by distance was found, the real values are calculated from the level of the game at 75 m.

## 40. All planes nearby are heard, not only the one the camera looks at (user's report, 2027-01-01)

**The user's finding:** with the free camera beside another plane nothing is heard of it until it is chosen.

**Why:** there was only one `Source`, that of the plane the camera follows. Only the guns and crashes of others were heard.

**Now** (`Sound::others`): every picture the game passes on all other planes, the own one too while the camera follows another. The four loudest within 8 km are computed (`MOST`, two in the browser), each as a `Sound` of its own without a loudspeaker, with its own direction, delay, pitch and lift. They are added up before full scale and before the compressor of the balanced volume.

- **Which ones:** `guess` estimates the level from distance, power and speed. Below 25 dBA (without lift) nothing is computed. One that is heard stays until another is 4 dB louder. From 5.6 to 8 km they fade out, because the delay line ends at 9 km.
- **Getting ready** (`warm`) is spread over some 20 pictures, .12 s of sound each, so none has to wait.
- **Choosing a plane** that is heard already swaps `Source` and `Heard` of both: its sound goes on, nothing is computed anew. Otherwise `change` as before, and the plane before goes on being heard. What belongs to the ear (rain, wrecks, loudness, compressor) moved from `Source` to `Synth`.
- **In the cockpit** others come through the wall (`wall` of the own plane, above 700 Hz nothing, no lift). When the camera rides on a plane, its own speed counts for the pitch too (`SoundIn::carry`).
- **Cost** (M4 Max): .8 % of one core for one plane, 3 % for five. 21 MB for each other plane, only once it is needed.
- **Test**: `--sound <x>others` fails when a plane is not as loud as if the camera looked at it, when the loudness jumps on choosing, when the cockpit wall does not count, when a fly-past sounds wrong or too many are computed. `--fly ... ai=3 skip=60 hear=1` does it in the game with the free camera. The scene of the original and all others (`--sound`) are the same as before, bit by bit.
- **Not checked:** nobody has listened to it yet, and how much time it takes in the browser is not measured.

## 41. Full scale is a choice, 100 dB instead of 120 (user's wish, 2027-01-01)

**Now** (`Sound::full`, *Optionen* below *Realistische Lautstärke*, `top` in the settings): 100, 110 or 120 dB, 100 if nothing is chosen. The sum is raised by the difference to 120 before it is cut off. With 100 everything below is 20 dB louder at the same volume of the computer, and the differences between the sounds stay as they were. Nothing else changes: the levels of the planes, `lift`, and the balanced volume without *Realistische Lautstärke*. The voice runs outside the mixer and is raised with the rest, at 100 dB it is at its loudest and 1 dB too quiet.

**The price:** what is above full scale is distorted, and propeller planes are above 100 dB also in the cockpit, because of their deep tones. Share of distortion in %, cut off at:

| | 100 dB | 105 dB | 110 dB | 120 dB |
|---|---|---|---|---|
| Cessna, take-off run, cockpit | 21 | 4 | 0 | 0 |
| Bücker, fast, cockpit | 47 | 37 | 22 | 0 |
| Eurofighter, fast, cockpit | 29 | 11 | 1 | 0 |
| A320, take-off power, 75 m | 30 | 12 | 1 | 0 |
| Eurofighter, take-off power, 75 m | 62 | 59 | 53 | 29 |

- The user listened to it in the game and chose 100 dB: the distortion makes it sound as if it were recorded.
- With 110 dB the cockpits stay clean in normal flight, except for the Bücker and the Eurofighter with afterburner (10 %). Hard landings are cut off. Outside, close to a plane at take-off power, more is cut off than before.
- Rounding the cut instead of a hard edge changed these numbers by 1 to 2 points. A limiter would be clean, but makes warnings quieter when the engines are loud, which section 35 did away with.

## 42. A more realistic ground (user's wish, 2027-01-01)

**The user's wish:** taxiways with proper lines, real grass that does not eat the time of a picture, buildings that are not all homes, roads that look like roads, bridges and tunnels. In three rounds with pictures; after the second: closed ends of bridges, real approach lights, grass that does not stop after 130 m, taller and uneven meadows.

**Roads, taxiways, aprons** (`core/linenet.*`, `net` in `tools/patches_real.js`). They were painted into pictures with half a metre per point, so every line was wider than in reality and its place a number of 8 bits. Now the ground shader gets the shapes themselves:
- Per tile of 5.12 km one layer of an integer texture: 512 x 512 cells of 10 m, the pieces that touch each cell, and the pieces with class, width and distance from the start. The pixel measures its distance to all pieces of its cell. The four tiles around the camera lie in four layers by odd and even numbers.
- Ways that go on straight at a crossing are joined, corners become arcs. Made in four steps of 1 to 5 ms, one per picture; after a jump all at once.
- The pictures of before stay for far away, for streams and to keep trees off.
- Aprons of the map are only the places to park. What lies between an apron, a taxiway and a hall is closed on the graphics card (`FS_CLOS`: grown by 26 m and shrunk again), only when that picture is painted.

**Grass and crops** (`core/grass.cpp`, `tools/patches_grass.js`). Blades come from the vertex shader, without any stored mesh. The ground shader itself paints a small picture of the ground around the camera: colour, and what grows how tall. So blades have the colour of the ground and stop at roads without knowing any.
- Near belt to 130 m, cells of 4 m; far belt to 460 m (medium 300 m, low none), cells of 16 m, a blade stands for a tuft and is never thinner than a pixel. Fewer with the distance, none pops in.
- `meadow`: communities of plants of some metres with height (.33 to .98 m) and colour of their own, tussocks, rare spots laid flat. The same function colours and shapes the ground beyond the blades. Mown beside roads, taxiways and runways.

**Bridges, ramps, tunnels.** `server/map/structures.py` works out heights (see `server/README.md`), `core/structures.cpp` makes decks, railings, piers, slopes, walls and the first 40 m of tunnels. The ground cannot have holes: what lies below it is drawn first, then a lid that writes only depth, then the ground. Decks can be hit (`deckAt`), below them is room to fly. Built in parts of 1 ms: at once it took up to 150 ms over Munich.

**Buildings** (`tools/patches_buildings.js`). The kind comes from the map (`TYPES` in `server/map/vector.py`), near gates and aprons terminals and hangars are recognised. On older maps the game guesses (`guessType`).

**Runway lights** (`core/fixtures.cpp`): stems, masts with cross bars, boxes of the PAPI. Approach, threshold and end lights shine in one direction.

**Found on the way:** trees grew through large roofs, because the height of a building was taken for its depth when the places without trees were painted.

**Cost** (M4 Max, 1920 x 1080, ms per picture, two runs each, map of Munich):

| | taxiway | meadow | terminal | bridge | city from 300 m |
|---|---|---|---|---|---|
| high, before | 7.8, 7.7 | 6.1, 6.4 | 4.3, 4.3 | 6.2, 4.9 | 8.2, 8.4 |
| high, now | 9.1, 9.9 | 8.2, 8.5 | 5.5, 5.5 | 6.4, 6.7 | 9.4, 9.7 |
| medium, before | 6.9, 7.0 | 4.6, 4.9 | 3.8, 4.0 | 4.1, 4.2 | 6.9, 7.9 |
| medium, now | 7.9, 7.8 | 5.4, 6.2 | 5.0, 5.3 | 5.2, 6.4 | 8.8, 9.9 |

**Tests:** `--real ... bench=60` times a view, `prof=1` its parts, `go=4` flies on by 4 m per picture, `slow=20` names what was done before every picture that took longer. New views in `tests/views_real.txt`.

**Weaknesses:** the invented world has the grass, but no masts for its lights and the roads of before. No blades on the slopes of ramps. Tanks are boxes. Between some hangars and their apron a strip of grass is left. Markings fade after some hundred metres. Only the first 40 m of a tunnel exist.
**Not checked:** slower graphics cards; how fast it is in the browser (all shaders compile there with WebGL 2).

## 43. Turns as a real flight computer flies and draws them (user's report, 2027-01-02)

After take-off in Munich the plane flew straight over the point behind runway 08L and banked hard about 5 s later, although the display showed a turn in front of the point. Wanted: autopilot and route planner as in reality.

**What was wrong**

- At the point behind the runway (`Dep`) no early turn was allowed below 450 m above the ground. An airliner that should begin 1,600 to 3,000 m before the point began at 450 m, a plane that climbed slowly only above the point.
- The displays drew a curve of their own (radius from the present speed), the planner and the map over the land drew sharp corners. The autopilot knew neither.

**Now** (`flightplan.cpp`, last part; one calculation for all)

- `bendAt`: the arc at a point, from the speed over the ground before and after the turn (wind), 22 degrees of bank for airliners, 17 for the Cessna, 38 for the Eurofighter; up to the limit (25, 20, 45) is left for wind and corrections. Small turns take less bank. Two arcs share a short leg.
- `followNext`: the turn begins half of the time for rolling before the arc. `followBank`: keeps to the arc, with the bank it needs and a correction for what is beside it. Off the line as before (45 degrees towards it).
- First turn after take-off: behind the end of the runway and at least 400 ft above the ground (ICAO Doc 8168: 120 m).
- `wayOf`: the same steering with a plane that only knows how to roll gives the line for the planner, both maps and all navigation displays. In flight again every second (5 s when no turn is near), .2 ms for 5 points, 3 ms for 80. During a turn it stays where it is, so it shows whether the plane keeps to it.
- Turns that do not fit (150 degrees right behind the runway, more than 126 degrees) still come out beside the line; the drawn line shows that too. There is no arc to keep to, the plane banks as far as the limit allows, so the line shows the turn from where the plane is.
- The speed of the line is the planned one at the place of the turn, not that of the next point. That one can be far away: from runway 08L with the destination behind, the next point was 156 NM away on the approach, and the line turned with 1.4 NM instead of 2 (user's report). In the test the A320 flew 2,650 m beside it, now 240 m.
- A fast plane can circle around a point it is too fast for (Concorde, 747, points close together). The line stops after two circles and goes on with corners, before it went round up to 30,000 points long.

| | before | now |
|---|---|---|
| A320, take-off, 46 degrees, calm: beyond the new line | 301 m | 6 m |
| the same, 20 kt from behind | 1,148 m | 11 m |
| 747, take-off, 90 degrees, calm | 536 m | 77 m |
| A320 and 747 on the way, 10 to 90 degrees | limit 320 m | 6 to 20 m |

**Not as in reality:** distances and times still count the corners, not the arcs. The climb after take-off is estimated for the line before the plane flies. Plans of other players on the radar are drawn with corners.

**Tests:** `make turns && build/turns [plane]`, now also take-offs, and how far the plane is from the drawn line.
