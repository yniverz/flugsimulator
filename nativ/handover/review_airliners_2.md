# Second independent review of the A320 and the 747-8

State reviewed: 433b64d (then only test tools were added). Everything was looked at in the running game (software drawing), nothing on a real graphics card. Nothing was corrected.

How to see things. `C` = `build/linux/flugsimulator --fly x.bmp type=T scen=2 cam=0 wx=0 wind=0 turb=0 secs=.3 w=1600 h=900 ...` under `xvfb-run -a` (T 1 = A320, 2 = 747). "eye x y z" = the same with `plane=` a copy of the plane file whose `eye` line has these numbers. `F` = `handover/tools/freecam.py g OUT_DIR PLANE:VIEW:LIGHT ...` (free camera `@cx/cy/cz/tx/ty/tz/fov`). `secs` below .05 leaves the displays black and below about .2 the small lamps dark: a picture taken like that proves nothing about them. Confidence: high = seen from more than one place or confirmed in the file; medium = seen once.

## 1. Faults, most visible first

1. **747: the keys of the mode control panel have no names.** A/T, SPD, LNAV, VNAV, FLCH, HOLD, V/S, LOC, APP, CMD are blank black squares, only a green bar shows when one is active. The plane file has the names (`button 271 19 ... "LNAV"`), they do not reach the picture; all these keys have a `lampcell`. `C lx=-.45 ly=-.2 zoom=1`; eye .02 3.72 -30.72 `lx=.25 ly=-.12 zoom=.6`. Same before this whole effort. High.
   **Fixed** (833dda6). The lamp of a key was drawn over the whole key and covered the name. It is only a bar below the name now, as on the A320; the lit overhead keys got the same.
