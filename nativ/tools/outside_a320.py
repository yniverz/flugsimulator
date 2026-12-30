#!/usr/bin/env python3
# Outside of the A320 for [shape]: fin, sharklet, belly fairing, engines (CFM56-5B), pylons, flap tracks, landing gear and wheel wells. Writes the lines between "# outside NAME" and "# outside NAME end", and the lines of [move] between "# outside moves" and its end.
# Usage: python3 tools/outside_a320.py flugzeuge/a320.flugzeug
# The game's plane is an A320-214: CFM56-5B engines with four pivoting reverser doors, sharklets, 37.57 m. Sizes were taken off photos with the cameras worked out from known lengths (wheelbase 12.64 m, track 7.59 m, fan 1.735 m, tyres 46x17 R20 and 30x8.8 R15).
from outside_kit import *
P_ = sys.argv[1]
WING, HULL = Wing(P_, 'W'), Hull(P_, 'H'); TAIL = Wing(P_, 'T')
BEL = [l for l in open(P_, encoding='utf8') if l.startswith('bulge B ')][0].split(); BEL = [float(x) for x in BEL[3:8]] + [float(dict(q.split('=') for q in BEL[8:] if '=' in q).get(k, v)) for k, v in (('round', .45), ('box', .62))]
BELLY = bulge(*BEL)  # lower side of the fairing
deg = lambda a: a * 360 / TAU
rad = lambda a: a * TAU / 360

# thin strips and small sheets just in front of a surface S(u, v): joints, covers, lettering
def outline(S, P, w=.014, mat=83, closed=True):  # P: corners or curve in u, v
    P = [np.array(q, float) for q in P]; P = [q for i, q in enumerate(P) if (i == 0 and not closed) or np.linalg.norm(q - P[i - 1]) > 1e-6]; n = len(P); R = []
    for i in range(n + 1 if closed else n):
        a, b, c = (P[(i - 1) % n], P[i % n], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[i], P[min(i + 1, n - 1)]); t1, t2 = (norm(x) if np.linalg.norm(x) > 1e-9 else None for x in (b - a, c - b)); t1 = t2 if t1 is None else t1; t2 = t1 if t2 is None else t2
        m = norm(t1 + t2); m = np.array((-m[1], m[0])) * w / 2 / max(.5, float(m @ t1)); R.append([S(*(b + m)), S(*b), S(*(b - m))])
    loft(mat, R, open=1)
def dense(P, step=.3, closed=True):  # points in between, so that a strip follows a curved surface
    P = [np.array(q, float) for q in P]; o = []
    for a, b in zip(P, P[1:] + P[:1] if closed else P[1:]): n = max(1, math.ceil(np.linalg.norm(b - a) / step)); o += [a + (b - a) * k / n for k in range(n)]
    return o if closed else o + [P[-1]]
def cover(S, u, v, w, h, r=.03, lw=.012, mat=83, step=.3): outline(S, dense([(u + x, v + y) for x, y in rounded(w, h, r, 2 if r < .04 else 4 if r < .07 else 8)], step), lw, mat)
def disc(mat, S, u, v, a, b, n=16): loft(mat, [[S(u + a * k * math.cos(TAU * i / n), v + b * k * math.sin(TAU * i / n)) for i in range(n)] for k in (.02, .5, 1)])
# ---------------------------------------------------------------- sharklet, top of the fin
block('tip')
note('sharklet: x, height, leading edge, chord, thickness, upright 0 to 1')
def spline(rows, n):  # smooth curve through all columns, n steps from row to row
    q = np.array(rows, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; o = []
    m = np.zeros_like(q); m[1:-1] = (q[2:] - q[:-2]) / (d[2:] - d[:-2])[:, None]; m[0] = (q[1] - q[0]) / (d[1] - d[0]); m[-1] = (q[-1] - q[-2]) / (d[-1] - d[-2])
    for i in range(len(q) - 1):
        h = d[i+1] - d[i]
        for k in range(n): t = k / n; o.append((2*t**3-3*t*t+1)*q[i] + (t**3-2*t*t+t)*h*m[i] + (3*t*t-2*t**3)*q[i+1] + (t**3-t*t)*h*m[i+1])
    return o + [q[-1]]
y17 = WING.at(17.05)[0]; U = y17 - .22123
tip = [(17.05, .22123, 3.84654, 1.5, .105, 0), (17.20, .262, 3.89, 1.43, .098, .08), (17.36, .345, 3.955, 1.33, .092, .25), (17.52, .485, 4.04, 1.235, .09, .45), (17.645, .67, 4.145, 1.15, .09, .66), (17.725, .90, 4.28, 1.065, .09, .85), (17.765, 1.16, 4.46, .975, .09, .96), (17.79, 1.45, 4.68, .885, .09, 1), (17.82, 1.80, 4.96, .775, .09, 1), (17.85, 2.15, 5.265, .672, .09, 1), (17.877, 2.44, 5.545, .583, .085, 1)]
R = spline(tip, 4) + [np.array(r) for r in ((17.884, 2.53, 5.645, .53, .08, 1), (17.889, 2.60, 5.75, .45, .075, 1), (17.892, 2.645, 5.865, .345, .07, 1), (17.894, 2.67, 5.99, .22, .06, 1))]
put('wingtip 32', [(a, b + U, *c) for a, b, *c in R])

FIN = table(P_, 'fin F'); f0, f1 = FIN[0], FIN[-1]
def fin(y): t = (y - f0[0]) / (f1[0] - f0[0]); return f0[2] + (f1[2] - f0[2]) * t, f0[3] + (f1[3] - f0[3]) * t  # front edge, chord
# ---------------------------------------------------------------- wing between hull and kink: its flap has the same chord everywhere, so it begins further back near the hull, behind the landing gear
FC = .98; TEZ = lambda x: WING.z(x, 1); frac = lambda x, d: (TEZ(x) - d - WING.z(x, 0)) / WING.at(x)[2]
def foil(x, a, b, n=9, nose=False):  # ring around a piece of the wing from chord share a to b; nose: round front
    pt = lambda t, side: (x, WING.y(x, t, side), WING.z(x, t)); g = .10 * (b - a) if nose else 0
    q = [a + g + (b - a - g) * k / n for k in range(n + 1)]; up, lo = [pt(t, 1) for t in q], [pt(t, -1) for t in q]; o = up[::-1]
    if nose: yu, yl, z1 = up[0][1], lo[0][1], up[0][2]; L_ = z1 - WING.z(x, a); o += [(x, (yu + yl) / 2 + (yu - yl) / 2 * math.cos(w), z1 - L_ * math.sin(w)) for w in (TAU / 2 * k / 7 for k in range(1, 7))]
    return o + lo
block('inner wing'); note('box of the inner wing')
loft(31, [foil(x, .07, frac(x, FC - .05), 14) for x in (1.6, 2.05, 2.6, 3.2, 3.8, 4.4, 5.0, 5.7, 6.4)], caps=3, crease=.35)
block('inner flap'); note('inner flap')
loft(31, [foil(x, frac(x, FC), 1, 7, True) for x in (2.09, 2.8, 3.5, 4.2, 4.9, 5.6, 6.36)], caps=3, crease=.45)
a, b = ((x, WING.at(x)[0] - .03 - (frac(x, FC) - .25) * WING.at(x)[5] * TAU / 360 * WING.at(x)[2], WING.z(x, frac(x, FC)) + .03) for x in (2.09, 6.36)); h_ = norm(np.subtract(b, a)); raw('hinge fl1% ' + ' '.join(num(v) for v in (*a, *h_)))

block('fin')
note('top of the fin with its round front corner, ridge in front of it')
te = lambda y: sum(fin(y)); y1 = f1[0]
put('foils 35 0 1', [(0, y1 + a, fin(y1 + a)[0] + b, te(y1 + a) - fin(y1 + a)[0] - b, t) for a, b, t in ((-.004, 0, .105), (.04, .015, .104), (.09, .05, .103), (.14, .12, .101), (.18, .22, .098), (.21, .36, .092), (.225, .52, .080), (.23, .60, .05))], upright=1)
q = [(12.05, .012), (12.35, .055), (12.65, .13), (12.95, .245), (13.2, .40), (13.45, .60), (13.7, .85), (13.95, 1.13), (14.25, 1.47)]; ro = []
for z, h in q:
    top = 2.47 - .012; b = fin(top + h)[0]; w = lambda f: .02 + .10 * min(f, 1) ** .8
    ro.append([(s * w0, y, z1) for s, w0, y, z1 in ((1, .012, top + h, z), (1, .06, top + h * .9 - .02, z + .10), (1, .13, top + h * .5 - .02, z + .35), (1, .19, top - .05, z + .75), (-1, .19, top - .05, z + .75), (-1, .13, top + h * .5 - .02, z + .35), (-1, .06, top + h * .9 - .02, z + .10), (-1, .012, top + h, z))])
loft(30, ro, caps=1, crease=.6)

# ---------------------------------------------------------------- engine. d: metres behind the front edge of the fan case ring
AT = (5.75, -1.72, 0); DZ = -4.23; TIP = .866; FAN = DZ + .06
E_ = lambda *r: [(DZ + d, q) for d, q in r]
OUTER = smooth(E_((-.88, 1.022), (-.50, 1.064), (-.12, 1.082), (.50, 1.100), (1.0, 1.100), (1.34, 1.088), (1.65, 1.042), (1.956, .968), (2.20, .897), (2.368, .846)), .11)
oz, or_ = np.array(OUTER).T
cowl = lambda z: float(np.interp(z, oz, or_))
SEAM, DOOR1, END = DZ + 1.34, DZ + 1.956, DZ + 2.368
block('engine')
note('lip: bare metal, inside, round the front, outside')
q = [k / 7 for k in range(8)]
inner = ell(DZ - 1.13, .905, .30, .110, lambda x: x * TAU / 4, q); inner = [(z, 2 * .905 - r) for z, r in inner]
outer = [(DZ - 1.13 + .25 * (1 - math.cos(a)), .905 + .117 * math.sin(a) ** .92) for a in (x * TAU / 4 for x in q)]
lathe(71, inner[::-1] + outer[1:], 120, at=AT, crease=.2)
lp = inner[::-1] + outer[1:]; ln_ = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(lp, lp[1:])])]
def lipat(u, w, o):  # point of the lip: u share of its length from inside to outside, w angle in degrees, o in front of it
    q = u * ln_[-1]; z, r_ = (float(np.interp(q, ln_, [p[i] for p in lp])) for i in (0, 1)); a, b = (np.array([np.interp(q + d, ln_, [p[i] for p in lp]) for i in (0, 1)]) for d in (-.01, .01)); t = b - a; t = t / np.linalg.norm(t); z -= t[1] * o * -1 * -1; r_ += t[0] * o; return AT[0] + r_ * math.cos(rad(w)), AT[1] + r_ * math.sin(rad(w)), z
for w in (97, 212, 328):  # joints of the pieces of the lip with two rows of rivets on each side
    for u0, u1 in ((.03, .30), (.72, .97)):
        loft(83, [[lipat(u0 + (u1 - u0) * k / 8, w + e * .10, .0015) for e in (-1, 0, 1)] for k in range(9)], open=1)
        for e in (-2.0, -1.0, 1.0, 2.0):
            for k in range(9): u = u0 + (u1 - u0) * (k + .5) / 9; loft(83, [[lipat(u + .0055 * c_ * math.cos(TAU * j / 6), w + e + .30 * c_ * math.sin(TAU * j / 6), .0018) for j in range(6)] for c_ in (.1, 1)])
lathe(33, [(z, r) for z, r in OUTER if z < SEAM - .02] + [(SEAM - .004, cowl(SEAM)), (SEAM - .004, 1.06)], 120, at=AT)
note('lining, ring around the fan, lining behind it')
lathe(70, smooth([(inner[-1][0], inner[-1][1]), (DZ - .60, .812), (DZ - .35, .846), (DZ - .165, .8715)], .11), 96, at=AT)
lathe(81, [(DZ - .165, .8715), (DZ - .163, .8765), (DZ - .160, .8735), (DZ - .08, .8735), (DZ, .8735)], 96, at=AT, crease=.4)
for k in range(6):  # screws and joints of the ring
    for a in (2.2, -2.2, 26, 34): w = rad(k * 60 + a + 88); tube(3, [(AT[0] + .876 * math.cos(w), AT[1] + .876 * math.sin(w), DZ - .06 + (.0 if abs(a) > 5 else .0), .007), (AT[0] + .8715 * math.cos(w), AT[1] + .8715 * math.sin(w), DZ - .06, .007)], 6); tube(3, [(AT[0] + .876 * math.cos(w), AT[1] + .876 * math.sin(w), DZ - .125, .007), (AT[0] + .8715 * math.cos(w), AT[1] + .8715 * math.sin(w), DZ - .125, .007)], 6)
