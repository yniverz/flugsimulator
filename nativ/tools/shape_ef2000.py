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
ZR = 4.55 # behind it the hull narrows around the two engines, whose barrels are bare metal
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
def hx(z, y, g=.003): # half width of the hull at a height
    lo, hi = 0.0, math.pi
    for _ in range(40):
        m = (lo + hi) / 2
        if hull.point(z, m, g)[1] > y: lo = m
        else: hi = m
    return hull.point(z, lo, g)[0]
def low(z, x, g=.0):
    lo, hi = math.pi / 2, math.pi
    for _ in range(40):
        m = (lo + hi) / 2
        if hull.point(z, m, g)[0] > x: lo = m
        else: hi = m
    return hull.point(z, lo, g)[1]
w('part body', hull.skin(60, .14, z1=ZR), *['cut %s %s %s' % (nums(*sorted((.10 * t, .80 * t))), nums(-1.2, y), nums(a, b)) for t in (1, -1) for a, b, y in ((-4.0, -3.2, -.465), (-3.2, -1.9, -.375))]) # room for the ducts of the intake
EX, EY = .465, -.115
def lobes(r, k, n=132): # outline of the tail: two circles of radius r around the engines, joined by a waist; k: 0 outline of the hull, 1 lobes
    o = []
    for x, y, _ in hull.ring(ZR, n=n)[:-1]:
        a = math.atan2(y - EY, x); c, s = math.cos(a), math.sin(a); d = 0
        q = r * r - (EX * s) ** 2
        if q > 0: d = EX * abs(c) + math.sqrt(q)
        w_ = .30 if s > 0 else .36; d = max(d, 1 / math.hypot(c / .55, s / w_)); o.append((lerp(x, c * d, k), lerp(y, EY + s * d, k)))
    return o + o[:1]
RB = .432 # radius of the barrels
w(loft([[(x, y, z) for x, y in lobes(RB + g, k)] for z, g, k in ((ZR, .02, 0), (4.66, .026, .10), (4.80, .026, .36), (4.92, .024, .70), (5.02, .018, .93), (5.08, .012, 1), (5.09, .004, 1), (5.085, -.02, 1))], 60, closed=False, crease=.6))
TAILO = lobes(RB + .004, 1)[:-1]
def bay(z, r): return rim([(x, y) for x, y in TAILO], EX, EY, r, z, side=0)
both(loft([bay(5.086, 9), bay(5.086, .42)], 81, crease=.7)) # closes the hull around each barrel
both(lathe([(4.70, .428), (5.06, RB), (5.20, RB + .001), (5.202, RB - .0015), (5.206, RB - .0015), (5.208, RB + .001), (5.555, RB - .004), (5.56, RB - .010)], 85, EX, EY, 72, crease=.6), # barrel of bare titanium
     lathe([(5.555, .418), (5.557, RB - .003), (5.575, RB + .001), (5.625, RB), (5.632, RB - .003), (5.633, .415)], 71, EX, EY, 72, crease=.6)) # ring in front of the petals
for q in range(21): # shingles between the painted hull and the barrel
    a = (q * 6.2 - 34) * D
    for t in (1, -1): both_ = [(t * (EX + math.cos(a + e) * (RB + g)), EY + math.sin(a + e) * (RB + g), z) for z, g in ((5.075, .0165), (5.13, .010)) for e in (-.052, .052)]; w(slab(both_[0], both_[1], both_[3], both_[2], .003 * t, 60))
def keel(z, g, y0, y1, n=22): # body between the barrels, its sides follow them
    h = [(min(EX - math.sqrt(max((RB + g) ** 2 - (y - EY) ** 2, 0)), .13), y) for y in span(y0, y1, n)]; return [(x, y, z) for x, y in h] + [(-x, y, z) for x, y in reversed(h)]
span = lambda a, b, n: [lerp(a, b, i / n) for i in range(n + 1)]
w(loft([keel(z, g, a, b) for z, g, a, b in ((4.95, .004, -.50, .28), (5.45, .006, -.50, .28), (5.70, .012, -.47, .26), (5.80, .016, -.42, .22), (5.81, .03, -.40, .20))], 60, caps=2, crease=.6))
w(bar((0, -.50, 4.9), (0, -.50, 5.86), (.045, .05), (.04, .045), (1, 0, 0), 82), loft([[(x, y, z) for x, y in ((-.028, a), (.028, a), (.028, b), (-.028, b))] for z, a, b in ((5.80, -.54, -.44), (5.90, -.55, -.46), (5.97, -.53, -.47))], 82, caps=3, crease=.8)) # hook of the runway cable
# fairing between the nozzles with the brake parachute below the fin, cooling intake in front of the fin
def egg(cx, cy, rx, ry, z, n=20): return [(cx + math.cos(i / n * 2 * math.pi) * rx, cy + math.sin(i / n * 2 * math.pi) * ry, z) for i in range(n)]
def case(z, hw, y0, y1, r, n=4): r = min(r, hw * .98); return [(cx + r * math.cos(t), cy + r * math.sin(t), z) for cx, cy, q in ((-hw + r, y0 + r, 180), (hw - r, y0 + r, 270), (hw - r, y1 - r, 0), (-hw + r, y1 - r, 90)) for t in [(q + 90 * i / n) * D for i in range(n + 1)]]
w(loft([case(*q) for q in ((1.335, .098, .775, 1.010, .095), (1.35, .104, .77, 1.016, .10), (1.9, .106, .72, 1.012, .10), (2.6, .104, .62, .975, .09), (3.4, .100, .50, .90, .07), (4.2, .098, .38, .80, .05), (5.0, .098, .28, .715, .045), (5.6, .098, .22, .655, .042), (6.05, .098, .17, .615, .04), (6.12, .097, .17, .61, .04), (6.125, .090, .18, .60, .036))], 60, caps=2, crease=.7), # one long case: air for the coolers in front, brake parachute behind
  loft([case(1.334, .086, .79, .998, .085), case(1.40, .080, .80, .99, .079), case(1.75, .07, .82, .97, .069)], 3, caps=2), loft([case(1.334, .086, .79, .998, .085), case(1.330, .092, .783, 1.004, .091), case(1.336, .098, .775, 1.010, .095)], 60, crease=.3))
