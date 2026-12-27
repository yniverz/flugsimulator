#!/usr/bin/env python3
"""Writes flugzeuge/me262.flugzeug, the Messerschmitt Me 262 A-1a of 1944: python3 tools/shape_me262.py flugzeuge/me262.flugzeug
Published figures: span 12.5 m, length 10.6 m, wing 21.7 m2, leading edge swept 18.5 degrees, two Junkers Jumo 004 B with 8.8 kN, 6,473 kg loaded,
about 870 km/h in 6,000 m, 1,200 m/min climb, approach 230 to 250 km/h, no more than Mach .86. The outline between these figures is drawn by eye,
fine handling values are tuned until the plane flies these numbers. The fin carries no emblem on purpose."""
import math, sys
from plane_kit import *
from outside_parts import *
D = math.pi / 180; out = []
def w(*l):
    for x in l: out.extend(x if isinstance(x, list) else [x])
def both(*l): w('both', *l); w('end')
# ---------------------------------------------------------------- hull: a rounded triangle standing on its broad side
OP = Opening(-1.24, .34, .30, 5)
hull = Hull([(-5.15, .035, -.03, -.10, -.065, 2, 2), (-5.08, .105, .04, -.17, -.07, 2, 2), (-4.90, .185, .115, -.245, -.085, 1.95, 2.1), (-4.50, .305, .235, -.365, -.13, 1.9, 2.2), (-4.00, .410, .330, -.460, -.19, 1.8, 2.4), (-3.30, .505, .425, -.545, -.26, 1.72, 2.7), (-2.40, .580, .495, -.598, -.32, 1.66, 3.0), (-1.60, .612, .535, -.615, -.345, 1.64, 3.2),
  (.20, .612, .585, -.612, -.345, 1.64, 3.2), (.90, .580, .600, -.595, -.31, 1.68, 3.0), (1.90, .470, .560, -.515, -.21, 1.78, 2.7), (2.90, .335, .485, -.375, -.09, 1.9, 2.4), (3.90, .200, .395, -.195, .035, 2, 2.1), (4.80, .085, .300, -.010, .125, 2, 2), (5.30, .032, .235, .110, .17, 2, 2), (5.42, .008, .205, .165, .185, 2, 2)], [OP])
NW = (-3.64, -2.0, .18); SKIN, belly, BZ = holed(hull, 60, .12, *NW); w('part body', SKIN) # with the opening for the nose wheel
for a in (26, 58):
    for s in (-1, 1): p = hull.point(-4.42, s * a * D); q = hull.point(-4.62, s * a * D, .004); w(tube([add(q, (0, -.004, .05)), add(q, (0, -.004, -.035))], .027, 3, 14), tube([add(q, (0, -.004, .05)), add(q, (0, -.004, -.028))], .032, 4, 14)) # muzzles of the four MK 108
# ---------------------------------------------------------------- wing: leading edge swept 18.5 degrees, automatic slats, flaps inside and outside of the engines
LE = lambda x: -1.40 + abs(x) * .3346; C = lambda x: lerp(2.45, 1.02, abs(x) / 6.25); Y = lambda x: -.43 + max(0, abs(x) - .5) * .1051
w('# distance from the centre, height, leading edge, chord, thickness, camber, twist', 'wing W', *[nums(x, Y(x), LE(x), C(x), lerp(.115, .09, x / 6.25), .012, 0) for x in (0, .5, 6.25)])
w('skin W -.5 .5 2 0 1 60')
# between hull and engine the lower side is open for the main leg: x from .5 to SX, share of the chord from SA to SB
SX, SA, SB = 1.34, None, .735; XS = [.76 * (k := i / 14) * k * (1.6 - .6 * k) for i in range(15)]; SA = XS[11]
def foil(x, c, side, d=0.0): # point of the wing: +1 above, -1 below, d metres inwards; the same rule as in the game
    t = lerp(.115, .09, x / 6.25); th = 5 * t * (.2969 * math.sqrt(c) - .126 * c - .3516 * c * c + .2843 * c ** 3 - .1036 * c ** 4); cam = .012 / .16 * (.8 * c - c * c) if c < .4 else .012 / .36 * (.2 + .8 * c - c * c); return (x, Y(x) + (cam + side * max(th, .0012)) * C(x) - side * d, LE(x) + c * C(x))