lathe(76, smooth([(DZ, .8735), (DZ + .06, .8745), (DZ + .20, .878), (DZ + .5, .900), (DZ + .9, .930), (SEAM, .932)], .2), 72, at=AT)
note('splitter, inlet of the core, outlet guide vanes of the fan')
SPL = smooth(E_((.35, .520), (.6, .553), (1.1, .590), (1.6, .602), (2.1, .566), (2.40, .528), (2.63, .5035)), .2)
lathe(76, E_((.55, .455), (.42, .470), (.343, .496), (.337, .507)) + SPL, 56, at=AT, crease=.3)
lathe(76, E_((.20, .312), (.33, .338), (.55, .360)), 48, at=AT); lathe(86, E_((.54, .360), (.56, .455)), 48, at=AT)
vanes(85, 52, .334, .476, DZ + .36, DZ + .46, 14, 4, .004, AT); vanes(76, 60, .545, .902, DZ + .46, DZ + .66, 9, 0, .012, AT, rows=2)
note('hot nozzle with its rim, inside of the nozzle, the vent pipe that ends behind it')
lathe(72, [(DZ + 2.640, .490), (DZ + 2.646, .4995)] + smooth(E_((2.655, .5005), (2.95, .474), (3.3, .425), (3.6, .368), (3.808, .3225)), .13) + E_((3.822, .3195), (3.824, .3165), (3.818, .3135), (3.70, .331), (3.45, .372), (3.2, .405)), 72, at=AT)
lathe(86, E_((3.2, .405), (3.0, .41), (2.98, .22)), 48, at=AT); vanes(73, 12, .20, .41, DZ + 3.0, DZ + 3.15, 6, 0, .022, AT, 15)
lathe(73, smooth(E_((2.98, .235), (3.15, .238), (3.32, .195), (3.48, .118), (3.60, .080), (3.72, .074), (4.009, .073)), .07) + E_((4.013, .071), (4.010, .068), (3.85, .067)), 40, at=AT); lathe(86, E_((3.85, .067), (3.70, .066), (3.69, .001)), 24, at=AT)
note('strake on the side of the hull, drain mast, inlet of the starter on top')
w_ = rad(142); e_ = np.array((math.cos(w_), math.sin(w_), 0)); s_ = np.array((-math.sin(w_), math.cos(w_), 0)); R = []
for k in range(17):  # strake with a round outline
    q = k / 16; g = min(1, 1.35 * math.sin(TAU / 2 * min(q / 1.0, 1)) ** .75) if q < .5 else max(0, 1 - ((q - .5) / .5) ** 5); b = cowl(DZ + .02 + .78 * q) - .012; H = .012 + .235 * g; T = .016 * (.3 + .7 * min(1, 6 * q, 6 * (1 - q)))
    R.append([np.array(AT) + e_ * d + s_ * x + np.array((0, 0, DZ + .02 + .78 * q)) for d, x in ((b, T), (b + H * .6, T * .6), (b + H * .92, T * .38), (b + H, 0), (b + H * .92, -T * .38), (b + H * .6, -T * .6), (b, -T))])
loft(33, R, caps=3, crease=.6)
put('foils 85 0 1', [(5.75, -2.80, DZ + .62, .20, .14), (5.75, -2.915, DZ + .70, .13, .10)], upright=1)

# reverser: four doors in the rear cowl, each turns around an axle across the flow; its front edge goes out, its rear edge blocks the duct
DUCT = lambda z: float(np.interp(z, [SEAM, DZ + 1.65, DZ + 1.956, DZ + 2.2, END], [.932, .915, .872, .846, .8385]))
def pol(w, r): return AT[0] + r * math.cos(w), AT[1] + r * math.sin(w)
def slab(mats, ths, z0, z1, ro_, ri_, nz=6, edge=True):  # curved sheet with thickness between the angles ths; z0(w), z1(w): front and rear edge
    A, B, S = [], [], []
    for w in ths:
        a, b = z0(w), z1(w); zs = [a + (b - a) * k / nz for k in range(nz + 1)]
        A.append([(*pol(w, ro_(z)), z) for z in zs]); B.append([(*pol(w, ri_(z)), z) for z in zs])
    loft(mats[0], A, open=1); loft(mats[1], B, open=1)
    if edge:
        for i in (0, -1): loft(mats[2], [A[i], B[i]], open=1)
        for j in (0, -1): loft(mats[2], [[r[j] for r in A], [r[j] for r in B]], open=1)
note('fixed part of the rear cowl: beams between the doors and the ring behind them')
def doorend(c):  # rear edge of the door in the middle c: its corners at the side beams are cut off
    def f(w): a = deg(abs(((w - rad(c)) + TAU / 2) % TAU - TAU / 2)); side = abs(math.cos(w)) > abs(math.sin(w)); return DOOR1 - (min(max((a - 27) / 6, 0), 1) * .10 if side else min(max((a - 30) / 6, 0), 1) * .05)
    return f
seg = lambda a, b, n: [rad(a + (b - a) * k / n) for k in range(n + 1)]
HALF = 36  # the cowl has a corner every 3 degrees, doors and beams use the same ones
def arc(a, b, gap): r = seg(a, b, round((b - a) / 3)); r[0] += rad(gap); r[-1] -= rad(gap); return r
flat = lambda z: (lambda w: z)
for c in (0, 90, 180, 270): slab((33, 76, 76), arc(c - (45 - HALF), c + (45 - HALF), 0), flat(SEAM), flat(DOOR1 + .02), cowl, DUCT)
for c in (45, 135, 225, 315):  # strip between the cut corners of the door and the ring
    e = doorend(c); slab((33, 76, 76), arc(c - HALF, c + HALF, 0), lambda w: e(w) + .006, flat(DOOR1 + .02), cowl, DUCT, 2)
lathe(33, [(DOOR1 + .018, cowl(DOOR1 + .018))] + [(z, r) for z, r in OUTER if DOOR1 + .04 < z < END - .02] + [(END, .846)], 120, at=AT)
lathe(85, [(END, .846), (END + .003, .8425), (END - .002, .8385), (END - .05, .8395)], 120, at=AT, crease=.3)
lathe(76, [(END - .05, .8395), (DZ + 2.2, .846), (DOOR1 + .018, DUCT(DOOR1 + .018))], 120, at=AT)
AX = DZ + 1.70; ARAD = 1.00  # axle of a door: where it lies along the engine and how far from its middle
DN = {}
for n, c in (('a', 45), ('b', 135), ('c', 225), ('d', 315)):
    block('door ' + n); note('door of the reverser'); e = doorend(c)
    slab((33, 76, 85), arc(c - HALF, c + HALF, .22), flat(SEAM + .004), e, cowl, lambda z: DUCT(z) + .004); DN[n] = c

block('cowl details')
note('covers, latches and openings of the fan cowl and the doors')
Cs = lambda d, w: (AT[0] + (cowl(DZ + d) + .004) * math.cos(rad(w)), AT[1] + (cowl(DZ + d) + .004) * math.sin(rad(w)), DZ + d); Cq = lambda d, a: Cs(d, a / 1.09 * 360 / TAU)
def cq(d, w, l, h, **o): cover(Cq, d, w / 360 * TAU * 1.09, l, h, .02, .006, **o)
for w in (186, -6): cq(1.04, w - (7.6 if w < 90 else -7.6), .25, .29); cq(.35, w + 14, .10, .10); cq(1.62, w + 34, .16, .16, step=.1); cq(1.62, w - 34, .16, .16, step=.1)
outline(Cs, dense([(-.10, 268), (1.32, 268)], .15, False), .006, closed=False); outline(Cs, dense([(-.10, 272), (1.32, 272)], .15, False), .006, closed=False)
for d in (.12, .42, .72, 1.02, 1.24): disc(3, Cq, d, 270 / 360 * TAU * 1.09, .045, .022, 10); cq(d, 270, .13, .085)
oc = lambda d, v, o: (lambda w: (AT[0] + (cowl(DZ + d) + o) * math.cos(w), AT[1] + (cowl(DZ + d) + o) * math.sin(w), DZ + d))(v / 1.09 + rad(39))  # outlet of the oil cooler: bare frame, dark opening with a ramp behind it
loft(85, [[oc(1.04 + .118 * a, .078 * b, .0045) for b in (-1, 0, 1)] for a in (-1, 0, 1)], open=1); loft(3, [[oc(1.04 + a, .058 * b, .0060) for b in (-1, 0, 1)] for a in (-.095, -.05)], open=1); loft(82, [[oc(1.04 + a, .058 * b, .0060) for b in (-1, 0, 1)] for a in (-.05, .02, .095)], open=1)
block('fan')
note('fan: 36 blades of titanium with twist, their ring of shrouds, hub and cone')
S = [(.285, .150, 14, 58, .0150, .000, 0), (.36, .160, 27, 42, .0130, .000, .4), (.46, .172, 38, 29, .0110, .001, .6), (.56, .183, 46.5, 19, .0092, .002, .6), (.66, .193, 53, 12, .0076, .004, .4), (.77, .201, 58.5, 7.5, .0062, .006, 0), (TIP, .205, 62, 5, .0052, .008, -.6)]
loft(74, blade(S, 5), caps=2, crease=.3, around=36)
lathe(38, [(z - .020, r) for z, r in ((-.020, .628), (-.012, .6335), (.004, .6345), (.024, .6305), (.012, .6265), (-.006, .625), (-.020, .628))], 72, crease=.3)
lathe(39, [(-.335, .001), (-.332, .012), (-.322, .030), (-.300, .058), (-.265, .094), (-.225, .128), (-.185, .156), (-.146, .1785), (-.146, .172)], 48, crease=.45)
lathe(76, smooth([(-.143, .1795), (-.08, .214), (0, .250), (.07, .276), (.12, .290)], .04) + [(.13, .292), (.13, .20)], 48, crease=.4)
for r, z, n, s in ((.1625, -.171, 9, .006), (.284, .102, 30, .0042)): tube(85, [(r, 0, z, s), (r + .004, 0, z - .006, s)], 6, around=n)
raw('uvxy')

# ---------------------------------------------------------------- pylon
block('pylon'); part('pyl%')  # a part of its own: it moves with the engine when the wing bends
W = lambda z: WING.under(5.75, z); R = []; top0 = -1.72 + 1.09
for z, w, t, b in ((DZ + .12, .015, top0 + .015, -.75), (DZ + .20, .070, top0 + .075, -.75), (DZ + .35, .120, top0 + .145, -.75), (DZ + .60, .155, top0 + .205, -.75), (DZ + .95, .175, top0 + .255, -.75), (DZ + 1.35, .185, top0 + .300, -.75), (DZ + 1.75, .190, WING.y(5.75, 0, 1) - .015, -.80), (DZ + 2.05, .190, None, -.88), (DZ + 2.30, .188, None, -1.02), (DZ + 2.40, .185, None, -1.20), (DZ + 2.64, .182, None, -1.232), (DZ + 3.0, .180, None, -1.256), (DZ + 3.4, .175, None, -1.312), (DZ + 3.75, .170, None, -1.390), (DZ + 4.15, .162, None, -1.405), (DZ + 4.38, .150, None, -1.375), (DZ + 4.8, .125, None, -1.165), (DZ + 5.2, .090, None, -.965), (DZ + 5.55, .050, None, -.80), (DZ + 5.8, .014, None, -.68)):
    R.append([(5.75 + x, y, z) for x, y, _ in rail(z, w, t if t is not None else W(z) + .09, b, 20, .42)])
loft(31, R, caps=3, crease=.55)
note('sides of the pylon: bare titanium with rows of bolts, bare plates above and behind the nozzle, light covers')
def PW(z, y):  # half width of the pylon at a height
    q = []
    for r in R: p = sorted((b, a - 5.75) for a, b, _ in r if a > 5.75); q.append((r[0][2], float(np.interp(y, [b for b, _ in p], [a for _, a in p]))))
    return float(np.interp(z, [a for a, _ in q], [b for _, b in q]))