w(loft([egg(0, y, rx, ry, z, 28) for z, y, rx, ry in ((6.06, .30, .128, .150), (6.12, .30, .136, .158), (6.20, .295, .134, .150), (6.27, .29, .118, .130), (6.315, .285, .090, .100), (6.335, .283, .050, .055), (6.34, .283, .008, .009))], 60, crease=.4), loft([egg(0, y, rx, ry, z, 20) for z, y, rx, ry in ((6.10, .42, .062, .085), (6.17, .43, .058, .080), (6.24, .41, .045, .070), (6.30, .37, .02, .045))], 60, crease=.4, caps=2)) # door of the parachute
w(tube([(0, .545, z) for z in (6.10, 6.115, 6.12, 6.42, 6.475, 6.51, 6.528, 6.534)], [.060, .060, .055, .055, .050, .036, .018, .004], 60, 24)) # aerial of the jammer
for t in (1, -1): w(quad((.0985 * t, .50, 5.28), (.0985 * t, .50, 5.36), (.0985 * t, .59, 5.36), (.0985 * t, .59, 5.28), 3)) # scoop
# ---------------------------------------------------------------- intake below the cockpit: two mouths side by side, the lower lip bent like a smile
NW, NZ0, NZ1 = .13, -4.42, -3.10 # opening for the nose wheel: half width, from, to
UT = [.90, .73, .55, .37, .18, 0, -.18, -.37, -.55, -.73, -.90]
def mouth(z, hw, top, bot, bend, bow, r=.05, lean=0.0, d=0.0): # closed ring from the right lower corner over the top to the left and back below: the upper edge follows the belly, the lower one turns up at the sides, corners of radius r, sides that lean in towards the top; d: that much smaller all round
    hw, top, bot = hw - d, top - d, bot + d; ru, h = r / hw, top + bend - bot - bow; rv = min(r / h, .45); uv = []
    for cx, cy, q in ((1 - ru, rv, 270), (1 - ru, 1 - rv, 0)): uv += [(cx + ru * math.cos((q + 30 * i) * D), cy + rv * math.sin((q + 30 * i) * D)) for i in range(4)]
    right = uv; uv = right + [(u * (1 - ru), 1) for u in UT] + [(-u, v) for u, v in reversed(right)] + [(-u * (1 - ru), 0) for u in (.88, .70, .50, .32)] + [(-NW / hw, 0), (0, 0), (NW / hw, 0)] + [(u * (1 - ru), 0) for u in (.32, .50, .70, .88)]
    return [(hw * u * (1 - lean * v), lerp(bot + bow * abs(u) ** 2.2, top + bend * u * u, v), z) for u, v in uv]
ZW, ZH, ZP, ZF = -4.74, -4.50, -5.50, -4.94 # front edges of the side walls, hinge of the lower lip, front edge of the ramp above, of the lower lip
MR = [(ZH, .900, -.585, -1.200, .125, .100, .035, .095), (-4.42, .905, -.580, -1.195, .130, .100, .036, .090), (-3.70, .955, -.52, -1.180, .14, .105, .05, .055), (-2.90, .995, -.46, -1.155, .14, .12, .07, .02), (-2.00, 1.02, -.40, -1.120, .10, .14, .09, 0), (-1.00, 1.02, -.35, -1.065, .10, .15, .12, 0), (-.20, 1.00, -.35, -.985, .10, .13, .14, 0), (.45, .97, -.35, -.905, .10, .12, .15, 0)]
def mr(z, d=0.0): # the outline at any z
    i = max(0, min(len(MR) - 2, sum(z >= q[0] for q in MR) - 1)); a, b = MR[i], MR[i + 1]; t = clamp((z - a[0]) / (b[0] - a[0]), 0, 1); q = mix(a, b, t); return mouth(z, *q[1:], d)
NC = len(mr(-4)); CI = NC - 6 # index of the point below in the middle
DI = lambda z, d=0.0: mouth(z, .848, -.735, -1.150, .100, .095, .05, .09, d)
w(loft([DI(ZH + .02), DI(ZH - .012), mr(ZH, .012), mr(ZH, .003), mr(ZH + .012), mr(NZ0)], 60, crease=.6), loft([mr(z)[CI + 1:] + mr(z)[:CI] for z in (NZ0, -4.20, -3.95, -3.70, -3.40, NZ1)], 60, closed=False, crease=.5), loft([mr(z) for z in (NZ1, -2.90, -2.45, -2.00, -1.50, -1.00, -.60, -.20, .45)], 60, crease=.5))
# the two ducts: they bend upwards, so that one sees no engine but a floor that rises into the dark
def pipe_(z, cx, rx, cy, ry, e, tilt): # ring of a duct on the right: a box with round corners in front, a circle at the engine
    o = []
    for i in range(36): a = i / 36 * 2 * math.pi; c, q = math.cos(a), math.sin(a); X = math.copysign(abs(c) ** (2 / e), c) * rx; y = cy + math.copysign(abs(q) ** (2 / e), q) * ry + tilt * X; o.append(((cx + X) * (1 - clamp((-3.0 - z) / 1.2, 0, 1) * .11 * clamp((y + 1.1) / .5, 0, 1)) - .004, y, z))
    return o
DUCT = [(ZH - .01, .440, .412, -.900, .212, 9, .13), (-4.2, .447, .405, -.890, .222, 7, .13), (-3.8, .455, .385, -.865, .235, 5, .13), (-3.4, .462, .355, -.815, .250, 3.6, .10), (-3.0, .468, .325, -.745, .260, 2.8, .06), (-2.6, .468, .300, -.685, .275, 2.3, .03), (-2.25, .466, .285, -.655, .280, 2.05, 0), (-2.02, .465, .285, -.655, .283, 2, 0)]
both(loft([pipe_(*q) for q in DUCT], 76, crease=.4), loft([pipe_(-2.03, .465, r, -.655, r, 2, 0) for r in (.288, .05)], 3, caps=2),
  lathe([(-2.19, .006), (-2.16, .04), (-2.10, .07), (-2.03, .085)], 39, .465, -.655, 24), *[vane(.465, -.655, i * 2 * math.pi / 20, .08, .284, -2.12, -2.045, .012, 74) for i in range(20)]) # what can be seen of the engine
