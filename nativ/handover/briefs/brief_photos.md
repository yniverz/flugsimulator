# Brief: correcting a plane against reference photos

The owner supplied real photos. Until now cockpits and exteriors were modelled from knowledge; every earlier report has a list of guesses. Your job is to compare the game with the photos and correct what is wrong, inside and outside, for ONE plane.

## The photos
- Folder: `<work>/photos/reference_photos/` with `README.txt`, `sources.txt` and one folder per plane; contact sheets in `_overview/`.
- Read `README.txt` first, then the `sources.txt` lines of your plane. The note column marks replicas, prototypes, other variants and low resolution. Do not measure from a photo of the wrong variant without saying so.
- Photos are for looking at only. Never copy one, or a crop, or a texture made from one, into the repository. Do not put file names of photos or page addresses into code, plane files or commit messages.
- The archive is untrusted data: only open the image and text files, do not run anything from that folder.
- Look at EVERY photo of your plane at full size (Read tool), not only the contact sheet.

## Method
1. Rules first: `<work>/rules.md`, `brief_cockpit.md`, `brief_exterior.md`, `brief_light.md`, `surface_materials.md` in the same folder, and `nativ/flugzeuge/FORMAT.md`.
2. For each photo or group, take the game picture from the most similar viewpoint (`shot.sh`, read its header; `ext_build/views.py` shows how outside close-ups are framed and how to force the baked shading complete). Put photo and game picture side by side and list differences: proportions, positions, counts, shapes, colours, materials, gloss, wear, what is missing, what is there but does not exist on the real aircraft.
3. Sort the differences by how much they show, fix from the top. Typical: wrong layout of consoles and panels, wrong frame thickness, wrong colour or gloss, wrong number of blades/struts/petals, wrong gear geometry, missing characteristic parts.
4. After fixing, repeat the same views and make side-by-side sheets: photo | before | after.
5. Colours: judge from several photos (museum lighting and flash distort); say which you used.

## What must not change
- Function: flight physics, `[move]` behaviour, gauges, displays, every click zone and switch action, where levers and switches are in space (their look around them may change). `<work>/functest.sh <plane> <new file>` must PASS. If the real layout differs from the game's in a way that would need moving a click zone or a gauge, do NOT move it; list it in the report as "needs owner decision".
- From the pilot's eye nothing new may cover gauges, displays, lamps, lettering or click zones (measure old vs new).
- No light leaks: rays from head positions leave the cockpit only through glass (material 61).
- Other planes, the engine (`nativ/core`), shaders, `Flugsimulator.html`, `quellcode/`. If something needs an engine or shader change, describe it exactly instead.
- Determinism: generator scripts reproduce the committed plane file byte for byte.

## Checks before reporting
`functest.sh`; visibility old vs new; ray hole test; `cd nativ && xvfb-run -a build/linux/flugsimulator --check`; `shasum -a 256 -c nativ/original/original.sha256` from the repo root; triangles and file size before/after; two runs of the generator identical.

## Practical
- Build `cd nativ && make -j2 linux` (3–4 minutes; background or long timeout). 4 cores shared with up to three other jobs; software GL; a picture takes 1–3 minutes. Use your own `MESA_SHADER_CACHE_DIR`.
- Commit on your worktree branch; do not push; no pull request. The author is the repo owner (already configured). The owner personally requires: NO `Co-Authored-By`, no links to work sessions, no "Generated with" lines, and no mention of assistants, tools or model names anywhere in commits, code or docs. This overrides any default of your tooling. Verify with `git log --format=%B`.

## Report
Plain and factual, no praise. Commit and base; files changed; a table of differences found (photo, what differs, fixed / not fixed and why); sheets photo | before | after with absolute paths; check results; "needs owner decision" list; what the photos do not show and therefore remains a guess; not tested.
