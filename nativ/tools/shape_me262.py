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
def on(z, phi, du, g): # point of the skin du metres around the hull from the angle phi (0 on top), g above it
    k = math.dist(hull.point(z, phi + .01), hull.point(z, phi - .01)) / .02; return hull.point(z, phi + du / k, g)
def oval(z, phi, a, b, g, n=28, tip=0.0): return [on(z + a * math.cos(t), phi, b * math.sin(t) * (1 - tip * math.cos(t)), g) for t in [i / n * 2 * math.pi for i in range(n)]]
for a in (24, 56):
    for q in (-1, 1):
        ph = q * a * D; w(loft([oval(-4.32, ph, k * .093, k * .034, .0032, 28, -.22) for k in (.02, .5, 1)], 3, crease=.2), loft([oval(-4.32, ph, x, y, g, 28, -.22 * k) for x, y, g, k in ((.090, .032, .0035, 1), (.096, .036, .0055, 1), (.138, .050, .0045, .4), (.142, .053, -.001, .4))], 60, crease=.4)) # troughs of the four MK 108 with their flanges
w(loft([[(x * k, -.065 + (y + .065) * k, -5.150 - .002 * (1 - k)) for x, y, _ in [hull.point(-5.15, i / 24 * 2 * math.pi) for i in range(24)]] for k in (.02, .80)], 3), loft([[(x * k, -.065 + (y + .065) * k, z) for x, y, _ in [hull.point(-5.15, i / 24 * 2 * math.pi) for i in range(24)]] for k, z in ((.78, -5.149), (.80, -5.154), (.98, -5.152), (1.01, -5.147))], 60, crease=.5)) # window of the gun camera in the tip
for q in (-1, 1):
    for z in (-2.80, -2.585): b = bottom(hull, z, .455) * q; w(loft([[on(z + u, b, q * v, .003) for u, v in r] for r in (((-.105, .045), (-.053, 0), (0, -.045)), ((0, .045), (.052, 0), (.105, -.045)))], 3, closed=False)) # openings for the cartridge cases
for i in range(-7, 8): w(loft([[on(-4.50 + z, math.pi, i * .098 + u, .0026) for u in (-.033, 0, .033)] for z in (-.010, .010)], 3, closed=False)) # dashes where the nose may be lifted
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
w(tube([(0, .708 + math.cos(a / 32 * 2 * math.pi) * .098, 1.74 + math.sin(a / 32 * 2 * math.pi) * .098) for a in range(34)], .0065, 3, 8, caps=0), tube([(0, .545, 1.74), (0, .585, 1.74), (0, .600, 1.74), (0, .620, 1.74)], [.075, .070, .040, .016], 60, 20))
# ---------------------------------------------------------------- canopy
CR, CT = .30, .72 # rear bow of the hood and rear tip of the glass: from the foot of the windscreen to the tip 2.4 m
BEND = {-1.10: (0, .985, .53), CR: (.14, .905, -.52)} # the bows at both ends of the hood lean: the foot of the front one stands 32 cm behind its top, the rear one leans the other way
def bend(z, y): q = BEND.get(z); return z + (q[0] + q[2] * (q[1] - y) if q else 0)
def arch(z, hw, yb, yt, n=16):
    r = []
    for i in range(n + 1): a = math.pi * (i / n - .5); s, c = math.sin(a), math.cos(a); r.append((math.copysign(abs(s) ** .80, s) * hw, yb + (yt - yb) * abs(c) ** .72 if abs(c) > 1e-9 else yb, z))
    return [(p[0], p[1], bend(z, p[1])) for p in r]
rail = lambda z: hull.point(z, hull.edge(z) or .001)[1] if OP.half(z) > .25 else .385
AT = [(-1.10, .305, .385, .985), (-.60, .312, .385, 1.005), (-.15, .309, .388, .985), (CR, .283, .393, .905), (CT, .070, .545, .620)]; A0, A1, A2, A3, A4 = [arch(*q) for q in AT]
WB = [(-.315, .385, -1.17), (-.145, .505, -1.66), (.145, .505, -1.66), (.315, .385, -1.17)]; WT = [(-.262, .80, -1.10), (-.140, .962, -1.10), (.140, .962, -1.10), (.262, .80, -1.10)]
w(quad(WB[1], WB[2], WT[2], WT[1], 61))
def pane_(t, s): # side window: from the post of the flat pane (t from its foot to its top) to the leaning bow
    p = mix(WB[2], WT[2], t); a = lerp(math.pi / 2, math.asin((.140 / .305) ** 1.25), t); y = .385 + .6 * math.cos(a) ** .72 if t else .385; b = (math.sin(a) ** .80 * .305, y, bend(-1.10, y)); k = (1 - t) ** 2.5
    m = add(mix(p, b, .55), mul(sub(WB[3], mix(WB[2], (.305, .385, bend(-1.10, .385)), .55)), k)); return [(s * q[0], q[1], q[2]) for q in (p, m, b)]