SR = sorted((y, x) for x, y, _ in mr(ZH)[3:5]) # straight part of the side of the outline
def flank(y, side): # plan of a side wall at this height: thin round front edge, the outside runs on in the skin behind
    v = clamp((y + 1.10) / .60, 0, 1); xo = lerp(SR[0][1], SR[1][1], (y - SR[0][0]) / (SR[1][0] - SR[0][0])) + .0006; xi = .848 * (1 - .09 * v) - .002; zf = ZW + .03 * (1 - v); p = [(xi, ZH + .06), (xi, ZH - .06), (xo - .046, zf + .06), (xo - .036, zf + .018), (xo - .028, zf + .004), (xo - .020, zf), (xo - .011, zf + .004), (xo - .004, zf + .018), (xo, zf + .06), (xo, ZH - .03), (xo, ZH + .001), (xo - .004, ZH + .006)]
    return [(side * x, y, z) for x, z in p]
sag = lambda x: .118 * (abs(x) / .8) ** 2 # how far the ramp and the lip rise towards the sides
rl = lambda x, z: lerp(-.604, -.748, clamp((z - ZP) / (ZH - ZP), 0, 1)) + sag(x); ru_ = lambda x, z: lerp(-.598, -.583, clamp((z - ZP) / (ZH - ZP), 0, 1) ** .7) + sag(x) # ramp: lower and upper side
RX = lambda z: lerp(.792, .820, clamp((z - ZP) / (ZH - ZP), 0, 1))
for s in (-1, 1): w(loft([[(x, lerp(a[1], b[1], t), z) for (x, _, z), a, b in zip(flank(lerp(-1.105, -.47, t), s), flank(-1.105, s), [(0, ru_(.80, q[2]) - .004, 0) for q in flank(-.5, s)])] for t in (0, .02, .25, .5, .75, .98, 1)], 60, caps=3, crease=.5))
XU = [k / 8 for k in range(-8, 9)]
w(loft([[(RX(z) * u, rl(RX(z) * u, z) - e, z) for u in XU] + [(RX(z) * u, ru_(RX(z) * u, z) + e, z) for u in reversed(XU)] for z, e in ((ZP, -.002), (ZP + .006, .0005), (ZP + .03, .001), (-5.25, 0), (-5.0, 0), (-4.75, 0), (ZH + .03, 0))], 60, caps=3, crease=.8)) # ramp above the ducts, runs far ahead
for s in (-1, 1): # fields of small holes in the ramp that suck off the slow air
    for x0, x1 in ((.075, .225), (.27, .42), (.47, .60), (.64, .755)):
        for z0, z1 in ((-5.29, -5.15), (-5.11, -4.97)): w(loft([[(s * x, rl(x, z) - .0012, z) for x in span(x0, x1, 3)] for z in (z0, z1)], 70, closed=False))
def lower(x, z): t = clamp((ZH - z) / (ZH - ZF), 0, 1); return mr(ZH)[CI][1] + .100 * (abs(x) / .9) ** 2.2 - .115 * t ** 1.15 # lower side of the lip, which hangs down a little
for s in (-1, 1): # lower lip: two flaps with a gap for the wall between them
    xs = span(.048, .884, 10); w(loft([[(s * x, lower(x, z) + a, z) for x in xs] + [(s * x, lower(x, z) + b, z) for x in reversed(xs)] for z, a, b in ((ZF - .004, .006, .008), (ZF, .001, .013), (ZF + .02, 0, .020), (ZF + .12, 0, .034), (ZF + .26, 0, .046), (ZH - .012, 0, .050), (ZH - .006, .006, .044))], 60, caps=3, crease=.7))
    w(loft([[(s * x, lower(x, ZH) + a, z) for x in xs] for z, a in ((ZH - .014, .012), (ZH + .004, .012))], 83, closed=False))
    for x in (.27, .66): w(loft([egg(s * x, lower(x, ZH) + .030, .036 * k, .024 * k, ZH - .09 + e, 12) for e, k in ((0, .1), (.012, .7), (.035, 1), (.09, 1))], 60, crease=.3)) # humps over the hinges
def wall(y, z0): # plan of the wall between the ducts: thin in front, then around the well of the nose wheel; z0 front edge
    b = -4.40; r = [(.004, z0), (.011, z0 + .006), (.016, z0 + .025), (.022, z0 + .09)] + [(lerp(.022, .096, t * t * (3 - 2 * t)), lerp(z0 + .09, b, t)) for t in (.2, .4, .6, .8, 1)] + [(.128, -4.22), (.150, -4.05), (.152, -3.8), (.150, -3.05), (.11, -2.7), (.10, -2.55)]
    fl = lambda z: mr(z)[CI][1] + .010 if z > ZH else lower(.05, z) + .004
    return [(x, max(y, fl(z)), z) for x, z in r] + [(-x, max(y, fl(z)), z) for x, z in reversed(r)]
