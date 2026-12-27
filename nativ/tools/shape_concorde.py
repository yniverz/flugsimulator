#!/usr/bin/env python3
"""Writes flugzeuge/concorde.flugzeug, the Aerospatiale/BAC Concorde as it flew in service: python3 tools/shape_concorde.py flugzeuge/concorde.flugzeug
Published figures: length 61.66 m, span 25.6 m, height 12.2 m, wing 358.25 m2 with a root chord of 27.66 m, hull 2.87 m wide and 3.30 m high, fin 33.9 m2, nose gear 18.7 m behind the nose, main gear 18.2 m behind that,
track 7.72 m, engine pairs 11 m apart, front edge of the root chord 21.57 m behind the datum of the FAA type certificate. The outline between these figures is drawn by eye. z = distance from the nose minus 33.8 m, the centre of gravity at 53.5 % of the root chord."""
import math, sys
from plane_kit import *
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
both('part eng%', loft([rr(3.02, 1.655, -1.445, -2.945, .20, 1.05), rr(3.0, 1.675, -1.425, -2.965, .20, 1.05), rr(3.05, 1.70, -1.405, -2.985, .20, 1.05), rr(4.3, 1.72, -1.36, -3.0, .22, .8), rr(6.5, 1.725, -1.27, -2.99, .24, .3), rr(9, 1.72, -1.18, -2.86, .28), rr(10.8, 1.68, -1.07, -2.62, .34), rr(12.2, 1.58, -.97, -2.37, .45), rr(13.0, 1.50, -.95, -2.27, .55)], 62, crease=.5),
  loft([rr(12.99, 1.50, -.95, -2.27, .55), rr(13.0, 1.2, -1.2, -2.0, .7)], 37, caps=2, crease=.8),
  loft([rr(3.02, 1.655, -1.445, -2.945, .20, 1.05), rr(3.9, 1.63, -1.47, -2.92, .22, .8), rr(6.2, 1.60, -1.50, -2.86, .3, 0)], 76, caps=2, crease=.5), quad((CX - 1.6, -1.52, 6.18), (CX + 1.6, -1.52, 6.18), (CX + 1.6, -2.85, 6.18), (CX - 1.6, -2.85, 6.18), 3),
  slab((CX - 1.64, -1.455, 3.15), (CX + 1.64, -1.455, 3.15), (CX + 1.62, -2.02, 5.2), (CX - 1.62, -2.02, 5.2), .02, 76), slab((CX - 1.62, -2.02, 5.2), (CX + 1.62, -2.02, 5.2), (CX + 1.60, -1.80, 6.17), (CX - 1.60, -1.80, 6.17), .02, 76),
  loft([[(CX + a, y, z) for a, y, z in ((-h, -1.43, z0), (h, -1.43, z0), (h, -2.96, z1), (-h, -2.96, z1))] for h, z0, z1 in ((.012, 2.72, 3.82), (.075, 3.15, 4.25), (.085, 6.2, 6.2))], 60, caps=3, crease=.6),
  loft([[(CX - h, -1.40, z), (CX + h, -1.40, z), (CX + h, -1.05, z), (CX - h, -1.05, z)] for z, h in ((3.4, .05), (4.6, 1.2), (6.0, 1.56), (11.5, 1.56))], 60, caps=3, crease=.7),
  *[l for q in (-1, 1) for l in (['lathe 72 seg=36 at=%s,%s,0' % (f(CX + q * NX), f(NY))] + [nums(*p) for p in ((12.4, .655), (13.05, .690), (13.45, .690), (13.47, .64), (12.9, .60))] + ['lathe 77 seg=32 at=%s,%s,0' % (f(CX + q * NX), f(NY))] + [nums(*p) for p in ((12.6, .56), (13.1, .53), (13.55, .46), (13.54, .43), (12.9, .47), (12.0, .47))] + ['lathe 3 seg=28 caps=2 at=%s,%s,0' % (f(CX + q * NX), f(NY)), nums(12.02, .47), nums(12.0, .1), 'lathe 73 seg=24 caps=2 at=%s,%s,0' % (f(CX + q * NX), f(NY)), nums(12.0, .24), nums(12.35, .18), nums(12.6, .04)])])
def shell(up): # one half of the round shell behind an engine pair, both engines
    o = []
    for q in (-1, 1):
        a = [(-6 + 12 * 0 + i * 180 / 16) for i in range(17)]; R = lambda r, z: [(CX + q * NX + math.cos((v if up else -v) * D) * r, NY + math.sin((v if up else -v) * D) * r * .985 + (.004 if up else -.004), z) for v in a]
        o += loft([R(.66, 14.55), R(.70, 14.5), R(.725, 14.0), R(.715, 13.42), R(.675, 13.40), R(.68, 13.9), R(.66, 14.55)], 72, closed=False, crease=.6)
    return o