def cell(xs, cs, caps): return loft([[foil(x, c, 1) for c in cs] + [foil(x, c, -1) for c in reversed(cs) if c > 0] for x in xs], 60, caps=caps, crease=.6)
X1 = [.5, .78, 1.06, SX]; WELL = cell(X1, XS[:12], 3) + cell(X1, [SB, .76], 3) + cell([SX, 1.62], XS[:14] + [SB, .76], 1) + loft([[foil(x, c, 1) for c in XS[11:14] + [SB]] for x in X1], 60, closed=False, crease=.6)
def slot(x, i=.007): return [foil(x, SA, -1, -.001), foil(x, SA, 1, .022), foil(x, SB, 1, .022), foil(x, SB, -1, -.001)] if i == 0 else [add(p, (0, 0, i * s)) for p, s in zip(slot(x, 0), (1, 1, -1, -1))]
WELL += loft([slot(x) for x in (.5, .92, SX - .007)], 81, closed=False, crease=.7) + quad(*slot(SX - .007), 81)
for x in (.70, .92, 1.14): WELL += bar(add(slot(x)[1], (0, -.012, .004)), add(slot(x)[2], (0, -.012, -.004)), (.03, .024), (.03, .024), (1, 0, 0), 81) # stiffeners of the roof
for z in (.030, .052): WELL += tube([add(slot(x)[1], (0, -.035, z)) for x in (.5, 1.0, 1.32)], .007, 83, 8) # pipes
rows = []
for x, k in ((5.98, 0), (6.08, .05), (6.16, .14), (6.22, .30), (6.255, .55)): c = C(x) * (1 - k); rows.append(nums(x, Y(x), LE(x) + k * C(x) * .5, c, .09 * (1 - k * .5), .012 * (1 - k), 0))
both(*WELL, 'skin W 1.62 2.48 3 0 1 60', 'skin W 2.48 2.62 1 0 .76 60', 'skin W 2.62 3.55 3 .105 .76 60', 'skin W 3.55 5.98 6 .105 .765 60', 'skin W 5.92 5.98 1 0 1 60', 'foils 60 0 1', *rows, tube([(6.235, Y(6.2), 1.08), (6.285, Y(6.2), 1.12)], .022, '12/13', 8))
w(tube([(-5.55, Y(5.55) - .03, LE(5.55) + .1), (-5.55, Y(5.55) - .05, LE(5.55) - .42)], [.014, .009], 4, 8))
# ---------------------------------------------------------------- tail
fin = [(.30, 3.10, 2.02, .075), (.75, 3.55, 1.66, .075), (1.55, 4.18, 1.02, .075)]
w('# height, x, leading edge, chord, thickness, camber, twist', 'fin F', *[nums(y, 0, z, c, t, 0, 0) for y, z, c, t in fin], 'skin F .30 1.55 6 0 .66 60', 'foils 60 0 .66 upright=1', *(FT := [nums(0, 1.55, 4.18, 1.02, .075), nums(0, 1.68, 4.31, .87, .07), nums(0, 1.79, 4.47, .66, .065), nums(0, 1.86, 4.66, .40, .055), nums(0, 1.885, 4.80, .22, .05)]))
w('wing T', nums(0, .80, 3.78, 1.12, .085, 0, 0), nums(1.95, .80, 4.42, .56, .08, 0, 0), 'skin T -1.80 1.80 8 0 .66 60')
both('foils 60 0 1', nums(1.80, .80, 4.371, .603, .08), nums(1.90, .80, 4.43, .52, .075), nums(1.96, .80, 4.53, .38, .06), nums(1.985, .80, 4.64, .20, .05))
w('hinge elev T -1.8 1.8 .70', 'hinge rud F .35 1.5 .69', tube([(0, .20, 5.37), (0, .20, 5.43)], .022, 14, 10))
# D/F loop behind the canopy
w(tube([(0, .74 + math.cos(a / 16 * 2 * math.pi) * .115, 1.42 + math.sin(a / 16 * 2 * math.pi) * .115) for a in range(18)], .009, 3, 6, caps=0), tube([(0, .56, 1.42), (0, .64, 1.42)], .022, 3, 10))
# ---------------------------------------------------------------- canopy
def arch(z, hw, yb, yt, n=16):
    r = []
    for i in range(n + 1): a = math.pi * (i / n - .5); s, c = math.sin(a), math.cos(a); r.append((math.copysign(abs(s) ** .80, s) * hw, yb + (yt - yb) * abs(c) ** .72 if abs(c) > 1e-9 else yb, z))
    return r