w(loft([wall(lerp(-1.30, -.600, t), lerp(-4.80, -5.22, t)) for t in (0, .12, .3, .5, .75, 1)], 60, crease=.5))
def wedge(z, wd): return [(wd * u, low(z, wd * abs(u), -.03), z) for u in (-1, -.5, 0, .5, 1)] + [(wd * u * .97, (ru_(wd * u * .97, z) if z < ZH else mr(z, .01)[13][1] + .13 * (wd * u) ** 2) - .004, z) for u in (1, .5, 0, -.5, -1)]
w(loft([wedge(z, wd) for z, wd in ((-4.97, .012), (-4.88, .10), (-4.75, .21), (-4.55, .33), (-4.3, .44), (-3.9, .58), (-3.5, .66))], 60, caps=3, crease=.7)) # diverter that keeps the slow air of the hull out
# well of the nose wheel
def nbox(z, i=.006): y = mr(z)[CI][1]; k = min(NW - i, lerp(.078, NW, clamp((z - NZ0) / .34, 0, 1)) - i); return [(NW - .001, mr(z)[CI + 1][1] + .001, z), (k, y + .012, z), (k, -.640, z), (-k, -.640, z), (-k, y + .012, z), (-NW + .001, mr(z)[CI - 1][1] + .001, z)]
w(loft([nbox(z) for z in (NZ0 + .001, -4.25, NZ0 + .34, -3.7, NZ1 - .001)], 81, closed=False, crease=.7), *[quad(*nbox(z)[1:5], 81) for z in (NZ0 + .001, NZ1 - .001)], *[quad(*[(x, y, z) for x, y in ((-NW, mr(z)[CI][1]), (NW, mr(z)[CI][1]), (NW, mr(z)[CI][1] + .014), (-NW, mr(z)[CI][1] + .014))], 81) for z in (NZ0 + .001, NZ1 - .001)])
for z in (-4.02, -3.80, -3.56, -3.32): q = nbox(z, .016)[1:5]; w(bar(q[1], q[2], (.024, .020), (.024, .020), (0, 0, 1), 81), *[bar(add(q[a], (0, .03, 0)), q[b], (.024, .020), (.024, .020), (0, 0, 1), 81) for a, b in ((0, 1), (3, 2))])
# ---------------------------------------------------------------- wing: cropped delta, own lofts because slats and flaperons have the same depth along the whole span
LE = lambda x: -3.70 + abs(x) * 1.327; TE = 4.55; C = lambda x: TE - LE(x); Y = lambda x: -.32 - .012 * max(0, abs(x) - 1); T = lambda x: lerp(.052, .036, abs(x) / 5.4)
def droop(x, z): u = (z - LE(x)) / C(x); return -.23 * clamp(1.24 - abs(x) / 4.2, 0, 1) * max(0, 1 - max(u, 0) / .36) ** 2 # near the hull the front of the wing hangs down
def thick(t, u): return 5 * t * (.2969 * math.sqrt(max(u, 0)) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4)
def sheet(xs, z0, z1, mat, grow=0.0, n=9, nose=0.0): # piece of the wing between two lines z0(x) and z1(x), a closed box
    rs = []
    for x in xs:
        a, b = z0(x), z1(x); c = C(x); up = []; dn = []
        for i in range(n):
            k = i / (n - 1); k = k * k if a <= LE(x) + 1e-6 else k; z = lerp(a, b, k); u = clamp((z - LE(x)) / c, 0, 1); h = thick(T(x), u) * c + grow; h = h * (min(1, .35 + k * 6) if nose else 1); q = Y(x) + droop(x, z); up.append((x, q + h, z)); dn.append((x, q - h, z))
        rs.append(up + dn[::-1])
    return loft(rs, mat, caps=3, crease=.5)
span = lambda a, b, n: [lerp(a, b, i / n) for i in range(n + 1)]
SLAT = lambda x: .34 - .030 * abs(x); HF = 3.72 # depth of the slats, hinge line of the flaperons
for s in (-1, 1): w(sheet([s * x for x in span(.45, 5.34, 14)], LE, lambda x: HF, 60, n=16), sheet([s * x for x in (.85, 1.13)], lambda x: HF, lambda x: TE, 60), sheet([s * x for x in (5.22, 5.34)], lambda x: HF, lambda x: TE, 60))
PX, PR = 5.46, .160 # pods on the wing tips: warning and jamming, the starboard one throws the decoys
for s in (-1, 1):
    w(['lathe 60 seg=32 at=%s,%s,0' % (f(PX * s), f(Y(5.4)))] + [nums(z, PR * r) for z, r in ((2.27, .02), (2.275, .12), (2.31, .30), (2.40, .52), (2.55, .73), (2.75, .88), (3.0, .97), (3.25, 1), (4.95, 1))])
    if s < 0: w(['lathe 60 seg=32 at=%s,%s,0' % (f(PX * s), f(Y(5.4)))] + [nums(4.95 + z, PR * r) for z, r in ((0, 1), (.12, .96), (.22, .86), (.29, .68), (.33, .42), (.345, .15), (.347, .02))])
    else: w(['lathe 60 seg=32 caps=2 crease=.7 at=%s,%s,0' % (f(PX * s), f(Y(5.4)))] + [nums(z, PR * r) for z, r in ((4.95, 1), (5.22, .97), (5.235, .95), (5.236, .90), (5.230, .89))], [tube([(PX * s + .05 * t, Y(5.4) + .055 * t, 5.225), (PX * s + .05 * t, Y(5.4) + .055 * t, 5.238)], [.054, .054], 82, 20) for t in (-1, 1)][0], tube([(PX * s + .05, Y(5.4) + .055, 5.225), (PX * s + .05, Y(5.4) + .055, 5.238)], [.054, .054], 82, 20))
    lx = PX * s + PR * .97 * s; w(loft([[(lx + s * math.cos(a) * .034 * k, Y(5.4) + .02 + math.sin(a) * .030 * k, z) for a in [i / 14 * 2 * math.pi for i in range(14)]] for z, k in ((3.66, 1), (3.76, 1), (3.88, .85), (4.0, .55), (4.09, .12))], 60, caps=2, crease=.3), loft([[(lx + s * math.cos(a) * .034 * k, Y(5.4) + .02 + math.sin(a) * .030 * k, z) for a in [i / 14 * 2 * math.pi for i in range(14)]] for z, k in ((3.515, .10), (3.525, .36), (3.555, .68), (3.60, .90), (3.66, 1))], 12 if s < 0 else 13, crease=.3, caps=1)) # position light in its drop
    for z in (2.72, 4.80): w(loft([egg(PX * s, Y(5.4) - PR + .008, .032 * k, .045 * k, z + e, 14) for e, k in ((-.09, .1), (-.07, .55), (-.03, .95), (.03, 1), (.10, .8), (.17, .1))], 60, crease=.3)) # aerials below
