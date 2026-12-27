#!/usr/bin/env python3
"""Writes flugzeuge/ef2000.flugzeug, the Eurofighter Typhoon as it is built today (single seat, Tranche 4): python3 tools/shape_ef2000.py flugzeuge/ef2000.flugzeug
Published figures: length 15.96 m, span 10.95 m, height 5.28 m, wing 51.2 m2 with 53 degrees of sweep, foreplanes 2.4 m2, two EJ200 with 60 kN each, 90 kN with reheat.
The outline between these figures is drawn by eye. German colours without the badge of a squadron. Missiles are dummies."""
import math, sys
from plane_kit import *
from outside_parts import *
D = math.pi / 180; out = []
def w(*l):
    for x in l: out.extend(x if isinstance(x, list) else [x])
def both(*l): w('both', *l); w('end')
# ---------------------------------------------------------------- hull: round nose, broad flat body around the two engines, spine behind the canopy
OP = Opening(-6.50, -4.30, .43, 5)
hull = Hull([(-9.55, .006, -.015, -.035, -.025, 2, 2), (-9.44, .058, .036, -.086, -.025, 2, 2), (-9.10, .178, .148, -.206, -.03, 2, 2), (-8.40, .335, .295, -.350, -.03, 2, 2), (-7.70, .450, .415, -.445, -.02, 2, 2), (-7.00, .530, .510, -.495, 0, 2, 2), (-6.40, .582, .580, -.515, .02, 2.1, 2.1),
  (-5.60, .620, .610, -.520, .04, 2.2, 2.2), (-4.80, .670, .650, -.530, .05, 2.2, 2.3), (-4.20, .715, .780, -.545, .05, 2.1, 2.4), (-3.60, .770, .935, -.570, .04, 1.95, 2.5), (-2.80, .860, .955, -.660, 0, 1.8, 2.8), (-1.80, .960, .930, -.860, -.10, 1.7, 3.3), (-.50, 1.02, .885, -.935, -.14, 1.65, 3.8),
  (1.00, 1.03, .820, -.915, -.14, 1.65, 3.8), (2.50, 1.01, .720, -.850, -.13, 1.7, 3.6), (3.80, .97, .610, -.745, -.12, 1.8, 3.3), (4.80, .925, .500, -.635, -.11, 2.0, 3.0), (5.60, .875, .360, -.555, -.11, 2.6, 2.8)], [OP])
def surf(z, x, g=.0): # height of the upper skin at this distance from the middle
    lo, hi = 0.0, math.pi / 2
    for _ in range(40):
        m = (lo + hi) / 2
        if hull.point(z, m, g)[0] < x: lo = m
        else: hi = m
    return hull.point(z, lo, g)[1]
def low(z, x, g=.0):
    lo, hi = math.pi / 2, math.pi
    for _ in range(40):
        m = (lo + hi) / 2
        if hull.point(z, m, g)[0] > x: lo = m
        else: hi = m
    return hull.point(z, lo, g)[1]