for s in (-1, 1):
    Ps = lambda d, y: (5.75 + s * (PW(DZ + d, y) + .004), y, DZ + d); Pc = lambda d, y: (5.75 + s * (PW(DZ + d, y) + .008), y, DZ + d)
    def zone(mat, d0, d1, lo, hi, n=8, S=Ps): loft(mat, [[S(d, lo(d) + (hi(d) - lo(d)) * k / 4) for k in range(5)] for d in (d0 + (d1 - d0) * i / n for i in range(n + 1))], open=1)
    hi = lambda d: float(np.interp(d, [1.5, 2.0, 2.5, 3.2, 4.37], [-.62, -.575, -.56, -.585, -.665])); lo = lambda d: float(np.interp(d, [1.5, 2.1, 2.5, 2.8, 4.37], [-.68, -.82, -.95, -1.03, -1.04]))  # dark bare structure between the cowl and the plate at the rear edge (photo)
    BL = -1.045  # below it: painted skirt over the nozzle between two bare plates
    zone(37, 1.5, 4.37, lo, hi, 16); zone(4, 3.80, 4.40, lambda d: float(np.interp(d, [3.80, 4.1, 4.40], [-1.355, -1.375, -1.345])), lambda d: BL, 6)
    zone(4, 2.71, 3.05, lambda d: -1.232 - (d - 2.8) * .08, lambda d: BL, 3); zone(37, 3.80, 4.40, lambda d: float(np.interp(d, [3.80, 4.1, 4.40], [-1.360, -1.380, -1.350])), lambda d: float(np.interp(d, [3.80, 4.1, 4.40], [-1.312, -1.332, -1.302])), 6, Pc)
    zone(4, .92, 1.50, lambda d: -.598, lambda d: float(np.interp(d, [.92, 1.5], [-.475, -.440])), 5)
    Pd = lambda d, y: (5.75 + s * (PW(DZ + d, y) + .012), y, DZ + d); bolt = lambda d, y, r_=.0058, m_=4, S=Pc: disc(m_, S, d, y, r_, r_, 6)
    for a, b, f in ((1.60, 4.34, lambda d: hi(d) - .022), (1.62, 4.34, lambda d: hi(d) - .058), (2.74, 4.34, lambda d: lo(d) + .020), (3.14, 4.34, lambda d: lo(d) + .056)):
        for k in range(int((b - a) / .058) + 1): bolt(a + k * .058, f(a + k * .058))
    for a, b, f in ((2.74, 3.03, lambda d: BL - .020), (2.74, 3.03, lambda d: -1.212 - (d - 2.8) * .08), (3.83, 4.38, lambda d: BL - .022), (3.83, 4.38, lambda d: float(np.interp(d, [3.80, 4.1, 4.40], [-1.296, -1.316, -1.286])))):
        for k in range(int((b - a) / .034) + 1): bolt(a + k * .034, f(a + k * .034), .0038, 3)
    for d in (3.84, 4.10, 4.36):
        for k in range(7): bolt(d, BL - .05 - k * .034, .0038, 3)
    for k in range(7): bolt(3.86 + k * .085, float(np.interp(3.86 + k * .085, [3.80, 4.1, 4.40], [-1.336, -1.356, -1.326])), .0085, 85, Pd)
    for a, b, y in ((.95, 1.48, -.585), (.95, 1.48, None)):
        for k in range(10): d = a + (b - a) * k / 9; bolt(d, y if y else float(np.interp(d, [.92, 1.5], [-.490, -.455])), .0042, 3)
    for d, y0, y1 in ((2.570, -.60, -.93), (2.600, -.60, -.93), (2.86, -.62, -.74), (2.90, -.62, -.74), (3.085, -.62, -.73), (3.405, -.64, -.99), (3.44, -.64, -.99), (4.33, -.73, -.98)):
        for k in range(max(2, round((y0 - y1) / .042)) + 1): bolt(d, y0 + (y1 - y0) * k / max(2, round((y0 - y1) / .042)))
    q = [(2.71, -1.014), (2.71, -.762)] + [(3.03 + .075 * math.sin(TAU / 4 * k / 6), -.845 + .075 * math.cos(TAU / 4 * k / 6)) for k in range(7)] + [(3.04 + .065 * math.cos(TAU / 4 * k / 6), -.949 - .065 * math.sin(TAU / 4 * k / 6)) for k in range(7)]  # painted plate behind the cowl
    qc = np.mean(q, axis=0); loft(31, [[Pc(*(qc + (np.array(p_) - qc) * k)) for p_ in q] for k in (1, .7, .02)], crease=.2); outline(Pd, dense(q, .12), .006)
    disc(31, Pd, 3.245, -.745, .128, .128, 32); outline(Pd, [(3.245 + .130 * math.cos(TAU * k / 32), -.745 + .130 * math.sin(TAU * k / 32)) for k in range(32)], .005)
    for k in range(4): w_ = TAU * (k + .5) / 4; Pe = lambda d, y: (5.75 + s * (PW(DZ + d, y) + .015), y, DZ + d); bolt(3.245 + .10 * math.cos(w_), -.745 + .10 * math.sin(w_), .007, 85, Pe)
    disc(85, Pc, 2.44, -.665, .076, .062, 24); outline(Pd, [(2.44 + .078 * math.cos(TAU * k / 24), -.665 + .064 * math.sin(TAU * k / 24)) for k in range(24)], .005)
    for k in range(6): bolt(2.44 + .062 * math.cos(TAU * k / 6), -.665 + .048 * math.sin(TAU * k / 6), .0042, 3, Pd)
    outline(Pd, dense([(2.71, BL), (4.40, BL)], .15, False), .007, closed=False); outline(Pd, dense([(3.05, BL), (3.05, -1.25)], .1, False), .008, closed=False); outline(Pd, dense([(3.80, BL), (3.80, -1.355)], .1, False), .008, closed=False)
    outline(Pc, dense([(1.5, lo(1.5)), (1.5, -.45)], .1, False), .006, closed=False); outline(Pc, dense([(.92, -.60), (.92, -.475), (1.5, -.440)], .1, False), .005, closed=False); outline(Pc, dense([(4.37, -.665), (4.37, -1.04)], .1, False), .007, closed=False)
    for m_, o_ in ((33, 0),):  # the cowl runs out on both sides of the pylon in a flat beak
        R_ = []
        for d, u, y, up_, dn in ((2.16, 1.0, -.835, .10, .06), (2.36, 1.0, -.848, .085, .055), (2.50, .84, -.846, .070, .045), (2.64, .62, -.840, .050, .036), (2.77, .40, -.832, .032, .026), (2.88, .19, -.825, .018, .016), (2.94, .05, -.822, .008, .008)):
            w = PW(DZ + d, y); R_.append([(5.75 + s * (w + x_), y + h_, DZ + d) for x_, h_ in ((-.03, up_), (.004, up_), (.05 * u, up_ * .62), (.10 * u, up_ * .22), (.125 * u, -.1 * dn), (.115 * u, -.45 * dn), (.05 * u, -.9 * dn), (-.03, -dn))])
        loft(m_, R_, caps=3, crease=.35)
note('rows of rivets around the hot nozzle')
rn = lambda d: float(np.interp(d, [2.655, 2.95, 3.3, 3.6, 3.808], [.5005, .474, .425, .368, .3225])); NZ = lambda u, v: (5.75 + (rn(u) + .0016) * math.cos(v / rn(u)), -1.72 + (rn(u) + .0016) * math.sin(v / rn(u)), DZ + u)
for d in (2.685, 2.865, 2.895, 3.095, 3.125, 3.33):
    n = round(TAU * rn(d) / .050)
    for k in range(n):
        w = TAU * (k + .5) / n
        if abs(w - TAU / 4) > .38: disc(37 if d > 3 else 3, NZ, d, w * rn(d), .0040, .0040, 5)
part('body'); note('fixed leading edge where there is no slat'); raw('skin W 1.6 2.5 1 0 .07 31', 'skin W 4.9 6.55 2 0 .07 31')
note('round front of the wing behind the slats'); raw('skin W 2.5 4.9 3 .022 .07 31 nose=.047 thin=.97', 'skin W 6.55 16.2 8 .026 .07 31 nose=.043 thin=.97')
part('pyl%'); note('it goes on inside the fan duct, a second wall stands at the bottom')
loft(76, [rail(z, w, 1.10, .50) for z, w in ((DZ + .70, .012), (DZ + .78, .045), (DZ + 1.0, .085), (DZ + 1.5, .14), (DZ + 2.0, .175), (DZ + 2.42, .183))], caps=1, crease=.5, at=(5.75, -1.82, 0))
loft(76, [rail(z, w, -.45, b) for z, w, b in ((DZ + .72, .012, -.93), (DZ + .80, .04, -.94), (DZ + 1.2, .065, -.945), (DZ + 1.7, .07, -.90), (DZ + 2.15, .05, -.852), (DZ + 2.36, .012, -.838))], caps=3, crease=.5, at=(5.75, -1.72, 0)); part('body')

# ---------------------------------------------------------------- fairings of the flap tracks: front part fixed, rear part goes down with the flap
TR = ((4.87, .15, 3.06, .170, .345, 1), (8.10, .75, 3.66, .165, .335, 2), (11.35, 2.02, 4.74, .140, .285, 2)); PIV = {}
def fairing(x, z0, z1, wd, h, part):  # part 0: in front of the joint, 1: behind it
    t_ = lambda t: (1 - (1 - min(t / .46, 1)) ** 2.0) ** .62 if t < .46 else 1 - .62 * ((t - .46) / .54) ** 2.3 if t < .985 else .30; te_ = WING.z(x, .97); R = []; J = .36
    for k in range(15):
        t = (J * 1.02 * k / 14) ** 1 if part == 0 else J + (1 - J) * k / 14; z = z0 + (z1 - z0) * t; g = max(t_(t), .035); u = WING.under(x, min(z, te_)); over = max(z - te_, 0)
        R.append([(x + a, y, z) for a, y, _ in rail(z, wd * min(g * 1.05, 1) + (.004 if part == 0 else 0), u + min(h * .35, .10) - over * .16, u - h * g - over * .02, 18, .72)])
    loft(31, R, caps=3, crease=.5); return z0 + (z1 - z0) * J, WING.under(x, z0 + (z1 - z0) * J)
block('tracks')
note('front parts of the fairings of the flap tracks')
for q in TR: PIV[q[0]] = fairing(*q[:5], 0)
note('static dischargers')
for x in (13.6, 14.9, 16.2): z = WING.z(x, 1); y = WING.y(x, 1, 1); tube(83, [(x, y, z - .02, .006), (x, y - .01, z + .22, .003)], 5)
for x in (4.6, 5.4, 5.95): tube(83, [(x, 1.2815 + (x - .3) * .105, 14.9 + (x - .3) * .6166 + 3.9 - (x - .3) * .4307 - .02, .006), (x, 1.2815 + (x - .3) * .105, 14.9 + (x - .3) * .6166 + 3.9 - (x - .3) * .4307 + .20, .003)], 5)
for i, q in enumerate(TR): block('track %d' % (i + 1)); note('rear part of a fairing'); fairing(*q[:5], 1); x = q[0]; tube(83, [(x, WING.under(x, WING.z(x, .97)) - (q[2] - WING.z(x, .97)) * .10, q[2] - .03, .006), (x, WING.under(x, WING.z(x, .97)) - (q[2] - WING.z(x, .97)) * .12, q[2] + .20, .003)], 5)

# ---------------------------------------------------------------- probes and aerials
block('probes')
note('pitot tubes, angle of attack vanes')
for y, z in ((-.62, -15.15), (-.98, -14.75)): x = HULL.side(y, z); bar(85, (x - .02, y, z), (x + .115, y - .035, z - .03), .060, .014, .035, .010); tube(85, [(x + .115, y - .035, z + .01, .009), (x + .115, y - .035, z - .13, .007)], 8)
x = HULL.side(-.36, -14.3); bar(85, (x - .01, -.36, -14.30), (x + .07, -.37, -14.27), .035, .006)

block('aerials')
note('flat aerials on the back (seen from the side in a photo): place z, length, width')
for z, l, w in ((-7.9, .30, .20), (.70, .46, .22), (2.95, .46, .22)):
    t = HULL.top(z); loft(1, [[(w / 2 * k * math.cos(TAU * i / 20), HULL.top(z + l / 2 * k * math.sin(TAU * i / 20)) - .4 * (w / 2 * k * math.cos(TAU * i / 20)) ** 2 + h, z + l / 2 * k * math.sin(TAU * i / 20)) for i in range(20)] for k, h in ((1.02, -.004), (1, .006), (.96, .016), (.86, .024), (.5, .029), (.01, .030))], crease=.6)
note('blade below behind the wheel bay (photo); drain masts and the small blades of transponder and distance measuring are placed from knowledge')
def below(x, z): return min(HULL.under(x, z), BELLY(x, z) if BEL[0] < z < BEL[1] else 9)
def fin_(mat, x, z, h, c0, c1, sweep, t=.012): y = below(x, z); loft(mat, [[(x + t * k * a, y + .02 - u * (h + .02), z + sweep * u + (c0 + (c1 - c0) * u) * b) for a, b in ((0, 0), (.7, .12), (1, .35), (.7, .7), (0, 1), (-.7, .7), (-1, .35), (-.7, .12))] for u, k in ((0, 1), (.4, .9), (.85, .7), (1, .35))], caps=3, crease=.9)
fin_(1, 0, 3.75, .24, .30, .14, .16)
for z in (-10.55, -9.95, 6.9, 7.5): fin_(1, 0, z, .075, .11, .08, .03, .008)
for x, z in ((.22, -6.35), (-.18, 8.9)):
    fin_(85, x, z, .20, .17, .10, .14, .016); y = below(x, z) - .19; tube(85, [(x, y, z + .13, .012), (x, y, z + .30, .010)], 10)