rail = lambda z: hull.point(z, hull.edge(z) or .001)[1] if OP.half(z) > .25 else .385
A0, A1, A2, A3, A4 = arch(-1.10, .305, .385, .985), arch(-.60, .312, .385, 1.005), arch(-.02, .305, .39, .985), arch(.40, .262, .40, .885), arch(.98, .115, .50, .615)
WB = [(-.315, .385, -1.17), (-.145, .505, -1.66), (.145, .505, -1.66), (.315, .385, -1.17)]; WT = [(-.262, .80, -1.10), (-.140, .962, -1.10), (.140, .962, -1.10), (.262, .80, -1.10)]
for i in range(3): w(quad(WB[i], WB[i + 1], WT[i + 1], WT[i], 61))
w(loft([A0, A1, A2], 61, closed=False), loft([A2, A3, A4], 61, closed=False))
fr = lambda pts, r=.013, m=60: tube(pts, r, m, 6); w(fr(WB, .015)) # the other frames follow below, inside those of the cockpit
# fairing between windscreen and hull
w(loft([[hull.point(z, a * D, g) for a in (-46, -38, -28, -16, 0, 16, 28, 38, 46)] for z, g in ((-1.80, -.004), (-1.66, .010), (-1.40, .012), (-1.28, .010), (-1.22, .002))], 60, closed=False, crease=.2))
# ---------------------------------------------------------------- inside, also seen through the glass
def tub(z): # inner wall: from the rail down to the floor
    r = [p for p in Hull(hull.rows).ring(z, -.02, 44) if p[1] < .36 and p[1] > -.44]; R_ = sorted([p for p in r if p[0] > 0], key=lambda p: -p[1]); n = 12; o = []
    top = (.302, min(.383, max(hull.point(z, q * D)[1] for q in range(80) if hull.point(z, q * D)[0] >= .302) - .016) if z < -1.2 else .383, z); pts = [top] + R_
    for i in range(n): k = i / (n - 1) * (len(pts) - 1); j = min(int(k), len(pts) - 2); o.append(mix(pts[j], pts[j + 1], k - j))
    o = [(min(p[0], .50), p[1], z) for p in o]; return o + [(-p[0], p[1], z) for p in reversed(o)]
w(loft([tub(z) for z in (-1.36, -1.1, -.8, -.5, -.2, .1, .36)], 40, closed=False, crease=.6))
for z in (-1.36, .345): t = tub(z); w(loft([t, [add(p, (0, 0, .004)) for p in t]], 40, caps=3))
w('box 41 0 -.445 -.52 .84 .012 1.64')
# ---------------------------------------------------------------- engines
EX, EY = 2.05, -.62
prof = [(-2.135, .2915), (-2.092, .3085), (-1.88, .354), (-1.55, .392), (-1.05, .425), (-.40, .437), (.30, .422), (.85, .380), (1.24, .3315)]
def ellip(z, r): k = 1 + .05 * clamp((z + 1.6) / 1.2, 0, 1) * clamp((1.2 - z) / 1.2, 0, 1); return (z, EX, EY, r * (2 - k), r * k)
def cowl(z): return smooth_table(prof, z)[0]
def strap(z, b, d): return ['rings 62 seg=60 crease=.8'] + [nums(*ellip(z + a * b, cowl(z + a * b) + h)) for a, h in ((-1, -.001), (-.92, d), (.92, d), (1, -.001))] # joint between two pieces of the cowling
under = lambda z: foil(EX, clamp((z - LE(EX)) / C(EX), .02, .995), -1)[1]
def fairing(z, wd, top): # closes the gap between the engine and the wing and runs out behind the trailing edge
    r = cowl(min(z, 1.2)) if z < 1.2 else lerp(.336, .274, (z - 1.2) / .42); return [(EX + a * wd, y, z) for a, y in ((-1.7, EY + r - (.10 if z < .9 else .03)), (-1.12, EY + r + .3 * (top - EY - r)), (-.85, top - .004), (-.5, top), (.5, top), (.85, top - .004), (1.12, EY + r + .3 * (top - EY - r)), (1.7, EY + r - (.10 if z < .9 else .03)))]