w('part body', hull.skin(60, .14))
EX, EY = .465, -.115
TAILO = [(x, y) for x, y, _ in hull.ring(5.6, n=132)]
def bay(z, r, k): p = rim([(x * k, -.11 + (y + .11) * k) for x, y in TAILO], EX, EY, r, z, side=0); return p if r > 1 else [(EX + (x - EX) * q, EY + (y - EY) * q, z) for x, y, z in p for q in (max(1, .413 / math.hypot(x - EX, y - EY)),)] # opening around a nozzle, or the outline of the hull (k: share of its size) where that is closer
both(loft([bay(5.595, 9, .994), bay(5.622, 9, .985), bay(5.625, 9, .975), bay(5.618, .452, .968), bay(5.60, .447, .960), bay(5.572, .440, .955)], 85, crease=.7)) # end of the hull, a gap around each nozzle
# fairing between the nozzles with the brake parachute below the fin, cooling intake in front of the fin
def egg(cx, cy, rx, ry, z, n=20): return [(cx + math.cos(i / n * 2 * math.pi) * rx, cy + math.sin(i / n * 2 * math.pi) * ry, z) for i in range(n)]
w(loft([egg(0, y, rx, ry, z) for z, y, rx, ry in ((4.2, .42, .10, .12), (4.9, .40, .17, .17), (5.6, .34, .18, .17), (6.10, .32, .15, .14), (6.30, .32, .118, .108), (6.335, .32, .106, .097), (6.350, .32, .085, .077), (6.356, .32, .045, .040))], 60, crease=.5, caps=2))
w(loft([egg(0, y, rx, ry, z) for z, y, rx, ry in ((1.34, .885, .080, .080), (1.8, .885, .085, .095), (2.5, .83, .07, .10), (3.2, .74, .03, .06))], 60, crease=.5), loft([egg(0, .885, .066, .066, 1.342), egg(0, .885, .05, .05, 1.6)], 3, caps=2))
# ---------------------------------------------------------------- intake below the cockpit: two mouths side by side, the lower lip bent like a smile
NW, NZ0, NZ1 = .17, -4.42, -3.30 # opening for the nose wheel: half width, from, to
UT = [.90, .73, .55, .37, .18, 0, -.18, -.37, -.55, -.73, -.90]
def mouth(z, hw, top, bot, bend, bow, k=0.0, r=.05, d=0.0): # closed ring from the right lower corner over the top to the left and back below: upper edge follows the belly, lower edge turns up at the sides, corners of radius r; d: that much smaller all round
    hw, top, bot = hw - d, top - d, bot + d; ru, h = r / hw, top + bend - bot - bow; rv = min(r / h, .45); uv = []
    for cx, cy, q in ((1 - ru, rv, 270), (1 - ru, 1 - rv, 0)): uv += [(cx + ru * math.cos((q + 30 * i) * D), cy + rv * math.sin((q + 30 * i) * D)) for i in range(4)]
    right = uv; uv = right + [(u * (1 - ru), 1) for u in UT] + [(-u, v) for u, v in reversed(right)] + [(-u * (1 - ru), 0) for u in (.88, .70, .50, .32)] + [(-NW / hw, 0), (0, 0), (NW / hw, 0)] + [(u * (1 - ru), 0) for u in (.32, .50, .70, .88)]
    return [(hw * u, lerp(bot + bow * abs(u) ** 2.6, top + bend * u * u, v), z + k * (1 - .25 * u * u) * v) for u, v in uv]
RAKE = -.42
MR = [(-4.62, .985, -.565, -1.130, .30, .36, RAKE, .05), (-4.56, 1.005, -.545, -1.150, .31, .37, RAKE, .055), (-4.30, 1.015, -.53, -1.165, .32, .36, -.20, .06), (-3.70, 1.02, -.50, -1.160, .35, .33, 0, .08), (-2.90, 1.02, -.40, -1.115, .32, .28, 0, .10), (-2.00, 1.02, -.30, -1.035, .20, .20, 0, .13), (-1.00, 1.01, -.30, -.960, .12, .14, 0, .15), (.2, .99, -.35, -.900, .10, .12, 0, .15)]
def mr(z, d=0.0, dz=0.0): # the outline at any z
    i = max(0, min(len(MR) - 2, sum(z >= q[0] for q in MR) - 1)); a, b = MR[i], MR[i + 1]; t = clamp((z - a[0]) / (b[0] - a[0]), 0, 1); q = mix(a, b, t); return mouth(z + dz, *q[1:], d)
NC = len(mr(-4)); CI = NC - 6 # index of the point below in the middle
w(loft([mr(-4.62, .012), mr(-4.62, .004, .008), mr(-4.62, 0, .03), mr(-4.56), mr(NZ0)], 60, crease=.5), loft([mr(z)[CI + 1:] + mr(z)[:CI] for z in (NZ0, -4.30, -4.0, -3.70, NZ1)], 60, closed=False, crease=.5), loft([mr(z) for z in (NZ1, -2.90, -2.00, -1.00, .2)], 60, crease=.5))
# the lip and the two ducts: they bend upwards, so that one sees no engine but a floor that rises into the dark
DU = [(-4.62, 0, .012), (-4.62, .008, .021), (-4.62, .035, .027), (-4.50, 0, .030)]
def duct(z, hw, top, bot, bend, bow, r): return mouth(z, hw, top, bot, bend, bow, 0, r)
w(loft([mr(z, d, dz) for z, dz, d in DU] + [mouth(-4.2, .960, -.588, -1.110, .27, .33, -.13, .08), duct(-3.8, .93, -.600, -1.075, .22, .27, .11), duct(-3.4, .90, -.615, -1.000, .17, .22, .13), duct(-3.0, .87, -.655, -.905, .12, .15, .11), duct(-2.6, .84, -.710, -.815, .08, .09, .05)], 76, crease=.4, caps=2))
def wall(y, z0, k): # plan of the wall between the ducts: thin in front, then around the well of the nose wheel; z0 front edge, k: how blunt
    b = -4.44; r = [(.010, z0), (.020, z0 + .008), (.026, z0 + .025), (.034, z0 + .07)] + [(lerp(.034, .190, t * t * (3 - 2 * t)), lerp(z0 + .07, b, t)) for t in (.3, .5, .7, .85, 1)] + [(.192, -3.9), (.190, -3.25), (.12, -2.7), (.10, -2.55)]
    return [(x, max(y, mr(z)[CI][1] + .010), z) for x, z in r] + [(-x, max(y, mr(z)[CI][1] + .010), z) for x, z in reversed(r)]