note('lamps in the tailplane that light the fin')
for e in (1, -1):
    y = TAIL.y(1.75, .22, 1); z = TAIL.z(1.75, .22); loft(85, [[(e * (1.75 + .085 * k * math.cos(TAU * i / 20)), TAIL.y(1.75 + .085 * k * math.cos(TAU * i / 20), .22 + .13 * k * math.sin(TAU * i / 20) / 3.5, 1) + h, z + .13 * k * math.sin(TAU * i / 20)) for i in range(20)] for k, h in ((1.15, -.004), (1.1, .010), (1.0, .013))], open=0, crease=.6)
    loft(84, [[(e * (1.75 + .085 * k * math.cos(TAU * i / 20)), TAIL.y(1.75 + .085 * k * math.cos(TAU * i / 20), .22 + .13 * k * math.sin(TAU * i / 20) / 3.5, 1) + h, z + .13 * k * math.sin(TAU * i / 20)) for i in range(20)] for k, h in ((1.0, .012), (.8, .018), (.4, .022), (.01, .023))], open=0)
block('fin wicks')
note('static dischargers at the rear edge of the rudder (photo)')
for y in (6.75, 7.25, 7.75): z = sum(fin(y)); tube(83, [(0, y, z - .03, .006), (0, y + .02, z + .19, .003)], 5)
block('nose door arms')
note('inside of the front doors (photo): goose neck hinges, frame, ribs and the inner sheet')
def inn(x, z, o): return x, HULL.under(x, z) + .016 + o, z
for z, w in ((-13.90, .030), (-13.30, .030), (-12.50, .030)):
    P = [(.200, .012, .010), (.250, .020, .018), (.310, .034, .026), (.360, .062, .030), (.400, .088, .028), (.432, .094, .024), (.455, .078, .022), (.462, .058, .020)]
    loft(82, [[(x_ + a * .30 * h_, inn(x_ if x_ < .44 else .44, z, o_)[1] + b * h_ * .5, z + zz * w / 2) for a, b, zz in ((0, 1, -1), (0, 1, 1), (0, -1, 1), (0, -1, -1))] for x_, o_, h_ in P], caps=3, crease=.4); y = inn(.44, z, .058)[1]
    tube(85, [(.460, y, z - .034, .016), (.460, y, z + .034, .016)], 12); loft(82, [[inn(.30 + a * k_, z + b * k_, o_) for a, b in rounded(.20, .15, .02, 2)] for k_, o_ in ((1, .001), (.95, .007), (.9, .007), (.01, .007))], crease=.5)
for x in (.035, .425): loft(82, [[inn(x + a, z, o) for a, o in ((-.012, .001), (-.012, .010), (.012, .010), (.012, .001))] for z in np.linspace(-14.02, -12.25, 9)], caps=3, crease=.5)
for z in (-14.02, -13.62, -13.05, -12.78, -12.25): loft(82, [[inn(x, z + a, o) for a, o in ((-.014, .001), (-.010, .014), (.010, .014), (.014, .001))] for x in np.linspace(.03, .43, 7)], caps=3, crease=.5)
for x in (.09, .37):
    for z in np.linspace(-13.95, -12.32, 14): tube(85, [(*inn(x, z, .001), .005), (*inn(x, z, .005), .004)], 6)
block('slats')
note('five slats: bare metal over the nose, short heel below, hollow behind; the gap to the round front of the wing opens when they go out')
SLT = ((2.5, 4.9, 4, .130), (6.55, 9.44, 5, .150), (9.456, 11.88, 4, .155), (11.896, 14.1, 4, .160), (14.116, 16.2, 4, .165))
def slat(x, b):  # outer line from the rear edge over the nose to the heel, inner line from the heel back
    p = lambda q, side: (x, WING.y(x, q, side), WING.z(x, q)); m = lambda q, k: (x, lerp(WING.y(x, q, -1), WING.y(x, q, 1), k), WING.z(x, q))
    up_ = lambda q: (x, WING.y(x, q, 1) + .006 * min(q / .04, 1), WING.z(x, q)); return [up_(b * k) for k in (1, .9, .8, .7, .6, .5, .4, .32, .24, .17, .11, .065, .032, .011)] + [p(0, 1)] + [p(q, -1) for q in (.0012, .004, .008, .013, .020, .028)], [p(.028, -1), m(.0275, .16), m(.030, .36), m(.038, .55), m(.055, .70), m(.085, .82), m(b * .84, .90), up_(b)]
lerp = lambda a, b, t: a + (b - a) * t
for x0, x1, n, b in SLT:
    R_ = [slat(x0 + (x1 - x0) * k / n, b) for k in range(n + 1)]; loft(34, [r[0] for r in R_], open=1, crease=.35); loft(31, [r[1] for r in R_], open=1, crease=.35)
    for x, e in ((x0, .0015), (x1, -.0015)): o, i = slat(x + e, b); c = tuple(sum(q[j] for q in o + i) / len(o + i) for j in range(3)); q_ = o + i[1:-1]; loft(31, [q_, [tuple(c[j] + (q[j] - c[j]) * .02 for j in range(3)) for q in q_]], crease=.1)
block('slat tracks')
note('curved tracks behind the slats: they move with them and end inside the wing')
def out_(x, y, z, f):  # where the moves of the slat (see [move] sl%) take a point, f 0 to 1
    a, d = rad(21.6 * f), .4712 * f; zh, yh = WING.z(x, .10), (WING.y(x, .10, 1) + WING.y(x, .10, -1)) / 2; dy, dz = y - yh, z - zh; return yh + dy * math.cos(a) + dz * math.sin(a) - .42 * d, zh + dz * math.cos(a) - dy * math.sin(a) - .75 * d
for x in (2.84, 3.35, 4.60, 7.20, 8.45, 9.20, 9.75, 11.40, 12.30, 13.70, 14.50, 15.75):
    z0, c = WING.z(x, 0), WING.at(x)[2]; H_ = min(.028, .010 * c); path = []
    for k in range(9):  # the height that stays deepest inside the wing on the whole way out
        z = z0 + .032 * c + .50 * k / 8; lo, hi = WING.y(x, (z - z0) / c, -1), WING.y(x, (z - z0) / c, 1); best = (-9, 0)
        for n in range(1, 60):
            y = lo + (hi - lo) * n / 60; m = min(y - lo, hi - y)
            for f_ in (.35, .7, 1):
                y1_, z1_ = out_(x, y, z, f_); q = (z1_ - z0) / c
                if q > .05: m = min(m, y1_ - WING.y(x, q, -1), WING.y(x, q, 1) - y1_)
            best = max(best, (m, y))
        path.append((best[1], z))
    ys = np.polyval(np.polyfit([q[1] for q in path], [q[0] for q in path], 2), [q[1] for q in path]); w, R_ = .017, []
    for (_, z), y in zip(path, ys): h = H_; R_.append([(x - w, y - h, z), (x + w, y - h, z), (x + w, y - h * .55, z), (x + w * .35, y - h * .45, z), (x + w * .35, y + h * .45, z), (x + w, y + h * .55, z), (x + w, y + h, z), (x - w, y + h, z), (x - w, y + h * .55, z), (x - w * .35, y + h * .45, z), (x - w * .35, y - h * .45, z), (x - w, y - h * .55, z)])
    loft(85, R_, caps=3, crease=.5)
block('wipers')
note('windscreen wipers, parked along the lower edge; only drawn from outside: the pilot sees those of [cockpit]')
W0, W1_, W3 = (np.array(p) for p in ((.07, .84, -15.25), (.90, .86, -14.83), (.03, 1.27, -14.86)))  # lower corners and upper inner corner of pane1
WU = (W1_ - W0) / np.linalg.norm(W1_ - W0); WN = np.cross(WU, W3 - W0); WN = WN / np.linalg.norm(WN); WN = WN if WN[2] < 0 else -WN; WV = (W3 - W0) - (W3 - W0) @ WU * WU; WV = WV / np.linalg.norm(WV)
def onhull(p):  # moves p along the normal of the pane until it lies on the skin
    a, b = -.3, .3
    for _ in range(40): m = (a + b) / 2; q = p + WN * m; a, b = (m, b) if abs(q[0]) < HULL.side(q[1], q[2]) else (a, m)
    return p + WN * a
Wp = lambda r, s_, h: onhull(W0 + WU * r + WV * s_) + WN * h
WH = Wp(.055, -.105, 0); b0, b1 = Wp(.33, -.038, .012), Wp(.88, -.030, .012); bl = lambda t, h: tuple(b0 + (b1 - b0) * t + WN * h)
tube(3, [(*(WH - WN * .01), .021), (*(WH + WN * .030), .021), (*(WH + WN * .036), .014)], 16, 2)
tube(1, [(*(WH + WN * .026), .015), (*Wp(.16, -.088, .040), .012), (*Wp(.40, -.052, .050), .0095), (*bl(.5, .040), .008)], 10, 3)
tube(1, [(*bl(.44, .034), .011), (*bl(.56, .034), .011)], 8, 3); tube(3, [(*bl(0, .014), .005), (*bl(.25, .024), .006), (*bl(.5, .028), .007), (*bl(.75, .024), .006), (*bl(1, .014), .005)], 8, 3); tube(83, [(*bl(-.01, .006), .0055), (*bl(1.01, .006), .0055)], 6, 3)
WMOVE = 'move wipo%% R %s %s wipe .86' % (' '.join(num(x, 4) for x in WH), ' '.join(num(x, 5) for x in (np.cross(WU, WV))))

# ---------------------------------------------------------------- main gear
PX, PY, PZ = 3.82, -.65, .82; GX, WY, WZ = 3.795, -3.08, 1.0; SWING = -89.3
def L(y, dx=0, dz=0): t = (PY - y) / (PY - WY); return PX + (GX - PX) * t + dx, y, PZ + (WZ - PZ) * t + dz  # point of the leg at height y
def shaft(mat, rows, seg=28, caps=None, line=L): tube(mat, [(*line(y), r) for y, r in rows], seg, caps)
def rot2(p, c, a): C, S_ = math.cos(rad(a)), math.sin(rad(a)); x, y = p[0] - c[0], p[1] - c[1]; return c[0] + x * C - y * S_, c[1] + x * S_ + y * C
def meet(a, ra, b, rb, near, side=0):  # third corner of a triangle, the one next to `near`, or on one side of the line a-b
    a, b = np.array(a), np.array(b); d = b - a; D = np.linalg.norm(d); u = (ra * ra - rb * rb + D * D) / (2 * D); h = math.sqrt(max(ra * ra - u * u, 0)); m = a + d / D * u; n = np.array((-d[1], d[0])) / D
    if side: return m + n * h * side
    return min((m + n * h, m - n * h), key=lambda p: np.linalg.norm(p - np.array(near)))
def ang(a, b): return deg(math.atan2(b[1] - a[1], b[0] - a[0]))
def fold(P, T, E, B, swing, extra=None, side=0, n=20):  # links T-E and E-B; B hangs on the leg that turns around P. Curves over `swing`: angle of T-E, angle of B-E against the leg, and of the lock links
    r1, r2 = math.dist(T, E), math.dist(E, B); e = E; c1, c2, c3, c4 = [], [], [], []; un = lambda x, k: x + 360 * round((k - x) / 360)
    if extra: U, M = extra; m = M; l1, l2 = math.dist(U, M), math.dist(M, E)
    for k in range(n + 1):
        s = k / n; b = rot2(B, P, s * swing); e = meet(T, r1, b, r2, e, side); a1 = ang(T, e) - ang(T, E); a2 = ang(b, e) - ang(B, E) - s * swing; c1.append((s, un(a1, c1[-1][1] if c1 else 0))); c2.append((s, un(a2, c2[-1][1] if c2 else 0)))
        if extra: u = rot2(U, P, s * swing); m = meet(u, l1, e, l2, m); a3 = ang(u, m) - ang(U, M) - s * swing; a4 = ang(e, m) - ang(E, M) - c1[-1][1]; c3.append((s, un(a3, c3[-1][1] if c3 else 0))); c4.append((s, un(a4, c4[-1][1] if c4 else 0)))
    return c1, c2, c3, c4