for s in (-1, 1): w(loft([pane_(i / 8, s) for i in range(9)], 61, closed=False))
w(loft([A0, A1, A2, A3], 61, closed=False), loft([A3, A4], 61, closed=False))
fr = lambda pts, r=.013, m=60: tube(pts, r, m, 6); w(fr(WB, .015)) # the other frames follow below, inside those of the cockpit
# fairing between windscreen and hull
w(loft([[hull.point(z, a * D, g if abs(a) < 30 else lerp(g, -.012, (abs(a) - 30) / 16)) for a in (-46, -42, -38, -34, -30, -24, -16, -8, 0, 8, 16, 24, 30, 34, 38, 42, 46)] for z, g in ((-1.84, -.010), (-1.78, 0), (-1.66, .010), (-1.52, .012), (-1.40, .012), (-1.28, .010), (-1.22, .002))], 60, closed=False, crease=.2)) # its edges run in under the skin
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
A4 = [a * D for a in (3, 93, 183, 273)]
both('part eng%', ['rings 62 seg=60 crease=.2'] + [nums(*ellip(z, cowl(z))) for z in (-2.135, -2.092, -2.0, -1.9, -1.78, -1.65, -1.5, -1.3, -1.05, -.75, -.4, -.05, .3, .5, .7, .85, .98, 1.11, 1.24)], strap(-1.80, .016, .0022), strap(-.62, .016, .0022), strap(.98, .016, .0022),
  lathe([(-2.1845, .2580), (-2.183, .2610), (-2.168, .2735), (-2.135, .2905)], 62, EX, EY, 60, crease=.2), lathe([(-2.130, .2335), (-2.168, .2360), (-2.182, .2425), (-2.187, .2510), (-2.1845, .2580)], 71, EX, EY, 60, crease=.2), # the paint runs round the lip, only its edge is worn bright
  lathe([(-2.132, .2338), (-1.95, .238), (-1.74, .243), (-1.60, .245)], 76, EX, EY, 60), lathe([(-1.600, .246), (-1.598, .10)], 86, EX, EY, 60, 2),
  # fairing of the Riedel starter: sheet metal, in front the hole with the ring one pulls to start it by hand
  lathe([(-2.050, .0405), (-2.106, .0410), (-2.1125, .0440), (-2.1125, .0490), (-2.104, .0610), (-2.080, .0800), (-2.040, .1000), (-1.985, .1180), (-1.915, .1330), (-1.840, .1430), (-1.775, .1470)], 85, EX, EY, 48, crease=.3), lathe([(-2.052, .0405), (-2.050, .004)], 86, EX, EY, 24, 2),
  tube([(EX + math.cos(a * 30 * D) * .027, EY - .004 + math.sin(a * 30 * D) * .010, -2.106 - .010 * math.sin(a * 30 * D)) for a in range(14)], .0034, 4, 8, caps=0), tube([(EX, EY, -2.05), (EX, EY, -2.092), (EX, EY - .006, -2.106)], .0045, 4, 8), lathe([(-1.945, .1265), (-1.943, .1285), (-1.930, .1310), (-1.928, .1295)], 85, EX, EY, 48, crease=.8),
  *[vane(EX, EY, a, .136, .241, -1.960, -1.822, .042, 76) for a in A4], lathe([(-1.782, .1445), (-1.776, .1445), (-1.60, .1450)], 3, EX, EY, 44), # four struts of the front bearing
  lathe([(-1.825, .2415), (-1.823, .2300), (-1.60, .2300)], 76, EX, EY, 60, crease=.8), *[shift(blade([(.144, i * 2 * math.pi / 34, -1.42, .031, .0045, -1.805, .06), (.231, i * 2 * math.pi / 34, -1.42, .044, .0040, -1.805, .06)], 88), EX, EY) for i in range(34)], # fixed guide vanes in golden varnish
  # behind the turbine: the cooling air leaves between cowling and pipe, inside stands the onion
  lathe([(1.238, .3325), (1.245, .3335), (1.40, .3075), (1.612, .2740), (1.6180, .2705), (1.612, .2690), (1.40, .3020), (1.30, .3140)], 85, EX, EY, 60), lathe([(1.302, .3145), (1.300, .250)], 86, EX, EY, 60),
  lathe([(1.30, .2660), (1.50, .2635), (1.622, .2610), (1.6275, .2590), (1.6260, .2560), (1.620, .2545), (1.50, .2570), (1.20, .2590), (.955, .2600)], 72, EX, EY, 60, crease=.3), lathe([(.957, .262), (.955, .10)], 86, EX, EY, 40, 2),
  lathe([(.956, .1490), (1.225, .1490), (1.232, .1460), (1.2325, .1380)], 73, EX, EY, 44), lathe([(1.228, .1385), (1.236, .1450), (1.262, .1490), (1.30, .1500), (1.335, .1470), (1.370, .1390), (1.41, .1245), (1.46, .1015), (1.52, .0730), (1.58, .0445), (1.63, .0205), (1.655, .0085), (1.661, .0020)], 73, EX, EY, 44, 2, .2),
  *[vane(EX, EY, (i + .5) * 60 * D, .146, .2585, 1.035, 1.175, .020, 87) for i in range(6)], *[tube([(EX + math.cos(a) * .2585, EY + math.sin(a) * .2585, 1.306), (EX + math.cos(a) * .3115, EY + math.sin(a) * .3115, 1.306)], .008, 87, 6, caps=0) for a in [(i + .5) * 45 * D for i in range(8)]],
  *[shift(blade([(.150, i * 2 * math.pi / 22, -.55, .055, .008, .985, .10), (.2585, i * 2 * math.pi / 22, -.85, .05, .006, .985, .06)], 87), EX, EY) for i in range(22)], # turbine
  loft([fairing(z, wd, top) for z, wd, top in ((.20, .06, under(.20) + .02), (.45, .13, under(.45) + .02), (.75, .15, under(.75) + .02), (1.0, .125, under(1.0) + .015), (1.18, .095, under(1.18) + .008), (1.30, .072, -.279), (1.42, .046, -.303), (1.54, .018, -.334))], 62, caps=3, crease=.3))