w(loft([wall(lerp(-1.128, -.578, t), lerp(-4.60, -5.02, t), 1) for t in (0, .25, .5, .75, 1)], 76, crease=.5))
for z in (-4.275, -4.10): # joint of the lower lip, which can droop
    a = [(x, y - .0015 * (1 - abs(x) ** 3), z) for x, y, _ in mr(z)]; q = [i % NC for i in range(CI - 9, CI + 11)]; q = [i for i in q if abs(a[i][0]) > NW - .001] if z > NZ0 else q
    for t in (1, -1): w(loft([[(x * 1.001, y, z + dz) for x, y, _ in [a[i] for i in q if a[i][0] * t > 0]] for dz in (0, .009)], 83, closed=False))
def wedge(z, wd): return [(wd * u, low(z, wd * abs(u), -.03), z) for u in (-1, -.5, 0, .5, 1)] + [(wd * u * .97, (lambda v: -.556 + .31 * v * v)(wd * u / .985), z) for u in (1, .5, 0, -.5, -1)]
w(loft([wedge(z, wd) for z, wd in ((-4.97, .012), (-4.88, .10), (-4.75, .21), (-4.55, .33), (-4.3, .42), (-3.7, .48))], 60, caps=3, crease=.7)) # diverter that keeps the slow air of the hull out
# well of the nose wheel
def nbox(z, i=.006): y = mr(z)[CI][1]; return [(NW - i, mr(z)[CI + 1][1] + .001, z), (NW - i, -.640, z), (-NW + i, -.640, z), (-NW + i, mr(z)[CI - 1][1] + .001, z)]
w(loft([nbox(z) for z in (NZ0 + .006, -4.0, -3.7, NZ1 - .006)], 81, closed=False, crease=.7), quad(*nbox(NZ0 + .006), 81), quad(*nbox(NZ1 - .006), 81))
for z in (-4.12, -3.88, -3.64, -3.42): q = nbox(z, .016); w(bar(q[1], q[2], (.024, .020), (.024, .020), (0, 0, 1), 81), *[bar(add(q[a], (0, .03, 0)), q[b], (.024, .020), (.024, .020), (0, 0, 1), 81) for a, b in ((0, 1), (3, 2))])
# ---------------------------------------------------------------- wing: cropped delta, own lofts because slats and flaperons have the same depth along the whole span
LE = lambda x: -3.70 + abs(x) * 1.327; TE = 4.55; C = lambda x: TE - LE(x); Y = lambda x: -.32 - .012 * max(0, abs(x) - 1); T = lambda x: lerp(.052, .036, abs(x) / 5.4)
def thick(t, u): return 5 * t * (.2969 * math.sqrt(max(u, 0)) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4)
def sheet(xs, z0, z1, mat, grow=0.0, n=9, nose=0.0): # piece of the wing between two lines z0(x) and z1(x), a closed box
    rs = []
    for x in xs:
        a, b = z0(x), z1(x); c = C(x); up = []; dn = []
        for i in range(n):
            k = i / (n - 1); k = k * k if a <= LE(x) + 1e-6 else k; z = lerp(a, b, k); u = clamp((z - LE(x)) / c, 0, 1); h = thick(T(x), u) * c + grow; h = h * (min(1, .35 + k * 6) if nose else 1); up.append((x, Y(x) + h, z)); dn.append((x, Y(x) - h, z))
        rs.append(up + dn[::-1])
    return loft(rs, mat, caps=3, crease=.5)
