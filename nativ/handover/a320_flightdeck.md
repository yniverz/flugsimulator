# A320 flight deck: state at the pause

Branch `a320-flightdeck`, started from "Merge the Eurofighter corrected against photos" (4667346). Reference photos are named by file (folder `a320/` of the photo collection).

## Verdict: do NOT merge as it is
The flight deck was found to be wrong in its basic proportions, so the whole of it was rebuilt from measurements. The rebuild has been seen in ONE finished picture only (from behind the captain's eye, midday). It loads, and that picture looks far closer to the photos than before, but most directions have never been looked at. Commit 35e7974 alone (six free interior materials) is additive and can be merged on its own; it was compiled and used, `--check` was not run on it.
The commit before the last one (b54e7d9) holds a plane file with an EMPTY main panel block (a snapshot in the middle of generating). Use the last commit.

### Checked
- `--load`: accepted, flies 10 s, 468,570 triangles in all, 70 moving parts. This was for the version before the last small change (`pane` lines); the final file was generated without an error, but its own `--load` result was not read.
- One picture of the rebuilt deck.
### NOT checked
`functest.sh` (will differ by design, see below), `--check`, checksums of `original/`, two runs of the generator identical, visibility of instruments from the eye, light leaks (ray test), left/right/up/down/behind views, low sun (all four directions, also from ahead and behind, as the reviewer asked), night, flood, dome, other planes, program size. The plane file grew from about 1.6 to 1.77 million characters.
### Known faults of the present state
- Wipers: in the only picture they stood in the middle of the windscreen because the `pane` lines still described the old windows. The `pane` lines were then moved to the new panes; the result was not seen.
- Loudspeaker panel beside the main panel: small spikes stand out of its rim at three corners; it does not meet the console or the end of the glareshield cleanly; a pale triangle of lining and a dark opening show between them.
- Pedals are hardly visible, the column between them looks like a plain box.
- Lining still looks almost white in the sun; in the photos it is a clearly blue light grey.
- Side stick, tiller and side console stand where they were; the console was not fitted to the new, lower side windows. Trim made for the old windows (blinds, visor, rails, map lights, grab rail) was only moved by eye and may float or poke through.
- The rear wall and ceiling follow new curves nobody has looked at.
- The hull of the plane is still the old shape: the top of the new (real) windscreen lies about 20 cm OUTSIDE it at z -14.9. From inside this does not show. With windows one can see through from outside it will, until the exterior branch, which measured the same panes, has reshaped the nose. Merge the two together.
- The two texture sheets of the outer glareshield panels now lie at atlas (0,444) and (0,800); overlaps with neighbours were calculated, not seen.

## What comes from the plane file and what from the engine
- Plane file `[cockpit]`: ALL layout, panels, lettering, knobs, switches, buttons, frames, levers, click zones (`hot`), pivots, places and sizes of the screens.
- Engine: only the CONTENT of the screens, `core/glass320.cpp`, into one texture of 2048 x 1024. A `screen` line (or `quaduv` with material 22) chooses a piece of it. Pieces in pixels: PFD 0..512, ND 512..1024, E/WD 1024..1536, SD 1536..2048 (all y 0..512); FCU window 0,512..1024,576; QNH windows 1024/1152,512 (128 x 48); standby instrument 0,768..256,1024; data link display 256,768..512,960; clock 512,768..640,940; brake pressure 640,768..768,896; MCDU 768,576..1152,896; radio, squawk, rudder trim, battery figures at y 512..624 right of x 1152; lamps from 768,896 (`lampcell`). `core/plate.cpp` draws the paint, lettering and buttons the plane file asks for.
- Shader: colours of the interior materials. Only 40 (`panelcolour`) and 46 (`plasticcolour`) could be set per plane; hence the new `inside1`..`inside6` = materials 53..58 (documented in FORMAT.md).

## Measured layout of the real flight deck
Method: about 180 points marked in ten photos (`a320_flightdeck_lining_1` to `_5`, `a320_flightdeck_windows_visor_1`, `_2`, `a320_flightdeck_seat_1`, `a320_flightdeck_night_1`, `a320_flightdeck_pedestal_2`), cameras and points solved together, left/right symmetric, scale from the display glass (159 mm, 6.25 in), level from the horizon in `visor_1`. Fit about 3 parts in 1000 of the picture width. Script: `a320_flightdeck_tools/measure_photos.py`. Game axes in m, FCU centre held at y .969, z -14.73. Error about 5 mm around the panel, 1 to 3 cm at the windows, unless noted. Independent confirmation: the exterior work measured the panes from side photos and got the windscreen corners within a few cm.
| Part | Real | Game before |
|---|---|---|
| FCU with both EFIS panels | 572 to 584 wide, 84 to 88 high, leans 19 deg (top forward) | same size, 3.4 deg |
| Main panel | leans 24.5 deg; side panels 45 mm further forward than the middle one | 12 deg, one flat sheet |
| Display glass | 159 x 159 mm | 200 mm |
| E/WD, SD | top edges y .802 z -14.888 and y .630 z -14.824 | |
| ND, PFD middle | x .353 and .550 (PFD in front of the pilot, seat .53) | .446 and .69 |
| Middle panel | half width .268, lower edge y .452 z -14.778 | .30 |
| Pedestal | front y .458 z -14.78; wide part ends z -14.257 y .404, half width .257; rear z -13.96; ENG masters y .406 z -14.306 | 11 cm higher, 16 cm further back |
| Overhead panel | front edge x +-.160 y 1.365 z -14.496, outer front corners x .307 y 1.384 z -14.412, slope 25 deg, .707 wide | y 1.835, 20 deg, .786 |
| Blue panel beside the FCU | ends at x .627, upper edge falls from 1.009 to .964, lower edge level at .927; dark end piece to about .82 | a level slab to .905 |
| Windscreen pane (outside) | (.052,.845,-15.25) (.90,.86,-14.83) (.76,1.30,-14.47) (.052,1.27,-14.86) | .985 to 1.765 high |
| Sliding window | (.97,.88,-14.71) (1.32,.785,-14.08) (.99,1.29,-14.08) (.86,1.28,-14.39) | |
| Rear window | (1.43,.77,-13.95) (1.52,.775,-13.49) (1.31,1.15,-13.50) (1.18,1.29,-13.65) (1.11,1.29,-13.94), corner cut off at the upper rear | |
| Leather beam in front of the overhead panel | lower edge y 1.319 z -14.590 | missing |

### Other facts from the photos
- Variant chosen: the later classic A320 of `lining_5`, `visor_2`, `pedestal_2` (the last an A321, same deck): integrated standby instrument, octagonal cover below it, rectangular electronic clock, two data link displays at the bottom corners. Others differ: round standby instruments (`lining_3`, `night_2`, `night_3`, `pedestal_1`), DDRMI (`lining_1`, `visor_2`), plain covers instead of data link displays (`lining_1`, `night_1`, `seat_1`), cathode ray displays with rounded corners (`lining_3`, `seat_1`, `pedestal_1`).
- GPWS-G/S button sits above the brightness knobs outside the PFD on both sides, not on the middle panel. TERR ON ND: one left of the standby instrument, one below BRK FAN right of the clock.
- Colours: panels blue-grey (about `#667886` in neutral light); glareshield, beam, rails beside the overhead panel and rim of the pedestal dark navy leather with creases; side walls below the windows, pedal area, pedestal sides, seat shells dark blue-grey; window surround and ceiling light blue-grey; head rests and seat sides light blue cloth; cushions navy with light pinstripes from front to back (`lining_1`, `lining_5`); a red LIFE VEST plate on the back of the seats (`lining_2`, `lining_4`); carpet dark blue, bare metal plates beside the pedestal; red FLASH LIGHT label with a torch low on the side wall (`lining_1`, `pedestal_1`).
- Middle post: about 108 mm wide with its seals, light flanks, dark navy face, wider at both ends, device with white-red-white lights at y 1.146 (`visor_1`, `visor_2`). The standby compass is folded away behind a plate above it (oval slot, four screws) in every photo.
- Under the displays: slot with the rails of the stowed table (about x .325 to .688), below it two pads and a middle box; column with PULL TO ADJUST crank between two ribbed pedals about .30 apart.
- Side stick (`a320_sidestick_1`): glossy black grip, thumb hollow in a grey diamond plate with two screws, red button on a shoulder to the right, square black plate, light blue rubber boot of four steps.
- Thrust levers, trim wheels, ENG masters, SPEED BRAKE, FLAPS close up: `pedestal_1`, `pedestal_2`. Trim wheels glossy black with white bars, green band on the scale beside them; levers with thick round cross grips; ENG masters metal with a square black cap; flap lever with two discs. PARK BRK is a T bar with white lettering. Rear edge of the pedestal: ribbed roll.
- Overhead exactly from the front: `overhead_1`, `overhead_2`: section borders, green flow lines, red guards, guarded buttons, knobs with a black line, switches with different grips.
- Visors: large smoked glass with a ribbed upper bar on a swinging arm (`visor_1`, `lining_4`); orange blind in a side window (`lining_4`).

## Done in this branch
Everything in the table above except the hull; new main panel, outer glareshield panels, glareshield, foot wells with pedals, leather beam, rails, middle post, colours, pinstripe cloth, seats 7 cm lower. Overhead panel, pedestal and FCU kept their contents and were moved as rigid pieces with their click zones and pivots (`a320_flightdeck_tools/migrate_once.py`, only a record: already applied, reads the plane file of 4667346).
Removed: hanging compass (shown nowhere else than as heading on ND and standby instrument), handle on the front post (in no photo), GPWS button of the middle panel (now on both outer panels), flat table and grilles below the panel. Click names are meant to be the same set as before; moved: all of them on main panel, glareshield, pedestal, overhead. This has to be proved by comparing the lists of names in `hot` lines and `functest.sh`.

## Differences still open, by how much they show
1. Look at the new deck from all directions and repair it (list of known faults above). Script functions `speaker`, `panel_sides`, `footwell`, `glareshield`, `soffit`, `trim`, `shell`.
2. Lining colour and gloss: `inside1` in `[paint]`.
3. Side consoles, side stick, tiller: shapes from `a320_sidestick_1`, `lining_3`; positions still to be measured (console top is at y .661). Stick and tiller are hand lines (`mesh stkL`, `tilL` ...) with pivots.
4. Pedestal: levers, trim wheels with green band, ENG masters, flap and speed brake levers, PARK BRK bar, printer, handle, ribbed rear roll; compare label by label with `pedestal_1`, `pedestal_2`. Hand lines after `plate 18`.
5. Overhead: compare every section with `overhead_1`, `overhead_2`: borders, order, guards, switch grips, lettering. Hand lines after `plate 21`; rear breaker panel after `plate 36` is only a painted, repeated sheet.
6. FCU: knobs grey with the blue triangle, black round buttons with white rings, displays amber on black, mode knobs with a white line (`visor_2`). Hand lines after `plate 15`.
7. Seats: head rest square with a seam, armrests, LIFE VEST plate, shell with the recline handle (`lining_2`, `lining_3`, `lining_4`).
8. Visors, blinds, air outlets with ball joints in the ceiling, lockers (`visor_1`, `visor_3`, `lining_3`).
9. Night: lettering glows amber to white, buttons have lit rims, screens throw light on the soffit (`night_1` to `night_4`).
10. Screen contents against the photos (engine, `glass320.cpp`): not compared yet.
11. No photo shows: side console and tiller, roller blinds, rear wall, dome light. These stay guesses.

## Reviewer's points
Outer glareshield panel was a nearly empty slab: replaced. Seat cloth looked like fleece: replaced by cloth materials. Low sun from ahead and behind: not checked. Teeth on dark edges and white specks belong to the renderer.

## How to go on
- `python3 tools/cockpit_a320.py flugzeuge/a320.flugzeug` (in `nativ/`) writes the lines between `# main panel` and `# main panel end` and between `# lining` and `# lining end`. Everything else in the file is edited by hand. `Plane` CEN, SID, FC in the script carry the measured panel planes, `PANES` the windows, `plate()` gives out room in the texture atlas (rows below y 3160, x below 2636; nearly full).
- `plane=<file>` loads a plane without a rebuild, but the colours `inside1..6` need this branch's program. To look from a photographer's place, change the `eye` line in a copy: `0 1.44 -13.35` with `ly=-.42` is close to `lining_1`, `0 1.42 -12.95` to `seat_1`, `0 1.22 -14.05` to `visor_2`.
- First steps next time: load, look at eight directions, fix, `functest.sh`, ray test for holes, merge together with the exterior branch, then the list above from the top.

## Questions for the owner
- The standby compass is folded away as in all photos, so it can no longer be read. Agreed?
- The variant with data link displays and integrated standby instrument is assumed. Agreed?
