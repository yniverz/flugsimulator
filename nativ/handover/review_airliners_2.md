# Second independent review of the A320 and the 747-8 (DRAFT, being filled)

State reviewed: 433b64d. Notes written while looking; the final order comes at the end.

## Flight deck, noted so far
- A320, first officer's EFIS panel: lower right part of the panel shows a strip of another panel (cut lettering, screws, black slot, FD and LS without names). Two art pictures overlap: `plate 15` (584 mm at 5 px/mm = 2920 px wide from 0,0) and `plate 18` (from 2420,370) share 500 x 70 px.
- A320, head of the middle post: a corner of the collar stands free in the right windscreen like a claw; visible from the captain's eye.
- A320, joints left and right of the EFIS panels: open slits, sky shows through.
- A320 night: red gravity gear crank glows; seat rails bright.
- 747, radio windows: "VHF L" and the first digit are printed over each other ("VHF C21.500").
- 747, light patches of the ceiling with saw-tooth edges come through at both front corners of the overhead panel.
- 747, pane edges: bright broken slit between the green and the orange edge.
- 747 night: door placards glow with the panel light; the beam of the glareshield strip lights the middle post above the glareshield with a hard edge; compass lit with all lights off.
- 747: hand microphone cord ends in the air; BANK LIMIT printed over 25; blue screws everywhere (also A320).

## Outside, noted so far
- A320: black brush-like smears on the hull along the joint with the belly fairing.
- A320: overwing exits have polygon corners.

## Repo
- `make server-check` fails; the workflow runs it, so the build on GitHub fails.
- A320 reverser doors turn the wrong way: the REAR edge comes out and the FRONT edge goes into the duct (`rev=1`, camera 8/.3/-5.5 to 5.75/-1.5/-2.5). The comment in `outside_a320.py` says the opposite of what is drawn. KEEP AWAY hangs over the corner of the door in the air.
- 747 has no logo light (no `logolight` line), its tail is black at night; no wipers from outside (no `wipo` part) though they are seen from inside.
- Cargo door outlines are polygons (both planes); passenger door outlines very faint on both.