span = lambda a, b, n: [lerp(a, b, i / n) for i in range(n + 1)]
SLAT = lambda x: .34 - .030 * abs(x); HF = 3.72 # depth of the slats, hinge line of the flaperons
for s in (-1, 1): w(sheet([s * x for x in span(.45, 5.34, 14)], LE, lambda x: HF, 60, n=16), sheet([s * x for x in (.85, 1.13)], lambda x: HF, lambda x: TE, 60), sheet([s * x for x in (5.22, 5.34)], lambda x: HF, lambda x: TE, 60))
for s in (-1, 1): # pods on the wing tips: warning and jamming, two rods at the port one trail the decoy
    w(['lathe 60 seg=20 at=%s,%s,0' % (f(5.42 * s), f(Y(5.4)))] + [nums(z, r) for z, r in ((2.62, .004), (2.68, .034), (2.85, .068), (3.15, .098), (3.55, .112), (4.70, .112), (5.05, .098), (5.28, .070))], ['lathe 3 seg=16 caps=2 at=%s,%s,0' % (f(5.42 * s), f(Y(5.4)))] + [nums(5.28, .070), nums(5.29, .02)])
    w(tube([(5.53 * s, Y(5.4), 3.55), (5.545 * s, Y(5.4), 3.72)], .020, 12 if s < 0 else 13, 8))
for s in (-1, 1): # strakes on the hull behind the foreplanes, trunnions of the flaperons
    w(slab((.70 * s, .16, -4.05), (1.03 * s, .13, -3.10), (1.03 * s, .13, -2.86), (.76 * s, .16, -2.80), .02 * s, 60))
    for x in (2.05, 3.35, 4.62): w(loft([egg(x * s, Y(x) - thick(T(x), (z - LE(x)) / C(x)) * C(x) - .01, rx, ry, z, 12) for z, rx, ry in ((3.0, .008, .01), (3.3, .035, .055), (3.8, .042, .075), (4.3, .034, .05), (4.78, .006, .008))], 60, crease=.5))
# ---------------------------------------------------------------- fin with one large rudder
fin = [(.45, 1.38, 3.98, .050), (3.12, 4.80, 1.40, .040)]
w('# height, x, leading edge, chord, thickness, camber, twist', 'fin F', *[nums(y, 0, z, c, t, 0, 0) for y, z, c, t in fin], 'skin F .45 .86 2 0 1 60', 'skin F .86 2.86 8 0 .77 60', 'skin F 2.86 3.12 1 0 1 60', 'foils 60 0 1 upright=1', nums(0, 3.12, 4.80, 1.40, .040), nums(0, 3.17, 4.90, 1.27, .034), nums(0, 3.205, 5.06, 1.05, .024))
w('hinge rud F .86 2.86 .775', loft([egg(0, 2.98, .040, .050, 6.10, 10), egg(0, 2.98, .040, .050, 6.33, 10)], 60, caps=2, crease=.6), tube([(0, 2.98, 6.33), (0, 2.98, 6.36)], .024, 14, 10))
# ---------------------------------------------------------------- canopy in one piece behind a wrapped windscreen
exec(open(__file__.replace('shape_ef2000.py', 'interior_ef2000.py'), encoding='utf-8').read()) # also tub, seat and glareshield
# infrared sensor on the port side in front of the windscreen, probes on the nose, aerials
w(loft([egg(-.22, .455, .10, .10, -7.34, 16), egg(-.22, .465, .115, .115, -7.14, 16), egg(-.23, .48, .10, .10, -6.74, 16), egg(-.24, .50, .04, .04, -6.42, 16)], 60, crease=.5), loft([egg(-.22, .455, .10 * math.cos(a * D), .10 * math.cos(a * D), -7.34 - .10 * math.sin(a * D), 16) for a in (0, 25, 50, 75, 89)], 3, crease=.2, caps=2))
for s in (-1, 1): w(tube([(.27 * s, -.16, -8.10), (.33 * s, -.17, -8.14), (.335 * s, -.17, -8.32)], [.016, .012, .006], 4, 8))
w(slab((0, .93, -2.9), (0, 1.13, -2.72), (0, 1.13, -2.60), (0, .93, -2.52), .012, 60), slab((0, -1.0, -.4), (0, -1.15, -.25), (0, -1.15, -.12), (0, -1.0, 0), .012, 60))
# ---------------------------------------------------------------- engines: petals of the nozzle narrow and wide, the inside glows
PN = 20
both('part noz%', lathe([(5.578, .413), (5.576, .3945)], 86, EX, EY, 60), lathe([(5.606, .408), (5.612, .4255), (5.665, .426), (5.670, .4295), (5.715, .4290), (5.722, .425), (5.722, .398)], 72, EX, EY, 60, crease=.6), # ring that carries the petals
  lathe([(5.722, .3985), (5.45, .392), (5.10, .384), (4.75, .378)], 77, EX, EY, 60), lathe([(4.75, .378), (4.40, .372), (3.95, .366), (3.95, .02)], 86, EX, EY, 48, 2, .5), # pipe of the reheat
  *[lathe([(4.335, r - .018), (4.262, r - .003), (4.262, r + .003), (4.335, r + .018)], 73, EX, EY, 40, crease=.6) for r in (.155, .275)], *[vane(EX, EY, (i + .5) * 2 * math.pi / 10, .10, .368, 4.225, 4.300, .016, 73) for i in range(10)], # flame holders: two rings and ten arms
  lathe([(3.96, .190), (4.10, .172), (4.25, .135), (4.38, .085), (4.46, .040), (4.485, .008)], 73, EX, EY, 32, 2), *[vane(EX, EY, i * 2 * math.pi / 16, .170, .368, 3.99, 4.10, .014, 73) for i in range(16)]) # cone and vanes behind the turbine