for s in (-1, 1): # strakes on the hull behind the foreplanes, trunnions of the flaperons
    w(loft([[(x * s, y + a, z) for x, z, y in ((.62, z0, .175), (xo, z0 + d0, .150), (xo, z1 + d1, .150), (.62, z1, .175))] for a, z0, d0, z1, d1, xo in ((-.017, -3.97, .24, -2.74, -.14, .985), (-.010, -4.02, .27, -2.72, -.13, 1.005), (.006, -4.03, .28, -2.715, -.13, 1.012), (.015, -4.0, .27, -2.73, -.14, 1.0), (.018, -3.96, .26, -2.75, -.15, .985))], 60, caps=3, crease=.5))
    ya = Y(1.05) + droop(1.05, LE(1.05)); w(loft([egg(1.03 * s, ya + .02 + b, r, r * .92, z, 20) for z, r, b in ((-2.96, .004, 0), (-2.94, .035, 0), (-2.86, .075, 0), (-2.70, .115, .004), (-2.45, .138, .01), (-2.1, .135, .02), (-1.7, .10, .04), (-1.3, .05, .07), (-1.05, .01, .09))], 60, crease=.3)) # rounded body in front of the wing root
    if s > 0: gy = ya + .021; w(tube([(1.03, gy, -2.880), (1.03, gy, -2.948), (1.03, gy, -2.954)], [.0560, .0500, .0455], 4, 24), tube([(1.03, gy, -2.900), (1.03, gy, -2.9548)], [.0390, .0390], 86, 24)) # port of the gun, with its sooty mouth
    for i in range(10): # slots of the coolers above the wing root
        z = -2.46 + i * .062; ys = (.06, .02, -.03, -.09, -.13); e = [(hx(z + (.06 - y) * .16, y), y, z + (.06 - y) * .16) for y in ys]
        w(loft([[(x * s, y, z + d) for x, y, z in e] for d in (-.017, .017)], 3, closed=False))
    w(loft([[((hx(z, y) + .001) * s, y, z) for z, y in ((-3.62 + .13 * k * math.cos(a), -.20 + .062 * k * math.sin(a)) for a in [i / 20 * 2 * math.pi for i in range(20)])] for k in (1, .5, .02)], 3)) # outlet of the cooling air above the intake
    for x in (2.05, 3.35, 4.62): w(loft([egg(x * s, Y(x) - thick(T(x), (z - LE(x)) / C(x)) * C(x) - .01, rx, ry, z, 12) for z, rx, ry in ((3.0, .008, .01), (3.3, .035, .055), (3.8, .042, .075), (4.3, .034, .05), (4.78, .006, .008))], 60, crease=.5))
# ---------------------------------------------------------------- fin with one large rudder
fin = [(.45, 1.38, 3.98, .050), (3.12, 4.80, 1.40, .040)]
w('# height, x, leading edge, chord, thickness, camber, twist', 'fin F', *[nums(y, 0, z, c, t, 0, 0) for y, z, c, t in fin], 'skin F .45 .86 2 0 1 60', 'skin F .86 2.86 8 0 .77 60', 'skin F 2.86 3.12 1 0 1 60', 'foils 60 0 1 upright=1', nums(0, 3.12, 4.80, 1.40, .040), nums(0, 3.17, 4.90, 1.27, .034), nums(0, 3.205, 5.06, 1.05, .024))
w('hinge rud F .86 2.86 .775', loft([egg(0, 2.98, .040, .050, 6.10, 10), egg(0, 2.98, .040, .050, 6.33, 10)], 60, caps=2, crease=.6), tube([(0, 2.98, 6.33), (0, 2.98, 6.36)], .024, 14, 10))
# ---------------------------------------------------------------- canopy in one piece behind a wrapped windscreen
exec(open(__file__.replace('shape_ef2000.py', 'interior_ef2000.py'), encoding='utf-8').read()) # also tub, seat and glareshield
# infrared sensor on the port side in front of the windscreen, housing of the refuelling probe on the other side, sensors of the nose, aerials
IR = [(-7.30, .37, .478, .089, .090), (-7.16, .375, .478, .098, .102), (-6.98, .38, .474, .098, .104), (-6.75, .39, .462, .088, .094), (-6.50, .40, .445, .066, .075), (-6.25, .415, .425, .035, .045), (-6.08, .43, .405, .008, .01)]
w(loft([[(-cx + rx * math.cos(a) * (1 if math.sin(a) > 0 else 1 + .35 * abs(math.sin(a))), min(cy + ry * math.sin(a), 9) if math.sin(a) > 0 else cy + math.sin(a) * (cy - surf(z, min(cx, .5)) + .10), z) for a in [i / 28 * 2 * math.pi for i in range(28)]] for z, cx, cy, rx, ry in IR], 60, crease=.4))
w(loft([egg(-.37, .478, .086 * math.cos(a * D), .087 * math.cos(a * D), -7.295 - .087 * math.sin(a * D), 28) for a in (0, 15, 30, 45, 60, 75, 89)], 3, crease=.2, caps=2), loft([egg(-.37, .478, .093, .095, -7.302, 28), egg(-.37, .478, .087, .089, -7.311, 28), egg(-.37, .478, .083, .085, -7.302, 28)], 83, crease=.6))
w(loft([[(cx + r * math.cos(a), cy + r * math.sin(a) * .9, z) for a in [i / 20 * 2 * math.pi for i in range(20)]] for z, cx, cy, r in ((-7.36, .395, .235, .006), (-7.32, .40, .24, .040), (-7.22, .405, .25, .068), (-7.05, .43, .26, .080), (-6.75, .465, .27, .082), (-6.45, .495, .27, .074), (-6.2, .52, .26, .052), (-6.0, .535, .25, .012))], 60, crease=.3))
w(loft([egg(0, -.025, r, r, z, 20) for z, r in ((-9.61, .002), (-9.60, .008), (-9.52, .034), (-9.445, .059), (-9.44, .057))], 88, crease=.4)) # tip of the radome
for s in (-1, 1):
    a = hull.point(-7.52, 1.12); w(loft([[(a[0] * s + s * .030 * math.sin(t) , a[1] + .034 * math.cos(t) * math.cos(b), a[2] + .034 * math.cos(t) * math.sin(b)) for b in [i / 14 * 2 * math.pi for i in range(14)]] for t in (0, .4, .8, 1.2, 1.56)], 4, crease=.2)) # eye of the approach warner
    for q, h in ((2.55, .085), (2.87, .080)): # probes that measure the flow
        a, b = hull.point(-7.60, q), hull.point(-7.50, q); n = (math.sin(q), math.cos(q), 0); m = lambda p, k, dz=0: (s * (p[0] + n[0] * k), p[1] + n[1] * k, p[2] + dz); w(slab(m(a, -.004), m(a, h, .062), m(b, h * .96, -.005), m(b, -.004, .015), .006 * s, 85))