A4 = [a * D for a in (45, 135, 225, 315)]
both('part eng%', ['rings 62 seg=60 crease=.2'] + [nums(*ellip(z, cowl(z))) for z in (-2.135, -2.092, -2.0, -1.9, -1.78, -1.65, -1.5, -1.3, -1.05, -.75, -.4, -.05, .3, .5, .7, .85, .98, 1.11, 1.24)], strap(-1.80, .016, .0022), strap(-.62, .016, .0022), strap(.98, .016, .0022),
  lathe([(-2.130, .2335), (-2.168, .2360), (-2.182, .2425), (-2.187, .2510), (-2.183, .2610), (-2.168, .2735), (-2.135, .2905)], 71, EX, EY, 60, crease=.2), # bare ring of the intake
  lathe([(-2.132, .2338), (-1.95, .238), (-1.74, .243), (-1.60, .245)], 76, EX, EY, 60), lathe([(-1.600, .246), (-1.598, .10)], 86, EX, EY, 60, 2),
  # fairing of the Riedel starter: sheet metal, in front the hole with the ring one pulls to start it by hand
  lathe([(-2.150, .0345), (-2.206, .0350), (-2.2125, .0385), (-2.2120, .0450), (-2.203, .0600), (-2.180, .0790), (-2.140, .0975), (-2.080, .1130), (-1.990, .1255), (-1.880, .1325), (-1.775, .1345)], 76, EX, EY, 44, crease=.3), lathe([(-2.152, .0345), (-2.150, .004)], 86, EX, EY, 24, 2),
  tube([(EX + math.cos(a * 30 * D) * .021, EY + math.sin(a * 30 * D) * .021, -2.196) for a in range(14)], .0034, 4, 8, caps=0), tube([(EX, EY, -2.15), (EX, EY, -2.182), (EX, EY - .020, -2.194)], .0045, 4, 8), lathe([(-2.045, .1185), (-2.043, .1205), (-2.030, .1225), (-2.028, .1205)], 76, EX, EY, 44, crease=.8),
  *[vane(EX, EY, a, .125, .241, -1.965, -1.80, .024, 76) for a in A4], lathe([(-1.782, .1320), (-1.776, .1320), (-1.60, .1330)], 3, EX, EY, 44), # four struts of the front bearing
  # behind the turbine: the cooling air leaves between cowling and pipe, inside stands the onion
  lathe([(1.238, .3325), (1.245, .3335), (1.40, .3075), (1.612, .2740), (1.6165, .2715), (1.612, .2690), (1.40, .3020), (1.30, .3140)], 85, EX, EY, 60), lathe([(1.302, .3145), (1.300, .250)], 86, EX, EY, 60),
  lathe([(1.30, .2610), (1.50, .2545), (1.642, .2480), (1.6485, .2455), (1.6470, .2425), (1.640, .2405), (1.50, .2455), (1.20, .2545), (.955, .2600)], 72, EX, EY, 60, crease=.3), lathe([(.957, .262), (.955, .10)], 86, EX, EY, 40, 2),
  lathe([(.956, .1490), (1.225, .1490), (1.232, .1460), (1.2325, .1380)], 73, EX, EY, 44), lathe([(1.228, .1385), (1.236, .1500), (1.262, .1560), (1.33, .1615), (1.41, .1605), (1.50, .1500), (1.59, .1310), (1.67, .1060), (1.74, .0790), (1.80, .0510), (1.838, .0300), (1.853, .0170), (1.857, .0040)], 73, EX, EY, 44, 2, .2),
  *[vane(EX, EY, (i + .5) * 60 * D, .146, .2585, 1.035, 1.175, .020, 87) for i in range(6)], *[tube([(EX + math.cos(a) * .2585, EY + math.sin(a) * .2585, 1.306), (EX + math.cos(a) * .3115, EY + math.sin(a) * .3115, 1.306)], .008, 87, 6, caps=0) for a in [(i + .5) * 45 * D for i in range(8)]],
  *[shift(blade([(.150, i * 2 * math.pi / 22, -.55, .055, .008, .985, .10), (.2585, i * 2 * math.pi / 22, -.85, .05, .006, .985, .06)], 87), EX, EY) for i in range(22)], # turbine
  loft([fairing(z, wd, top) for z, wd, top in ((.20, .06, under(.20) + .02), (.45, .13, under(.45) + .02), (.75, .15, under(.75) + .02), (1.0, .125, under(1.0) + .015), (1.18, .095, under(1.18) + .008), (1.30, .072, -.279), (1.42, .046, -.303), (1.54, .018, -.334))], 62, caps=3, crease=.3))
