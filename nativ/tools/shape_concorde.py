#!/usr/bin/env python3
"""Writes flugzeuge/concorde.flugzeug, the Aerospatiale/BAC Concorde as it flew in service: python3 tools/shape_concorde.py flugzeuge/concorde.flugzeug
Published figures: length 61.66 m, span 25.6 m, height 12.2 m, wing 358.25 m2 with a root chord of 27.66 m, hull 2.87 m wide and 3.30 m high, fin 33.9 m2, nose gear 18.7 m behind the nose, main gear 18.2 m behind that,
track 7.72 m, engine pairs 11 m apart, front edge of the root chord 21.57 m behind the datum of the FAA type certificate. The outline between these figures is drawn by eye. z = distance from the nose minus 33.8 m, the centre of gravity at 53.5 % of the root chord."""
import math, sys
from plane_kit import *
from outside_parts import *
D = math.pi / 180; out = []
def w(*l):
    for x in l: out.extend(x if isinstance(x, list) else [x])
def both(*l): w('both', *l); w('end')
span = lambda a, b, n: [lerp(a, b, i / n) for i in range(n + 1)]
# ---------------------------------------------------------------- hull; in front of it the nose, which is a part of its own
w('part body', 'hull H 30 curve=cubic step=.5,.12,-26.6,-19 seg=64 caps=3', '# z, half width, top, bottom, middle, roundness',
  *[nums(*r) for r in ((-26.6, .870, .66, -.980, -.12, 2.1), (-26.2, .920, .95, -1.02, -.10, 2.15), (-25.8, .965, 1.24, -1.05, -.06, 2.2), (-25.4, 1.005, 1.46, -1.08, -.02, 2.25), (-25.0, 1.045, 1.595, -1.115, .02, 2.3), (-23.8, 1.145, 1.76, -1.20, .11, 2.25), (-21.8, 1.285, 1.89, -1.30, .24, 2.1), (-19.8, 1.385, 1.94, -1.34, .29, 2), (-17.3, 1.435, 1.95, -1.35, .30, 2),
    (6.2, 1.435, 1.95, -1.35, .30, 2), (9.2, 1.42, 1.95, -1.27, .34, 2), (12.2, 1.36, 1.95, -1.05, .45, 2), (16.2, 1.17, 1.93, -.60, .67, 2), (20.2, .88, 1.84, -.06, .90, 2), (24.2, .50, 1.66, .52, 1.09, 2), (26.7, .21, 1.46, .92, 1.19, 2), (27.86, .04, 1.27, 1.19, 1.23, 2))])
NR = [(-33.00, .040, -.150, -.230, -.190, 2, 2), (-32.3, .150, -.060, -.330, -.19, 2, 2), (-31.3, .280, .090, -.450, -.18, 2, 2), (-30.3, .400, .235, -.565, -.17, 2, 2), (-29.2, .540, .385, -.690, -.16, 2, 2), (-28.4, .640, .470, -.780, -.15, 2.05, 2), (-27.6, .745, .560, -.870, -.14, 2.1, 2), (-26.62, .868, .640, -.978, -.12, 2.1, 2)]
nose = Hull(NR)
w(loft([[(x * k, -.15 + (y + .15) * k, z) for x, y, _ in nose.ring(-26.62)] for z, k in ((-27.5, .80), (-26.7, .955), (-26.55, .955))], 37, caps=1, crease=.4)) # sleeve that shows in the gap when the nose is down
w('part tip', nose.skin(60, .25, n=48), loft([nose.ring(-26.62, 0, 48), [(x * .9, y * .9, -26.63) for x, y, _ in nose.ring(-26.62, 0, 48)]], 37, caps=2, crease=.8), tube([(0, -.19, -33.8), (0, -.19, -33.55), (0, -.19, -32.95)], [.012, .016, .036], 4, 12))
w(loft([[nose.point(z, k * 7 * D, .004) for k in range(-6, 7)] for z in span(-28.7, -26.64, 8)], 44, closed=False, crease=.3)) # dark bay of the visor
for s in (-1, 1): w(tube([(.36 * s, -.42, -30.2), (.42 * s, -.44, -30.24), (.425 * s, -.44, -30.5)], [.018, .014, .007], 4, 8)) # pitot tubes
# ---------------------------------------------------------------- visor: glazed cover in front of the windscreen, sinks into the nose
HB = Hull([(-26.6, .870, .66, -.980, -.12, 2.1, 2.1), (-26.2, .920, .95, -1.02, -.10, 2.15, 2.15), (-25.8, .965, 1.24, -1.05, -.06, 2.2, 2.2), (-25.4, 1.005, 1.46, -1.08, -.02, 2.25, 2.25), (-25.0, 1.045, 1.595, -1.115, .02, 2.3, 2.3)]) # front of the hull once more
def inhull(z, x, y, g_=.022): hw, t, b, m, e, _ = HB.at(z); h = (t - m if y > m else m - b) + g_; return (abs(x) / (hw + g_)) ** e + (abs(y - m) / h) ** e < 1
def vs(z): return smooth_table([(-29.35, .34, .37, .28), (-28.6, .47, .605, .31), (-27.6, .60, .905, .37), (-26.6, .72, 1.195, .46), (-25.8, .80, 1.415, .72), (-25.30, .80, 1.535, 1.02)], z) # half width, top, lower edge
def arch(z, g=0.0, n=20, e=.86, k=.72):
    hw, yt, yb = vs(z); r = []
    for i in range(n + 1): a = math.pi * (i / n - .5); s, c = math.sin(a), max(math.cos(a), 0); r.append((math.copysign(abs(s) ** e, s) * (hw + g), yb + (yt + g - yb) * c ** k, z))
    for i, (x, y, z_) in enumerate(r): # never inside the hull, where the pilots would see it
        if z < HB.rows[0][0]: break
        c0 = HB.at(z)[3]; lim = lambda k: (x * k, c0 + (y - c0) * k); k = 1.0
        while k < 1.6 and inhull(z, *lim(k)): k += .01
        r[i] = (*lim(k), z)
    return r
