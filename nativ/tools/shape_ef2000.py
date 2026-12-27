#!/usr/bin/env python3
"""Writes flugzeuge/ef2000.flugzeug, the Eurofighter Typhoon as it is built today (single seat, Tranche 4): python3 tools/shape_ef2000.py flugzeuge/ef2000.flugzeug
Published figures: length 15.96 m, span 10.95 m, height 5.28 m, wing 51.2 m2 with 53 degrees of sweep, foreplanes 2.4 m2, two EJ200 with 60 kN each, 90 kN with reheat.
The outline between these figures is drawn by eye. German colours without the badge of a squadron. Missiles are dummies."""
import math, sys
from plane_kit import *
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
w(loft([hull.ring(5.6), [(x * .97, -.11 + (y + .11) * .97, 5.63) for x, y, _ in hull.ring(5.6)]], 37, caps=2, crease=.7))
# fairing between the nozzles with the brake parachute below the fin, cooling intake in front of the fin
def egg(cx, cy, rx, ry, z, n=20): return [(cx + math.cos(i / n * 2 * math.pi) * rx, cy + math.sin(i / n * 2 * math.pi) * ry, z) for i in range(n)]
w(loft([egg(0, y, rx, ry, z) for z, y, rx, ry in ((4.2, .42, .10, .12), (4.9, .40, .17, .17), (5.6, .34, .18, .17), (6.10, .32, .15, .14), (6.34, .32, .11, .10))], 60, crease=.5, caps=2))
w(loft([egg(0, y, rx, ry, z) for z, y, rx, ry in ((1.34, .885, .080, .080), (1.8, .885, .085, .095), (2.5, .83, .07, .10), (3.2, .74, .03, .06))], 60, crease=.5), loft([egg(0, .885, .066, .066, 1.342), egg(0, .885, .05, .05, 1.6)], 3, caps=2))
# ---------------------------------------------------------------- intake below the cockpit: two mouths side by side, the lower lip bent like a smile
def mouth(z, hw, top, bot, bend, bow, k=0.0, n=13): # closed ring: upper edge follows the belly, lower edge turns up at the sides
    e = [-1 + 2 * i / (n - 1) for i in range(n)]; up = [(hw * x, top + bend * x * x, z + k * (1 - .25 * x * x)) for x in e]; dn = [(hw * x * (1 if abs(x) < 1 else .985), bot + bow * abs(x) ** 2.6, z) for x in reversed(e)]
    return up + dn
RAKE = -.42
outer = [mouth(-4.62, .985, -.565, -1.130, .30, .36, RAKE), mouth(-4.56, 1.005, -.545, -1.150, .31, .37, RAKE), mouth(-4.30, 1.015, -.53, -1.165, .32, .36, -.20), mouth(-3.70, 1.02, -.50, -1.160, .35, .33, 0), mouth(-2.90, 1.02, -.40, -1.115, .32, .28, 0), mouth(-2.00, 1.02, -.30, -1.035, .20, .20, 0), mouth(-1.00, 1.01, -.30, -.960, .12, .14, 0), mouth(.2, .99, -.35, -.900, .10, .12, 0)]
w(loft(outer, 60, crease=.5))
inner = [mouth(-4.62, .985, -.565, -1.130, .30, .36, RAKE), mouth(-4.55, .955, -.590, -1.105, .29, .35, RAKE), mouth(-4.1, .94, -.600, -1.095, .28, .33, -.1), mouth(-3.2, .90, -.560, -1.05, .22, .26)]
w(loft(inner[:3], 76, crease=.5), loft(inner[2:], 3, crease=.5, caps=2))
w(slab((0, -.56, -5.06), (0, -1.12, -4.64), (0, -1.07, -3.3), (0, -.57, -3.3), .018, 60), slab((.0, -.56, -5.06), (.0, -1.12, -4.64), (.0, -1.07, -3.3), (.0, -.57, -3.3), -.018, 60))
w(loft([[(x, y, z) for x, y in ((-.30, low(z, .30, -.03)), (-.24, t), (.24, t), (.30, low(z, .30, -.03)))] for z, t in ((-5.02, -.565), (-4.5, -.56), (-3.6, -.54))], 60, caps=3, crease=.7)) # diverter that keeps the slow air of the hull out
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
for s in (-1, 1): w(sheet([s * x for x in span(.45, 5.34, 14)], LE, lambda x: HF, 60, n=16), sheet([s * x for x in (.45, 1.13)], lambda x: HF, lambda x: TE, 60), sheet([s * x for x in (5.22, 5.34)], lambda x: HF, lambda x: TE, 60))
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
def arch(z, hw, yt, yb=None, n=18, e=.80, k=.78):
    yb = surf(z, hw) if yb is None else yb; r = []
    for i in range(n + 1): a = math.pi * (i / n - .5); s, c = math.sin(a), math.cos(a); r.append((math.copysign(abs(s) ** e, s) * hw, yb + (yt - yb) * abs(c) ** k if abs(c) > 1e-9 else yb, z))
    return r