def petals(r1, r2, n=PN): # outer petals that lie over seals, inside the narrowest place and the petals behind it
    o = []; q = lambda a, r, z: (EX + math.cos(a) * r, EY + math.sin(a) * r, z); da = math.pi / n; L = ((5.700, 0, .93), (5.80, .22, .93), (5.93, .55, .92), (6.06, .85, .90), (6.135, .99, .86), (6.150, 1.02, .78)); R = lambda t: lerp(.4185, r1, t)
    for i in range(n):
        a = (i + .5) * 2 * da
        o += loft([[q(a - da * k, R(t) - .001, z), q(a - da * k * .8, R(t) + .004, z), q(a, R(t) + .0055, z), q(a + da * k * .8, R(t) + .004, z), q(a + da * k, R(t) - .001, z), q(a + da * k * .97, R(t) - .008, z), q(a, R(t) - .008, z), q(a - da * k * .97, R(t) - .008, z)] for z, t, k in L], 72, caps=2, crease=.75)
        o += loft([[q(a + da + b * da, R(t) + g, z) for b, g in ((-.34, -.0095), (0, -.0075), (.34, -.0095), (.34, -.0150), (-.34, -.0150))] for z, t, _ in L[:-1:2] + (L[-2],)], 72, caps=2, crease=.75)
    ring = lambda z, r, g: [q((i + b) * 2 * da, r - (0 if b else g), z) for i in range(n) for b in (0, .16, .5, .84)]
    return o + loft([ring(6.142, r1 - .0085, .002), ring(6.138, r1 - .017, .004), ring(6.06, lerp(r1 - .017, r2, .38), .006), ring(5.94, r2 + .004, .006), ring(5.915, r2, .004), ring(5.885, r2 + .010, .004), ring(5.80, lerp(r2, .396, .55), .003), ring(5.735, .394, .002), ring(5.715, .396, 0)], 77, crease=.5)
both('part nzc%', petals(.318, .262)); both('part nzo%', petals(.392, .345))
both('part flm%', *[['lathe 65 seg=28 at=%s,%s,0' % (f(EX), f(EY))] + [nums(5.0 + 5.2 * t, .34 * k * r) for t, r in ((0, .95), (.17, 1.0), (.30, 1.02), (.45, .93), (.62, .74), (.78, .50), (.90, .27), (1, .04))] for k in (1.0, .72, .42)])
# ---------------------------------------------------------------- moving surfaces
CY = lambda x: .245 - (abs(x) - .60) * math.tan(12 * D)
both('part can%', 'foils 60 0 1', nums(.585, CY(.585), -5.99, 1.33, .050), nums(.70, CY(.70), -5.84, 1.27, .050), nums(1.94, CY(1.94), -4.19, .56, .042), nums(2.00, CY(2.00), -4.05, .43, .034), nums(2.025, CY(2.025), -3.93, .27, .024))
for s, n in ((-1, 'L'), (1, 'R')):
    xs = lambda a, b, k: [s * x for x in span(a, b, k)]
    w('part fi' + n, sheet(xs(1.15, 3.12, 6), lambda x: HF + .012, lambda x: TE + .02, 60, nose=1), 'part fo' + n, sheet(xs(3.15, 5.20, 6), lambda x: HF + .012, lambda x: TE + .02, 60, nose=1), 'part sl' + n, sheet(xs(1.42, 3.30, 5), LE, lambda x: LE(x) + SLAT(x), 60, .004), sheet(xs(3.33, 5.20, 5), LE, lambda x: LE(x) + SLAT(x), 60, .004))