zz = lambda a, b, n: [arch(z) for z in span(a, b, n)]
w('part vis', loft(zz(-29.35, -28.55, 6), 60, closed=False, crease=.2), loft(zz(-25.62, -25.30, 4), 60, closed=False, crease=.2)); fr = lambda p, r, m=60: tube(p, r, m, 6)
w(fr(arch(-29.35), .012), *[fr([arch(z)[i] for z in span(-29.35, -25.30, 16)], r) for i, r in ((0, .018), (20, .018), (10, .016), (5, .014), (15, .014))], fr(arch(-28.55), .018), fr(arch(-27.0), .014), fr(arch(-25.62), .016), fr(arch(-25.30), .010))
w('part vig', loft(zz(-28.55, -25.62, 14), 61, closed=False, crease=.2))
# ---------------------------------------------------------------- wing: ogee front edge, thin, drooped in front; own lofts because the elevons have the same depth along the span
LR = [(1.0, -1.6), (1.44, 0), (1.8, 2.05), (2.2, 3.95), (2.7, 5.85), (3.3, 7.8), (4, 9.75), (5, 12.2), (6, 14.35), (7, 16.25), (8, 18.0), (9, 19.7), (10, 21.4), (11, 23.2), (11.8, 24.85), (12.35, 26.2), (12.68, 27.2), (12.8, 27.75)]
LE = lambda x: -14.8 + smooth_table(LR, abs(x))[0]; TE = lambda x: 12.86 + .038 * abs(x); C = lambda x: TE(x) - LE(x); T = lambda x: lerp(.030, .0215, clamp((abs(x) - 1.4) / 5, 0, 1)); HF = lambda x: TE(x) - 1.75
YB = lambda x: -.80 - .033 * (abs(x) - 1.4) - .0016 * (abs(x) - 1.4) ** 2; DR = lambda x: smooth_table([(1, .03), (1.44, .05), (4, .30), (8, .36), (11, .22), (12.8, .06)], abs(x))[0]
def thick(t, u): return 5 * t * (.2969 * math.sqrt(max(u, 0)) * (1 - .35 * math.exp(-u * 60)) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4)
def mid(x, z): u = clamp((z - LE(x)) / C(x), 0, 1); return YB(x) - DR(x) * (1 - u) ** 2.2
def half(x, z): return thick(T(x), clamp((z - LE(x)) / C(x), 0, 1)) * C(x)
def sheet(xs, z0, z1, mat, n=9, nose=0.0, P=None): # piece of the wing between two lines z0(x) and z1(x), a closed box
    rs = []
    for x in xs:
        a, b = z0(x), z1(x); up = []; dn = []
        for i in range(n):
            k = i / (n - 1); k = k * k if a <= LE(x) + 1e-6 else k; z = lerp(a, b, k); h = half(x, z) * (min(1, .35 + k * 6) if nose else 1); m = mid(x, z); up.append((x, m + h, z)); dn.append((x, m - h, z))
        rs.append(up + dn[::-1])
    return loft(rs, mat, caps=3, crease=.5)
