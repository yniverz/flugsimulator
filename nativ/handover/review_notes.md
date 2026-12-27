# Independent review, state of commit 7ca7f3a ("Merge the corrections of the cockpit light")
R = <work>/review. cp/, cp2/ = cockpit via cp.py (--fly, all options per picture in repro.txt); ext/ = outside via v.py (free camera, views in v.py). (P) = plane since corrected against photos: seen BEFORE that.
## Clearly wrong
1. all cockpits (seen c172, a320, b748), q=1: teeth of single pixels along dark edges before light lining (visor, wire). cp/c172_up.png cp2/c172_up~z.png cp/a320_up.png, ly=1 lx=-.25. Smooth in baseline/ and at q=0 (q0/c172_up.png, no contact shadows): contact shadows are read once per pixel, not per sample. SHADER.
2. b748: body gear legs end on the closed belly, no well or opening. ext/b748_mgr_day.png ext/b748_well_day.png. MODEL.
3. a320: main leg and side stay end on the closed lower wing, no well. ext/a320_mgr_day.png ext/a320_c7822_day.png. MODEL.
4. a320: sharklet bend is a polygon, 3-4 kinks. ext/a320_z_tip_day.png. MODEL.
5. concorde(P), ef2000(P): reheat = hard concentric discs, burnt out white at night; concorde also flat orange corners. ext/concorde_reheat_night.png ext/ef2000_reheat_{day,night}.png (ab=1). SHADER+MODEL. Was so before the work too (brief_exterior.md).
6. bu131(P): centre of upper wing tan, rest green, hard diagonal line; at night with dome=2 centre section and rigging lit, wings black. cp/bu131_fwd.png cp/bu131_fwd~dome.png; not in baseline/bu131_fwd.png. SHADER (edge of the cabin light).
7. c172(P): gear legs end in visible flat caps under the belly, strut ends cut off square. ext/c172_c9561_day.png ext/c172_c869_day.png. MODEL.
8. c172(P): white spike in the glass instead of a front post; all windows opaque navy. ext/c172_glass_day.png. SHADER (painted windows).
9. concorde(P): visor hood kinked, dark, ball ends, landscape between it and the hull. cp/concorde_fwd.png cp/concorde_left.png. Window corner beside the head has facets cp2/concorde_up~z.png. MODEL.
10. a320: one white pixel with glow on the seat strap. cp2/a320_bk.png at 341,450 (lx=3.1 ly=-.1). Cause unknown.
## Could be more real
a320/b748/concorde cockpit windows from outside opaque (ext/*_pit_day.png, *_glass_day.png); a320 low sun: orange light shafts from the windows over the outer skin (ext/a320_winl_low.png); a320 hard horizon line in the white paint (ext/a320_wins_day.png); a320 gap under the rudder (ext/a320_z_tail_day.png); c172(P) lavender strut against the sun (cp/c172_left~low.png), landing light like lettering; me262(P) front bow heavy, thicker than baseline (cp/me262_fwd.png); ef2000(P) mirrors show no picture.
## Taste
seat fabric of a320/b748 like fleece in low sun; saturated light green on me262(P).
## Checks
original.sha256 all OK; --check 52 programs, GL error 0. functest: c172 a320 bu131 me262 ef2000 PASSED; concorde control lines differ only in the visor lines; b748 PASSED on the second run (first one was a process killed for memory).
Not reproduced: black dot of the c172 (21 cockpit views then outside, one process); notch at concorde side window.
## Resumed at 8b26bc9: pictures in new/ (rudder gap new/a320_c2304_day.png, reverse new/*_nozzle_day.png, q=0 new/q0, detail=0 new/d0, q=2 new/q2)
## Open
functest of the new state for all; q=0 b748 outside; a320/b748 reverse, flaps; b748 glass at night; code: vertex buffers, cost of the light grid.
## Final state (8b26bc9; airliner files and shaders identical to 7ca7f3a)
Added: a320 rudder ends far above the tail cone, clearly wrong (new/a320_c2304_day.png). Reverse shows a plain band, no cascades. Stray white pixels also ext/me262_c3090_day.png 126,472 and ext/me262_c6920_day.png 614,37. Cockpit light 7.0 s in one blocking step on one core (a320, test machine); outside shading of the 747 18-21 s of CPU at 6 ms per picture. functest at 8b26bc9: a320 b748 c172 PASSED, other four stopped (passed at 7ca7f3a, concorde with the approved visor lines only).