both('part fan%', *[blade([(.140, i * 2 * math.pi / 27, .62, .044, .0060, -1.685, .09), (.185, i * 2 * math.pi / 27, .80, .043, .0046, -1.685, .07), (.2285, i * 2 * math.pi / 27, .95, .042, .0032, -1.685, .05)], 74) for i in range(27)])
# ---------------------------------------------------------------- moving parts
both('hinge fi% W .62 1.60 .77', 'hinge fo% W 2.64 3.90 .77', 'hinge ail% W 3.95 5.9 .775 top=4', 'part fi%', 'skin W .58 1.61 3 .74 1 60 nose=.05', 'part fo%', 'skin W 2.50 3.92 4 .74 1 60 nose=.05', 'part ail%', 'skin W 3.93 5.91 5 .745 1 60 nose=.05', 'part sl%', 'skin W 2.63 3.54 3 0 .115 60', 'skin W 3.57 5.90 6 0 .115 60')
# The real aircraft has no flap gauge: degrees are painted on top of the left inner flap (0 to 50, the 20 for take-off in red) and come out from under the wing. The mark at the edge of the wing, seen from the pilot's eye, is the angle
FX, EYE = 1.36, (0, .765, -.37)
def flaptop(x, n=14): # upper side of the flap from its nose to the rear, the same rule as nose=.05 in the game: height, z
    r = []
    for i in range(n + 1): c = .74 + .26 * i / n; k = max(0, 1 - (c - .74) / .05); m_, t_ = [(foil(x, c, s_)[1] - Y(x)) / C(x) for s_ in (1, -1)]; m_, t_ = (m_ + t_) / 2, (m_ - t_) / 2; r.append((Y(x) + (m_ + t_ * math.sqrt(max(1 - k * k, .02))) * C(x), LE(x) + c * C(x)))
    return r