w(slab((0, .93, -2.9), (0, 1.13, -2.72), (0, 1.13, -2.60), (0, .93, -2.52), .012, 60), slab((0, -.98, -.4), (0, -1.15, -.25), (0, -1.15, -.12), (0, -.95, 0), .012, 60))
# ---------------------------------------------------------------- engines: petals of the nozzle narrow and wide, the inside glows
PN = 12
both('part noz%', lathe([(5.578, .413), (5.576, .3945)], 86, EX, EY, 60), lathe([(5.625, .412), (5.722, .398)], 86, EX, EY, 60, crease=.6),
  lathe([(5.722, .3985), (5.45, .392), (5.10, .384), (4.60, .378)], 77, EX, EY, 60), lathe([(4.60, .378), (4.40, .372), (3.95, .366), (3.95, .02)], 86, EX, EY, 48, 2, .5), # pipe of the reheat
  *[lathe([(z - .012, r + .004), (z - .008, r - .006), (z + .008, r - .006), (z + .012, r + .004)], 85, EX, EY, 60, crease=.6) for z, r in ((5.40, .3895), (5.16, .3845), (4.86, .3800))], # edges of the lining
  lathe([(3.96, .185), (4.12, .183), (4.18, .176), (4.22, .155), (4.245, .115), (4.255, .06), (4.257, .008)], 73, EX, EY, 40, 2, .3), lathe([(4.16, .338), (4.24, .330), (4.24, .350), (4.18, .368)], 85, EX, EY, 60, crease=.6), # blunt cone and holder ring
  *[bar((EX + math.cos(a) * .186, EY + math.sin(a) * .186, 4.225), (EX + math.cos(a) * .325, EY + math.sin(a) * .325, 4.235), (.026, .05), (.026, .04), (-math.sin(a), math.cos(a), 0), 85) for a in [(i + .5) * 2 * math.pi / 15 for i in range(15)]]) # fifteen flame holders
def petals(r1, r2, n=PN): # twelve outer petals with open wedges between them, below them the dark petals of the inner cone that end a little further back
    o = []; q = lambda a, r, z: (EX + math.cos(a) * r, EY + math.sin(a) * r, z); da = math.pi / n; L = ((5.636, -.01, .975), (5.70, .06, .965), (5.82, .30, .905), (5.95, .62, .84), (6.06, .90, .785), (6.105, .99, .765)); R = lambda t: lerp(RB - .004, r1 + .012, t)
    for i in range(n):
        a = (i + .5) * 2 * da; fl = lambda k: 1 / math.cos(da * k * .55) # nearly flat
        o += loft([[q(a + da * k * j, (R(t) - .002) * fl(k * (1 - abs(j))) - g, z) for j, g in ((-1, .013), (-1, 0), (-.94, -.004), (-.5, -.004), (0, -.004), (.5, -.004), (.94, -.004), (1, 0), (1, .013), (.94, .005), (0, .005), (-.94, .005))] for z, t, k in L], 85, caps=3, crease=.75)
        for j in (-.45, .45): o += bar(q(a + da * j - .03, R(.95) - .013, 6.112), q(a + da * j + .03, R(.95) - .013, 6.112), (.010, .016), (.010, .016), (0, 0, 1), 82)
        b = a + da; o += bar(q(b - .055, lerp(.405, r1 + .006, .62), 5.96), q(b + .055, lerp(.405, r1 + .006, .62), 5.96), (.012, .010), (.012, .010), (0, 0, 1), 73) + bar(q(b, lerp(.405, r1 + .006, .30), 5.84), q(b, lerp(.405, r1 + .010, .70), 6.00), (.010, .010), (.010, .010), (-math.sin(b), math.cos(b), 0), 73) # links in the wedges
    ring = lambda z, r, g: [q((i + b) * da, r - (g if b in (0, .06) and i % 2 else 0), z) for i in range(2 * n) for b in (0, .06, .5, .94)]
    return o + loft([ring(5.70, .400, 0), ring(5.90, lerp(.400, r1, .45), .002), ring(6.150, r1 + .004, .003)], 86, crease=.7) + loft([ring(6.150, r1 + .004, .003), ring(6.152, r1, .004), ring(6.06, lerp(r1, r2, .38), .005), ring(5.94, r2 + .004, .005), ring(5.915, r2, .003), ring(5.885, r2 + .010, .003), ring(5.80, lerp(r2, .396, .55), .002), ring(5.735, .394, .001), ring(5.715, .396, 0)], 86, crease=.7)
both('part nzc%', petals(.318, .262)); both('part nzo%', petals(.392, .345))
both('part flm%', *[['lathe 65 seg=28 at=%s,%s,0' % (f(EX), f(EY))] + [nums(5.0 + 5.2 * t, .34 * k * r) for t, r in ((0, .95), (.17, 1.0), (.30, 1.02), (.45, .93), (.62, .74), (.78, .50), (.90, .27), (1, .04))] for k in (1.0, .72, .42)])
# ---------------------------------------------------------------- moving surfaces
CY = lambda x: .245 - (abs(x) - .60) * math.tan(12 * D)
both('part can%', 'foils 60 0 1', nums(.716, CY(.716), -5.822, 1.262, .046), nums(.722, CY(.722), -5.812, 1.255, .050), nums(1.99, CY(1.99), -4.125, .535, .040), nums(2.012, CY(2.012), -4.095, .505, .030), nums(2.020, CY(2.020), -4.085, .490, .012))
for s, n in ((-1, 'L'), (1, 'R')):
    xs = lambda a, b, k: [s * x for x in span(a, b, k)]
    w('part fi' + n, sheet(xs(1.15, 3.12, 6), lambda x: HF + .012, lambda x: TE + .02, 60, nose=1), 'part fo' + n, sheet(xs(3.15, 5.20, 6), lambda x: HF + .012, lambda x: TE + .02, 60, nose=1), 'part sl' + n, sheet(xs(1.42, 3.30, 5), LE, lambda x: LE(x) + SLAT(x), 60, .004), sheet(xs(3.33, 5.20, 5), LE, lambda x: LE(x) + SLAT(x), 60, .004))
