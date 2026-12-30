# Reviewer's findings for the A320 and 747 (independent review, pictures under <work>/review/)
Reproduce outside views with `review/v.py` (free camera; `v.py g outdir plane:view:day|low|night`), cockpit views with `review/cp.py` or `shot.sh`; options of every cockpit picture in `review/repro.txt`. Full notes: `review/HANDOVER.md`.

## Model (EXTERIOR modellers)
1. 747: the two body gear legs end in a grey collar on a closed belly; no well, no opening, no door. `ext/b748_mgr_day.png`, `ext/b748_well_day.png`.
2. A320: the main leg ends in a flat cylinder top just under the closed lower wing and the side stay ends in the air; no well or opening where they meet the wing. `ext/a320_mgr_day.png`, `ext/a320_c7822_day.png` (view `a320:@1.2/-3.2/2.8/3.6/-1.5/1.6/34:day`).
3. A320: the rudder is cut off level far above the tail cone; landscape shows through the wedge between them. `new/a320_c2304_day.png` (`a320:@6.5/2.6/19/0/2.0/16.5/34:day`), `ext/a320_z_tail_day.png`.
4. A320: the bend of the sharklet is a polygon, 3–4 kinks in both edges. `ext/a320_z_tip_day.png`.
5. Both: thrust reverser open shows only a plain light band and a black gap; real ones show cascade grids. `new/a320_nozzle_day.png`, `new/b748_nozzle_day.png` (`rev=1 n1=60`).
6. A320 tyres slightly angular in close-up. `ext/a320_mg_day.png`.
Still unchecked by the reviewer: flaps fully out from below and the side, spoilers, gear in mid-travel, fuselage under the wing, 747 upper deck windows close up.

## Flight deck (FLIGHT DECK modellers)
- No light leaks found in any direction at midday, low sun from two sides, night with no lamp/dome/flood; frames, posts, headrests round.
- A320: the outer glareshield panel is a large, nearly empty blue slab (`cp/a320_fwd.png`). Seat fabric on both looks like fleece in low sun (`cp/b748_behind~low.png`).
- Low sun straight from the front and from behind was not checked.

## Renderer/shader (a separate person is working on these; do not fix in plane files)
- Dark edges in front of light lining have one-pixel teeth at medium/high quality (contact shadow looked up once per pixel).
- Single white pixels with a glow, view dependent.
- Cockpit windows opaque from outside (being made see-through).
- A320 low sun: orange light shafts from the cabin windows across the outer skin; white fuselage shows a hard horizontal line with a darker lower part.
- 747 fan turning: blades break into parallel streaks. Cabin at night very evenly bright.
- Cockpit light precompute blocks the first cockpit picture for seconds; outside baked shading arrives over tens of seconds (test pictures force it complete with `surfAll`).