WX = [1.0, 1.25, 1.44, 1.62, 1.8, 2.0, 2.2, 2.45, 2.7, 3.0, 3.3, 3.65, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10, 10.5, 11, 11.4, 11.8, 12.1, 12.35, 12.55, 12.68, 12.76, 12.8]
w('part body')
for s in (-1, 1):
    w(sheet([s * x for x in WX if x <= 12.3], LE, HF, 60, n=24), sheet([s * x for x in (12.3, 12.35, 12.55, 12.68, 12.76, 12.8)], LE, TE, 60, n=16))
    for a, b in ((1.0, 1.70), (3.83, 7.20)): w(sheet([s * x for x in span(a, b, 3)], HF, TE, 60, n=6))
    for x in (2.6, 8.4, 11.0): w(loft([[(x * s + math.cos(a * 30 * D) * rx, mid(x, z) - half(x, z) + math.sin(a * 30 * D) * ry, z) for a in range(12)] for z, rx, ry in ((9.3, .01, .01), (9.8, .07, .10), (10.9, .09, .17), (11.9, .06, .10), (12.7, .01, .01))], 60, crease=.5)) # covers of the control jacks
    w('box 14 %s %s -13.2 .30 .10 .12' % (f(1.36 * s), f(-.98)))
AREA = 2 * sum((C(a) + C(b)) / 2 * (b - a) for a, b in zip(span(1.44, 12.8, 400), span(1.44, 12.8, 400)[1:])) + 2 * 1.44 * 27.66
both('part el1%', sheet(span(1.74, 3.79, 5), lambda x: HF(x) + .02, TE, 60, n=8, nose=1), 'part el2%', sheet(span(7.24, 9.78, 6), lambda x: HF(x) + .02, TE, 60, n=8, nose=1), 'part el3%', sheet(span(9.83, 12.26, 6), lambda x: HF(x) + .02, TE, 60, n=8, nose=1))
def hinge(n, a, b): p, q = (a, mid(a, HF(a)), HF(a)), (b, mid(b, HF(b)), HF(b)); v = norm(sub(q, p)); return 'hinge %s %s %s' % (n, nums(*p), nums(*v))
both(hinge('el1%', 1.74, 3.79), hinge('el2%', 7.24, 9.78), hinge('el3%', 9.83, 12.26))
# ---------------------------------------------------------------- fin with a rudder in two pieces
FR = [(1.45, 9.4, 24.00), (1.95, 11.3, 24.03), (2.3, 12.65, 24.06), (2.8, 14.0, 24.1), (3.6, 15.55, 24.17), (4.6, 17.15, 24.30), (5.6, 18.75, 24.47), (6.4, 20.05, 24.62), (6.95, 21.0, 24.73), (7.12, 21.4, 24.77), (7.2, 21.85, 24.79)]
fL = lambda y: smooth_table(FR, y)[0]; fT = lambda y: smooth_table(FR, y)[1]; RH = lambda y: lerp(21.75, 23.35, (y - 2) / 5.1)
def plate_(ys, z0, z1, n=10, nose=0): # upright piece of the fin
    rs = []
    for y in ys:
        a, b = z0(y), z1(y); r = []; l = []
        for i in range(n): k = i / (n - 1); k = k * k if a <= fL(y) + 1e-6 else k; z = lerp(a, b, k); h = thick(lerp(.026, .030, (y - 1.4) / 5.8), clamp((z - fL(y)) / (fT(y) - fL(y)), 0, 1)) * (fT(y) - fL(y)) * (min(1, .35 + k * 6) if nose else 1); r.append((h, y, z)); l.append((-h, y, z))
        rs.append(r + l[::-1])
    return loft(rs, 35, caps=3, crease=.5)
YS = [1.45, 1.7, 1.95, 2.1, 2.3, 2.55, 2.8, 3.2, 3.6, 4.1, 4.6, 5.1, 5.6, 6.0, 6.4, 6.7, 6.95]
w('part body', plate_(YS, fL, RH, 16), plate_([1.45, 1.7, 1.95, 2.16], RH, fT), plate_([6.95, 7.05, 7.12, 7.17, 7.2], fL, fT, 14)); w('hinge rud 0 2 21.75 %s' % nums(*norm((0, 5.1, 1.6))))
w('part rul', plate_(span(2.18, 4.38, 5), lambda y: RH(y) + .02, fT, 8, 1), 'part rup', plate_(span(4.41, 6.93, 6), lambda y: RH(y) + .02, fT, 8, 1))
# ---------------------------------------------------------------- two boxes with two engines each: raked intakes, round nozzles with the shells of the reverser
CX, NY, NX = 5.5, -1.60, .80
def rr(z, hw, top, bot, e=.22, k=0.0, n=56, cx=CX): # rounded rectangle; k: lower edge lies that much further back
    o = []; cy, hh = (top + bot) / 2, (top - bot) / 2
    for i in range(n): a = (i + .5) / n * 2 * math.pi; c, s = math.cos(a), math.sin(a); y = cy + math.copysign(abs(s) ** e, s) * hh; o.append((cx + math.copysign(abs(c) ** e, c) * hw, y, z + k * (top - y) / (top - bot)))
    return o