w('part rud', 'skin F .87 2.85 7 .765 1 60 nose=.05')
w('part body'); both(tube([(.60, .240, -5.02), (.690, .2215, -5.02), (.697, .2200, -5.02)], [.075, .075, .066], 60, 28)) # bearing of the foreplane
AB = [(-2.98, .30), (-2.9, .36), (-2.2, .38), (-1.42, .38), (-1.34, .30)]
top = lambda g: [[(x, surf(z, abs(x), g) if abs(x) > 1e-6 else hull.at(z)[1] + g, z) for x in [hw * k / 5 for k in range(-5, 6)]] for z, hw in AB]
w('part abr', loft(top(.010), 60, closed=False, crease=.4), loft(top(-.03), 31, closed=False, crease=.4)); w('part abh', loft(top(.004), 3, closed=False)); w(tube([(0, .93, -1.9), (0, 1.30, -1.62)], .035, 4, 10))
# ---------------------------------------------------------------- undercarriage: main legs fold inwards below the wing root, the nose leg folds back between the ducts
SX0, SX1, SZ0, SZ1 = .95, 1.60, .60, 1.10 # place of the leg below the wing
def wy(x, z, side): c = C(x); return Y(x) + side * thick(T(x), clamp((z - LE(x)) / c, 0, 1)) * c
GP = (1.50, -.42, .85) # hinge of the main leg, which leans outwards
ln = lambda a, dx=0, dz=0: (1.50 + .1065 * a + dx, -.42 - a, .85 + dz)
def leaf(x, z): return turnback((x, wy(x, z, -1), z), GP, -92)
both('part mg%', turned([(-.19, .040), (-.185, .048), (.185, .048), (.19, .040)], 82, GP, 0, 16), tube([ln(a) for a in (-.05, -.04, .05, .06, .30, .305, .345, .35, .60, .608, .690, .70)], [.060, .078, .078, .066, .066, .073, .073, .066, .066, .076, .076, .058], 82, 24), tube([ln(a) for a in (.66, 1.09)], .046, 80, 24),
  tube([ln(a) for a in (1.06, 1.068, 1.16, 1.18, 1.30, 1.315)], [.046, .060, .062, .066, .066, .052], 82, 22), turned([(-.06, .040), (-.05, .052), (.10, .052), (.105, .040), (.215, .036), (.22, .030)], 82, (1.635, -1.67, .85), 0, 18), # leg, piston, axle
  scissors(ln(.635, 0, .070), ln(1.12, 0, .062), (0, 0, .15), .080, th=.014), tube([ln(.32, -.04), (1.26, -.60, .85), (1.02, -.44, .83)], [.030, .030, .028], 82, 12), tube([ln(.32, -.12, 0), (1.26, -.60, .85), (1.16, -.535, .842)], .038, 82, 12), # links, brace into the wing
  tube([ln(.05, -.02, -.085), ln(.35, -.02, -.090), ln(.64, -.02, -.095), ln(.80, -.03, -.125), ln(.98, -.03, -.120), ln(1.12, -.02, -.085), ln(1.25, .06, -.075)], .009, 83, 8), tube([ln(.10, .03, -.080), ln(.62, .03, -.090), ln(.82, .03, -.110), ln(1.10, .02, -.080)], .006, 83, 6), *[tube([ln(a), ln(a, -.02, -.100)], .012, 82, 6) for a in (.20, .50)], # hoses
  *[tube([ln(a), (1.550 + .030 * (a > .3), -.42 - a + .01, .85)], .014, 82, 8) for a in (.14, .42)],
  'part md%', door([[leaf(x, z) for z in (SZ0 + .004, .76, .94, SZ1 - .004)] for x in (.955, 1.10, 1.25, 1.40, 1.594)], .020, lambda p: (-1, 0, 0), ribs=4), 'part mw%', wheel((1.80, -1.67, .85), .38, .245, 52, .60))