ST, SB = (2.92, -.74), (3.625, -1.935); q_ = math.dist(ST, SB) * 1.0003; SE = tuple(meet(ST, .34 * q_, SB, .66 * q_, 0, 1)); LU = (3.695, -.885); LM = tuple(meet(LU, math.dist(LU, SE) * .5005, SE, math.dist(LU, SE) * .5005, (3.45, -1.0)))
MC = fold((PX, PY), ST, SE, SB, SWING, (LU, LM), 1)
SZ = .885  # the stay lies in one plane
block('main gear')
note('leg: fitting with the pin it turns around, cylinder with collars, lugs')
shaft(82, [(-.50, .085), (-.53, .118), (-.80, .120), (-.84, .114), (-1.18, .113), (-1.20, .123), (-1.24, .123), (-1.26, .106), (-2.24, .1055), (-2.26, .121), (-2.40, .121), (-2.415, .110), (-2.418, .088)])
tube(82, [(PX, PY, .36, .070), (PX, PY, .38, .086), (PX, PY, .64, .098), (PX, PY, 1.00, .098), (PX, PY, 1.12, .086), (PX, PY, 1.14, .070)], 20); tube(73, [(PX, PY, 1.135, .056), (PX, PY, 1.155, .054)], 20)
bar(82, L(-1.90, -.06), (SB[0] - .01, SB[1], SZ), .13, .12, .10, .13, up=(0, 0, 1)); tube(85, [(*SB, SZ - .085, .034), (*SB, SZ + .085, .034)], 14)
bar(82, L(-2.10, -.08), L(-2.16, -.21), .11, .11, .10, .10); tube(83, [(3.600, -2.10, .925, .050), (3.600, -2.24, .935, .054), (3.600, -2.27, .937, .040)], 16)
bar(82, L(LU[1], -.05), (*LU, SZ), .06, .07, up=(0, 0, 1)); tube(85, [(*LU, SZ - .05, .017), (*LU, SZ + .05, .017)], 8)
note('pipes and hoses along the leg, held by clamps')
for dx, dz, r in ((-.118, .035, .009), (-.112, .060, .009), (-.095, .085, .007), (-.075, .100, .006), (.100, .080, .007)): hose([L(-.62, dx * .9, dz * .9), L(-1.0, dx * 1.05, dz * 1.05), L(-1.5, dx, dz), L(-2.0, dx, dz), L(-2.36, dx * 1.12, dz * 1.12)], r, 85, n=3)
for y in (-.98, -1.45, -1.72, -2.12): shaft(85, [(y - .013, .1165), (y - .012, .121), (y + .012, .121), (y + .013, .1165)] if y > -1.2 else [(y - .013, .108), (y - .012, .1125), (y + .012, .1125), (y + .013, .108)], 24); bar(85, L(y, -.115, .02), L(y, -.02, .118), .022, .02)
block('leg door'); note('door on the leg: it lies in front of the leg and closes the bay in the wing')
def D(s, w): y = PY - s; x, _, z = L(y); return x + .118 + .055 * s, y, z + .135 - w  # s: down from the pin, w: forward from the rear edge
OUTL = [(-.12, .0), (1.53, .0), (1.53, .31), (1.47, .345), (1.36, .385), (1.27, .435), (1.19, .52), (1.15, .62), (1.09, .90), (1.05, 1.02), (.99, 1.08), (.88, 1.11), (.60, 1.105), (-.12, 1.03)]
def sheet(mo, mi, pts, t, cen, n_=(1, 0, 0), mid=(.96, .85, .5)):  # plate from its outline: rim, outside and inside get rings towards the middle
    pts = np.array(pts, float); n_ = np.array(n_, float); c = np.array(cen, float); loft(mo, [pts - n_ * t, pts - n_ * .004, *[c + (pts - c) * k for k in (.992,) + mid]], caps=2, crease=.6); loft(mi, [pts - n_ * t, *[c - n_ * t + (pts - c) * k for k in mid]], caps=2, crease=.6)
sheet(31, 82, [D(*p) for p in OUTL], .026, D(.75, .42))
for w in (.24, .52, .82): bar(82, np.array(D(.14, w)) - (.040, 0, 0), np.array(D(1.44 if w < .3 else 1.10 if w < .6 else .98, w)) - (.040, 0, 0), .030, .030, up=(1, 0, 0))
for s_ in (.22, .60, .98): bar(82, np.array(D(s_, .08)) - (.040, 0, 0), np.array(D(s_, 1.02)) - (.040, 0, 0), .026, .028, up=(1, 0, 0))
for s_ in (.60, 1.25):
    for w in (.10, .24): tube(82, [(*L(PY - s_, .10, -.01), .015), (*(np.array(D(s_, w)) - (.03, 0, 0)), .013)], 8)

note('small upper door that lies over the one on the leg, screwed covers')
sheet(31, 82, [np.array(D(*p)) + (.024, 0, 0) for p in ((-.12, .03), (.20, .03), (.23, .05), (.47, .98), (.46, 1.02), (.42, 1.05), (-.12, 1.03))], .012, np.array(D(.10, .52)) + (.024, 0, 0))
Dc = lambda u, v: tuple(np.array(D(u, v)) + (.004, 0, 0))
for u, v, r_ in ((.36, .06, .020), (.83, .38, .020), (1.30, .10, .020), (.58, .60, .058), (1.30, .33, .055)): outline(Dc, [(u + r_ * math.cos(TAU * k / 14), v + r_ * math.sin(TAU * k / 14)) for k in range(14)], .005)

block('stay upper'); note('side stay, upper link with the springs of its lock')
T3, E3, B3 = (*ST, SZ), (*SE, SZ), (*SB, SZ)
bar(82, T3, E3, .125, .085, .135, .10, up=(0, 0, 1)); tube(82, [(*ST, SZ - .10, .055), (*ST, SZ + .10, .055)], 16); tube(85, [(*SE, SZ - .075, .042), (*SE, SZ + .075, .042)], 16)
n_ = np.array((-(SE[1] - ST[1]), SE[0] - ST[0])); n_ = n_ / np.linalg.norm(n_) * -.095; a, b = np.array(ST) + n_ * 1.05, np.array(SE) + n_ * .9
tube(83, [(*a, SZ + .02, .022), (*(a * .25 + b * .75), SZ + .02, .022)], 10); tube(85, [(*a, SZ + .02, .010), (*b, SZ + .02, .010)], 8)
block('stay lower'); note('side stay, lower link')
bar(82, B3, E3, .115, .070, .125, .080, up=(0, 0, 1)); tube(82, [(*SB, SZ - .06, .058), (*SB, SZ + .06, .058)], 16)
block('lock upper'); bar(82, (*LU, SZ), (*LM, SZ), .040, .045, .034, .05, up=(0, 0, 1)); tube(85, [(*LM, SZ - .035, .016), (*LM, SZ + .035, .016)], 8)
block('lock lower'); bar(82, (*LM, SZ), (*SE, SZ), .040, .040, .055, .050, up=(0, 0, 1))

TL = dict(up=(-2.33, -.115), low=(-3.01, -.115), out=.33)  # torque links in front of the leg: height and distance of their lugs, reach of the knee
def link(a, b, wa, wb, t):  # fork seen from the front: two arms that come together
    a, b = np.array(a, float), np.array(b, float); X = np.array((1., 0, 0)); up = np.cross(X, b - a)
    for s in (-1, 1): bar(82, a + X * s * wa, b + X * s * wb, t * 1.5, t * 1.8, t * 1.2, t * 1.3, up=up)
    m = a + (b - a) * .45; bar(82, m - X * wa * .7, m + X * wa * .7, t * 1.1, t, up=up); tube(82, [(*(a - X * wa * 1.3), t * .95), (*(a + X * wa * 1.3), t * .95)], 10)
KN = np.array(L((TL['up'][0] + TL['low'][0]) / 2, 0, TL['up'][1] - TL['out'])); UP, LO = np.array(L(TL['up'][0], 0, TL['up'][1])), np.array(L(TL['low'][0], 0, TL['low'][1]))
block('torque upper'); link(UP, KN, .080, .024, .022); tube(85, [(KN[0] - .05, *KN[1:], .015), (KN[0] + .05, *KN[1:], .015)], 8)
block('torque lower'); link(LO, KN, .080, .024, .022)
def knee(d0, out, c): h = math.hypot(d0 / 2, out); return deg(math.acos((d0 - c) / 2 / h) - math.acos(d0 / 2 / h)) / c  # degrees per metre of travel
KM = knee(UP[1] - LO[1], TL['out'], .27)

block('main axle')
note('piston, axle, brakes with their hoses')
shaft(80, [(-2.36, .083), (-2.90, .083)], 28); shaft(82, [(-2.875, .098), (-2.89, .110), (-2.97, .118), (-3.16, .114), (-3.20, .085)], 24)
tube(82, [(-.50, WY, WZ, .060), (-.14, WY, WZ, .070), (-.12, WY, WZ, .098), (.12, WY, WZ, .098), (.14, WY, WZ, .070), (.50, WY, WZ, .060)], 18, at=(GX, 0, 0))
bar(82, L(-3.02, 0, -.09), LO, .11, .07); WS = .4635
for s in (-1, 1): brake(GX + s * .150, GX + s * .47, WY, WZ, .222, s)
for k, dx in enumerate((-.075, -.030, .030, .075)): s = 1 if dx > 0 else -1; hose([L(-2.42, dx, .10), L(-2.55, dx * 1.05, .30), L(-2.80, dx * 1.1, .375), L(-3.02, dx * 1.2, .33), L(-3.20, dx * 1.5, .20), L(-3.19, s * .17, .12)], .0085, 83 if k % 3 else 85, n=5)
for y, z in ((-2.56, .305), (-2.76, .365), (-2.95, .350)): bar(85, L(y, -.10, z), L(y, .10, z), .022, .016, up=(0, 0, 1))

def bigwheel(c, R, w, rim, side, bolts, grooves, seg=72, cage=False):  # tyre with grooves in its tread, wheel with bead seat, dish, nuts and hub cap
    h = w / 2; H = R - rim; T = [(.80, .00), (.93, .10), (1.0, .30), (1.0, .46), (.975, .60), (.925, .73), (.845, .845), (.72, .925), (.56, .968)]; T = [(a * h, rim + H * b) for a, b in T]
    tr = lambda x: rim + H * (1 - .032 * (x / (.56 * h)) ** 2)
    for g, gw in sorted(grooves, reverse=True): d = .011; T += [(g + gw, tr(g + gw)), (g + gw * .72, tr(g) - d), (g - gw * .72, tr(g) - d), (g - gw, tr(g - gw))]
    T += [(x, tr(x)) for x in ((grooves[0][0] * .45,) if grooves else (h * .2,))] + [(0, R)]
    lathe(79, [(-a, b) for a, b in T] + [(a, b) for a, b in T[-2::-1]], seg, at=c, axis='x', crease=.42)
    f = rim * 1.075; b = h * .80; d = b - w * .30
    P = [(b - .10 * h, f - .012), (b + .015 * h, f + .002), (b + .055 * h, f - .004), (b + .055 * h, f - .014), (b + .02 * h, rim * .985), (b - .02 * h, rim * .955), (b - .16 * h, rim * .935), (b - .40 * h, rim * .915), (d + .06 * h, rim * .885), (d, rim * .84), (d, rim * .60), (d + .035 * h, rim * .575), (d + .20 * h, rim * .54), (d + .26 * h, rim * .50)]
    if cage: P = P[:-6] + [(d + .06 * h, rim * .945), (d, rim * .915), (d, rim * .775), (d - .20 * h, rim * .768)]  # main wheel: 18 slots between spokes, a ring of bolts outside them, large hub cap
    else: P += [(d + .24 * h, rim * .36), (d + .24 * h, rim * .30), (d + .62 * h, rim * .285), (d + .68 * h, rim * .25), (d + .68 * h, .001)]
    lathe(78, [(x * side, r) for x, r in P], 48, at=c, axis='x', crease=.5)
    lathe(78, [(x * side, r) for x, r in ((-b + .10 * h, f - .012), (-b - .015 * h, f + .002), (-b - .055 * h, f - .006), (-b - .03 * h, rim * .97), (-b + .10 * h, rim * .93), (d - .03 * h, rim * .90))], 40, at=c, axis='x', crease=.5)
    n = rim * .034; ra = .845 if cage else .72; tube(80, [(0, rim * ra, (d + .004) * side, n * 1.35), (0, rim * ra, (d + n * .5) * side, n * 1.35), (0, rim * ra, (d + n * .52) * side, n), (0, rim * ra, (d + n * 2.3) * side, n * .9)], 8, at=c, axis='x', around=bolts)
    if cage:
        t = d - .20 * h; lathe(83, [(t * side, rim * .772), (t * side, rim * .44)], 36, at=c, axis='x'); lathe(78, [(x * side, r) for x, r in ((t, rim * .485), (d, rim * .478), (d, rim * .405), (d - .06 * h, rim * .400))], 48, at=c, axis='x', crease=.5)
        lathe(83, [(x * side, r) for x, r in ((d - .06 * h, rim * .402), (d - .06 * h, rim * .36))], 48, at=c, axis='x'); lathe(78, [(x * side, r) for x, r in ((d - .06 * h, rim * .372), (d + .40 * h, rim * .366), (d + .47 * h, rim * .345), (d + .52 * h, rim * .30), (d + .54 * h, rim * .16), (d + .54 * h, .001))], 48, at=c, axis='x', crease=.5)
        q = [(.472, .0215), (.490, .0150), (.515, .0118), (.56, .0115), (.63, .0135), (.695, .0165), (.735, .0215), (.760, .0290), (.780, .0370)]
        loft(78, [[(rim * a, y, x * side) for y, x in ((-w_ - .0015, t), (-w_, d - .003), (-w_ + .0035, d), (w_ - .0035, d), (w_, d - .003), (w_ + .0015, t))[::side]] for a, w_ in q], open=1, crease=.6, at=c, axis='x', around=(18, 10, 20))
    else: tube(86, [(0, rim * .80, (d + .001) * side, .011), (0, rim * .80, (d + .0015) * side, .0105)], 10, at=c, axis='x', around=(12, 15, 30))