OUT = [(3.0, 1.675, -1.425, -2.965, .20, 1.05), (4.3, 1.72, -1.36, -3.0, .22, .8), (6.5, 1.725, -1.27, -2.99, .24, .3), (9, 1.72, -1.18, -2.86, .28, 0), (10.8, 1.68, -1.07, -2.62, .34, 0), (12.2, 1.58, -.97, -2.37, .45, 0), (13.0, 1.50, -.95, -2.27, .55, 0)]
def box(z, d=0.0, dz=0.0): i = max(0, min(len(OUT) - 2, sum(z >= q[0] for q in OUT) - 1)); q = mix(OUT[i], OUT[i + 1], clamp((z - OUT[i][0]) / (OUT[i + 1][0] - OUT[i][0]), 0, 1)); return rr(z + dz, q[1] - d, q[2] - d, q[3] + d, q[4], q[5])
def rear(z, d, r, q): c = CX + q * NX; p = rim([(x, y) for x, y, _ in box(13.0, d)], CX + q * NX, NY, r, z, 48, CX); return p if r > 1 else [(c + (x - c) * k, NY + (y - NY) * k, z) for x, y, z in p for k in (max(1, .655 / math.hypot(x - c, y - NY)),)] # never inside the nozzle
def strip(a, b, h=.004, wd=.007): t = norm(sub(b, a)); n = (-t[2], 0, t[0]); return loft([[(lambda q: (q[0], BOT(q[2]) - h, q[2]))(add(mix(a, b, k), mul(n, s * wd))) for s in (-1, 0, 1)] for k in (0, .33, .67, 1)], 83, closed=False) # seal of a flap in the lower side
BOT = lambda z: min(p[1] for p in box(z)) # height of the lower side, behind the raked front
both('part eng%', loft([box(3.0, .010), box(3.0, .003, .010), box(3.0, 0, .035)] + [box(q[0]) for q in OUT[1:-2]] + [box(12.2)], 62, crease=.5), loft([box(12.2, -.004), box(12.24, -.004), box(12.6, -.002), box(13.0)], 85, crease=.5), # box with sharp lips, bare metal at its end
  loft([box(3.0, .010), box(3.0, .018, .006), box(3.0, .028, .040), box(3.0, .034, .13)], 71, crease=.4), loft([box(3.0, .034, .13), rr(4.6, 1.655, -1.44, -2.93, .20, .42), rr(6.2, 1.64, -1.44, -2.90, .20, 0), rr(8.0, 1.61, -1.40, -2.82, .26)], 76, crease=.5), loft([rr(8.0, 1.62, -1.39, -2.83, .26), rr(8.01, .5, -1.9, -2.3, .6)], 86, caps=2, crease=.5),
  # wall between the two intakes, thin and sharp in front
  loft([[(CX + a, lerp(-1.41, -2.950 if z0 < 3.2 else -2.955 if z0 < 7 else -2.84, t), lerp(z0, z1, t)) for a, z0, z1 in ((.008, 2.70, 3.86), (.016, 2.74, 3.90), (.040, 3.05, 4.15), (.075, 3.55, 4.60), (.085, 4.6, 5.2), (.085, 8.0, 8.0), (-.085, 8.0, 8.0), (-.085, 4.6, 5.2), (-.075, 3.55, 4.60), (-.040, 3.05, 4.15), (-.016, 2.74, 3.90), (-.008, 2.70, 3.86))] for t in (0, .5, 1)], 76, caps=3, crease=.6),
  # ramps: the front one leads down from the upper lip, behind the gap for the slow air the rear one leads up again
  *[l for q in (-1, 1) for l in loft([[(CX + q * lerp(.10, 1.635, u), y + dy, z) for u, dy in ((0, 0), (1, 0), (1, .035), (0, .035))] for z, y in ((3.12, -1.462), (3.30, -1.490), (4.10, -1.725), (4.82, -1.945), (4.90, -1.955))], 76, caps=3, crease=.8) + loft([[(CX + q * lerp(.10, 1.625, u), y + dy, z) for u, dy in ((0, 0), (1, 0), (1, .035), (0, .035))] for z, y in ((5.03, -1.965), (5.10, -1.962), (5.80, -1.80), (6.60, -1.57), (7.0, -1.46))], 76, caps=3, crease=.8)
    + tube([(CX + q * .12, -1.944, 4.93), (CX + q * 1.62, -1.944, 4.93)], .022, 82, 10) + quad((CX + q * .10, -1.60, 4.95), (CX + q * 1.63, -1.60, 4.95), (CX + q * 1.63, -1.95, 5.0), (CX + q * .10, -1.95, 5.0), 86)],
  *[l for q in (-1, 1) for a, b in (((.22, 5.35), (1.36, 5.35)), ((.22, 6.45), (1.36, 6.45)), ((.22, 5.35), (.22, 6.45)), ((1.36, 5.35), (1.36, 6.45))) for l in strip((CX + q * a[0], BOT(a[1]), a[1]), (CX + q * b[0], BOT(b[1]), b[1]))], # flap that lets air out or in
  loft([[(CX + a * h, y, z) for a, y in ((-1, b), (1, b), (1, -1.05), (-1, -1.05))] for z, h, b in ((3.4, .03, -1.40), (3.7, .34, -1.40), (4.1, .75, -1.40), (4.6, 1.16, -1.40), (5.2, 1.42, -1.40), (6.0, 1.56, -1.38), (9.0, 1.56, -1.24), (11.5, 1.56, -1.12))], 60, caps=3, crease=.7),
  *[l for q in (-1, 1) for l in loft([rear(13.0, 0, 9, q), rear(13.004, .003, 9, q), rear(13.0, .004, .716, q), rear(12.96, .005, .712, q)], 85, crease=.7)
    + lathe([(12.60, .684), (12.96, .698), (13.10, .702), (13.105, .708), (13.14, .708), (13.145, .702), (13.36, .702), (13.365, .706), (13.44, .706), (13.452, .698), (13.450, .672), (13.436, .655), (13.28, .628), (13.12, .592), (12.70, .588)], 72, CX + q * NX, NY, 52, crease=.6) + lathe([(12.72, .590), (12.70, .555)], 86, CX + q * NX, NY, 52)
    + lathe([(12.68, .572), (12.90, .572), (12.96, .566), (13.25, .518), (13.50, .474), (13.515, .468), (13.512, .458), (13.495, .454), (13.25, .496), (12.95, .530), (12.60, .505), (12.2, .455)], 77, CX + q * NX, NY, 72, crease=.6) # nozzle of the engine inside the shell of the box
    + lathe([(12.2, .455), (11.6, .435), (11.0, .43), (11.0, .01)], 86, CX + q * NX, NY, 40, 2, .5) + lathe([(11.62, .185), (11.53, .200), (11.62, .215)], 73, CX + q * NX, NY, 40, crease=.6) + lathe([(11.62, .325), (11.53, .342), (11.62, .359)], 73, CX + q * NX, NY, 40, crease=.6)
    + [m for i in range(8) for m in vane(CX + q * NX, NY, (i + .5) * math.pi / 4, .12, .437, 11.50, 11.60, .022, 73)] + lathe([(11.02, .25), (11.2, .23), (11.45, .16), (11.66, .08), (11.76, .02)], 73, CX + q * NX, NY, 32, 2)
    + turned([(-.030, .058), (-.025, .070), (.030, .070), (.035, .058)], 72, (CX + q * (NX + .728), NY, 13.75), 0, 20)])