both('part fan%', *[blade([(.128, i * 2 * math.pi / 27, .62, .044, .0060, -1.685, .09), (.185, i * 2 * math.pi / 27, .80, .043, .0046, -1.685, .07), (.2415, i * 2 * math.pi / 27, .95, .042, .0032, -1.685, .05)], 74) for i in range(27)])
# ---------------------------------------------------------------- moving parts
both('hinge fi% W .62 1.60 .77', 'hinge fo% W 2.64 3.90 .77', 'hinge ail% W 3.95 5.9 .775 top=4', 'part fi%', 'skin W .58 1.61 3 .74 1 60 nose=.05', 'part fo%', 'skin W 2.50 3.92 4 .74 1 60 nose=.05', 'part ail%', 'skin W 3.93 5.91 5 .745 1 60 nose=.05', 'part sl%', 'skin W 2.63 3.54 3 0 .115 60', 'skin W 3.57 5.90 6 0 .115 60')
w('part elev'); both('skin T .10 1.79 5 .645 1 60 nose=.05')
w('part rud', 'skin F .34 1.55 6 .645 1 60 nose=.05', 'foils 60 .645 1 upright=1', *FT)
# undercarriage: the main legs fold inwards, the nose leg folds back
GP = (1.27, -.42, .42) # hinge of the main leg
def sleeve(c, rows, mat=82, seg=20): return turned([(a, r) for a, r in rows], mat, c, 1, seg)
def leaf(x, c, d=.0): p = foil(x, c, -1, d); return turnback(p, GP, -90) # skin below the wing, turned to where the open door hangs
DX = [.502, .70, .92, 1.12, SX - .002]
both('part mg%', sleeve(GP, [(-.462, .044), (-.458, .058), (-.442, .062), (-.402, .062), (-.396, .054), (-.170, .053), (-.166, .058), (-.140, .058), (-.136, .053), (-.02, .053), (-.016, .064), (.028, .064), (.034, .050)]), turned([(-.115, .034), (-.11, .040), (.105, .040), (.11, .034)], 82, GP, 0, 16),
  sleeve(GP, [(-.845, .0385), (-.45, .0385)], 80), sleeve(GP, [(-.968, .034), (-.96, .046), (-.875, .049), (-.868, .056), (-.838, .056), (-.832, .046)]), turned([(-.285, .026), (-.28, .030), (-.115, .034), (-.105, .049), (.030, .049), (.036, .040)], 82, (1.27, -1.33, .42), 0, 18),
  scissors((1.27, -.85, .374), (1.27, -1.268, .372), (0, .0, -.115), .062), tube([(1.225, -.665, .42), (1.05, -.555, .405), (.86, -.42, .39)], [.021, .021, .019], 82, 12), tube([(1.13, -.612, .412), (1.05, -.555, .405), (.97, -.505, .399)], .029, 82, 12), tube([(1.205, -.72, .42), (1.205, -.61, .42)], .030, 82, 10), # brace into the wing
  tube([(1.262, -.44, .478), (1.262, -.60, .482), (1.255, -.80, .485), (1.236, -.94, .507), (1.232, -1.10, .512), (1.236, -1.22, .490), (1.215, -1.30, .468), (1.175, -1.335, .462)], .0075, 83, 8), *[tube([(1.27, y, .42), (1.263, y, .490)], .010, 82, 6) for y in (-.60, -.84)], # brake hose
  *[tube([(1.30, y, .42), (1.332 + .02 * (y < -.7), y + .012, .40)], .010, 82, 8) for y in (-.60, -.80, -1.02)],
  'part md%', door([[leaf(x, c) for c in (SA + .003, .62, SB - .003)] for x in DX], .014, lambda p: (-1, 0, 0), ribs=4), 'part mw%', wheel((1.11, -1.33, .42), .42, .235, 52, .54))
BB = lambda x, z: hull.point(z, bottom(hull, z, x))
both('part wd%', door([[(x, BB(x, z)[1] - .007, z) for x in (.03, .18, .34, .49)] for z in (-.06, .18, .42, .66, .90)], .016, lambda p: (-.12, 1, 0), ribs=4), 'part well%', loft([[(x, BB(x, z)[1] - .002, z) for x in (.035, .18, .34, .485)] for z in (-.055, .18, .42, .66, .895)], 3, closed=False))
NP = (0, -.24, -3.42); lean = lambda a: (0, NP[1] - a, NP[2] - .0673 * a) # nose leg, a: metres down from its hinge
w('part ng', tube([lean(a) for a in (-.03, -.024, .03, .036, .30, .305, .335, .34, .615, .620, .655, .662)], [.044, .056, .056, .046, .046, .052, .052, .046, .046, .054, .054, .040], 82, 20), tube([lean(a) for a in (.64, .815)], .036, 80, 20), tube([lean(a) for a in (.80, .806, .875, .885)], [.038, .050, .050, .038], 82, 20), turned([(-.150, .024), (-.145, .030), (.145, .030), (.150, .024)], 82, NP, 0, 14),
  scissors(add(lean(.63), (0, 0, .045)), add(lean(.845), (0, 0, .045)), (0, 0, .085), .055), tube([add(lean(.33), (0, 0, .04)), (0, -.43, -3.12), (0, -.33, -2.92)], [.022, .020, .020], 82, 10), tube([add(lean(a), (.030, 0, .048 + b)) for a, b in ((.06, 0), (.30, 0), (.58, .01), (.68, .045), (.78, .045), (.86, .01))], .006, 83, 6))