block('main wheels')
for s in (-1, 1): bigwheel((GX + s * WS, WY, WZ), .584, .435, .262, s, 18, ((.040, .0085), (.112, .0085)), 80, True)

# ---------------------------------------------------------------- nose gear
NP = (-1.40, -11.50); NW = (-3.24, -11.64); NSW = 100
def N_(y, dx=0, dz=0): t = (NP[0] - y) / (NP[0] - NW[0]); return dx, y, NP[1] + (NW[1] - NP[1]) * t + dz
nsh = lambda mat, rows, seg=24: shaft(mat, rows, seg, None, N_)
# in the plane of y and -z the leg turns like the main leg: forward and up
fl = lambda p: (-p[1], p[0]); NT, NE, NA = (-1.06, -12.42), (-1.47, -12.05), (-2.09, -11.60); NC = fold(fl(NP), fl(NT), fl(NE), fl(NA), NSW)
block('nose gear')
note('leg: arms to the axle it turns around, cylinder')
for s in (-1, 1): bar(82, N_(-1.98, s * .055), N_(-1.38, s * .20), .12, .13, .10, .11, up=(0, 0, 1))
tube(82, [(-.34, NP[0], NP[1], .042), (-.33, NP[0], NP[1], .055), (.33, NP[0], NP[1], .055), (.34, NP[0], NP[1], .042)], 16)
nsh(82, [(-1.70, .070), (-1.82, .105), (-2.02, .112), (-2.16, .108), (-2.20, .092), (-2.27, .092), (-2.29, .118), (-2.48, .118), (-2.50, .098), (-2.52, .098), (-2.525, .078)])
for s in (-1, 1): bar(82, N_(-2.06, s * .10, -.01), (s * .125, NA[0], NA[1]), .10, .045, .09, .045, up=(1, 0, 0))
tube(85, [(-.16, *NA, .024), (.16, *NA, .024)], 12)
note('cylinders of the steering across the leg, box, pipes')
tube(82, [(-.335, -2.375, -11.51, .050), (-.33, -2.375, -11.51, .064), (-.15, -2.375, -11.51, .064), (-.145, -2.375, -11.51, .080), (.145, -2.375, -11.51, .080), (.15, -2.375, -11.51, .064), (.33, -2.375, -11.51, .064), (.335, -2.375, -11.51, .050)], 20)
for s in (-1, 1): tube(82, [(s * .30, -2.30, -11.51, .022), (s * .30, -2.23, -11.51, .020)], 10)
bar(82, N_(-2.20, .02, -.13), N_(-2.33, .02, -.14), .16, .09, up=(0, 0, 1)); tube(82, [(*N_(-2.08, -.085, .10), .040), (*N_(-2.26, -.085, .10), .040)], 14)
for dx, dz in ((.05, .095), (.075, .085), (-.05, .10), (.095, -.06)): hose([N_(-1.60, dx * 1.6, dz), N_(-1.95, dx * 1.35, dz * 1.15), N_(-2.24, dx * 1.2, dz * 1.1)], .0075, 83 if dx > 0 else 85)
note('taxi and take-off light at the top, turn-off lights below')
bar(82, N_(-1.63, -.24, -.10), N_(-1.63, .24, -.10), .04, .05)
lamp(N_(-1.62, -.155, -.20), .095); lamp(N_(-1.61, .155, -.20), .080)
for s in (-1, 1): bar(82, N_(-2.20, s * .10, -.02), N_(-2.23, s * .19, -.05), .035, .035); lamp(N_(-2.23, s * .20, -.12), .058, l=.07)
for s in (-1, 1): tube(85, [(s * .055, -1.44, -11.72, .020), (s * .045, -1.80, -11.68, .020)], 10)
block('nose strut upper'); note('drag strut in front of the leg, it folds upwards')
for s in (-1, 1): bar(82, (s * .125, *NT), (s * .125, *NE), .085, .05, .08, .055, up=(1, 0, 0))
tube(82, [(-.20, *NT, .036), (.20, *NT, .036)], 14); tube(85, [(-.17, *NE, .030), (.17, *NE, .030)], 14)
block('nose strut lower')
for s in (-1, 1): a, b = np.array((s * .125, *NA)), np.array((s * .125, *NE)); tube(82, [(*(a + (b - a) * k), r) for k, r in ((.0, .030), (.12, .030), (.20, .038), (.42, .038), (.44, .047), (.80, .047), (.90, .036), (1.0, .034))], 16)
bar(82, (-.125, *(np.array(NA) * .45 + np.array(NE) * .55)), (.125, *(np.array(NA) * .45 + np.array(NE) * .55)), .05, .05)
UPN, LON = np.array(N_(-2.50, 0, .10)), np.array(N_(-3.00, 0, .10)); KNN = (UPN + LON) / 2 + (0, 0, .25); KN2 = knee(.50, .25, .26)
block('nose piston'); note('piston and axle; they turn with the wheels')
nsh(80, [(-2.50, .066), (-3.06, .066)]); nsh(82, [(-3.02, .074), (-3.04, .084), (-3.30, .084), (-3.33, .06)], 18)
tube(82, [(-.30, *NW, .040), (-.11, *NW, .046), (-.10, *NW, .066), (.10, *NW, .066), (.11, *NW, .046), (.30, *NW, .040)], 16)
bar(82, (0, NW[0], NW[1] - .05), (0, NW[0] - .01, NW[1] - .15), .06, .05); tube(85, [(-.06, NW[0] - .01, NW[1] - .14, .019), (.06, NW[0] - .01, NW[1] - .14, .019)], 10)
bar(82, N_(-3.00, 0, .05), LON, .09, .05); bar(82, N_(-2.52, 0, .05), UPN, .09, .05)
block('nose torque upper'); link(UPN, KNN, .055, .018, .017); tube(85, [(-.035, *KNN[1:], .012), (.035, *KNN[1:], .012)], 8)
loft(82, [[(x, y, z) for x in (-.085, 0, .085)] for y, z in ((UPN[1] - .03, UPN[2] + .03), (UPN[1] - .02, UPN[2] + .13), (UPN[1] + .035, UPN[2] + .20))], open=1)
block('nose torque lower'); link(LON, KNN, .055, .018, .017)
block('nose wheels')
for s in (-1, 1): bigwheel((s * .25, *NW), .381, .22, .198, s, 12, ((.022, .005), (.058, .005)), 64)

# ---------------------------------------------------------------- wheel wells: openings in the hull and closed boxes behind them
block('wells')
note('wheel wells: openings below the doors, closed boxes with frames above them')
BX0, BX1, BZ0, BZ1 = .15, 2.12, .12, 1.95; NOSE = ((0, .44, -14.0, -11.72), (0, .40, -11.70, -11.04)); YS = -1.02  # YS: upper edge of the main door on the side of the fairing
for v in ((BX0 + .02, 2.3, -2.6, YS - .03, BZ0 + .03, BZ1 - .03),) + tuple((a, b, -2.2, -.70, c, d) for a, b, c, d in NOSE): raw('cut ' + ' '.join(num(x) for x in v))
XW = 2.02; shell(BX0 + .02, XW, BZ0 + .03, BZ1 - .03, BELLY, -.03, 3, 1.80); shell(NOSE[0][0], NOSE[0][1], NOSE[0][2], NOSE[0][3], HULL.under, -.55, 4); shell(NOSE[1][0], NOSE[1][1], NOSE[1][2], NOSE[1][3], HULL.under, -.55, 1)
note('bay of the leg in the wing: open below, it goes on into the well of the wheels')
X0, X1, Z0, Z1 = 2.10, 4.00, -.17, 1.09; und = WING.under; roof = lambda x, z: WING.y(x, (z - WING.at(x)[1]) / WING.at(x)[2], 1) - .03
raw('cut ' + ' '.join(num(x) for x in (X0, X1, -1.6, -.50, Z0, Z1)), 'cut ' + ' '.join(num(x) for x in (1.70, X0 + .06, -.90, -.48, .66, Z1)))
XB = 1.78; xs = [XB + (X1 - XB) * k / 9 for k in range(10)]; zs = [Z0 + (Z1 - Z0) * k / 5 for k in range(6)]
loft(81, [[(x, roof(x, z), z) for z in zs] for x in xs], open=1)
for z in (Z0, Z1): loft(81, [[(x, und(x, z) - .002, z) for x in xs], [(x, (und(x, z) + roof(x, z)) / 2, z) for x in xs], [(x, roof(x, z), z) for x in xs]], open=1)
loft(81, [[(X1, und(X1, z) - .002, z) for z in zs], [(X1, (und(X1, z) + roof(X1, z)) / 2, z) for z in zs], [(X1, roof(X1, z), z) for z in zs]], open=1)
note('skin around the opening: it has the outline of the door on the leg')
DS = sorted((a, b) for a, b in OUTL if b > .2); legz = lambda x: L(PY - (PX - x))[2]
rf = lambda x: max(Z0 + .004, legz(x) + .135 - float(np.interp(PX - x, [a for a, _ in DS], [b for _, b in DS])) - .014); rr = lambda x: legz(x) + .149
rx = [1.98 + (X1 + .004 - 1.98) * k / 28 for k in range(29)]
for a, b in ((lambda x: Z0 - .004, rf), (rr, lambda x: Z1 + .004)):
    loft(31, [[(x, und(x, z), z) for z in (a(x), (a(x) + b(x)) / 2, b(x))] for x in rx], open=1); e = b if b is rf else a; loft(82, [[(x, und(x, e(x)), e(x)) for x in rx], [(x, und(x, e(x)) + .03, e(x)) for x in rx]], open=1)
note('ribs, jack that pulls the leg up, pipes, bracket of the stay')
for x in (2.55, 3.05, 3.50): bar(81, (x, roof(x, Z0) - .03, Z0 + .01), (x, roof(x, Z1) - .03, Z1 - .01), .03, .055)
tube(82, [(3.60, -.60, .52, .030), (3.56, -.605, .52, .052), (2.98, -.655, .52, .052), (2.95, -.657, .52, .030)], 16); tube(80, [(2.96, -.656, .52, .022), (2.66, -.68, .52, .022)], 12); bar(82, (2.70, -.68, .52), (2.56, -.62, .52), .07, .07)
for z in (SZ - .135, SZ + .125): bar(82, (ST[0] - .06, roof(ST[0], SZ) - .02, z), (*ST, z), .13, .045, .09, .045, up=(0, 0, 1))
for z, r, m in ((.05, .012, 85), (.12, .010, 83), (.20, .012, 85), (.60, .010, 85)): hose([(x, roof(x, z) - .075 - .012 * (k % 2), z + .012 * (k % 3)) for k, x in enumerate((3.98, 3.5, 3.0, 2.5, 2.05))], r, m, n=3)
note('dark opening of the retractable landing light at the wing root'); LLX, LLZ = 2.27, .30; LLY = und(LLX, LLZ)
put('lathe 82', [(-.012, .122), (.004, .118), (.006, .106)], seg=24, at=(LLX, LLY - .004, LLZ), axis='y', crease=.5); put('lathe 3', [(.0045, .108), (.005, .06), (.0055, .001)], seg=24, at=(LLX, LLY - .004, LLZ), axis='y')