def shell(up): # one half of the round shell behind an engine pair, both engines: outer and inner sheet, two ribs, cut out at the sides like a fish's mouth
    o = []
    for q in (-1, 1):
        ring = []
        for v in (0, 3, 8, 15, 24, 34, 45, 56, 67, 78, 90, 102, 113, 124, 135, 146, 156, 165, 172, 177, 180):
            a = (v if up else -v) * D; e = 14.56 - .30 * abs(math.cos(a)) ** 5; g = lambda r, z: (CX + q * NX + math.cos(a) * r, NY + math.sin(a) * r * .985 + (.006 if up else -.006), z)
            ring.append([g(r, z) for r, z in ((.672, 13.45), (.706, 13.452), (.722, 13.47), (.726, 13.60), (.740, 13.605), (.741, 13.645), (.728, 13.65), (.728, 14.02), (.741, 14.025), (.740, 14.065), (.724, 14.07), (lerp(.712, .702, .5), e - .06), (.698, e), (.690, e + .004), (.682, e - .004), (.678, e - .08), (.682, 13.9), (.676, 13.6))])
        o += loft(ring, 72, caps=3, crease=.7)
    return o
both('part bku%', shell(1), 'part bkd%', shell(0))
both(*['part fl%s%%' % n for n in ()], *[l for n, q in (('mi', -1), ('mo', 1)) for l in ['part fl%s%%' % n] + [m for k in (1.0, .72, .42) for m in ['lathe 65 seg=24 at=%s,%s,0' % (f(CX + q * NX), f(NY))] + [nums(14.0 + 6.0 * t, .50 * k * r) for t, r in ((0, .95), (.17, 1.0), (.30, 1.02), (.45, .93), (.62, .74), (.78, .50), (.90, .27), (1, .04))]]])
# ---------------------------------------------------------------- undercarriage: main legs with four wheels fold inwards, the nose leg folds forward, small tail wheels
G, GZ = 3.86, 3.1
under = lambda x, z: mid(x, z) - half(x, z)
at = lambda y, dx=0, dz=0: (G + dx, y, GZ + dz)
both('part mg%', turned([(-.32, .11), (-.31, .135), (.31, .135), (.32, .11)], 82, at(-1.05), 0, 20), tube([at(y) for y in (-.92, -.94, -1.16, -1.18, -1.95, -1.965, -2.12, -2.135, -2.86, -2.88, -3.05, -3.07)], [.16, .21, .21, .165, .165, .185, .185, .165, .165, .195, .195, .14], 82, 28), tube([at(-2.95), at(-4.16)], .118, 80, 28), tube([at(y) for y in (-4.10, -4.115, -4.22, -4.24, -4.50, -4.52)], [.125, .150, .155, .165, .165, .12], 82, 24),
  tube([(G, -4.40, GZ + a) for a in (-1.00, -.98, -.72, -.66, -.2, .2, .66, .72, .98, 1.00)], [.075, .115, .115, .095, .125, .125, .095, .115, .115, .075], 82, 20), *[turned([(-.56, .050), (-.555, .062), (-.16, .072), (.16, .072), (.555, .062), (.56, .050)], 82, (G, -4.4, GZ + d), 0, 16) for d in (-.84, .84)], # beam and axles
  *[turned([(a - .075, .22), (a - .07, .235), (a + .07, .235), (a + .075, .22)], 4, (G, -4.4, GZ + d), 0, 28) for d in (-.84, .84) for a in (-.19, .19)], # brakes
  tube([at(-2.72, -.10), (2.95, -1.98, GZ), (2.05, -1.05, GZ)], [.078, .070, .062], 82, 14), tube([(3.10, -2.10, GZ), (2.70, -1.72, GZ)], .100, 82, 14), tube([at(-2.78, 0, -.12), at(-1.95, 0, -.95), at(-1.05, 0, -1.75)], [.078, .070, .062], 82, 14), tube([at(-2.10, 0, -.80), at(-1.72, 0, -1.15)], .098, 82, 14), tube([at(-2.02, -.16), (2.75, -1.30, GZ + .05)], [.055, .045], 82, 12), # braces and jack
  scissors(at(-2.98, 0, .175), at(-4.14, 0, .145), (0, 0, .30), .22, th=.030), tube([at(-3.02, .10, -.16), at(-4.30, .06, -.60)], .040, 82, 12), tube([at(-3.35, .088, -.275), at(-3.95, .069, -.48)], .058, 82, 14), # links, pitch damper of the beam
  *[tube([at(-1.10, s, .150), at(-2.90, s, .205), at(-3.35, s, .33), at(-3.90, s, .30), at(-4.25, s * 1.3, .20), (G + s * 2.0, -4.30, GZ + e)], .014, 83, 8) for s, e in ((-.09, -.62), (-.05, .62), (.09, .62), (.05, -.62))], *[tube([at(y, -.10, .185), at(y, .10, .185)], .026, 82, 8) for y in (-1.5, -2.4)],
  *[tube([at(y, .14), at(y + .02, .318)], .030, 82, 10) for y in (-1.55, -2.55)],
  'part md%', door([[(G + lerp(.340, .310, t) + .045 * u * u * (1 - t), lerp(-1.12, -3.25, t), GZ + (lerp(-.95, -.72, t) if u < 0 else lerp(.75, .55, t)) * abs(u)) for u in (-1, -.5, 0, .5, 1)] for t in (0, .02, .35, .7, .97, 1)], .045, lambda p: (-1, 0, 0), ribs=5),
  *[l for n, d in (('ma', -.84), ('mb', .84)) for l in ('part %s%%' % n, *[k for a in (-.345, .345) for k in wheel((G + a, -4.4, GZ + d), .60, .38, 44, .56)])])
