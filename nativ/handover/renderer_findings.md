# Renderer and shader: eight findings on the two airliners

Begun at 4667346 ("Merge the Eurofighter corrected against photos"). An inspection of the A320 (`type=1`) and the 747-8 (`type=2`) listed eight defects of the renderer. All eight are worked on here. Only engine code and shader patches are touched, no plane file.

## State

All eight items are checked on software OpenGL and ready to merge. Pictures were judged by eye and by comparing pixels with the main working branch; reference photos were not at hand for the last round.

| Item | Commit | State |
|---|---|---|
| 1 teeth in the cockpit | `8931dbe` | verified: gone in the A320, 747 and Cessna, view up; the rest of the picture is the same |
| 2 cockpit light beside the game, 3 shading outside beside the game | `88a7756` | verified, kept; one possible race removed, see below |
| 4 turning fan | `5cef32a` | not good enough as it was: at 60 and 95 % N1 the blades showed a woven pattern of 4 x 4 pixels. Corrected: the resolve takes the mean over the cell. Seen at idle, 60, 95 % (747) and 95 % (A320) |
| 5 orange rays on the skin | `709af77` | verified |
| 6 line in white paint | `59cf96d` | verified; the grey belly of the livery is left (question for the owner) |
| 7 white pixels | `14c8394` | verified in the view that showed it. A second cause was found: outside, the baked shading ran on beyond the corners of narrow triangles. Corrected (centroid, clamped); single pixels are now also gone at the wheel hubs of the Bücker and on the seat of the Eurofighter |
| 8 cabin at night | `f960909` | verified, brightness left as it is: warm bright wall and ceiling, seats clearly darker, as one sees it in a lit cabin from outside |

How items 2 and 3 were checked (`surf=0`, software OpenGL, four cores):
- First cockpit picture of the A320 (shaders already compiled): 10.0 s before, 2.1 s now, 1.8 s with the result on disk. The first frame is lit from the start (the guess), then two fades; no jump, nothing black. The 747 outside: wells and gear get darker over about a second, nothing jumps.
- Cockpit light after the fade against all at once: A320 and 747 equal in every pixel; Cessna and Bücker equal but for single levels of noise that also lie over the sky (mean .07 and .24 of 255). Old program against new one with `q=0` and with `detail=0`, A320 cockpit: equal in every pixel.
- Second start: files are read, not written again; the picture is the same but for a few pixels (numbers with 16 bits).
- Byte changed, file cut off, empty, or filled with something else: worked out again, and the new files are the same byte by byte. Plane file changed: worked out again. Folder cannot be written: no crash, worked out at each start. Two processes at once with the same folder: files correct. End of the program while the threads work: six times, exit code 0.
- Thread sanitizer: one complete run (Cessna outside: both calculations, upload, saving) without a report. All GL calls are on the main thread. By reading, one race was found and removed: a thread asking for more work could read the list of work while the main thread threw it away.
- The number of ms in the message "cockpit light" counts from the moment the job was made, waiting included.

Regression: seven planes, cockpit and outside, day and night, and `q=0`, `detail=0` (A320 cockpit, 747 outside). Differences: soft instead of sharp reflections in paint (item 6, up to a few levels on fuselage and fin), windows at night (item 8), fans (item 4), edges in the cockpit (item 1), edges of small parts outside and the vanished single pixels (item 7). Nothing else.
`--check`: 52 programs, GL error 0. `functest.sh` for a320 and b748: PASSED. `original.sha256`: all OK.

Browser version: `make web` with Emscripten 3.1.6 builds; in Chromium with software rendering all 52 programs compile, GL error 0. A320 outside and Cessna cockpit were run with `surf=0`, no error, lit from the start; the end of the calculation in slices was not waited for there. Built natively with `-DSLICED`, the A320 cockpit is equal in every pixel to the version with threads. A dotted light line on the blue cowl of the A320 in the browser was there before these changes.

Not checked: a real graphics card (frame rate during the calculation, cost of items 1 and 4), macOS, Windows, a browser with a real graphics card.
Left over: at 95 % N1 very faint waves can be found in the blades when the picture is enlarged.