BL = lambda x, z, d: (x, low(z, x) - d, z); BX, BZ = (.10, .30, .52, .72, .86), (.38, .62, .85, 1.08, 1.32)
both('part wd%', door([[BL(x, z, .008) for x in BX] for z in BZ], .020, lambda p: (-.10, 1, 0), ribs=4), 'part well%', loft([[BL(x, clamp(z, .39, 1.31), .002) for x in (.106, .30, .52, .72, .855)] for z in BZ], 3, closed=False), loft([[(x, wy(x, z, -1) - .003, z) for x in (.95, 1.15, 1.35, 1.57)] for z in (.70, .85, 1.02)], 3, closed=False))
w('part ng', turned([(-.155, .034), (-.150, .042), (.150, .042), (.155, .034)], 82, (0, -.92, -4.30), 0, 16), tube([(0, y, -4.30 + (y + .92) * .0909) for y in (-.88, -.89, -.97, -.98, -1.20, -1.205, -1.24, -1.245, -1.32, -1.328, -1.375, -1.382)], [.050, .066, .066, .054, .054, .061, .061, .054, .054, .062, .062, .046], 82, 22), tube([(0, -1.34, -4.338), (0, -1.545, -4.348)], .038, 80, 20), tube([(0, y, -4.35) for y in (-1.53, -1.536, -1.60, -1.61)], [.040, .052, .052, .040], 82, 20),
  scissors((0, -1.345, -4.285), (0, -1.57, -4.300), (0, 0, .085), .055, th=.011), tube([(0, -1.215, -4.29), (0, -1.10, -3.98), (0, -.96, -3.62)], [.026, .026, .022], 82, 12), tube([(.03, -.95, -4.355), (.03, -1.30, -4.390), (.034, -1.40, -4.425), (.034, -1.50, -4.420), (.03, -1.57, -4.392)], .007, 83, 8))
for s in (-1, 1): # two lamps on the leg, fork
    w(['lathe 82 seg=24 caps=1 at=%s,-1.25,0' % f(.10 * s)] + [nums(*q) for q in ((-4.352, .012), (-4.360, .030), (-4.385, .046), (-4.440, .050), (-4.446, .048), (-4.440, .044))], ['lathe 14 seg=24 caps=2 at=%s,-1.25,0' % f(.10 * s)] + [nums(*q) for q in ((-4.438, .0445), (-4.443, .036), (-4.446, .018))], tube([(.04 * s, -1.25, -4.335), (.10 * s, -1.25, -4.362)], .014, 82, 8))
    w(tube([(.01 * s, -1.575, -4.35), (.075 * s, -1.585, -4.35), (.112 * s, -1.605, -4.35), (.124 * s, -1.65, -4.35), (.124 * s, -1.74, -4.35), (.124 * s, -1.82, -4.35)], [.032, .031, .029, .026, .022, .025], 82, 14, 1.4), turned([(min(.095 * s, .142 * s), .020), (max(.095 * s, .142 * s), .020)], 82, (0, -1.79, -4.35), 0, 12))
w('part nw', wheel((0, -1.79, -4.35), .26, .19, 48, .60))
both('part nd%', door([[turnback((x, lerp(mr(z)[CI][1], mr(z)[CI + 1][1], x / NW) - .001, z), (.21, -1.15), -82) for x in (.002, .06, .12, NW - .001)] for z in (NZ0 + .001, -4.30, -4.0, -3.70, NZ1 - .001)], .016, lambda p: (-1, .1, 0), ribs=5)); w('part nwell', *[tube([(x, -.70, -4.40), (x * 1.05, -.68, -3.9), (x, -.70, -3.32)], .008, 83, 8) for x in (-.13, .13, .10)])
# ---------------------------------------------------------------- dummies: four Meteor half sunk into the belly, two IRIS-T outside; brake parachute
def missile(x, y, z, L, r, m, fins, ram=False):
    o = ['lathe %d seg=24 at=%s,%s,%s' % (m, f(x), f(y), f(z))] + [nums(*p) for p in ((0, .002), (.10, r * .42), (.26, r * .80), (.46, r), (L - .012, r * .97), (L, r * .88), (L + .001, r * .66), (L - .05, r * .50))] + ['lathe 3 seg=20 caps=2 at=%s,%s,%s' % (f(x), f(y), f(z)), nums(L - .052, r * .505), nums(L - .05, .004)]
    for z0, c, h, a0, k in fins:
        for i in range(4): a = (a0 + i * 90) * D; u = (math.cos(a), math.sin(a)); o += slab((x + u[0] * r * .8, y + u[1] * r * .8, z + z0), (x + u[0] * (r + h), y + u[1] * (r + h), z + z0 + c * k), (x + u[0] * (r + h), y + u[1] * (r + h), z + z0 + c), (x + u[0] * r * .8, y + u[1] * r * .8, z + z0 + c), .008, m)
    if ram:
        for a in (-150, -30): u = (math.cos(a * D), math.sin(a * D)); o += loft([egg(x + u[0] * (r + .02), y + u[1] * (r + .02), .045, .045, z + q, 10) for q in (1.55, 1.75, L - .1)], m, caps=3, crease=.5)
    return o