w('part rud', 'skin F .87 2.85 7 .765 1 60 nose=.05')
w('part body'); FB = hull.point(-5.10, 1.10)
both(loft([[(.555 + .150 * k, .235 - .03 * k + r * math.cos(b), -5.06 + r * math.sin(b) * (1.35 if math.sin(b) < 0 else 1.1) - .02 * (1 - k)) for b in [i / 28 * 2 * math.pi for i in range(28)]] for k, r in ((0, .215), (.25, .200), (.45, .178), (.62, .150), (.76, .118), (.87, .082), (.95, .045), (.99, .015), (1, .002))], 60, crease=.2), tube([(.64, .2325, -5.02), (.80, .1985, -5.02)], .030, 82, 20)) # smooth dome over the bearing of the foreplane, shaft
AB = [(-2.98, .30), (-2.9, .36), (-2.2, .38), (-1.42, .38), (-1.34, .30)]
top = lambda g: [[(x, surf(z, abs(x), g) if abs(x) > 1e-6 else hull.at(z)[1] + g, z) for x in [hw * k / 5 for k in range(-5, 6)]] for z, hw in AB]
w('part abr', loft(top(.010), 60, closed=False, crease=.4), loft(top(-.03), 31, closed=False, crease=.4)); w('part abh', loft(top(.004), 3, closed=False)); w(tube([(0, .93, -1.9), (0, 1.30, -1.62)], .035, 4, 10))
# ---------------------------------------------------------------- undercarriage: main legs fold inwards below the wing root, the nose leg folds back between the ducts
SX0, SX1, SZ0, SZ1 = .95, 1.60, .60, 1.10 # place of the leg below the wing
def wy(x, z, side): c = C(x); return Y(x) + droop(x, z) + side * thick(T(x), clamp((z - LE(x)) / c, 0, 1)) * c
GP = (1.50, -.42, .85) # hinge of the main leg, which leans outwards
ln = lambda a, dx=0, dz=0: (1.50 + .1065 * a + dx, -.42 - a, .85 + dz)
def leaf(x, z): return turnback((x, wy(x, z, -1), z), GP, -92)
both('part mg%', turned([(-.19, .040), (-.185, .048), (.185, .048), (.19, .040)], 82, GP, 0, 16), tube([ln(a) for a in (-.05, -.04, .05, .06, .30, .305, .345, .35, .60, .608, .690, .70)], [.060, .078, .078, .066, .066, .073, .073, .066, .066, .076, .076, .058], 82, 24), tube([ln(a) for a in (.66, 1.09)], .046, 80, 24),
  tube([ln(a) for a in (1.06, 1.068, 1.16, 1.18, 1.30, 1.315)], [.046, .060, .062, .066, .066, .052], 82, 22), turned([(-.06, .040), (-.05, .052), (.10, .052), (.105, .040), (.215, .036), (.22, .030)], 82, (1.635, -1.67, .85), 0, 18), # leg, piston, axle
  scissors(ln(.635, 0, .070), ln(1.12, 0, .062), (0, 0, .15), .080, th=.014), tube([ln(.32, -.04), (1.26, -.60, .85), (1.02, -.44, .83)], [.030, .030, .028], 82, 12), tube([ln(.32, -.12, 0), (1.26, -.60, .85), (1.16, -.535, .842)], .038, 82, 12), # links, brace into the wing
  tube([ln(.05, -.02, -.085), ln(.35, -.02, -.090), ln(.64, -.02, -.095), ln(.80, -.03, -.125), ln(.98, -.03, -.120), ln(1.12, -.02, -.085), ln(1.25, .06, -.075)], .009, 83, 8), tube([ln(.10, .03, -.080), ln(.62, .03, -.090), ln(.82, .03, -.110), ln(1.10, .02, -.080)], .006, 83, 6), *[tube([ln(a), ln(a, -.02, -.100)], .012, 82, 6) for a in (.20, .50)], # hoses
  *[tube([ln(a), (1.550 + .030 * (a > .3), -.42 - a + .01, .85)], .014, 82, 8) for a in (.14, .42)],
  *[tube([ln(a, 0, dz) for dz in (-.080, -.066, .066, .080)], [.060, .080, .080, .060], 82, 22) for a in ()], tube([ln(.52, .02, -.04), ln(.52, .02, -.135)], .016, 82, 8), 'rbox 3 1.578 -.940 .690 .115 .125 .075 round=.18', 'rbox 80 1.578 -.940 .653 .096 .104 .012 round=.15', # landing lamp
  tube([ln(1.0, .0, -.03), ln(1.05, .02, -.13), ln(1.22, .07, -.12)], [.018, .026, .024], 82, 10), tube([ln(1.0, 0, .03), ln(1.05, .02, .12), ln(1.22, .07, .11)], [.018, .024, .022], 82, 10), # brackets of the brake
  tube([(1.655, -1.67, .74), (1.655, -1.67, .96)], .030, 82, 12), *[tube([ln(.62, .01, -.09 - k), ln(.85, .015, -.12 - k), ln(1.05, .03, -.15 - k), (1.67, -1.60 - k, .72)], .007, 47, 6) for k in (0, .016)],
  'part md%', door([[leaf(x, z) for z in (SZ0 + .004, .76, .94, SZ1 - .004)] for x in (.955, 1.10, 1.25, 1.40, 1.594)], .020, lambda p: (-1, 0, 0), ribs=4), 'part mw%', wheel((1.80, -1.67, .85), .38, .245, 52, .60))
BL = lambda x, z, d: (x, low(z, x) - d, z); BX, BZ = (.10, .30, .52, .72, .86), (.38, .62, .85, 1.08, 1.32)
both('part wd%', door([[BL(x, z, .008) for x in BX] for z in BZ], .020, lambda p: (-.10, 1, 0), ribs=4), 'part well%', loft([[BL(x, clamp(z, .39, 1.31), .002) for x in (.106, .30, .52, .72, .855)] for z in BZ], 3, closed=False), loft([[(x, wy(x, z, -1) - .003, z) for x in (.95, 1.15, 1.35, 1.57)] for z in (.70, .85, 1.02)], 3, closed=False))
w('part ng', turned([(-.084, .034), (-.080, .042), (.080, .042), (.084, .034)], 82, (0, -.92, -4.30), 0, 16), tube([(0, y, -4.30 + (y + .92) * .0909) for y in (-.88, -.89, -.97, -.98, -1.20, -1.205, -1.24, -1.245, -1.32, -1.328, -1.375, -1.382)], [.050, .066, .066, .054, .054, .061, .061, .054, .054, .062, .062, .046], 82, 22), tube([(0, -1.34, -4.338), (0, -1.545, -4.348)], .038, 80, 20), tube([(0, y, -4.35) for y in (-1.53, -1.536, -1.60, -1.61)], [.040, .052, .052, .040], 82, 20),
  scissors((0, -1.345, -4.385), (0, -1.57, -4.395), (0, 0, -.115), .055, th=.011), tube([(0, -1.215, -4.29), (0, -1.10, -3.98), (0, -.96, -3.62)], [.026, .026, .022], 82, 12), tube([(.05, -.95, -4.30), (.062, -1.18, -4.30), (.058, -1.33, -4.285), (.064, -1.45, -4.265), (.05, -1.57, -4.30)], .007, 83, 8), 'rbox 82 -.052 -1.12 -4.30 .05 .11 .07 round=.2', 'rbox 82 .050 -1.08 -4.31 .045 .07 .06 round=.2', *[tube([(0, y, -4.30 + (y + .92) * .0909) for y in (y0, y0 + .012)], .0585, 78, 22) for y0 in (-1.03, -1.17)])