## Looking at things

Build: `cd nativ && make linux` (needs clang and the development packages named in the `Makefile`). A change in `tools/patches*.js` or a header compiles everything again.

- Cockpit: `xvfb-run -a build/linux/flugsimulator --fly out.bmp type=1 scen=2 cam=0 wx=0 wind=0 turb=0 secs=.01 w=960 h=540 hour=12.5 lx=.. ly=..` (`lx` + is left, `ly` + is up, radians; `q=0..2`, `detail=0`).
- Outside with a free camera in the axes of the plane: `--shot out.bmp jet=1 wx=heiter hour=.. achdg=.. ac=30 agl=160 n=2 q=1 w=900 h=600 fov=.. gear=.. cx= cy= cz= tx= ty= tz=` (camera, target; x right, y up, z back). `n1=95` sets the fan speed.
- Many pictures in one process: `list=file`, one line `picture.bmp key=value ...` each.
- `surf=0` (new, both commands): the light in the cockpit and the shading outside are worked out as in a real flight. Without it the test commands wait until they are complete, which hides everything items 2 and 3 are about. The console then says when they are complete ("cockpit light: .. ms", "shading outside after ..").
- `film=<n>` (`--fly`): every nth picture as `out.bmp.<number>.bmp`, to see fades. With `slow=1` the console says how long each picture took.
- Browser: `make web` (Emscripten 3.1.6 is enough), `node tests/web.js <dir> build/linux/flugsimulator` compares browser and native pictures.

## The items

### 1. Teeth of one pixel at dark edges before light lining (cockpit, medium and high quality)
- Seen: sun visor and curtain wire of the A320, 747 and Cessna, view up: `ly=1.0 lx=-.25`, `q=1` or `q=2`; smooth with `q=0`, which has no contact shadows.
- Reproduced. Cause as assumed: the contact shadow is worked out once per pixel, for the surface in the middle of it. In a pixel with an edge both surfaces took that one value, so the light lining got the value of the dark visor or the other way round.
- Fixed: the texture of the blurred contact shadow holds 1/distance as a second number (`GL_RG16F` instead of `GL_R8`, `cabin_gl.cpp`). `aoC()` in `tools/patches_planes.js` compares it with the distance of the surface being shaded. If it is another surface, it takes the values of those of the 3 x 3 neighbours that lie in its own plane; 1/distance runs linearly over the picture, so `dFdx`/`dFdy` give the plane exactly. Thinner than a pixel: the lightest neighbour.
- Works in WebGL2 as well (no samples needed). Cost: one lookup as before, nine more only at edges; 2 to 4 bytes more per pixel of the picture. Not measured on a graphics card.
- Checked: A320, 747, Cessna view up. The difference to the picture before lies on edges only.

### 2. The cockpit light stopped the game in the first cockpit picture
- Seen: 7 s for the A320 with one core, 4 to 14 s on a busy four-core machine.
- Reproduced. `bakeCabin` ran in one piece inside the first cockpit picture.
- Changed (`cabinlight.cpp/.h`, `cabin_gl.cpp`): copying the triangles around the pilot (20 to 60 ms) stays in the first picture. The rest runs on threads beside the game (all cores but two, at least one). The job owns everything it needs, so nothing waits for it, not even the end of the program. First a guess from the means of the built-in cockpits (`cabinGuess`: by height, brighter the more sky is free above the pilot), then a rough grid (5000 points, 24 rays), then the final one. They fade into each other in one second each by mixing the grids on the processor and uploading them; the shader knows nothing of it.
- In the browser there are no threads: the same function is a coroutine there (`PAUSE`, `PARALLEL`) and goes on for 6 ms per picture. `-DSLICED` builds that way natively, to test it.
- When somebody looks at the plane from outside first, the cockpit is prepared too, after the shading outside. Sitting in the cockpit it comes first (`Renderer::bakeTick`).
- Kept on disk, see item 3.
- Measured outside the game with the four cores loaded two to four times over: Cessna rough result after 0.58 s, off by 0.016 at a mean of 0.162 (the guess: 0.056); A320 0.79 s, off by 0.012 at a mean of 0.116. In slices: about 1500 to 1700 pictures of 5 ms, 99 % of them below 12 ms, the longest 18 to 30 ms.
- Results: with a small program the grids were compared number by number: before = threads = slices. Cessna, A320, 747 and Bücker are the same; the other three were not compared.