both('part bku%', shell(1), 'part bkd%', shell(0))
both(*['part fl%s%%' % n for n in ()], *[l for n, q in (('mi', -1), ('mo', 1)) for l in ['part fl%s%%' % n] + [m for k in (1.0, .72, .42) for m in ['lathe 65 seg=24 at=%s,%s,0' % (f(CX + q * NX), f(NY))] + [nums(14.0 + 6.0 * t, .50 * k * r) for t, r in ((0, .95), (.17, 1.0), (.30, 1.02), (.45, .93), (.62, .74), (.78, .50), (.90, .27), (1, .04))]]])
# ---------------------------------------------------------------- undercarriage: main legs with four wheels fold inwards, the nose leg folds forward, small tail wheels
G, GZ = 3.86, 3.1
both('part mg%', tube([(G, -.95, GZ), (G, -3.05, GZ)], .165, 82, 18), tube([(G, -3.0, GZ), (G, -4.32, GZ)], .115, 80, 18), tube([(G, -4.38, GZ - .84), (G, -4.38, GZ + .84)], .105, 82, 12), tube([(G, -2.75, GZ), (2.05, -1.05, GZ)], .075, 82, 10), tube([(G, -2.9, GZ - .1), (G, -1.05, GZ - 1.75)], .075, 82, 10), tube([(G, -3.05, GZ + .17), (G, -3.62, GZ + .42), (G, -4.2, GZ + .15)], .045, 82, 8),
  *[tube([(G - .50, -4.4, GZ + d), (G + .50, -4.4, GZ + d)], .065, 82, 12) for d in (-.84, .84)], 'part md%', slab((G + .34, -1.12, GZ - .95), (G + .34, -1.12, GZ + .75), (G + .30, -3.25, GZ + .55), (G + .30, -3.25, GZ - .75), .03, 60),
  *[l for n, d in (('ma', -.84), ('mb', .84)) for l in ('part %s%%' % n, 'wheel %s -4.4 %s .60 .38' % (f(G - .345), f(GZ + d)), 'wheel %s -4.4 %s .60 .38' % (f(G + .345), f(GZ + d)))])
under = lambda x, z: mid(x, z) - half(x, z)
both('part well%', quad((.12, -1.362, GZ - 1.6), (.80, -1.115, GZ - 1.6), (.80, -1.115, GZ + 1.6), (.12, -1.362, GZ + 1.6), 3), *[l for a, b in ((1.42, 2.6), (2.6, 4.15)) for l in quad(*[(x, under(x, z) - .012, z) for x, z in ((a, GZ - 1.3), (b, GZ - 1.3), (b, GZ + 1.2), (a, GZ + 1.2))], 3)],
  'part wd%', slab((.10, -1.385, GZ - 1.65), (.92, -1.13, GZ - 1.65), (.92, -1.13, GZ + 1.65), (.10, -1.385, GZ + 1.65), .025, 60))
NZ = -15.1
w('part ng', tube([(0, -.80, NZ), (0, -3.1, NZ)], .115, 82, 16), tube([(0, -3.05, NZ), (0, -4.55, NZ)], .078, 80, 16), tube([(-.34, -4.61, NZ), (.34, -4.61, NZ)], .05, 82, 12), tube([(0, -2.9, NZ), (0, -1.2, NZ - 1.9)], .06, 82, 10), tube([(0, -3.0, NZ + .1), (0, -3.6, NZ + .36), (0, -4.3, NZ + .1)], .035, 82, 8), slab((-.42, -4.52, NZ + .50), (.42, -4.52, NZ + .50), (.42, -4.28, NZ + .62), (-.42, -4.28, NZ + .62), .02, 31), *['rbox 14 %s -2.35 %s .22 .22 .08 round=.45' % (f(.19 * s), f(NZ - .14)) for s in (-1, 1)])
w('part nw', 'wheel -.235 -4.61 %s .39 .25' % f(NZ), 'wheel .235 -4.61 %s .39 .25' % f(NZ))
both('part nd%', slab((.46, -1.25, NZ - 4.3), (.46, -1.25, NZ + .5), (.49, -1.80, NZ + .4), (.49, -1.80, NZ - 4.2), .02, 60)); w('part nwell', quad((-.45, -1.335, NZ - 4.3), (.45, -1.335, NZ - 4.3), (.45, -1.335, NZ + .5), (-.45, -1.335, NZ + .5), 3))
w('part tb', tube([(0, -.2, 19.0), (0, -.80, 19.0)], .07, 82, 12), tube([(0, -.72, 19.0), (0, -.25, 18.0)], .045, 82, 8), 'wheel -.11 -.82 19 .17 .11', 'wheel .11 -.82 19 .17 .11')
shape = out; out = []
# ---------------------------------------------------------------- cockpit
exec(open(__file__.replace('shape_concorde.py', 'cockpit_concorde.py'), encoding='utf-8').read())
cockpit = out; shape += ['part vis', *VIS, 'part cabin', *D, 'both', *SIDE, 'end'] # lining, frames and seats of the flight deck, only seen from inside; dark inner side of the visor's frames
HEAD = open(__file__.replace('shape_concorde.py', 'head_concorde.txt'), encoding='utf-8').read()
MOVE = '''[move]
curve visor flapdeg 0 0 7 1
curve nosea flapdeg 7 0 12 5 19.5 12.5
move body
move tip R 0 -.62 -26.7 1 0 0 nosea -1d
move vis R 0 -.62 -26.7 1 0 0 nosea -1d T 0 -.20 -1.30 visor R 0 .37 -29.35 1 0 0 visor 11.6d
move vig R 0 -.62 -26.7 1 0 0 nosea -1d T 0 -.20 -1.30 visor R 0 .37 -29.35 1 0 0 visor 11.6d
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