W = [arch(-7.08, .10, .515), arch(-6.96, .250, .620), arch(-6.72, .360, .815), arch(-6.44, .428, 1.000), arch(-6.14, .466, 1.150), arch(-5.90, .482, 1.232)]
K = [W[-1], arch(-5.60, .492, 1.300), arch(-5.20, .494, 1.340), arch(-4.80, .484, 1.335), arch(-4.40, .452, 1.282), arch(-4.00, .390, 1.190), arch(-3.65, .28, 1.080), arch(-3.38, .11, .965)]
w(loft(W, 61, closed=False), loft(K, 61, closed=False)); fr = lambda p, r, m=60: tube(p, r, m, 6)
w(fr(W[-1], .017, 3), fr([r[0] for r in W + K[1:]], .020), fr([r[-1] for r in W + K[1:]], .020), fr(W[0], .014), fr(arch(-4.28, .430, 1.245), .016, 3), fr(K[-1], .014))
# infrared sensor on the port side in front of the windscreen, probes on the nose, aerials
w(loft([egg(-.22, .455, .10, .10, -7.34, 16), egg(-.22, .465, .115, .115, -7.14, 16), egg(-.23, .48, .10, .10, -6.74, 16), egg(-.24, .50, .04, .04, -6.42, 16)], 60, crease=.5), loft([egg(-.22, .455, .10 * math.cos(a * D), .10 * math.cos(a * D), -7.34 - .10 * math.sin(a * D), 16) for a in (0, 25, 50, 75, 89)], 3, crease=.2, caps=2))
for s in (-1, 1): w(tube([(.27 * s, -.16, -8.10), (.33 * s, -.17, -8.14), (.335 * s, -.17, -8.32)], [.016, .012, .006], 4, 8))
w(slab((0, .93, -2.9), (0, 1.13, -2.72), (0, 1.13, -2.60), (0, .93, -2.52), .012, 60), slab((0, -1.0, -.4), (0, -1.15, -.25), (0, -1.15, -.12), (0, -1.0, 0), .012, 60))
# ---------------------------------------------------------------- inside, also seen through the glass
def tub(z):
    r = sorted([p for p in Hull(hull.rows).ring(z, -.03, 44) if p[0] > 0 and -.36 < p[1] < surf(z, .43) - .02], key=lambda p: -p[1]); pts = [(.43, surf(z, .43) - .004, z)] + r; n = 12; o = []
    for i in range(n): k = i / (n - 1) * (len(pts) - 1); j = min(int(k), len(pts) - 2); o.append(mix(pts[j], pts[j + 1], k - j))
    return [(p[0], p[1], z) for p in o] + [(-p[0], p[1], z) for p in reversed(o)]