### 3. The shading outside came late and all at once
- Seen: 6 ms of rays per picture and nothing shown before the whole plane was finished: about 17 s for the A320 (6.2 s of work), 50 to 60 s for the 747 (18 to 22 s of work) at 60 pictures per second.
- Reproduced from the code and the times of work above, not with a stop watch in a real flight.
- Changed (`surface.cpp`): threads beside the game as in item 2. The triangles of pipes, wells and gear (materials 3, 37 to 39, 70 to 77, 81, 86 and all moving gear parts) are sorted to the front of each piece and worked on first, the piece nearest to the camera first. A piece is uploaded as soon as these are known, and once more when the rest is. Both parts fade in over 1.25 s (`surfaceGrow`, called by `drawFan` because every part passes there: no line of the drawing loop had to change). The preparation in the first picture (cutting the edges) uses all cores.
- In the browser: 6 ms per picture as before, but in the same order and piece by piece.
- Disk (`bakecache.cpp/.h`): `Berechnet/<plane>-aussen` and `-cockpit` in the folder of the settings. The key holds the text of the plane file, version of the program, quality and detail setting, and there is a checksum. One file per plane and kind, the next one replaces it. Not in the browser, and not in the test commands without `surf=0`. Pitfall: the version is the number of commits, so while changing the calculation without committing, delete the folder.
- Not one ray is counted differently, but `mend` adds the neighbours in another order, so the last digit can differ.


### 4. The turning fan of the 747 broke into parallel streaks
- Seen: `--shot jet=2 wx=heiter hour=12.2 achdg=135 ac=30 agl=160 n=2 q=1 w=900 h=600 fov=28 cx=12.8 cy=-2 cz=-12 tx=11.93 ty=-2.45 tz=-8`: four parallel lines in each blade.
- Reproduced. Cause: `drawFan` draws the fan four times, one moment for each sample of the pixel.
- Changed: 16 moments. The four pixel blocks (2 x 2 pixels each) of a cell see four different sets of four. They lie evenly over the turn while the shutter is open, at most over the gap between two blades; what it turns further is added in whole gaps, which blurs only the spiral on the spinner.
- That alone left a woven pattern of 4 x 4 pixels, plain at higher speeds. So the samples of the fan are marked (alpha 8 for blades, 64 for the spinner when it turns fast), and the resolve (`FS_RSV`, patched in `patches_surface.js`) gives each the mean of all samples marked alike in 4 x 4 pixels. Every one of the four sets occurs equally often there, so nothing of the pattern is left. Costs 64 lookups per pixel, only on the fan. Blocks instead of single pixels were chosen because the shader needs slopes over 2 x 2 pixels and leaves early.
- Cost: the triangles of the fan 16 instead of 4 times; about as many shaded pixels as before because the shader leaves at once in the others. Not measured on a graphics card. In the browser the fan stays sharp as before (it cannot choose the samples).

### 5. Orange rays from the cabin windows over the outer skin
- Seen: A320, sun low behind it: `--shot jet=1 wx=heiter hour=19.4 achdg=14 ac=30 agl=160 n=2 q=1 w=900 h=600 fov=34 gear=0 cx=4.6 cy=.75 cz=-6.5 tx=1.9 ty=.55 tz=-6.5`.
- Reproduced. Not a matter of the hull: the rays of the sun are drawn over the finished picture, away from everything bright, and the bright sky seen through the cabin windows counted too.
- Fixed in the last pass (`FS_FINAL`, patched in `patches_planes.js`): the rays grow with the distance of what is behind them, none up to 40 m, full from 500 m on. So they also no longer lie over a plane or a tree right in front of the camera. Cost: one lookup.