def onflap(x, s): # s metres from the nose along that line, 1.3 mm above it
    q = flaptop(x)
    for a, b in zip(q, q[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= l or b is q[-1]: return (-x, lerp(a[0], b[0], s / l) + .0013 * (b[1] - a[1]) / l, lerp(a[1], b[1], s / l) - .0013 * (b[0] - a[0]) / l)
        s -= l
def emerges(d, x=FX): # where the line of sight over the rear edge of the wing meets the flap when it stands at d degrees
    hy, hz = Y(x), LE(x) + .77 * C(x); e = foil(x, .76, 1); v = (e[1] - EYE[1], e[2] - EYE[2]); d *= D
    side = lambda s: (lambda p: (lambda y, z: v[1] * (y - EYE[1]) - v[0] * (z - EYE[2]))(hy + (p[1] - hy) * math.cos(d) - (p[2] - hz) * math.sin(d), hz + (p[1] - hy) * math.sin(d) + (p[2] - hz) * math.cos(d)))(onflap(x, s))
    return min((i * .0005 for i in range(400)), key=lambda s: abs(side(s)))
DIG = {'0': '00 06 46 40 00', '1': '15 26 20', '2': '05 06 46 43 00 40', '3': '06 46 43 13 43 40 00', '4': '36 02 42 34 30', '5': '46 06 03 43 40 00'} # strokes on a grid of 4 by 6
def paint(a, b, mat, h=.0016): # stroke on the flap: from, to (metres to the left as the pilot sees it, along the flap), half width
    l = math.hypot(b[0] - a[0], b[1] - a[1]); t = ((b[0] - a[0]) / l * h, (b[1] - a[1]) / l * h); a, b = (a[0] - t[0], a[1] - t[1]), (b[0] + t[0], b[1] + t[1]); n = max(1, math.ceil(abs(b[1] - a[1]) / .003)); out = []
    for i in range(n): p, q = [(lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)) for k in (i, i + 1)]; out += quad(*[onflap(FX + u - o_[0], s + o_[1]) for (u, s), o_ in ((p, (-t[1], t[0])), (q, (-t[1], t[0])), (q, (t[1], -t[0])), (p, (t[1], -t[0])))], mat)
    return out
w('part fiL')
for d in range(0, 60, 10):
    s, m, n = emerges(d) + .004, 18 if d == 20 else 1, str(d); w(paint((0, s), (.075, s), m, .0028 if d == 20 else .0016)) # the numbers stand by turns left and right of their marks
    for i, c in enumerate(n): u = .085 + i * .0155 if d % 20 else -.0208 - (len(n) - 1 - i) * .0155; g_ = [(u + int(q[0]) * .0027, s + (int(q[1]) - 3) * .0027) for q in DIG[c].split()]; w(*[paint(a, b, m, .0012) for a, b in zip(g_, g_[1:])])
w('part elev'); both('skin T .10 1.79 5 .645 1 60 nose=.05')
w('part rud', 'skin F .34 1.55 6 .645 1 60 nose=.05', 'foils 60 .645 1 upright=1', *FT)
# undercarriage: the main legs fold inwards, the nose leg folds back
GP = (1.27, -.42, .42) # hinge of the main leg
def sleeve(c, rows, mat=82, seg=20): return turned([(a, r) for a, r in rows], mat, c, 1, seg)
dark = lambda l: [q.replace('tube 78 ', 'tube 76 ') for q in l] # rims in dark grey paint
def leaf(x, c, d=.0): p = foil(x, c, -1, d); return turnback(p, GP, -90) # skin below the wing, turned to where the open door hangs
DX = [.502, .70, .92, 1.12, SX - .002]
both('part mg%', sleeve(GP, [(-.462, .044), (-.458, .058), (-.442, .062), (-.402, .062), (-.396, .054), (-.170, .053), (-.166, .058), (-.140, .058), (-.136, .053), (-.02, .053), (-.016, .064), (.028, .064), (.034, .050)]), turned([(-.115, .034), (-.11, .040), (.105, .040), (.11, .034)], 82, GP, 0, 16),
  sleeve(GP, [(-.845, .0385), (-.45, .0385)], 80), sleeve(GP, [(-.968, .034), (-.96, .046), (-.875, .049), (-.868, .056), (-.838, .056), (-.832, .046)]), turned([(-.285, .026), (-.28, .030), (-.115, .034), (-.105, .049), (.030, .049), (.036, .040)], 82, (1.27, -1.33, .42), 0, 18),
  scissors((1.27, -.85, .374), (1.27, -1.268, .372), (0, .0, -.115), .062), tube([(1.225, -.665, .42), (1.05, -.555, .405), (.86, -.42, .39)], [.021, .021, .019], 82, 12), tube([(1.13, -.612, .412), (1.05, -.555, .405), (.97, -.505, .399)], .029, 82, 12), tube([(1.205, -.72, .42), (1.205, -.61, .42)], .030, 82, 10), # brace into the wing
  tube([(1.262, -.44, .478), (1.262, -.60, .482), (1.255, -.80, .485), (1.236, -.94, .507), (1.232, -1.10, .512), (1.236, -1.22, .490), (1.215, -1.30, .468), (1.175, -1.335, .462)], .0075, 83, 8), *[tube([(1.27, y, .42), (1.263, y, .490)], .010, 82, 6) for y in (-.60, -.84)], # brake hose
  *[tube([(1.30, y, .42), (1.332 + .02 * (y < -.7), y + .012, .40)], .010, 82, 8) for y in (-.60, -.80, -1.02)],
  'part md%', door([[leaf(x, c) for c in (SA + .003, .62, SB - .003)] for x in DX], .014, lambda p: (-1, 0, 0), ribs=4), 'part mw%', dark(wheel((1.085, -1.33, .42), .42, .28, 52, .54)), *[turned([(s_ * .053 - .012 * (s_ < 0), .009), (s_ * .053 + .012 * (s_ > 0), .009)], 82, (1.085, -1.33 + math.cos(a) * .098, .42 + math.sin(a) * .098), 0, 8) for s_ in (-1, 1) for a in [i * math.pi / 5 for i in range(10)]])
BB = lambda x, z: hull.point(z, bottom(hull, z, x))
both('part wd%', door([[(x, BB(x, z)[1] - .007, z) for x in (.03, .18, .34, .49)] for z in (-.06, .18, .42, .66, .90)], .016, lambda p: (-.12, 1, 0), ribs=4), 'part well%', loft([[(x, BB(x, z)[1] - .002, z) for x in (.035, .18, .34, .485)] for z in (-.055, .18, .42, .66, .895)], 3, closed=False))
NP = (0, -.24, -3.42); lean = lambda a: (0, NP[1] - a, NP[2] - .0673 * a) # nose leg, a: metres down from its hinge
w('part ng', tube([lean(a) for a in (-.03, -.024, .03, .036, .30, .305, .335, .34, .615, .620, .655, .662)], [.044, .056, .056, .046, .046, .052, .052, .046, .046, .054, .054, .040], 82, 20), tube([lean(a) for a in (.64, .815)], .036, 80, 20), tube([lean(a) for a in (.80, .806, .875, .885)], [.038, .050, .050, .038], 82, 20), turned([(-.150, .024), (-.145, .030), (.145, .030), (.150, .024)], 82, NP, 0, 14),
  scissors(add(lean(.63), (0, 0, .045)), add(lean(.845), (0, 0, .045)), (0, 0, .085), .055), tube([add(lean(.33), (0, 0, .04)), (0, -.43, -3.12), (0, -.33, -2.92)], [.022, .020, .020], 82, 10), tube([add(lean(a), (.030, 0, .048 + b)) for a, b in ((.06, 0), (.30, 0), (.58, .01), (.68, .045), (.78, .045), (.86, .01))], .006, 83, 6))
w('part ng', tube([(-.012, -1.105, -3.480), (-.062, -1.112, -3.481), (-.098, -1.135, -3.484), (-.113, -1.175, -3.487), (-.112, -1.30, -3.495), (-.108, -1.385, -3.500), (-.108, -1.445, -3.500)], [.032, .033, .033, .032, .026, .028, .030], 82, 16, 1.5), turned([(-.128, .018), (-.122, .024), (.083, .024)], 82, (0, -1.42, -3.50), 0, 14), # the wheel hangs on one arm on the left
  door([[add(lean(a), (x, 0, -.115)) for x in (-.095, -.045, 0, .045, .095)] for a in (.245, .37, .50, .625)], .012, lambda p: (0, 0, 1), ribs=2), *[bar(add(lean(a), (0, 0, -.03)), add(lean(a), (0, 0, -.106)), (.07, .012), (.10, .012), (1, 0, 0), 82) for a in (.33, .56)]) # plate in front of the leg, closes the front of the well
w('part nw', dark(wheel((0, -1.42, -3.50), .33, .15, 48, .56)), *[turned(q if s > 0 else [(-a, b) for a, b in reversed(q)], 76, (0, -1.42, -3.50), 0, 40) for s in (-1, 1) for q in [[(.050, .172), (.056, .172), (.061, .160), (.065, .120), (.067, .062), (.073, .056), (.075, .030)]]], # smooth covers over the rim
  *[turned([(s * .062 - .004, .006), (s * .062 + .004, .006)], 82, (0, -1.42 + math.cos(a) * .148, -3.50 + math.sin(a) * .148), 0, 8) for s in (-1, 1) for a in [i * math.pi / 5 for i in range(10)]])
w('part nd', door([[turnback(p, (.185, -.56), -88) for p in (belly(z) if i else belly(z))] for i, z in enumerate(BZ)], .014, lambda p: (-1, -.05, 0), ribs=6), 'part nwell', *[tube([(.13 * s, -.12, -3.6), (.14 * s, -.10, -2.8), (.13 * s, -.12, -2.05)], .008, 83, 8) for s in (-1, 1)])
def nosebox(z, i=.006): e = belly(z); return [add(e[0], (-i if e[0][0] > 0 else i, .001, 0)), ((e[0][0] - math.copysign(i, e[0][0])), -.045, z), ((e[-1][0] - math.copysign(i, e[-1][0])), -.045, z), add(e[-1], (-i if e[-1][0] > 0 else i, .001, 0))]
w('part body', loft([nosebox(z) for z in (NW[0] + .006, -3.2, -2.8, -2.4, NW[1] - .006)], 81, closed=False, crease=.7), quad(*nosebox(NW[0] + .006), 81), quad(*nosebox(NW[1] - .006), 81))
for z in (-3.35, -3.05, -2.75, -2.45, -2.2): q = nosebox(z, .018); w(bar(q[1], q[2], (.028, .022), (.028, .022), (0, 0, 1), 81), bar(add(q[0], (0, .03, 0)), q[1], (.028, .022), (.028, .022), (0, 0, 1), 81), bar(add(q[3], (0, .03, 0)), q[2], (.028, .022), (.028, .022), (0, 0, 1), 81)) # frames
shape = out; out = []
# ---------------------------------------------------------------- cockpit
PW, PH, PS = 740, 500, 2.0
P = Panel((-.37, .455, -1.045), (1, 0, 0), (0, -1, .10), PW, PH, PS); g = P.g; g[0] += ' #1d1f21'
# stepped board of the A-1a: on the left the blind flying group on a sheet of its own, on the right the engines. mm(): from a drawing with the origin 1187, 10 and .25 mm a step
def mm(x, y): return (370 + (x - 1187) * .25, (y - 10) * .25)
O = [mm(*q) for q in ((640, 14), (850, 10), (1100, 16), (1250, 42), (1340, 86), (1400, 150), (1440, 215), (1480, 242), (1540, 252), (2110, 255), (2170, 270), (2205, 305), (2218, 360), (2226, 560), (2290, 580), (2306, 620), (2240, 1310), (165, 1330), (75, 600), (90, 560), (150, 545), (138, 330), (160, 230), (220, 130), (330, 60), (460, 28))]
def bent(o, r, n=5): # corners of a closed line rounded: r to both sides, but never more than half an edge
    out = []
    for a, b, c in zip(o[-1:] + o[:-1], o, o[1:] + o[:1]):
        p, q = [lerp(0, 1, min(r / math.dist(b, k), .5)) for k in (a, c)]; p, q = [tuple(lerp(u, v, t) for u, v in zip(b, k)) for t, k in ((p, a), (q, c))]; out += [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w_ for u, v, w_ in zip(p, b, q)) for t in [i / n for i in range(n + 1)]]
    return [p for i, p in enumerate(out) if math.dist(p, out[i - 1]) > .02]