both('part ng', tube([(.012, -1.105, -3.480), (.062, -1.112, -3.481), (.094, -1.135, -3.484), (.106, -1.175, -3.487), (.106, -1.30, -3.495), (.106, -1.385, -3.500), (.106, -1.445, -3.500)], [.030, .030, .029, .027, .022, .024, .026], 82, 14, 1.35), turned([(.083, .022), (.122, .022), (.126, .016)], 82, (0, -1.42, -3.50), 0, 12))
w('part nw', wheel((0, -1.42, -3.50), .33, .15, 48, .56))
w('part nd', door([[turnback(p, (-.185, -.56), 88) for p in (belly(z) if i else belly(z))] for i, z in enumerate(BZ)], .014, lambda p: (1, -.05, 0), ribs=6), 'part nwell', *[tube([(.13 * s, -.12, -3.6), (.14 * s, -.10, -2.8), (.13 * s, -.12, -2.05)], .008, 83, 8) for s in (-1, 1)])
def nosebox(z, i=.006): e = belly(z); return [add(e[0], (-i if e[0][0] > 0 else i, .001, 0)), ((e[0][0] - math.copysign(i, e[0][0])), -.045, z), ((e[-1][0] - math.copysign(i, e[-1][0])), -.045, z), add(e[-1], (-i if e[-1][0] > 0 else i, .001, 0))]
w('part body', loft([nosebox(z) for z in (NW[0] + .006, -3.2, -2.8, -2.4, NW[1] - .006)], 81, closed=False, crease=.7), quad(*nosebox(NW[0] + .006), 81), quad(*nosebox(NW[1] - .006), 81))
for z in (-3.35, -3.05, -2.75, -2.45, -2.2): q = nosebox(z, .018); w(bar(q[1], q[2], (.028, .022), (.028, .022), (0, 0, 1), 81), bar(add(q[0], (0, .03, 0)), q[1], (.028, .022), (.028, .022), (0, 0, 1), 81), bar(add(q[3], (0, .03, 0)), q[2], (.028, .022), (.028, .022), (0, 0, 1), 81)) # frames
shape = out; out = []
# ---------------------------------------------------------------- cockpit
PW, PH, PS = 740, 500, 2.0
P = Panel((-.37, .485, -1.045), (1, 0, 0), (0, -1, .10), PW, PH, PS); g = P.g; g[0] += ' #1d1f21'
half = [(0, 0), (150, 0), (205, 18), (252, 60), (292, 108), (322, 190), (345, 300), (352, 420), (352, 498)]
O = [(370 - x, y) for x, y in reversed(half)] + [(370 + x, y) for x, y in half[1:]]; P.face(O); P.edge(O, 16, 3)
def dial(t, u, x, y, r, rg, st, *o): g.append('dial "%s" "%s" %s %s %s %s %s %s' % (t, u, f(x), f(y), f(r), rg, st, ' '.join(o))); P.ring(x, y, r, 6, 3, 3.4)
# left: blind flying group in a white frame; right: engines
g.append('area 98 60 262 222 #232628 round=14 edge=1.6'); L, M, R_, Y1, Y2, r = 145, 229, 313, 112, 214, 36
dial('km/h', '', L, Y1, r, '0 1000 0 330', '20 5 100', 'per=100', 'size=8', 'uy=.4'); g += ['text "x 100" %d %d 4' % (L, Y1 + 15), 'arc 230 250 #d9b428 1.6', 'arc 950 950 #d02018 2.6', 'hand ias .80 .055']
g.append('horizon %d %d %d' % (M, Y1, r)); P.ring(M, Y1, r, 6, 3, 3.4)
dial('', 'm/s', R_, Y1, r, '-15 15 -248 68', '1 5 5', 'size=8'); g += ['hand vsi .80 .05']
dial('km', '', L, Y2, r, '0 1000 0 360', '20 5 100', 'per=100', 'ring=1', 'size=8.5'); g += ['hand alt .80 .05 wrap=1', 'counter alt %d %d 18 9 times=.001 digits=2' % (L, Y2 + 15)]
g.append('compass %d %d %d' % (M, Y2, r)); P.ring(M, Y2, r, 6, 3, 3.4)
g.append('beacon %d %d %d' % (R_, Y2, r)); P.ring(R_, Y2, r, 6, 3, 3.4); g += ['text "AFN 2" %d %d 4.4' % (R_, Y2 + 23), 'counter dist %d %d 16 7 digits=2' % (R_, Y2 - 23)]
for x, n in ((437, 1), (517, 2)):
    dial('U/min', 'x 1000', x, 98, 33, '0 10000 -140 140', '500 2 2000', 'per=1000', 'size=8'); g += ['arc 6000 8700 #2c9a48 1.5', 'arc 8700 8700 #d02018 2.6', 'hand rpm%d .78 .055' % n]
    dial('GAS °C', 'x 100', x, 177, 28, '200 900 -130 130', '50 2 200', 'per=100', 'size=7'); g += ['arc 700 750 #d9b428 1.5', 'arc 750 900 #d02018 1.5', 'hand egt%d .78 .06' % n]
    dial('ÖL', 'kg/cm²', x, 244, 22, '0 10 -120 120', '1 5 5', 'size=6.4'); g += ['hand oilp .78 .07']; g.append('text "%s" %d 58 6' % ('LINKS' if n == 1 else 'RECHTS', x))