HB_ = lambda x, d=.006: .30 - 1.65 * math.sqrt(1 - (x / 1.435) ** 2) - d # lower side of the hull
SL = lambda x, z: (x, under(x, z) - .012, z) # below the wing: narrow openings for leg and braces, the rest is closed by doors while the wheels are down
both('part well%', quad((.12, -1.362, GZ - 1.6), (.80, -1.115, GZ - 1.6), (.80, -1.115, GZ + 1.6), (.12, -1.362, GZ + 1.6), 3), loft([[SL(x, GZ + a) for a in (-.24, 0, .24)] for x in (1.95, 2.6, 3.3, 4.12)], 3, closed=False), loft([[SL(x, GZ + a) for x in (G - .24, G, G + .26)] for a in (-1.92, -1.1, -.235)], 3, closed=False),
  *[loft([[add(SL(*lerp2), (0, -.002, 0)) for lerp2 in ((a[0] + e[0], a[1] + e[1]), (b[0] + e[0], b[1] + e[1]), (b[0] + e[0], b[1] + e[1] + .0001))] for e in ((0, 0), g)], 83, closed=False) for a, b, g in (((1.42, GZ - 1.30), (3.62, GZ - 1.30), (0, .016)), ((1.42, GZ + 1.20), (4.12, GZ + 1.20), (0, .016)), ((1.42, GZ - 1.30), (1.42, GZ + 1.20), (.016, 0)), ((4.12, GZ + .24), (4.12, GZ + 1.20), (.016, 0)))],
  'part wd%', door([[(x, lerp(-1.385, -1.13, (x - .10) / .82), z) for x in (.10, .37, .65, .92)] for z in (GZ - 1.65, GZ - .8, GZ, GZ + .8, GZ + 1.65)], .035, lambda p: (-.3, 1, 0), ribs=6))