for s in (-1, 1):
    w('part body'); w(missile(.70 * s, -1.02, -3.95, 3.65, .089, 36, [(3.30, .30, .17, 45, .5)], True), missile(.62 * s, -.80, 1.55, 3.65, .089, 36, [(3.30, .30, .17, 45, .5)], True))
    yw = Y(4.5) - .05; pyl = lambda y, z0, z1, t: [(4.52 * s + a * t, y, lerp(z0, z1, b)) for b, a in ((0, 0), (.02, .22), (.08, .40), (.25, .5), (.6, .46), (.9, .22), (1, .05), (1, -.05), (.9, -.22), (.6, -.46), (.25, -.5), (.08, -.40), (.02, -.22))]
    w(loft([pyl(yw + .03, 2.62, 4.02, .060), pyl(yw - .16, 2.42, 4.10, .060)], 60, crease=.5), bar((4.52 * s, yw - .185, 2.10), (4.52 * s, yw - .185, 4.16), (.075, .056), (.075, .056), (1, 0, 0), 60), tube([(4.52 * s, yw - .185, 1.98), (4.52 * s, yw - .185, 2.03), (4.52 * s, yw - .185, 2.10)], [.006, .022, .034], 60, 14), missile(4.52 * s, yw - .285, 1.40, 2.94, .064, 36, [(2.62, .28, .16, 45, .45), (1.05, 1.15, .045, 45, .25)]))
CH = lambda z, r, n=24: [(math.cos(i / n * 2 * math.pi) * r * (1 if i % 2 else .94), .32 + math.sin(i / n * 2 * math.pi) * r * (1 if i % 2 else .94), z) for i in range(n)]
w('part chute', loft([CH(z, r) for z, r in ((17.0, 1.85), (17.4, 2.05), (18.0, 1.95), (18.5, 1.45), (18.75, .75), (18.8, .25))], 51, crease=.3))
for i in range(0, 24, 3): a = i / 24 * 2 * math.pi; w(tube([(0, .32, 6.3), (math.cos(a) * 1.85, .32 + math.sin(a) * 1.85, 17.0)], .006, 51, 4))
shape = out; out = []
# ---------------------------------------------------------------- cockpit
exec(open(__file__.replace('shape_ef2000.py', 'cockpit_ef2000.py'), encoding='utf-8').read())
cockpit = out
HEAD = open(__file__.replace('shape_ef2000.py', 'head_ef2000.txt'), encoding='utf-8').read()
hx = lambda x: nums(x, Y(x), HF)
MOVE = '''[move]
curve slat alpha 3 0 11 1
move body
move noz%s
both
move nzc%% ! ab .02
move nzo%% ? ab .02
move flm%% ? ab .02 S %s %s 5.0 .8 .8 .45 abinv
move can%% R 1 .03 -5.02 1 -.21 0 canard
move fi%% R 1.1 %s %s 1 -.012 0 elevon%% 1
move fo%% R 1.1 %s %s 1 -.012 0 elevon%% 1
move sl%% T 0 -.05 -.10 slat
move well%% ? stay .01
move wd%% R .10 -.955 0 0 0 1 doors -85d
move mg%% ! swing .999 T 0 1 0 comp%% R 1.50 -.42 .85 0 0 1 swing -92d
move md%% ! swing .999 T 0 1 0 comp%% R 1.50 -.42 .85 0 0 1 swing -92d
move mw%% ! swing .999 T 0 1 0 comp%% R 1.50 -.42 .85 0 0 1 swing -92d R 1.80 -1.67 .85 1 0 0 wheel%% -1
move nd%% R .21 -1.15 0 0 0 1 swing -82d
end
move rud H rud rud
move abh ? brake .01
move abr R 0 .94 -2.98 1 0 0 brake -48d
move nwell ? stay .01
move ng ! swing .999 T 0 1 0 comp0 R 0 -.92 -4.30 1 0 0 swing -95d R 0 0 -4.35 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -.92 -4.30 1 0 0 swing -95d R 0 0 -4.35 0 1 0 steer -1 R 0 -1.79 -4.35 1 0 0 wheel0 -1
move chute ? rev .02 S 0 .32 6.3 .1 .1 .3 revinv
''' % ('%', f(EX), f(EY), f(Y(1.1)), f(HF), f(Y(1.1)), f(HF))
MOVE = MOVE.replace('move noz%\nboth\n', 'both\nmove noz%\n')
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + '\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