w(loft([tub(z) for z in (-6.50, -6.2, -5.8, -5.4, -5.0, -4.6, -4.32)], 40, closed=False, crease=.6), loft([tub(-4.33), [add(p, (0, 0, .004)) for p in tub(-4.33)]], 40, caps=3), loft([tub(-6.49), [add(p, (0, 0, -.004)) for p in tub(-6.49)]], 3, caps=3))
w('box 41 0 -.345 -5.4 .92 .012 2.1')
# ejection seat: pan, back, head box with the guides, harness
w(slab((-.23, .16, -5.42), (.23, .16, -5.42), (.22, .12, -4.93), (-.22, .12, -4.93), .10, 49), slab((-.22, .18, -4.92), (.22, .18, -4.92), (.20, .80, -4.70), (-.20, .80, -4.70), .07, 49), 'rbox 3 0 .97 -4.60 .30 .25 .17 round=.25', 'rbox 49 0 .96 -4.695 .24 .15 .07 round=.3', 'box 44 0 -.09 -5.18 .44 .40 .50')
for s in (-1, 1): w(slab((.25 * s, -.2, -4.95), (.25 * s, 1.0, -4.52), (.25 * s, 1.0, -4.42), (.25 * s, -.2, -4.80), .03 * s, 3), tube([(.09 * s, .80, -4.76), (.11 * s, .50, -4.87), (.14 * s, .20, -5.02)], .014, 52, 6, 2.6))
w(tube([(-.05, .22, -5.45), (-.05, .27, -5.47), (.05, .27, -5.47), (.05, .22, -5.45)], .010, 18, 8))
# ---------------------------------------------------------------- engines: petals of the nozzle narrow and wide, the inside glows
EX, EY = .465, -.115
both('part noz%', ['lathe 72 seg=40 at=%s,%s,0' % (f(EX), f(EY))] + [nums(*p) for p in ((5.30, .425), (5.62, .428), (5.72, .420))], ['lathe 86 seg=32 at=%s,%s,0' % (f(EX), f(EY))] + [nums(*p) for p in ((5.72, .400), (5.2, .385), (4.4, .36))], ['lathe 3 seg=32 caps=2 at=%s,%s,0' % (f(EX), f(EY))] + [nums(4.41, .36), nums(4.40, .10)], ['lathe 73 seg=24 caps=2 at=%s,%s,0' % (f(EX), f(EY))] + [nums(4.42, .20), nums(4.60, .17), nums(4.78, .05)])
def petals(r1, r2, n=20): # outer petals with gaps, inner cone
    o = []
    for i in range(n):
        a0, a1 = (i + .06) / n * 2 * math.pi, (i + .94) / n * 2 * math.pi; q = lambda a, r, z: (EX + math.cos(a) * r, EY + math.sin(a) * r, z); am = (a0 + a1) / 2
        o += loft([[q(a0, r, z), q(am, r * 1.012, z), q(a1, r, z)] for z, r in ((5.70, .418), (5.86, lerp(.418, r1, .42)), (6.04, lerp(.418, r1, .82)), (6.16, r1))], 72, closed=False, crease=.6)
    return o + ['lathe 77 seg=40 at=%s,%s,0' % (f(EX), f(EY))] + [nums(6.16, r1 - .004), nums(6.12, r1 - .022), nums(5.93, r2), nums(5.70, .40)]
both('part nzc%', petals(.318, .262)); both('part nzo%', petals(.392, .345))
both('part flm%', *[['lathe 65 seg=28 at=%s,%s,0' % (f(EX), f(EY))] + [nums(5.0 + 5.2 * t, .34 * k * r) for t, r in ((0, .95), (.17, 1.0), (.30, 1.02), (.45, .93), (.62, .74), (.78, .50), (.90, .27), (1, .04))] for k in (1.0, .72, .42)])
# ---------------------------------------------------------------- moving surfaces
CY = lambda x: .245 - (abs(x) - .60) * math.tan(12 * D)
both('part can%', 'foils 60 0 1', nums(.585, CY(.585), -5.99, 1.33, .050), nums(.70, CY(.70), -5.84, 1.27, .050), nums(1.94, CY(1.94), -4.19, .56, .042), nums(2.00, CY(2.00), -4.05, .43, .034), nums(2.025, CY(2.025), -3.93, .27, .024))
for s, n in ((-1, 'L'), (1, 'R')):
    xs = lambda a, b, k: [s * x for x in span(a, b, k)]
    w('part fi' + n, sheet(xs(1.15, 3.12, 6), lambda x: HF + .012, lambda x: TE + .02, 60, nose=1), 'part fo' + n, sheet(xs(3.15, 5.20, 6), lambda x: HF + .012, lambda x: TE + .02, 60, nose=1), 'part sl' + n, sheet(xs(1.42, 3.30, 5), LE, lambda x: LE(x) + SLAT(x), 60, .004), sheet(xs(3.33, 5.20, 5), LE, lambda x: LE(x) + SLAT(x), 60, .004))