block('landing light')
note('retractable landing light, drawn stowed (glass down); it turns forward around its front edge')
def ll_(rows, n=28):  # rows: depth behind the glass, radius
    a = 0; o = []
    for d_, r_ in rows:
        q = [(LLX + r_ * math.cos(TAU * k / n), .012 * -1 + d_, r_ * math.sin(TAU * k / n) + .108) for k in range(n)]; o.append([(x, LLY - .004 + y * math.cos(a) - z * math.sin(a), LLZ - .108 + y * math.sin(a) + z * math.cos(a)) for x, y, z in q])
    return o
loft(82, ll_([(.004, .088), (-.002, .092), (-.002, .102), (.006, .104), (.030, .102)]), crease=.5); loft(3, ll_([(.030, .102), (.055, .094), (.085, .070), (.100, .040), (.102, .002)]), crease=.4)
loft(4, ll_([(.034, .002), (.032, .030), (.020, .068), (.004, .089)]), crease=.4); loft(14, ll_([(.022, .002), (.020, .016), (.030, .020)]), crease=.6); loft(84, ll_([(.0025, .002), (.002, .06), (.0035, .089)]), crease=.4)
LLMOVE = 'move lnl%% R %s 1 0 0 landout 82d' % ' '.join(num(v, 4) for v in (LLX, LLY - .004, LLZ - .108))

block('belly')
note('fairing below: joints, covers, openings of the air conditioning, vents; seal where it meets the hull')
Bs = lambda x, z: (x, BELLY(x, z) - .007, z); Hs = lambda x, z: (x, HULL.under(x, z) - .006, z)
ln = lambda *P, w=.009: outline(Bs, dense(P, .25, False), w, closed=False)
for z in (-4.30, -3.10, -.32, 2.62, 4.05): ln((.0, z), (1.72, z))
ln((.21, -4.30), (.21, -.32)); ln((.10, .02), (.10, 4.05)); ln((1.35, -4.30), (1.35, -3.10)); ln((1.62, -3.10), (1.62, -.32)); ln((.88, 2.62), (.88, 4.05))
for q in ((.50, -3.62, .46, .86), (1.05, -.80, .52, .58), (.62, 3.05, .30, .36), (1.24, 2.86, .34, .30), (1.22, 3.72, .30, .36), (.80, -1.62, .34, .34), (1.30, -2.2, .20, .9), (.0, -2.75, .26, .30)): cover(Bs, *q, lw=.007)
for z in (-.92, 2.36):
    for k in range(6): disc(3, Bs, .32, z + k * .038 - .1, .085, .011, 4)
note('where the bays under the hull and its hatches are')
for q in ((.0, -9.6, .20, .30), (.42, -8.4, .22, .16), (.0, 7.3, .12, .22), (.35, 8.9, .5, .62), (.0, 9.7, .13, .13), (-.0, 10.6, .13, .13)): cover(Hs, *q, lw=.007)
def fseal():  # line where the fairing comes out of the hull: along the hull from below up to the wing
    z0, z1, cy, rx, ry, p, e = BEL; ins = lambda x, y, z: (lambda r: (abs(x) / (rx * r)) ** (2 / e) + (abs(y - cy + .02) / (ry * r)) ** (2 / e) < 1)(math.sin(math.pi * min(max((z - z0) / (z1 - z0), .001), .999)) ** p)
    def on(a, z, o=0): w, t, b, m = HULL.row(z); return (w + o) * math.sin(a), m - (m - b + o) * math.cos(a)
    for zo, zi in ((z0, 0), (z1, 0)):
        P = []
        for k in range(47):
            a = rad(2 * k); lo_, hi_ = zo, zi
            if not ins(*on(a, zi), zi): break
            for _ in range(34): m = (lo_ + hi_) / 2; lo_, hi_ = (lo_, m) if ins(*on(a, m), m) else (m, hi_)
            P.append((a * 1.97, hi_))
        outline(lambda a, z: (*on(a / 1.97, z, .009), z), P, .018, closed=False)
raw('part holeJ%'); fseal(); raw('part body')  # flat strips in front of the skin are parts called hole...: they would shade the corners of the skin behind them
block('signs')
note('type name below the windows, exits over the wing, cargo doors on the right, outlets of the air conditioning')
def hside(y, z): w, t, b, m = HULL.row(z); h = (t if y > m else b) - m; return w * math.sqrt(max(0, 1 - ((y - m) / h) ** 2))
Rs = lambda s, o=.006: (lambda z, y: (s * (hside(y, z) + o), y, z))
raw('part holeG')
for s in (-1, 1):
    h, p, n = .235, 0, 0; tot = sum((WD.get(c, .1) + .24) * h for c in 'AIRBUS A320'); u0 = -9.95 if s < 0 else -10.95
    for c in 'AIRBUS A320':
        for st in GLY.get(c, ()): outline(Rs(s), dense([((u0 + p + a * h + b * h * .16) if s < 0 else (u0 + tot - p - a * h - b * h * .16), -.17 + b * h) for a, b in st], .10, False), .040, 2, closed=False)
        p += (WD.get(c, .1) + .24) * h
    for z in (-2.700, -1.870): cover(Rs(s), z, .84, .53, 1.03, .11, .010); cover(Rs(s), z, 1.27, .13, .05, .01, .006)