### 6. Hard horizontal line in the white paint
- Seen: same view as item 5, and from the side at noon: `hour=12.2 achdg=90 fov=36 gear=0 cx=8 cy=1.2 cz=-6 tx=1.9 ty=.6 tz=-6`.
- Two different things. The line just below the windows was the horizon, mirrored too sharply: fixed. Paint now blurs sky and ground as a surface of roughness 0.34 does when seen straight on, down to 0.10 at flat angles (`envR` in `patches_surface.js`). The mirrored plane itself, the highlight of the sun, metal and glass are unchanged. In the photos `a320_low_sun_3` and `a320_windows_outside_1` white paint shows a soft change without a line; `a320_dusk_1` and `a320_dusk_2` show that reflections stay clear at flat angles.
- The line further down in the side view at noon, with the darker part below, is still there: it is the grey belly of the livery, `tailband -.60 ...` in `[paint]` of `a320.flugzeug` ("grey below this height"), colour fixed in the shader. Not a defect of the renderer. See the open question.
- At night the small mirrored lights in the lower hull are blurred away with it.

### 7. Single white pixels with a small glow
- Seen: A320 seat strap (`lx=3.1 ly=-.1`, pixel 341,450) and twice on the Me 262 outside. They depend on the view.
- Reproduced: not at that place, but at pixel 285,68 of the A320 view up (`ly=1.0 lx=-.25`), on the sun visor. A shader that painted numbers that are none (NaN) in colours showed that the reflection was the one.
- Cause: `pow(1.-max(dot(N,V),0.),5.)`. Where a surface faces the camera exactly, the product can be a hair above 1. The power of a negative number is no number, `min(c,60)` makes 60 of it, and the glow does the rest. That is why it was always one pixel, on any material.
- Fixed at the source in all shaders (last patch in `patches_surface.js`: every such base is at least 0; it complains when it no longer finds them).
- Second cause, outside only: `vOp`, `vOm` (open part of the sky per corner) were not `centroid`. In a pixel at the edge of a narrow triangle they were taken beyond its corners, and a share above 1 gave a white pixel, on the 747 for example at pixel 203,135 of 600 x 400 (`jet=2 hour=12.2 achdg=135 fov=40 gear=1 cx=12 cy=-4.4 cz=-9 tx=5 ty=-3.6 tz=0`). Now `centroid`, and held between 0 and 1.

### 8. Cabin at night evenly bright
- Seen: view of item 5 with `hour=22.5`.
- Reproduced. The light only depended a little on height and direction.
- Changed (`patches_cabin.js`, only for the share of night): strips under the lockers that shine down along the wall, light from the lockers up to the ceiling; seats and floor get what comes back from there. No shadows between seats. Cost: a few operations per pixel of the cabin.

## Besides
- The browser version did not build at the starting point: a lambda in `surface.cpp` used a structured binding, which clang 15 of Emscripten 3.1.6 refuses. Own commit.

## Decisions and what was rejected
- Items 2 and 3 are one commit, because both hang on `bakeTick` and `bakecache`.
- Fading by mixing grids on the processor instead of a second pair of 3D textures: WebGL2 promises only 16 textures per shader, and the hull shader is close to that.
- The contact shadow for each sample of a pixel instead of item 1's way: not possible in WebGL2.
- Fewer rays or a hint "last triangle hit" for the shading outside: would be faster, but could change which triangle is found first and with it the picture. Not done.

## Merging
The change that makes the cockpit windows see-through from outside works on `renderer.cpp/.h`, `cabin.cpp`, `cabin_gl.cpp`, `app.cpp`. Lines touched here in these: `renderer.cpp` one (the call `surfaceTick` became `bakeTick`), `renderer.h` three, `app.cpp` two (`surf=`), `cabin_gl.cpp` the functions `tex3`, `cabinGrid` and one line each in `cabinShadow` and `cabinDepth`. If the other change calls `cabinGrid`, it needs the second argument now.

## Next
A look on a real graphics card. Then shadows between the seats of the cabin if wanted.

## Open question for the owner
The A320 has a grey belly with a hard edge at a height of -0.60 m (`tailband`). Is that wanted, or should the belly be white like the rest? That would be a change of the plane file.