dial('KRAFTSTOFF', 'kg x 100', 591, 214, 31, '0 2200 -130 130', '100 5 500', 'per=100', 'size=7', 'ty=.18', 'uy=.42'); g += ['arc 0 350 #d02018 1.5', 'hand fuel .78 .06']; g += ['lamp lowfuel .5 591 262 4 #ff5030 "REST" size=4']
dial('', '', 598, 138, 24, '0 12 0 360', '1 3 3', 'ring=1', 'size=6.5'); g += ['hand hour .50 .08 wrap=1', 'hand min .78 .055 range=0,60,0,360 wrap=1', 'hand sec .84 .02 #d03020 range=0,60,0,360 wrap=1']
g.append('turnbank 229 332 34'); P.ring(229, 332, 34, 6, 3, 3.4)
dial('g', '', 145, 332, 28, '-4 10 -140 140', '1 2 2', 'size=7'); g += ['hand load .78 .06']
dial('KLAPPEN', 'Grad', 313, 332, 28, '0 60 -90 90', '10 1 20', 'size=7', 'ty=-.25', 'uy=.5'); g += ['hand flaps .78 .06']
g += ['area 420 300 200 84 #17191a round=6 edge=.8', 'text "FAHRWERK" 520 310 5.5', 'text "LINKS" 455 366 4', 'text "BUG" 520 366 4', 'text "RECHTS" 585 366 4']
for x in (455, 520, 585): g += ['lamp gear .99 %d 330 5 #30d060 "AUS" size=4' % x, 'lamp gear .01 %d 352 5 #ff4030 below=1' % x]
g += ['text "Me 262 A-1a" 370 16 6', 'text "Höchstgeschwindigkeit 950 km/h unter 8000 m" 370 408 5', 'text "Fahrwerk 400 km/h · Klappen 20° 400, 55° 350 km/h" 370 418 5', 'text "Gashebel langsam bewegen!" 370 430 6 #e0b040'] + ['screw %s %s 2.6' % q for q in ((180, 26), (560, 26), (62, 200), (678, 200), (40, 400), (700, 400), (370, 300), (370, 200), (110, 72), (348, 72), (110, 270), (348, 270))]
w('eye 0 .765 -.37', 'mesh cabin'); w(*P.m); P.m = []
exec(open(__file__.replace('shape_me262.py', 'cockpit_me262.py'), encoding='utf-8').read())
w('move cabin', 'move thrL H thrL one 24d H thrL throttle -50d', 'move thrR H thrR one 24d H thrR throttle -50d', 'move trimW H trimW trim 4', 'move flapLv H flapLv one -22d H flapLv flapstep 22d', 'move gearLv H gearLv gearlv 22d', 'move mag H mag engoff -40d', 'move stick R 0 -.42 -.72 1 0 0 sticky 12d R 0 -.42 -.72 0 0 1 stickx -13d', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal')
cockpit = out
# ---------------------------------------------------------------- what is seen through the canopy from outside: frames, seat, floor, consoles, hood. All of it lies a few millimetres behind the surfaces of the cockpit, so the pilot never sees it
O1, O2 = [], []
def frame(z, a, b, r0, r1, n=20): lo(O2, [[(p[0] + v * q[0], p[1] + v * q[1], p[2] + u) for u, v in rrect(a, b, r0, r1, .004, 1)] for p, q in bow(z, n)], 60, 1, crease=.6)
frame(-1.10, -.022, .048, -.008, .0150); frame(-.02, -.030, .038, -.008, .0150); frame(.40, -.015, .015, -.008, .0115, 14); frame(.98, -.017, .013, -.008, .0115, 8)
lo(O1, sweep([(0, AR(z)[2], z) for z in (-.02, .10, .22, .40, .60, .80, .98)], rrect(-.0145, .0145, -.010, .0100, .004, 1), (0, 1, 0)), 60, 1, crease=.6)
lo(O2, [[pane(xp(q) + a, q, d) for a, d in rrect(-.0185, .0185, -.0135, .020, .005, 1)] for q in (.02, .72)], 60, 1, crease=.6)
lo(O2, [[(AR(z)[0] + a, AR(z)[1] + b, z) for a, b in ((-.003, .015), (.012, .016), (.022, .012), (.026, -.028))] for z in (-1.12, -1.0, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, .97)], 60, crease=.6, k=4)
BK = .004; US = [0, .45, .75, .92, 1]; VS = [-1, -.92, -.75, -.4, 0, .4, .75, .92, 1]
lo(O2, [[(u * .216, ct_(u * .216, -.410 + v * .214) - BK, -.410 + v * .214) for u in US] for v in VS], 52, crease=.15); lo(O2, [[(bw(y) * u * .99, y, bf(bw(y) * u, y) + BK) for u in US] for y in [.235 + .318 * v for v in VS]], 64, crease=.15); lo(O2, [[(ph(u, v)[0] * .98, ph(u, v)[1], ph(u, v)[2] + BK) for u in US] for v in VS], 64, crease=.15)
lo(O2, [[(p[0] + .002 * (p[0] > 0), p[1] - .003, p[2] + .003) for p in r] for r in S_[::3]], L40, crease=.3); lo(O1, [ring2(.003, d) for d in (.0065, .0025)], 52, 1, 3, .6)
for q, up, wd in ((sb, lambda p: norm((0, .25 + .9 * sm(.07, -.022, p[1]), -1 + sm(.05, -.022, p[1]) * .95)), .040), (lb, lambda p: (0, 1, 0), .042)): lo(O2, sweep([add(p, mul(up(p), -.0050)) for p in q], [(-wd / 2, 0), (-wd / 2, .0012), (wd / 2, .0012), (wd / 2, 0)], [up(p) for p in q]), 81, crease=.9, k=4) # belts
lo(O2, [[(0, flo(z) - .006, z), (.16, flo(z) - .006, z), (.34 if z > -1.0 else .52, flo(z) - .006, z)] for z in (.33, -.86, -1.0, -1.12, -1.32)], 52)
for m, zs_ in ((1, (-1.0, -.6, -.2, .09)), (-1, (-1.0, -.7, ZT[0] - .01)), (-1, (ZT[1] + .01, .09))): lo(O1, [[(m * p[0], p[1] - .005, p[2]) for p in r] for r in cons(zs_, [CS[i] for i in (0, 2, 5, 7, 8)])], L40, crease=.5) # consoles, on the left with the notch for the trim wheel
lo(O2, [[add(p, (0, -.003 if z < -1.2 else -.006, 0)) for p in deck(z)[:-2]] for z in (-1.70, -1.62, -1.54, -1.46, -1.38, -1.31, -1.26, -1.22, -1.18, -1.14, -1.10, -1.06)], 3, crease=.3)
bd = O[::2] if len(O) % 2 else O; lo(O1, [[P.at(x, y, -h) for x, y in bd] for h in (9, 14)], 3, 1, 1, .6)
for x, y, r in ((145, 112, 34), (229, 112, 34), (313, 112, 34), (145, 214, 34), (229, 214, 34), (313, 214, 34), (437, 98, 31), (517, 98, 31), (437, 177, 26), (517, 177, 26), (591, 214, 29), (598, 138, 22)): tu(O1, [P.at(x, y, -9), P.at(x, y, -4), P.at(x, y, -3.5)], [r / 1000, r / 1000, r / 1150], 41, 20)
shape += ['part body'] + O1 + ['both'] + O2 + ['end']
HEAD = open(__file__.replace('shape_me262.py', 'head_me262.txt'), encoding='utf-8').read()
MOVE = '''[move]
curve slat flapdeg 0 0 15 1
move body
both
move fi% H fi% flap
move fo% H fo% flap
move ail% H ail% ail% 20d
move sl% T 0 -.045 -.075 slat
move eng%
move fan% T 2.05 -.62 0 one R 0 0 0 0 0 1 fan%
move well% ? stay .01
move wd% R .03 -.622 0 0 0 1 doors -82d
move mg% ! swing .999 T 0 1 0 comp% R 1.27 -.42 .42 0 0 1 swing -90d
move md% T 0 1 0 comp% R 1.27 -.42 .42 0 0 1 swing -90d
move mw% ! swing .999 T 0 1 0 comp% R 1.27 -.42 .42 0 0 1 swing -90d R 1.11 -1.33 .42 1 0 0 wheel% -1
end
move elev H elev ele
move rud H rud rud
move nwell ? stay .01
move nd R -.185 -.56 0 0 0 1 swing 88d
move ng ! swing .999 T 0 1 0 comp0 R 0 -.24 -3.42 1 0 0 swing -92d R 0 0 -3.50 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -.24 -3.42 1 0 0 swing -92d R 0 0 -3.50 0 1 0 steer -1 R 0 -1.42 -3.50 1 0 0 wheel0 -1
'''
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + '\n[gauges]                # instrument panel in millimetres\n' + '\n'.join(g) + '\n\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