NZ = -15.1; nt = lambda y, dx=0, dz=0: (dx, y, NZ + dz)
w('part ng', turned([(-.40, .070), (-.39, .085), (.39, .085), (.40, .070)], 82, nt(-.82), 0, 18), tube([nt(y) for y in (-.72, -.74, -.92, -.94, -1.95, -1.965, -2.08, -2.095, -2.90, -2.92, -3.12, -3.14)], [.12, .145, .145, .112, .112, .132, .132, .112, .112, .140, .140, .095], 82, 26), tube([nt(-3.05), nt(-4.42)], .080, 80, 26), tube([nt(y) for y in (-4.36, -4.375, -4.50, -4.70, -4.715)], [.085, .105, .110, .100, .07], 82, 22), turned([(-.35, .040), (-.345, .050), (-.09, .058), (.09, .058), (.345, .050), (.35, .040)], 82, nt(-4.61), 0, 16),
  tube([nt(-2.98, 0, -.10), nt(-2.05, 0, -1.02), nt(-1.18, 0, -1.90)], [.066, .060, .052], 82, 14), tube([nt(-2.30, 0, -.77), nt(-1.85, 0, -1.22)], .084, 82, 14), *[tube([nt(-2.62, .125 * s, .02), nt(-2.18, .125 * s, .02)], .040, 82, 12) for s in (-1, 1)], # brace to the front, steering jacks
  scissors(nt(-3.06, 0, .125), nt(-4.42, 0, .095), (0, 0, .28), .15, th=.024), *[tube([nt(-1.0, s * .05, .115), nt(-2.95, s * .05, .155), nt(-3.45, s * .05, .30), nt(-4.0, s * .05, .28), nt(-4.45, s * .06, .12)], .011, 83, 8) for s in (-1, 1)],
  # board behind the wheels that keeps the spray away from the engines
  door([[(x, y - .10 * (x / .56) ** 2 * (1 - t) + .05 * t, NZ + .60 + .13 * t - .10 * (x / .56) ** 2) for x in (-.56, -.42, -.21, 0, .21, .42, .56)] for t, y in ((0, -4.66), (.5, -4.50), (1, -4.34))], .022, lambda p: (0, .5, -1), 82, 82), *[tube([nt(-4.55, s * .06, .08), nt(-4.50, s * .20, .40), nt(-4.47, s * .24, .60)], .020, 82, 8) for s in (-1, 1)])