cover(Rs(1), -7.70, -.50, 1.82, 1.24, .13, .012, step=.12); cover(Rs(1), 8.30, -.42, 1.60, 1.05, .13, .012, step=.12)
for x, z in ((-.52, -1.32), (1.12, -1.32)): cover(Bs, x, z, .36, .32, .012, .022, 85); loft(3, [[(x + a, BELLY(x + a, z + b) - .010, z + b) for a in (-.165, 0, .165)] for b in (-.145, 0, .145)], open=1)
words = lambda *a, **o: lettering(outline, *a, **o)
def patch(S, mat, u0, u1, v0, v1, n=3, m=4): loft(mat, [[S(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * k / m) for k in range(m + 1)] for i in range(n + 1)], open=1)
note('cabin doors: joint, dark sill with raised ends, recessed handle; static ports; after a photo')
for e in (-1, 1):
    D1, D2 = Rs(e, .006), Rs(e, .009)
    for z in (-11.62, 12.60):
        cover(D1, z, .96, .93, 1.93, .12, .013, step=.12); outline(D2, dense([(z - .50, .07), (z - .47, .005), (z - .40, -.018), (z + .40, -.018), (z + .47, .005), (z + .50, .07)], .12, False), .034, 3, closed=False)
        g_ = 1 if z < 0 else -1; cover(D2, z - .16 * g_, .82, .24, .11, .025, .008); outline(D2, [(z - .25 * g_, .82), (z - .09 * g_, .82)], .024, 85, closed=False)
    dash = lambda P_, S_, n_, w_=.008: [outline(S_, P_[i * len(P_) // n_:i * len(P_) // n_ + max(2, len(P_) * 6 // n_ // 10) + 1], w_, 89, False) for i in range(n_)]
    for z, y in ((-9.62, .31), (-10.60, -.47)):  # static ports: screwed plate in a broken red ring
        disc(31, D1, z, y, .070, .070, 24); outline(D2, [(z + .070 * math.cos(TAU * i / 24), y + .070 * math.sin(TAU * i / 24)) for i in range(24)], .004); disc(85, D2, z, y, .020, .020, 12); dash([(z + .088 * math.cos(TAU * i / 48), y + .088 * math.sin(TAU * i / 48)) for i in range(48)], D1, 8)
        for i in range(8): disc(3, D2, z + .052 * math.cos(TAU * i / 8), y + .052 * math.sin(TAU * i / 8), .0045, .0045, 6)
    disc(85, D1, -6.20, .41, .075, .078, 28); disc(3, D2, -6.20, .41, .064, .067, 28); disc(84, Rs(e, .011), -6.20, .41, .062, .065, 28)  # lamp that lights the leading edge of the wing
    if e < 0:  # on the right the cargo door is there
        cover(D1, -8.25, -1.02, .50, .25, .03, .005); dash(dense([(-8.25 + a, -1.02 + b) for a, b in rounded(.57, .32, .04, 2)], .03), D1, 22)
        for i in range(12): a_ = rounded(.45, .20, .02, 2)[i]; disc(3, D2, -8.25 + a_[0], -1.02 + a_[1], .0045, .0045, 6)
    for z in (-2.700, -1.870): patch(D1, 89, z - .058, z + .058, .640, .706, 2, 2); words(D2, 'EXIT', z, .673, .038, .0075, 1, -e)
    for z, y, w_, h_ in ((-14.55, -.62, .34, .26), (-12.75, -1.02, .30, .22), (6.95, -.18, .22, .22), (10.6, .02, .26, .18), (15.4, .55, .24, .20), (16.6, .95, .34, .26)):  # access panels with their screws
        cover(D1, z, y, w_, h_, .025, .005)
        for a_, b_ in rounded(w_ - .05, h_ - .05, .02, 2): disc(3, D2, z + a_, y + b_, .0040, .0040, 6)
    for z in np.arange(-13.2, -7.2, .533).tolist() + np.arange(7.1, 12.6, .533).tolist(): y = HULL.under(.10, z); disc(3, lambda u, v: (e * v, HULL.under(v, u) - .004, u), z, .10, .006, .006, 6)  # drain holes
note('strips on the radome that lead lightning away')
for k in range(8):
    w = TAU * (k + .5) / 8; P = []
    for z in np.linspace(-15.90, -16.48, 9): hw, t_, b_, m_ = HULL.row(z); P.append((hw * math.cos(w), m_ + ((t_ if math.sin(w) > 0 else b_) - m_) * abs(math.sin(w)), z))
    P = np.array(P); c_ = np.array((0, -.3, 0)); n_ = np.array((math.cos(w), math.sin(w), -.35)); n_ /= np.linalg.norm(n_); t_ = np.cross(n_, P[-1] - P[0]); t_ /= np.linalg.norm(t_); loft(85, [[p_ + n_ * .005 + t_ * .0045, p_ + n_ * .008, p_ + n_ * .005 - t_ * .0045] for p_ in P], open=1)
note('registration below the left wing, read from behind'); Ws = lambda u, v: (-u, WING.under(u, v) - .006, v)
def wingreg(t, x, z, h, w, S=None):  # x: middle, z: middle, h: height of the letters along the flight direction, their feet to the rear
    S = S or Ws; adv = lambda c: WD.get(c, .60) + .30; p = -sum(adv(c) for c in t) * h / 2 + .15 * h; sl = WING.z(x + .5, .35) - WING.z(x - .5, .35)
    for c in t:
        for st in GLY[c]: outline(S, dense([(x + p + a * h, z + sl * (p + a * h) + (.5 - b) * h) for a, b in st], .18, False), w, 2, closed=False)
        p += adv(c) * h
raw('part holeG'); wingreg('D-ANHV', 9.75, .93, .70, .105)
note('cover over the fuelling connection below the right wing (place from knowledge of the type)'); Wr = lambda u, v: (u, WING.under(u, v) - .005, v)
cover(Wr, 9.60, .74, .36, .24, .03, .006); words(Wr, 'FUEL', 9.60, .74, .045, .008, 89, -1); [disc(3, Wr, 9.60 + a_, .74 + b_, .0045, .0045, 6) for a_, b_ in rounded(.31, .19, .02, 2)]
raw('part body')
block('engine warnings')
note('warnings on both sides of the fan cowls, KEEP AWAY on the turning doors; after a photo of a CFM56-5B on an A320')
def cowlside(sx, side, o):  # surface: u along the plane, v around it in m, upwards; sx: which engine, side: +1 away from the hull
    def S(u, v):
        r_ = cowl(DZ + u) + o; w = v / 1.09; return sx * (AT[0] + side * r_ * math.cos(w)), AT[1] + r_ * math.sin(w), DZ + u
    return S
for sx in (1, -1):
    raw('part eng' + ('R' if sx > 0 else 'L'))
    for side in (1, -1):
        A_, B_, C_ = (cowlside(sx, side, o) for o in (.0045, .0075, .0100)); d = -1 if sx * side > 0 else 1  # the letters run to the right for whoever stands beside the engine
        n = 28; ring_ = lambda r0, r1, S, mat, u, v: loft(mat, [[S(u + r * math.cos(TAU * i / n), v + r * math.sin(TAU * i / n)) for i in range(n)] for r in (r0, r1)])
        disc(1, A_, .56, -.47, .060, .060, n); ring_(.047, .060, B_, 89, .56, -.47)
        disc(3, B_, .56, -.440, .0075, .0085, 10); patch(B_, 3, .545, .575, -.478, -.450, 1, 2); outline(B_, [(.551, -.476), (.551, -.512)], .010, 3, False); outline(B_, [(.569, -.476), (.569, -.512)], .010, 3, False); outline(B_, [(.541, -.452), (.541, -.486)], .006, 3, False); outline(B_, [(.579, -.452), (.579, -.486)], .006, 3, False)
        outline(C_, [(.524, -.434), (.596, -.506)], .011, 89, False)
        outline(B_, dense([(.655, -.41), (.690, -.78)], .06, False), .024, 89, False); patch(A_, 1, .710, 1.055, -.555, -.390)
        F_ = [(.800, -.418), (.800, -.522)]; loft(89, [[B_(.800 - .044 * math.sin(TAU / 2 * k / 12) * q, -.47 + .052 * math.cos(TAU / 2 * k / 12)) for k in range(13)] for q in (0, 1)], open=1)
        loft(89, [[B_(.835 + .062 * q, -.47 + e * (.004 + .046 * q)) for e in (-1, 0, 1)] for q in (0, .5, 1)], open=1); loft(3, [[C_(u, -.47 + e * h) for e in (-1, 0, 1)] for u, h in ((.797, .012), (.830, .013), (.850, .009), (.868, .001))], open=1)
        t0 = .915 if d > 0 else 1.045; words(B_, 'WARNING', t0, -.418, .013, .0030, 89, d, False)
        for k, l in enumerate(('STAND CLEAR OF', 'HAZARD AREAS', 'WHILE ENGINE', 'IS RUNNING')): words(B_, l, t0, -.454 - .024 * k, .0115, .0026, 3, d, False)
        patch(A_, 1, .74, 1.08, -.80, -.70); words(B_, 'CAUTION', .91, -.722, .018, .0034, 3, d); words(B_, 'MAKE SURE THE FAN COWL DOORS', .91, -.750, .0112, .0024, 3, d); words(B_, 'ARE FULLY LATCHED WHEN CLOSED', .91, -.776, .0112, .0024, 3, d)
    for n_, side, up_v in (('a', 1, 1), ('b', -1, 1), ('c', -1, -1), ('d', 1, -1)):
        raw('part rev%s%s' % (n_, 'R' if sx > 0 else 'L')); B_ = cowlside(sx, side, .0060); d = -1 if sx * side > 0 else 1; v = .385 * up_v - .010
        words(B_, 'PIVOTING DOOR', 1.845, v + .026, .010, .0022, 1, d); words(B_, 'KEEP', 1.845, v, .020, .0040, 1, d); words(B_, 'AWAY', 1.845, v - .028, .020, .0040, 1, d)
block('wing marks')
note('red marks of the way over the wing: edge line, two bent arrows from the exits, four arrows to the rear; after photos of an A321, same wing root')
Us = lambda x, q: (x, WING.y(x, q, 1) + .006, WING.z(x, q))  # x and share of the chord
def zs_(x, z): _, z0, c, *_ = WING.at(x); return (z - z0) / c
Uz = lambda x, z: Us(x, zs_(x, z))
for side in (1, -1):
    raw('part holeV' + ('R' if side > 0 else 'L')); words(lambda u, v: (side * v, HULL.under(v, u) - .024, u), 'HV', -11.34, .215, .20, .034, 3, -side)
raw('part body')
raw('both'); outline(Uz, dense([(3.62, WING.z(3.62, .17)), (3.62, WING.z(3.62, .665))], .2, False), .075, 89, False)
for x, z in ((2.62, -.28), (3.16, -.28), (2.62, .42), (3.16, .42)): loft(89, [[Uz(x + e * w, z + t) for e in (-1, 0, 1)] for t, w in ((-.13, .040), (.02, .040), (.0201, .095), (.13, .002))], open=1)
for x0, x1, z in ((2.30, 2.75, -1.02), (2.95, 3.30, -1.18)):
    P = [(x0 + (x1 - .13 - x0) * k / 4, z) for k in range(5)] + [(x1 - .10 + .10 * math.sin(TAU / 4 * k / 5), z + .10 - .10 * math.cos(TAU / 4 * k / 5)) for k in range(6)] + [(x1, z + .23)]; outline(Uz, P, .07, 89, False); loft(89, [[Uz(x1 + e * w, z + t) for e in (-1, 0, 1)] for t, w in ((.22, .095), (.36, .002))], open=1)
raw('end')
block('main door')
note('door of the main well: from near the middle round to the side of the fairing, its outer corners are round')
def belly_at(a, z, off=0):  # point of the fairing, a: 0 at the side, 1 below in the middle
    z0, z1, cy, rx, ry, p, e = BEL; r = math.sin(math.pi * (z - z0) / (z1 - z0)) ** p; w = a * TAU / 4; q = lambda w: np.array((rx * r * max(math.cos(w), 0) ** e, cy - .02 - ry * r * max(math.sin(w), 0) ** e)); p0, t = q(w), q(w + .004) - q(w - .004); t = t / np.linalg.norm(t); n = np.array((-t[1], t[0])); n = n if n @ p0 - n[1] * cy > 0 else -n
    v = p0 + n * off; return v[0], v[1], z
def angle(f):  # share where f of the point becomes 0
    a, b = .001, .999
    for _ in range(40): m = (a + b) / 2; a, b = (m, b) if f(belly_at(m, 1.0)) > 0 else (a, m)
    return a
block('belly'); note('side of the fairing at the wing: the opening of the bay in the wing cuts it away')
A2 = angle(lambda p: p[1] - (YS - .004)); loft(30, [[belly_at(A2 * k / 6, z, .001) for k in range(7)] for z in (.72, .60, .48, .36, .25, .155)], open=1); A3 = angle(lambda p: p[0] - 2.03); loft(30, [[belly_at(A3 * k / 8, z, .001) for k in range(9)] for z in (.165, .08, -.02, -.10, -.19)], open=1)
block('bay seal'); note('dark seal behind the edges of the closed door on the leg'); loft(83, [[(x, und(x, z) + .090, z) for z in zs] for x in [1.985 + (X1 + .01 - 1.985) * k / 10 for k in range(11)]], open=1)
block('main door')
A0, A1 = angle(lambda p: BX0 * 0 + p[0] - BX0), angle(lambda p: p[1] - YS); NA_ = 16; zd = [BZ0 + (BZ1 - BZ0) * t for t in (0, .03, .08, .16, .3, .5, .7, .84, .92, .97, 1)]
top = lambda z: A1 + (lambda u: .045 * (1 - math.sqrt(max(1 - max(1 - u / .10, 0) ** 2, 0))))(min(z - BZ0, BZ1 - z))
grid = lambda off: [[belly_at(A0 + (top(z) - A0) * k / NA_, z, off) for k in range(NA_ + 1)] for z in zd]
go, gi = grid(.012), grid(-.028); loft(30, go, open=1); loft(82, gi, open=1); rim = lambda g: g[0] + [r[-1] for r in g[1:]] + g[-1][-2::-1] + [r[0] for r in g[-2:0:-1]]; loft(30, [rim(go), rim(gi)], crease=.9)
for z in (.55, 1.05, 1.55): tube(82, [(*belly_at(A0 + (A1 - A0) * k / 12, z, -.045), .022) for k in range(1, 12)], 8)
for a in (.35, .65): tube(82, [(*belly_at(A0 + (A1 - A0) * a, z, -.045), .018) for z in (.22, .7, 1.2, 1.85)], 8)
block('root door'); note('small panel at the wing root, it closes the bay behind the leg')
rx = [1.98 + .305 * k / 4 for k in range(5)]; rz = lambda x: [rf(x) + .008 + (rr(x) - rf(x) - .016) * k / 4 for k in range(5)]
loft(31, [[(x, und(x, z) - .004, z) for z in rz(x)] for x in rx], open=1); loft(82, [[(x, und(x, z) + .014, z) for z in rz(x)] for x in rx], open=1)

block('main bay')
note('pipes in the well, only drawn while the doors are open')
for x, r in ((.34, .016), (.42, .011), (1.40, .013)): hose([(x, -.13, .20), (x + .02, -.11, .7), (x - .02, -.13, 1.3), (x, -.11, 1.88)], r, 85)
hose([(.95, -.11, .22), (.92, -.21, .7), (1.02, -.15, 1.2), (1.2, -.11, 1.86)], .012)
for z in (.50, 1.0, 1.5): tube(85, [(.32, -.35, z - .13, .045), (.32, -.35, z + .13, .045)], 14)
block('nose bay')
hose([(.36, -.65, -13.95), (.34, -.65, -13.3), (.37, -.63, -12.6), (.36, -.65, -12.0)], .010, 85); hose([(.30, -.63, -13.9), (.29, -.71, -13.0), (.31, -.65, -12.0)], .011)
block('rear nose bay')
hose([(.32, -.65, -11.65), (.31, -.67, -11.4), (.32, -.65, -11.08)], .010, 85)

# ---------------------------------------------------------------- movement
block('moves')
def crv(n, c, ch='swing'): raw('curve %s %s ' % (n, ch) + ' '.join('%s %s' % (num(a), num(b, 2)) for a, b in c))
raw('curve rootd swing 0 82 .84 82 .98 0'); crv('stayT', MC[0]); crv('stayB', MC[1]); crv('lockT', MC[2]); crv('lockB', MC[3]); crv('nstayT', NC[0]); crv('nstayB', NC[1])
f = lambda *v: ' '.join(num(x) for x in v); leg = 'R %s 0 0 1 swing %sd' % (f(PX, PY, PZ), num(SWING)); up = 'T 0 1 0 comp% '; H, HS = ' ! swing .999 ', ' ! swing .93 '
raw('move holeG ? one 0')
raw('both', 'move holeJ% ? one 0', 'move fan%% T %s one R 0 0 0 0 0 1 fan%%' % f(AT[0], AT[1], FAN))
for n, c in DN.items():
    w = rad(c); px, py = pol(w, ARAD); raw('move rev%s%% R %s %s rev %sd' % (n, f(px, py, AX), f(-math.sin(w), math.cos(w), 0), -50))  # minus: the front edge comes out into the air stream, the rear edge goes into the duct and turns the air forwards
raw('move lidD% ' + leg, 'move mg%' + H + leg)
raw('move mgS%' + HS + 'R %s 0 0 1 stayT 1d' % f(*ST, SZ), 'move mgB%' + HS + leg + ' R %s 0 0 1 stayB 1d' % f(*SB, SZ))
raw('move mgU%' + HS + leg + ' R %s 0 0 1 lockT 1d' % f(*LU, SZ), 'move mgV%' + HS + 'R %s 0 0 1 stayT 1d R %s 0 0 1 lockB 1d' % (f(*ST, SZ), f(*SE, SZ)))
raw('move mgT%' + H + leg + ' R %s 1 0 0 comp%% %sd' % (f(*UP), num(KM, 2)))
ax = np.array((GX - PX, WY - PY, WZ - PZ)); ax = -ax / np.linalg.norm(ax)
trav = leg + ' T %s comp%%' % f(*ax)
raw('move mgW%' + H + trav + ' R %s 1 0 0 comp%% %sd' % (f(*LO), num(-KM, 2)), 'move mgp%' + H + trav, 'move mw%' + H + trav + ' R %s 1 0 0 wheel%% -1' % f(GX, WY, WZ))
for i, q in enumerate(TR): z, y = PIV[q[0]]; raw('move flt%d%% T 0 -.03 .12 out R %s 1 0 0 flap .62' % (i + 1, f(q[0], y, z)))
raw('move dm%% R %s 0 0 1 doors -80d' % f(BX0, BELLY(BX0, 1.0) - .012, 0), 'move dq%% ? swing .01 R %s 0 0 1 rootd -1d' % f(1.98, und(1.98, .8), 0))
raw(WMOVE, LLMOVE, 'move lidS% ? gearup .5')
raw('end')
nl = 'R 0 %s 1 0 0 swing %sd' % (f(*NP), num(NSW)); na = np.array((0, NP[0] - NW[0], NP[1] - NW[1])); na = na / np.linalg.norm(na); st = nl + ' T %s comp0 R 0 %s %s steer -1' % (f(*na), f(*NP), f(*na))
raw('move ng' + H + nl, 'move ngS' + H + 'R 0 %s 1 0 0 nstayT 1d' % f(*NT), 'move ngB' + H + nl + ' R 0 %s 1 0 0 nstayB 1d' % f(*NA))
raw('move ngp' + H + st, 'move ngT' + H + nl + ' R 0 %s %s steer -1 R 0 %s 1 0 0 comp0 %sd' % (f(*NP), f(*na), f(*UPN[1:]), num(-KN2, 2)), 'move ngW' + H + st + ' R 0 %s 1 0 0 comp0 %sd' % (f(*LON[1:]), num(KN2, 2)), 'move nw' + H + st + ' R 0 %s 1 0 0 wheel0 -1' % f(*NW))

write(P_)
if len(sys.argv) > 2: print('stay', MC[0][-1], MC[1][-1], 'knee', KM, KN2)