for s in (-1, 1): # two lamps on the leg
    w(['lathe 82 seg=24 caps=1 at=%s,-1.25,0' % f(.068 * s)] + [nums(*q) for q in ((-4.352, .010), (-4.360, .026), (-4.385, .038), (-4.440, .042), (-4.446, .040), (-4.440, .037))], ['lathe 14 seg=24 caps=2 at=%s,-1.25,0' % f(.068 * s)] + [nums(*q) for q in ((-4.438, .0375), (-4.443, .030), (-4.446, .015))], tube([(.03 * s, -1.25, -4.335), (.068 * s, -1.25, -4.362)], .014, 82, 8))
FK = curve([(0, -1.575, -4.352), (.045, -1.560, -4.390), (.100, -1.572, -4.455), (.128, -1.630, -4.505), (.134, -1.705, -4.500), (.134, -1.765, -4.440), (.134, -1.790, -4.350)], 5)
w(tube(FK, [lerp(.036, .026, i / (len(FK) - 1)) for i in range(len(FK))], 82, 16, 1.2), turned([(.088, .024), (.100, .040), (.146, .040), (.152, .032), (.158, .018)], 82, (0, -1.79, -4.35), 0, 20)) # fork with one arm that swings forward around the tyre
w('part nw', wheel((0, -1.79, -4.35), .26, .19, 48, .60))
ND = lambda x, z: (x, lerp(mr(z)[CI][1], mr(z)[CI + 1][1], min(abs(x) / NW, 1.5)) - .004, z)
w('part ndL', door([[turnback(ND(x, z), (-.21, -1.15), 82) for x in (.150, .09, .02, -.06, -.13, -.192)] for z in (NZ0 - .012, -4.2, -3.9, -3.6, -3.3, NZ1 + .012)], .018, lambda p: (1, .1, 0), ribs=6)) # one door, hinged on the port side
w('part nwell', *[tube([(x, -.70, -4.05), (x * 1.03, -.68, -3.7), (x, -.70, -3.14)], .008, 83, 8) for x in (-.108, .108, .085)])
# ---------------------------------------------------------------- dummies: four Meteor half sunk into the belly, two IRIS-T outside; brake parachute
def missile(x, y, z, L, r, m, fins, ram=False):
    o = ['lathe %d seg=24 at=%s,%s,%s' % (m, f(x), f(y), f(z))] + [nums(*p) for p in ((0, .002), (.10, r * .42), (.26, r * .80), (.46, r), (L - .012, r * .97), (L, r * .88), (L + .001, r * .66), (L - .05, r * .50))] + ['lathe 3 seg=20 caps=2 at=%s,%s,%s' % (f(x), f(y), f(z)), nums(L - .052, r * .505), nums(L - .05, .004)]
    for z0, c, h, a0, k in fins:
        for i in range(4): a = (a0 + i * 90) * D; u = (math.cos(a), math.sin(a)); o += slab((x + u[0] * r * .8, y + u[1] * r * .8, z + z0), (x + u[0] * (r + h), y + u[1] * (r + h), z + z0 + c * k), (x + u[0] * (r + h), y + u[1] * (r + h), z + z0 + c), (x + u[0] * r * .8, y + u[1] * r * .8, z + z0 + c), .008, m)
    if ram:
        for a in (-150, -30): u = (math.cos(a * D), math.sin(a * D)); o += loft([egg(x + u[0] * (r + .02), y + u[1] * (r + .02), .045, .045, z + q, 10) for q in (1.55, 1.75, L - .1)], m, caps=3, crease=.5)
    return o
for s in (-1, 1):
    w('part body'); w(missile(.70 * s, -1.125, -3.95, 3.65, .089, 36, [(3.30, .30, .17, 45, .5)], True), missile(.62 * s, -.80, 1.55, 3.65, .089, 36, [(3.30, .30, .17, 45, .5)], True))
    yw = Y(4.5) - .05; pyl = lambda y, z0, z1, t: [(4.52 * s + a * t, y, lerp(z0, z1, b)) for b, a in ((0, 0), (.02, .22), (.08, .40), (.25, .5), (.6, .46), (.9, .22), (1, .05), (1, -.05), (.9, -.22), (.6, -.46), (.25, -.5), (.08, -.40), (.02, -.22))]
    w(loft([pyl(yw + .03, 2.62, 4.02, .070), pyl(yw - .12, 2.42, 4.10, .070)], 60, crease=.5))
    rail = lambda z, hw, a, b: [(4.52 * s + x * hw, yw + y, z) for x, y in ((-1, a), (-.92, a - .012), (.92, a - .012), (1, a), (1, b + .02), (.7, b), (-.7, b), (-1, b + .02))]
    w(loft([rail(*q) for q in ((1.62, .006, -.185, -.205), (1.66, .022, -.165, -.215), (1.80, .042, -.135, -.222), (2.02, .050, -.112, -.226), (3.98, .050, -.105, -.226), (3.99, .050, -.105, -.226), (4.36, .050, -.105, -.226), (4.365, .044, -.112, -.220))], 60, caps=3, crease=.7), 'rbox 3 %s %s 4.362 .05 .07 .012 round=.1' % (f(4.52 * s), f(yw - .165)), bar((4.52 * s, yw - .230, 1.95), (4.52 * s, yw - .230, 4.0), (.046, .018), (.046, .018), (1, 0, 0), 85)) # long launcher: pointed in front, blunt behind
    M9 = (4.52 * s, yw - .305); w(missile(*M9, 1.30, 2.94, .064, 1, [(2.56, .22, .17, 45, .42), (1.30, 1.08, .085, 45, .16)]), *[lathe([(z, .0650), (z + w_, .0650)], 47, *M9, 24) for z, w_ in ((1.98, .055), (3.08, .055))])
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
