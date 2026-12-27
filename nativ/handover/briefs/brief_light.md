# Cockpit light (merged in 97f77db) — what cockpit modellers must know

The engine now lights cockpits differently. Build and test against commit 97f77db or later (`git merge --ff-only 97f77db` or merge it into your branch, then `cd nativ && make -j2 linux`).

What the engine does now
- The cockpit has its own sharp sun shadow map (2-3 mm per point). The whole hull blocks the sun except in its windows.
- Sky light: rays are cast through the finished plane once; they fill a 3D light grid with bounces. Closed, windowless corners are therefore dark, as in reality. Screen-space contact shadows on top.
- Sun rays over cockpit walls are almost gone; glass is faintly visible from inside.
- New builder commands in plane files (see `nativ/flugzeuge/FORMAT.md`): `smooth DEG` ... `smooth 0` (smooth normals for flat primitives), `fbox` (rounded box), `bow` (tube along a curve). Off unless used.
- Test options for `--fly`: `dome=` and `flood=` switch on cockpit lights for night pictures.

What your geometry must provide
- A watertight shell outside the glazing, with overlapping parts. Any slit now shows as a sharp line of sun or sky light. The hull is only a backstop.
- Window openings: the hull is open in its painted windows (`cockpit`, `panes1/2`; Cessna `window1a`...`rearpane`) plus about 10 cm. Cockpit frames must reach over that edge, because they define the edge of the light.
- Glass: any surface with material 61, also in `[cockpit]`, is glass from inside; one layer is enough. Without it the `pane` lines are used. A320/747 work through `pane`. Concorde has one pane only and needs material-61 glass for the rest. Bü 131, Me 262, Eurofighter have material 61. The Cessna has none and needs it.
- Do not make closed linings darker than needed: with real sky light, dark materials in corners far from windows go nearly black. Check midday, low sun and night (with `flood=1`, `dome=1`) pictures.

Holes the light work saw (azimuth + = right, elevation, from the pilot's eye), on the OLD shells — recheck on current files
- b748: console/wall gap at -116..-107 / -25..-23, -143..-135 / -19..-15, 99..103 / -14; slits at rear ceiling 153..173 / 21..23.
- concorde: large opening behind the side windows at ±119..151 / -23..71 where the hull has no window; also -147..-142 / -53..-48.
- c172: cabin open into the tail at about 175..185 / -6..6; sky line above the windscreen between the visors; wing skin through the ceiling.
- a320: from 35 cm below the eye a slit at the left sill at -70..-42 / 5..6; outer hull runs through the room above the ceiling.
- me262: wing skin forms the floor. ef2000: open strip beside the right console.

Pictures: `<work>/work_light/ba_<plane>.png` (old shells), `<work>/merged_light_sheet.png` (new A320/747/Concorde shells under the new light).
- Materials 70 and above are exterior materials (engines, gear, bare metal): inside the cockpit they get open sky light, so do not use them for interior parts.