for s in (-1, 1): w(['lathe 82 seg=28 caps=1 at=%s,-2.35,0' % f(.21 * s)] + [nums(NZ + a, r) for a, r in ((-.02, .03), (-.04, .07), (-.10, .108), (-.205, .114), (-.215, .111), (-.205, .104))], ['lathe 14 seg=28 caps=2 at=%s,-2.35,0' % f(.21 * s)] + [nums(NZ + a, r) for a, r in ((-.202, .105), (-.212, .085), (-.219, .045))], tube([nt(-2.35, .08 * s, 0), nt(-2.35, .21 * s, -.04)], .030, 82, 10))
w('part nw', *[wheel((.235 * s, -4.61, NZ), .39, .25, 44, .56) for s in (-1, 1)])
both('part nd%', door([[(lerp(.46, .49, t) + .02 * math.sin(math.pi * t), lerp(-1.25, -1.80, t), z) for t in (0, .35, .7, 1)] for z in (NZ - 4.28, NZ - 2.7, NZ - 1.1, NZ + .48)], .030, lambda p: (-1, 0, 0), ribs=9)); w('part nwell', loft([[(x, HB_(x, .012), z) for x in (-.45, -.3, -.1, .1, .3, .45)] for z in (NZ - 4.3, NZ - 1.9, NZ + .5)], 3, closed=False))
w('part tb', tube([(0, y, 19.0) for y in (.05, -.42, -.435, -.52, -.53, -.80)], [.075, .075, .088, .088, .055, .055], 82, 16), tube([(0, -.70, 19.0), (0, -.46, 18.45), (0, -.25, 18.0)], [.045, .042, .038], 82, 12), turned([(-.19, .026), (.19, .026)], 82, (0, -.82, 19), 0, 12), *[wheel((.11 * s, -.82, 19), .17, .11, 32, .56) for s in (-1, 1)])
shape = out; out = []
# ---------------------------------------------------------------- cockpit
exec(open(__file__.replace('shape_concorde.py', 'cockpit_concorde.py'), encoding='utf-8').read())
cockpit = out; shape += ['part vis', *VIS, 'part cabin', *D, 'both', *SIDE, 'end'] # lining, frames and seats of the flight deck, only seen from inside; dark inner side of the visor's frames
HEAD = open(__file__.replace('shape_concorde.py', 'head_concorde.txt'), encoding='utf-8').read()
MOVE = '''[move]
curve visz flapdeg 0 0 2.8 1 # the visor first slides forward, clear of the windscreen ...
curve visy flapdeg 0 0 3.5 0 7 1 # ... and only then sinks and tilts into the nose
curve nosea flapdeg 7 0 12 5 19.5 12.5
move body
move tip R 0 -.62 -26.7 1 0 0 nosea -1d
move vis R 0 -.62 -26.7 1 0 0 nosea -1d T 0 0 -1.30 visz T 0 -.20 0 visy R 0 .37 -29.35 1 0 0 visy 11.6d
move vig R 0 -.62 -26.7 1 0 0 nosea -1d T 0 0 -1.30 visz T 0 -.20 0 visy R 0 .37 -29.35 1 0 0 visy 11.6d
both
move el1% H el1% one 2d H el1% trimi 1 H el1% ele 1 H el1% ail% 6d
move el2% H el2% one 2d H el2% trimi 1 H el2% ele 1 H el2% ail% 9d
move el3% H el3% one 2d H el3% trimi 1 H el3% ele 1 H el3% ail% 9d
move eng%
move bku% R 0 -1.60 13.75 1 0 0 rev 62d
move bkd% R 0 -1.60 13.75 1 0 0 rev -62d
move flmi% ? ab .02 S 4.70 -1.60 14.0 .85 .85 .30 abinv
move flmo% ? ab .02 S 6.30 -1.60 14.0 .85 .85 .30 abinv
move well% ? stay .01
move wd% R .10 -1.385 0 0 0 1 doors -80d
move mg% ! swing .999 T 0 1 0 comp% R 3.86 -1.05 0 0 0 1 swing -90d T 0 .70 0 swing
move md% ! swing .999 T 0 1 0 comp% R 3.86 -1.05 0 0 0 1 swing -90d T 0 .70 0 swing
move ma% ! swing .999 T 0 1 0 comp% R 3.86 -1.05 0 0 0 1 swing -90d T 0 .70 0 swing R 3.86 -4.4 2.26 1 0 0 wheel% -1
move mb% ! swing .999 T 0 1 0 comp% R 3.86 -1.05 0 0 0 1 swing -90d T 0 .70 0 swing R 3.86 -4.4 3.94 1 0 0 wheel% -1
move nd% R .46 -1.25 0 0 0 1 swing -88d
end
move rul H rud rud
move rup H rud rud
move nwell ? stay .01
move ng ! swing .999 T 0 1 0 comp0 R 0 -.80 -15.1 1 0 0 swing 95d R 0 0 -15.1 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -.80 -15.1 1 0 0 swing 95d R 0 0 -15.1 0 1 0 steer -1 R 0 -4.61 -15.1 1 0 0 wheel0 -1
move tb ! swing .999 R 0 -.2 19 1 0 0 swing 80d
'''
GAUGES = '\n[gauges]                # round gauges, in millimetres: flight instruments (both pilots look at the same picture), engines, autopilot, flight engineer\n' + '\n'.join(g) + '\n'
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + GAUGES + '\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
print('wing area %.1f m2 (358.25)' % AREA)