w('part rud', 'skin F .87 2.85 7 .765 1 60 nose=.05')
AB = [(-2.98, .30), (-2.9, .36), (-2.2, .38), (-1.42, .38), (-1.34, .30)]
top = lambda g: [[(x, surf(z, abs(x), g) if abs(x) > 1e-6 else hull.at(z)[1] + g, z) for x in [hw * k / 5 for k in range(-5, 6)]] for z, hw in AB]
w('part abr', loft(top(.010), 60, closed=False, crease=.4), loft(top(-.03), 31, closed=False, crease=.4)); w('part abh', loft(top(.004), 3, closed=False)); w(tube([(0, .93, -1.9), (0, 1.30, -1.62)], .035, 4, 10))
# ---------------------------------------------------------------- undercarriage: main legs fold inwards below the wing root, the nose leg folds back between the ducts
both('part mg%', tube([(1.50, -.42, .85), (1.58, -1.10, .85)], .070, 82, 14), tube([(1.575, -1.05, .85), (1.625, -1.62, .85)], .046, 80, 14), tube([(1.62, -1.67, .85), (1.80, -1.67, .85)], .042, 82, 12), tube([(1.54, -.75, .85), (1.10, -.55, .72)], .032, 82, 8), tube([(1.57, -1.02, .95), (1.55, -1.30, 1.06), (1.61, -1.60, .95)], .018, 82, 8),
  'part md%', slab((1.70, -.46, .45), (1.70, -.46, 1.25), (1.735, -1.30, 1.18), (1.735, -1.30, .55), .018, 60), 'part mw%', 'wheel 1.80 -1.67 .85 .38 .24')
both('part wd%', slab((.10, -.955, .38), (.86, -.905, .38), (.86, -.895, 1.32), (.10, -.940, 1.32), .014, 60), 'part well%', quad((.10, -.952, .40), (.90, -.880, .40), (.90, -.870, 1.30), (.10, -.938, 1.30), 3), quad((.98, -.505, .45), (1.68, -.50, .45), (1.68, -.50, 1.25), (.98, -.505, 1.25), 3))
w('part ng', tube([(0, -.92, -4.30), (0, -1.36, -4.34)], .060, 82, 14), tube([(0, -1.34, -4.34), (0, -1.62, -4.35)], .038, 80, 14), tube([(0, -1.20, -4.33), (0, -1.02, -3.75)], .025, 82, 8), 'rbox 14 -.10 -1.25 -4.42 .10 .10 .05 round=.5', 'rbox 14 .10 -1.25 -4.42 .10 .10 .05 round=.5')
for s in (-1, 1): w(tube([(0, -1.60, -4.35), (.14 * s, -1.66, -4.35), (.14 * s, -1.79, -4.35)], .024, 82, 8))
w('part nw', 'wheel 0 -1.79 -4.35 .26 .19')
both('part nd%', slab((.21, -1.155, -4.46), (.21, -1.150, -3.30), (.235, -1.50, -3.36), (.235, -1.50, -4.40), .014, 60)); w('part nwell', quad((-.205, -1.172, -4.46), (.205, -1.172, -4.46), (.205, -1.160, -3.30), (-.205, -1.160, -3.30), 3))
# ---------------------------------------------------------------- dummies: four Meteor half sunk into the belly, two IRIS-T outside; brake parachute
def missile(x, y, z, L, r, m, fins, ram=False):
    o = ['lathe %d seg=20 caps=2 at=%s,%s,%s' % (m, f(x), f(y), f(z))] + [nums(*p) for p in ((0, .002), (.10, r * .42), (.26, r * .80), (.46, r), (L, r * .96))]
    for z0, c, h, a0, k in fins:
        for i in range(4): a = (a0 + i * 90) * D; u = (math.cos(a), math.sin(a)); o += slab((x + u[0] * r * .8, y + u[1] * r * .8, z + z0), (x + u[0] * (r + h), y + u[1] * (r + h), z + z0 + c * k), (x + u[0] * (r + h), y + u[1] * (r + h), z + z0 + c), (x + u[0] * r * .8, y + u[1] * r * .8, z + z0 + c), .008, m)
    if ram:
        for a in (-150, -30): u = (math.cos(a * D), math.sin(a * D)); o += loft([egg(x + u[0] * (r + .02), y + u[1] * (r + .02), .045, .045, z + q, 10) for q in (1.55, 1.75, L - .1)], m, caps=3, crease=.5)
    return o
for s in (-1, 1):
    w('part body'); w(missile(.70 * s, -1.02, -3.95, 3.65, .089, 36, [(3.30, .30, .17, 45, .5)], True), missile(.62 * s, -.80, 1.55, 3.65, .089, 36, [(3.30, .30, .17, 45, .5)], True))
    yw = Y(4.5) - .05; w(slab((4.5 * s, yw + .02, 2.62), (4.5 * s, yw - .20, 2.45), (4.5 * s, yw - .20, 4.05), (4.5 * s, yw + .02, 3.95), .05 * s, 60), missile(4.52 * s, yw - .285, 1.40, 2.94, .064, 36, [(2.62, .28, .16, 45, .45), (1.05, 1.15, .045, 45, .25)]))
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