2. **A320: right (first officer's) EFIS panel is damaged.** Its lower right part shows a strip of another panel: cut "ADF"/"VOR", foreign screws, a black slot, FD and LS keys without names. Cause: two drawings share the same place in the art picture: the glareshield plate (`plate 15`, 584 mm at 5 px/mm from 0,0, ends at 2920) and the pedestal plate (`plate 18`, from 2420,370) overlap by 500 x 70 px. Eye .30 1.05 -14.35 `lx=.1 ly=-.1 zoom=1`; visible from the captain's seat as well. High.
   **Fixed** (b0a37c4). The pedestal's picture lies 76 points lower in the art picture; no two drawings overlap any more.
3. **A320: thrust reverser doors turn the wrong way.** The REAR edge comes out and the FRONT edge goes into the duct, so the open engine looks like a flower opening backwards. On the CFM56-5B the front edge swings out and throws the air forwards (type knowledge; the comment in `outside_a320.py` says so too; also follows from the sign of `move reva% ... rev 50d`). Then "KEEP AWAY" also hangs in the air over the corner of each door. `F a320:@8/.3/-5.5/5.75/-1.5/-2.5/28:day rev=1 n1=60`. High.
   **Fixed** (b0a37c4). The front edge comes out, the rear edge goes into the duct: the air of the duct comes from the front and has to be sent outwards and forwards along the door. KEEP AWAY sits on the door, 20 degrees from its side.
4. **A320: black brush-like smears on the hull along the joint of the belly fairing**, about ten of them on each side, rear half and front. By day from the side, from behind, over the wing; hardly in low sun. `F a320:z_root:day`, `a320:mg:day`. Looks like baked shading of corners inside the fairing, the same family as the streak the third round removed. High.
   **Fixed** (b0a37c4). The 18 mm wide seal in front of the skin shaded single corners of the hull right behind it when the open sky was worked out. Such strips are parts called `hole...` now, which throw no shade there.
5. **A320: a corner of the collar at the head of the middle post stands free** in the right windscreen like a claw; from the captain's eye a dark tooth at the upper end of the post in every forward view. Eye -.2 1.2 -14.5 `lx=-.35 ly=.12 zoom=1`. High.
   **Fixed** (b0a37c4). The pillar follows the lining, widens where the window ends and runs into the ceiling, as in the photo.
6. **A320: open slits between the FCU block and both outer glareshield panels**: sky shows through from top to bottom. Same views as 2. The ray test does not count it, because the rays leave through glass afterwards. High.
   **Fixed** (b0a37c4). A dark web behind both joints; the narrow joint itself is real.
7. **747: no logo light.** The fin is black at night although the overhead panel has the switch LOGO; the A320 beside it has a lit fin. The file has no `logolight` line. `C cam=4 scen=8 hour=23 rx=36 ry=4 rz=58 sx=0 sy=2 sz=10 rfov=50`. High.
   **Fixed** (833dda6). `logolight` with covers on the tailplane.
8. **747: radio windows print the name over the frequency**: "VHF L" and "118.300" collide, reads "VHF C21.500". `core/glass747.cpp`, 128 px for both. Eye -.12 3.5 -30.05 `ly=-1.3 zoom=.5`; visible from the seat. High.
   **Fixed** (67fc2f2). The name is smaller and stands apart from the figures.
9. **747: pieces of the light ceiling come through at both front corners of the overhead panel**, with toothed edges, beside the first knob. `C lx=-.6 ly=.75`; eye 0 3.4 -30.1 `ly=1.3`. High.
   **Fixed** (833dda6). Strips of the ceiling ran across the corners of the panel; they lead round them now.
10. **747: broken bright line around every cockpit pane**, between the green edge and an orange one: single light pixels, crawls when the head moves; the orange line looks like a colour fault. `C lx=.9 ly=0 zoom=1`. High. The green edge itself is real (`b747_flightdeck_1`, `_4`).
   **Fixed** (833dda6). The orange sealant is gone (no photo shows it from inside), the green edge is one piece that begins under the rubber.
11. **747, night: the flood light throws a bright patch on the middle post above the glareshield**, ending in a soft edge in mid-post, and lights the side walls white; the strip sits below the glareshield and cannot reach there. `C hour=23 flood=1 integ=0 lx=-.45 ly=-.3`. `b747_flightdeck_night_1` (747-400): post black. High.
   **Fixed** (ec76adc, 833dda6). The second light strip lit everything within 17 cm, also above it. It shines downwards only. The first strip ends 0.4 m before the side walls; they still get a little light, as walls beside a lit board do.
12. **747, night: what should be dark glows with the panel light:** plates FLIGHT DECK DOOR and CREW REST on the rear wall, the notice "ISFD HEADING FROM LEFT IRS ONLY". The compass is lit with all lights off. `C hour=23 lx=2.7 ly=-.1 integ=1`. High that it glows, medium that it should not.
   **Fixed** (833dda6). Door plates and the ISFD notice are printed placards, not lit from behind: dark. The compass has a lamp that goes with the lettering: dark with all lights off, amber with the panel lights. Knowledge of the type, no photo.
13. **A320, night: the red crank of the gravity gear extension glows** as if lit from inside. `C hour=23 lx=-.7 ly=-.8 integ=1`. High that it glows; it is a painted handle, type knowledge.
   **Fixed** (b0a37c4). The crank is painted: its picture lies in the part that is not lit.
14. **Lamp test incomplete.** A320: ANN LT TEST lights the whole overhead panel correctly, but MASTER WARN and CAUT, LDG GEAR, AUTO BRK, the FCU keys and SIDE STICK PRIORITY stay as they are. 747: only the hydraulic, generator and bleed lamps light, not master warning, fuel, anti-ice, fire. `C scen=8 act=l_ann skip=2 lx=-.42 ly=-.38`. High for what is seen; what else lights in reality is type knowledge.
   **Fixed** (67fc2f2, 833dda6, b0a37c4). For the A320's main panel and glareshield the finding could not be repeated: they did light. The picture of the review was the second of a list, there `act=l_ann` had switched the test off again. But they showed the same amber triangle everywhere; now each shows its own wording and colour, and EXPED, SIDE STICK PRIORITY and BRK FAN have lamps too. On the 747 all amber lights of the overhead panel, the brake source light and the keys take part. The fire handles do not: they have a test of their own.
15. **747: wipers exist only for the pilot.** From outside the windscreen has none (no `wipo` part). `F b748:@-3.2/4.6/-34.2/-.8/3.8/-31/34:day`. High.
   **Fixed** (833dda6, ec76adc). Wipers outside; the pilot's blade had the length of the A320's whatever the plane file said and would have beaten over the frame.
16. **Edges where there are none:** cargo doors (both) and overwing exits (A320) are outlines with 45 degree corners made of straight pieces; the circles of the inspection covers are smooth. `F a320:wins:day`, `a320:z_root:day`. High.
   **Fixed** (b0a37c4, 833dda6). Eight steps per corner, larger radius for the A320's cargo doors.
17. **747 seen from above: the hand microphone's cord ends in the air**, and a white paper-thin piece sticks out of the pocket in the left wall. Eye -.55 3.9 -29.95 `ly=-1.3`. High.
   **Fixed** (833dda6). The cord ends in a socket, the pocket has end walls of 9 mm.
18. **747: "BANK LIMIT" is printed over the "25" of the same scale.** Same view as 1. High.
   **Fixed** (833dda6).
19. **747: slot along the rear edge of the aisle stand**: the floor shows between the last panels and the rim. Eye -.1 3.35 -29.75 `ly=-.9 zoom=1`. Medium.
   **Fixed** (833dda6).
20. **Screws of all panels shine blue** in both flight decks, brightest on the brown 747 panels. Real ones are grey or brass (`b747_flightdeck_pedestal_2`). High.
   **Fixed** (ec76adc). `screwcolour`: grey steel on the A320, warmer on the 747. The other planes keep theirs.
21. **747: small white dash-like marks on the leading edge near the root, seen across the wing.** `F b748:wins:day`, right edge. Medium.
   **Fixed** (833dda6). The skin of the wing came through the bare leading edge, because both were cut at different places along the span. They share all sections now.

## 2. Differences from the real aircraft

1. 747 thrust lever quadrant against `b747_flightdeck_pedestal_2` (747-8): SPEED BRAKE and FLAP are written on the grips, the slots are closed by light grey brushes, the flap scale is a metal sector with gates, go-around and autothrottle switches, two CURSOR CONTROL panels beside the levers; in the game plain grips and black slots. The TO/GA block (two ribbed keys) is missing. High.
   **Done** (2eb574a).
2. 747 overhead panel is thin compared with `b747_flightdeck_1` and `_overhead_1`: large empty covers in the front row, few guards and switches, wide spacing. High.
   **Done in part** (2eb574a): the empty strip in front is gone, the switches reach the front edge, behind them the rearmost row of the real panel. Contents of that row partly from a 747-400.
3. 747 passenger doors, against `b747_low_sun_dark_sky_1`: real ones have a dark outline, handle and a bigger window; in the game a hairline hardly visible beyond 50 m. The A320's doors have the same weakness (`a320_low_sun_3`). High.
   **Done** (2eb574a, 1cbd688): joint, sill, handle. The thick black outline on the photo of the 747 is tape: that aircraft is stored, its probes and radome are taped as well.
4. 747 hull is bare: no markings, static ports, sensors at the nose, small writing, radome joint (`b747_low_sun_dark_sky_1`). The A320 has only some of them. High.
   **In part** (2eb574a): edge of the radome, static ports. Two windows in front lay in the radome and are gone. Missing: small lettering, rivets.
5. A320 rivets and skin joints around the cockpit windows and on the forward hull (`a320_windows_outside_1`) are missing; the hull looks like moulded plastic in close-up. High.
6. A320 engine: exhaust nozzle too smooth and even against `a320_engine_nozzle_2`; the large round cover and rows of bolts on the pylon are simplified (known, `a320.md`). High.
7. A320 fan hub: a short comma, the photos show a longer spiral (known). High.
8. A320 pedestal at night still weaker than `a320_flightdeck_night_1`, mainly flight computer screens; displays of the game are a stronger blue than `_night_2`, `_night_4`. Medium.
9. Terrain on the navigation display: parked on the runway and after landing the whole sector is painted yellow up to the edge on both aircraft. The real system leaves terrain near the runway elevation out. Type knowledge, medium.
   **Fixed** (67fc2f2): nothing below 400 ft above the nearest runway is shown, yellow begins 250 ft below the plane with the gear down, 500 ft with it up. At Nordhaven the plain is black now, the hills around it stay yellow and red, as they should.

## 3. Guesses that need a photo

- Rear wall, door, lockers, third and fourth seat of both flight decks: a photo taken from the pilots' seats backwards, one per type.
- A320 side console with the hand wheel for the nose wheel, seen from the pilot's seat.
- A320 reverser doors open: any landing photo from the side (type knowledge is enough for the direction, not for the angle).
- Wing of the A320 in level flight from the front or behind (tip height); the bending looks plausible in the pictures.
- 747-8 nose gear, wells and gear doors from close; tail cone and stabiliser root of a 747-8.
- 747: whether the door plates and the ISFD notice are lit at night: night photo of a 747-8 flight deck.

## 4. Not looked at, or not enough

- Real graphics card, macOS, Windows, browser in play (it builds, 6.0 MB).
- Flicker, crawling and wobble in motion: only still pictures and a few series. **Looked at since:** four series of five pictures with the head or the camera moved by one to two pixels (both airliners outside and in the cockpit): no more than 61 single pixels of 540,000 leave the range of their neighbours in the pictures before and after, the same as before the joints and rivets.
- Strobes: never caught in a still picture. Heat haze, turn-off light beams, shadow of the lamps: not judged. **Done since:** strobes and beacons had one clock and one rhythm for all; now Airbus flashes twice, Boeing once, the beacons on their own. The switch of the turn-off lights had no effect outside; now two beams. Heat haze: right place and strength, edges seen through it are frayed.
- Whole flight by hand with every phase; only take-off run, hands-off climb, automatic approach and landing. Wing in turbulence only inside cloud, touchdown sequence only for the A320, doors and gear of the 747 in travel only at .3, .6 and .9.
- Reversers in travel (only fully open). **Looked at since** at .15, .4 and .75: right on both. Touchdown of the 747 from close outside: rear wheels of the wing gear first, then the body gear, bogies turn level within half a second, nose wheel last, wings sink by 1.5 m; tyre smoke was missing and is there now. Cabin from inside: no camera goes there in play.
- Multiplayer, crash in play; `pieces=1.7` was looked at from one side.
- `q=2` only for two pictures; clouds only once.

## 5. Checked and right

- Earlier review: body gear wells and doors of the 747, main gear bay, rudder root and sharklet of the A320, 747 cascades, 747 fan blades, see-through cockpit windows, no orange rays, no hard line in the white paint: all corrected. Not corrected or replaced by a new fault: A320 reverser (fault 3).
- Light: no leak in 1.6 million rays per aircraft from four head positions each; low sun from ahead, left, right and behind: no stray light, shadows of frames right; dome, flood and panel light separately switchable and sensible apart from 11 to 13.
- Overhead lamps of the A320: parked with engines off (GEN FAULT, pumps OFF, APU ON, AVAIL) and engines out in flight (GEN, PACK, pumps FAULT, MASTER WARN) are plausible; the 747 likewise with its master caution.
- `functest.sh` a320 (929) and b748 (803) PASSED against HEAD; against the plane files on the main branch the same actions exist (308, 256 and 8 new). All 117 and 138 click zones visible and picked; fewest free points `mcR0` 4 of 9.
- Displays through park, take-off run, cruise, approach, landing make sense; gear and flap levers, thrust levers follow; time of day right on both.
- Outside: proportions by day, in low sun and at night; flaps, slats, spoilers at the stops; gear at .3, .6, .9; wheels on the ground; landing with nose wheel last, tyres neither in nor above the ground; 1 g, 2.5 g and standing wing without tears; landing, taxi, navigation, tail and beacon lights at the right side and colour; contrails from the engines (747 two strands); cabin windows see-through on both sides, dark blinds, lit at night.
- `detail=0`, `q=0`, `surf=0`, `other=1`, rain outside and on the panes: no new fault.
- Other five planes: cockpit and two outside pictures by day, cockpit and one outside at night: nothing broken.
- `--check` 54 programs; seven planes `--load`; `original.sha256`; all eleven generator scripts reproduce the files; plane files at most 2.6 MB; no photo in the repository; author and messages of all commits clean; browser version builds.

## 6. Repository

1. **`make server-check` fails** (`server/traffic.wasm` is older than the plane files), and the workflow runs it: the Linux job goes red on every push that touches `nativ/`. The compiler for it (emscripten 3.1.6) is installed here, `make server` was not run.
2. FORMAT.md: of the statements new in this work only the range `inside1` to `inside6` is written as a range; the rest is named. About a hundred older words of `[physics]`, `[start]`, `[paint]`, and `mesh`, `fill`, `cylinder`, `sq`, `grille`, `lampcell` of `[cockpit]` are not in the text; it was so before. It also points to `tools/cockpit_b748.js` as the example, which the notes call out of date.
3. README of this folder: the tables "Unfinished branches", "State per plane", "Known defects", "Next steps" and "Not tested" describe the state before the merges; the first page misleads a newcomer. It also holds names of working branches and words the owner does not want in documents; so does PLAN.md line 161 (from before this work).
4. `handover/tools/meshinfo.sh` did not build any more (flex.cpp missing) and read the sources of a fixed folder: corrected here. `cockpitviews.py` still has fixed folders.
5. New test option `act=NAME,-NAME` for `--fly`: works switches by the names of their click places.

## 7. Outside the task, seen on the way

- 747, "Endanflug" with hands off: climbs at 4400 ft/min within 20 s (`scen=1 skip=20`); the A320 stays on the glide path. Same with the old plane file. **Fixed** (2c87215, 833dda6): the plane began untrimmed (`jetFinalTrim`) and 20 kt faster than the autothrust wanted. Now 1000 ft/min down after 20, 45 and 60 s with hands off.
- 747 after automatic landing: the brakes let go at about 15 kt and it rolls over the end of the runway into the grass (`scen=3 land=1 skip=290`). Same with the old plane file. **Fixed** (2c87215): the autobrake let go below 15 kt and the idling engines pushed on (15 kt at 270 s, still 11 kt at 284 s). It brakes to a stop now (276 s) and holds until thrust is given or the pedals are used.

## 8. Points of the first review that were not re-checked here

- Angular tyres of the A320: not seen any more, the wheels have 80 pieces around.
- Large plain outer part of the A320's glareshield: it is like that on the real aircraft (`a320_flightdeck_windows_visor_2`): paint, two warning keys, chronometer and side stick keys, screws.
- Stray white pixels: none found in more than 50 pictures of both airliners searched for single pixels far brighter than all their neighbours.
- `make server-check`: `server/traffic.wasm` rebuilt. It had grown from 0.45 to 1.7 MB because the plane files with shapes and cockpits were packed into it; the server gets only the sections needed to fly (0.2 MB), 12 simulated hours give the same result line by line.