O = bent(O, 14); P.face(O); P.edge(O, 16, 3)
def dial(t, u, x, y, r, rg, st, *o): g.append('dial "%s" "%s" %s %s %s %s %s %s' % (t, u, rf(x), rf(y), f(r), rg, st, ' '.join(o))); P.ring(x, y, r, 6, 3, 3.4)
rf = lambda v: f(round(v, 2)); txt = lambda t, x, y, h, *o: g.append(' '.join(['text "%s" %s %s %s' % (t, rf(x), rf(y), f(h))] + list(o)))
SPD, HOR, VSI, ALT, CMP, AFN = [mm(*q) for q in ((385, 312), (810, 320), (1235, 320), (487, 722), (825, 765), (1175, 725))]
RP1, RP2, GT1, GT2, IP1, IP2, OL1, OL2, FU1, FU2 = [mm(*q) for q in ((1675, 447), (1993, 447), (1710, 720), (1940, 722), (1685, 963), (1903, 965), (1465, 963), (2125, 967), (1660, 1185), (1870, 1185))]
CLK, LFU, SWI = mm(250, 1170), mm(2045, 1123), mm(1505, 1165); RS, RH, RM, RK = 38, 43, 35, 21
dial('', 'km/h', *SPD, RS, '100 1000 0 340', '20 5 0', 'size=8', 'uy=.32', 'map=0,-188,100,-169,200,-129,300,-94,400,-42,500,0,600,35,700,70,800,105,900,136,1000,168'); g += ['hand ias .84 .05']
for v, a_, h_ in ((100, -158, 6.4), (200, -129, 4.8), (300, -94, 6.4), (400, -44, 4.8), (500, 0, 6.4), (600, 37, 4.8), (700, 70, 6.4), (800, 105, 4.8), (900, 134, 6.4), (1000, 159, 4.8)): txt('%d' % v, SPD[0] + RS * (.66 if h_ > 5 else .70) * math.sin(a_ * D), SPD[1] - RS * (.72 if h_ > 5 else .74) * math.cos(a_ * D), h_)
g.append('horizon %s %s %s' % (rf(HOR[0]), rf(HOR[1]), RH)); P.ring(*HOR, RH, 6, 3, 3.4)
dial('', '', *VSI, RM, '-30 30 0 1', '2.5 2 10', 'size=7.6', 'map=-30,-222,-20,-197,-10,-168,-5,-139,0,-90,5,-42,10,-7,20,20,30,40'); txt('Steigt', VSI[0], VSI[1] - 12, 5.4); txt('Sinkt', VSI[0], VSI[1] + 12, 5.4); txt('m/s', VSI[0] + 23, VSI[1] + 3, 4.6); txt('5', VSI[0] - 15, VSI[1] - 17, 6.6); txt('5', VSI[0] - 15, VSI[1] + 17, 6.6); g += ['hand vsi .86 .045']
dial('', '', *ALT, RM, '0 1000 180 540', '20 5 100', 'per=1000', 'ring=1', 'size=6.6'); txt('km', ALT[0], ALT[1] + 9, 5.6); g += ['hand alt .82 .05 wrap=1', 'counter alt %s %s 12 7.5 times=.001 digits=2' % (rf(ALT[0]), rf(ALT[1] + 17))]
g.append('compass %s %s %s' % (rf(CMP[0]), rf(CMP[1]), RM)); P.ring(*CMP, RM, 6, 3, 3.4); g.append('beacon %s %s 23' % (rf(AFN[0]), rf(AFN[1]))); P.ring(*AFN, 23, 6, 3, 3.4); txt('nahe', AFN[0] - 7, AFN[1] - 6, 3.6)
for (x, y), n in ((RP1, 1), (RP2, 2)): dial('', '', x, y, 33, '20 150 0 1', '5 2 20', 'per=10', 'size=6.6', 'map=20,-137,40,-107,60,-73,80,-28,100,18,120,67,140,107,150,132'); txt('U/min', x, y + 16, 5.2); txt('x 1000', x, y + 23, 4.2); g += ['hand rpm%d .84 .05 times=.01' % n]
for (x, y), n in ((GT1, 1), (GT2, 2)): dial('', '', x, y, RK, '300 1000 0 1', '50 2 300', 'per=100', 'size=5.6', 'map=300,-68,600,-20,900,46,1000,68'); txt('x 100', x, y + 7.5, 3.6); txt('°C', x, y + 14, 4.8); g += ['hand egt%d .84 .06' % n]; txt('Gastemperatur', x, y + 29.4, 3.7)
for x, y in (IP1, IP2): dial('', 'kg/cm²', x, y, RK, '0 60 -90 90', '5 4 20', 'size=5.6', 'uy=.5'); g += ['hand flow .84 .06 range=0,3390,-90,90']; txt('Einspritzdruck', x, y + 29.4, 3.7)
for x, y in (OL1, OL2): dial('', 'kg/cm²', x, y, RK, '0 10 -140 140', '1 5 5', 'size=5.6', 'uy=.52'); g += ['hand oilp .84 .06']
for x, y in (FU1, FU2): dial('', '', x, y, RK, '0 900 -62 62', '100 3 300', 'per=100', 'size=5.6'); txt('x 100', x, y + 7, 3.6); txt('L', x, y + 13.5, 5.2); g += ['arc 250 250 #d02018 2.2', 'hand fuel .84 .06 range=0,1494,-62,62']
txt('Vorratsanzeige', (FU1[0] + FU2[0]) / 2, FU1[1] + 29, 3.7)
dial('', '', *CLK, RK, '0 12 0 360', '1 3 3', 'ring=1', 'size=6'); g += ['hand hour .50 .08 wrap=1', 'hand min .78 .055 range=0,60,0,360 wrap=1', 'hand sec .84 .02 #d03020 range=0,60,0,360 wrap=1']
g += ['lamp lowfuel .5 %s %s 4 #ff5030' % (rf(LFU[0]), rf(LFU[1]))]
# below the board, on the same picture: what is shown elsewhere. Needle and ball for the horizon, tail trim, position lights of the wheels for the left console
TB, TRM, WL_ = (430, 430), (60, 430), [(150 + i * 16, 430) for i in range(3)]
g.append('turnbank %d %d %s' % (*TB, RH)); g += ['dial "" "" %d %d 20 -1 1 -75 75 .1 5 1 size=.6' % TRM, 'hand trim .84 .06'] ; txt('0', TRM[0], TRM[1] - 9.5, 5.4)
for x, y in WL_: g += ['lamp gear .01 %d %d 6 #ff4030 below=1' % (x, y - 12), 'lamp gear .99 %d %d 6 #30d060' % (x, y + 12)]
w('eye 0 .765 -.37', 'mesh cabin'); w(*P.m); P.m = []
exec(open(__file__.replace('shape_me262.py', 'cockpit_me262.py'), encoding='utf-8').read())
w('move cabin', 'move thrL H thrL one 24d H thrL throttle -50d', 'move thrR H thrR one 24d H thrR throttle -50d', 'move trimW T 0 0 .024 trim', 'curve flsel flapstep 0 -1 1 1 2 1', 'move gearU T 0 .0032 0 gearlv', 'move gearD T 0 -.0032 0 gearlv', 'move flapU T 0 .0032 0 flsel', 'move flapD T 0 -.0032 0 flsel', 'move mag H mag engoff -40d', 'move stick R 0 -.42 -.72 1 0 0 sticky 12d R 0 -.42 -.72 0 0 1 stickx -13d', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal')
cockpit = out
# ---------------------------------------------------------------- what is seen through the canopy from outside: frames, seat, floor, consoles, hood. All of it lies a few millimetres behind the surfaces of the cockpit, so the pilot never sees it
O1, O2 = [], []
def frame(z, a, b, r0, r1, n=20): lo(O2, [[(p[0] + v * q[0], p[1] + v * q[1], bend(z, p[1] + v * q[1]) + u) for u, v in rrect(a, b, r0, r1, .004, 1)] for p, q in bow(z, n)], 60, 1, crease=.6)
frame(-1.10, -.032, .058, -.008, .0150); frame(CR, -.032, .038, -.008, .0150); frame(CT, -.017, .013, -.008, .0115, 8)
lo(O1, sweep(TOP, rrect(-.0145, .0145, -.010, .0100, .004, 1), (0, 1, 0)), 60, 1, crease=.6)
lo(O2, [[pane(xp(q) + a, q, d) for a, d in rrect(-.0185, .0185, -.0135, .020, .005, 1)] for q in (.02, .72)], 60, 1, crease=.6)
lo(O2, [[(AR(z)[0] + a * k_, AR(z)[1] + b * k_ - .012 * (1 - k_), z) for a, b in ((-.003, .015), (.012, .016), (.022, .012), (.026, -.028))] for z, k_ in ((-1.19, .50), (-1.165, .80), (-1.13, 1), (-1.0, 1), (-.8, 1), (-.6, 1), (-.4, 1), (-.15, 1), (.05, 1), (.16, 1), (.22, .92), (.28, .70), (.34, .35), (.39, .05))], 60, crease=.6, k=4) # frame along the sill: begins at the foot of the windscreen, sinks into the hull behind the rear bow
BK = .004; US = [0, .45, .75, .92, 1]; VS = [-1, -.92, -.75, -.4, 0, .4, .75, .92, 1]
lo(O2, [[(u * .216, ct_(u * .216, -.410 + v * .214) - BK, -.410 + v * .214) for u in US] for v in VS], 52, crease=.15); lo(O2, [[(bw(y) * u * .99, y, bf(bw(y) * u, y) + BK) for u in US] for y in [.235 + .318 * v for v in VS]], 64, crease=.15); lo(O2, [[(ph(u, v)[0] * .98, ph(u, v)[1], ph(u, v)[2] + BK) for u in US] for v in VS], 64, crease=.15)
lo(O2, [[(p[0] + .002 * (p[0] > 0), p[1] - .003, p[2] + .003) for p in r] for r in S_[::3]], L40, crease=.3); lo(O1, [ring2(.003, d) for d in (.0065, .0025)], 52, 1, 3, .6)
for q, up, wd in ((sb, lambda p: norm((0, .25 + .9 * sm(.07, -.022, p[1]), -1 + sm(.05, -.022, p[1]) * .95)), .040), (lb, lambda p: (0, 1, 0), .042)): lo(O2, sweep([add(p, mul(up(p), -.0034)) for p in q], [(-wd / 2, 0), (-wd / 2, .0012), (wd / 2, .0012), (wd / 2, 0)], [up(p) for p in q]), 81, crease=.9, k=4) # belts
lo(O2, [[(0, flo(z) - .006, z), (.16, flo(z) - .006, z), (.34 if z > -1.0 else .52, flo(z) - .006, z)] for z in (.33, -.86, -1.0, -1.12, -1.32)], 52)
for m, zs_ in ((1, (-1.0, -.6, -.2, .09)), (-1, (-1.0, -.6, -.2, .09))): lo(O1, [[(m * (p[0] + .004 * (p[0] < .35)), p[1] - .005, p[2]) for p in r] for r in cons(zs_, [CS[i] for i in (0, 2, 5, 7, 8)])], L40, crease=.5) # consoles
lo(O2, [[add(p, (0, -.003 if z < -1.2 else -.006, 0)) for p in deck(z)[:-2]] for z in (-1.70, -1.62, -1.54, -1.46, -1.38, -1.31, -1.26, -1.22, -1.18, -1.14, -1.10, -1.06)], 3, crease=.3)
bc = mm(1150, 700); lo(O1, [[P.at(bc[0] + (x - bc[0]) * .99, bc[1] + (y - bc[1]) * .99, -h) for x, y in O] for h in (9, 14)], 3, 1, 1, .6)
for x, y, r in [(x, y, r - 2) for x, y, r in G1 + G2]: tu(O1, [P.at(x, y, -9), P.at(x, y, -4), P.at(x, y, -3.5)], [r / 1000, r / 1000, r / 1150], 3, 20)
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
move nd R .185 -.56 0 0 0 1 swing -88d
move ng ! swing .999 T 0 1 0 comp0 R 0 -.24 -3.42 1 0 0 swing -92d R 0 0 -3.50 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -.24 -3.42 1 0 0 swing -92d R 0 0 -3.50 0 1 0 steer -1 R 0 -1.42 -3.50 1 0 0 wheel0 -1
'''
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + '\n[gauges]                # instrument panel in millimetres\n' + '\n'.join(g) + '\n\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
