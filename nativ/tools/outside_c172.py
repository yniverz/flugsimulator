#!/usr/bin/env python3
# Cowl openings, propeller, landing gear and small parts of the Cessna 172 for [shape]: writes the lines between "# outside NAME" and "# outside NAME end".
# Usage: python3 tools/outside_c172.py flugzeuge/c172.flugzeug
# The places of struts, gear legs, windows and doors come from photos of 172 R and S, solved together with the wheels of the game as the fixed points. The cabin of the game is about .35 m higher above the wheels than the real one (the pilot sits there), so heights on the cabin are shares of the height of the hull.
from outside_kit import *
WING = Wing(sys.argv[1], 'W'); K = np.array([(r + [2])[:6] for r in table(sys.argv[1], 'hull H')])
def row(z): return [float(np.interp(z, K[:, 0], K[:, i])) for i in range(1, 6)]
def belly(x, z): w, t, b, m, e = row(z); return m - (m - b) * max(0, 1 - (abs(x) / w) ** e) ** (1 / e)
def hull(z, n=48):  # the ring of the hull as the game builds it (seg=48 soft=.05,-1.3,5)
    q = row(z) if not -1.3 < z < 5 else [sum(k * v for k, v in zip((.25, .5, .25), c)) for c in zip(row(z - .05), row(z), row(z + .05))]
    w, t, b, m, e = q; o = []
    for j in range(n): a = TAU * j / n; c, s = math.cos(a), math.sin(a); o.append((math.copysign(abs(c) ** (2 / e), c) * w, m + math.copysign(abs(s) ** (2 / e), s) * (t - m if s > 0 else m - b)))
    return o
def side(y, z, o=0.):  # x of the right side of the hull at the height y, o in front of it
    q = [p for p in hull(z) if p[0] > 0]; q.sort(key=lambda p: p[1]); return float(np.interp(y, [p[1] for p in q], [p[0] for p in q])) + o

block('cowl')
ZB, NZ, RS = -2.0, .215, .166  # rear edge of the nose bowl, its length, radius of the hole for the spinner
note('nose bowl: one surface z(x, y) from the hull to the collar round the spinner, with the air inlets as holes in it')
def smoothstep(a, b, x): q = min(max((x - a) / (b - a), 0), 1); return q * q * (3 - 2 * q)
def bowl(x, y):
    w, t, b, m, e = row(ZB); s = min(((abs(x) / w) ** e + (abs(y - m) / (t - m if y > m else m - b)) ** e) ** (1 / e), 1); p = 1.75 + 1.6 * smoothstep(-.12, .12, y)
    z = ZB - NZ * max(0, 1 - s ** p) ** .5; k = smoothstep(.27, .175, math.hypot(x, y)); return z + (-2.214 - z) * k
C0 = (.285, -.005)
def corners(P, r, n, sd):  # polygon with rounded corners, anticlockwise from the middle of the first side
    P = [np.array(p, float) for p in P]; o = []
    for j in range(len(P)):
        a, b, c = P[j - 1], P[j], P[(j + 1) % len(P)]; u, v = norm(a - b), norm(c - b); h = math.acos(float(u @ v)) / 2; d = r[j] / math.tan(h); m = b + norm(u + v) * r[j] / math.sin(h); p0, p1 = b + u * d - m, b + v * d - m
        w = math.acos(max(-1, min(1, float(p0 @ p1) / r[j] ** 2)))
        for k in range(n + 1): t = k / n; o.append(m + (p0 * math.sin((1 - t) * w) + p1 * math.sin(t * w)) / math.sin(w))
        q1 = b + v * d; c2 = P[(j + 2) % len(P)]; v2, u2 = norm(c2 - c), norm(b - c); h2 = math.acos(float(u2 @ v2)) / 2; q2 = c + u2 * r[(j + 1) % len(P)] / math.tan(h2)
        m2 = sd[j] if isinstance(sd, tuple) else sd; o += [q1 + (q2 - q1) * k / m2 for k in range(1, m2)]
    return o
INLET = corners([(.408, -.088), (.402, .122), (.196, .108), (.190, -.125)], (.075, .062, .030, .030), 7, (6, 8, 16, 8))
def grown(e):  # outline moved out by e
    q = np.array(INLET); d = np.roll(q, -1, 0) - np.roll(q, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; return q + np.c_[d[:, 1], -d[:, 0]] * e
def border(p):  # point of the edge of the right half that belongs to a point of the outline
    w, t, b, m, e = row(ZB); d = np.array(p) - C0; a = math.atan2(d[1], d[0]); f = math.atan2((t if a > 0 else b) - C0[1], -C0[0]); q, g = abs(a), abs(f)
    if q < g:
        lo, hi = 0, 2.
        for _ in range(40): k = (lo + hi) / 2; x, y = C0[0] + math.cos(a) * k, C0[1] + math.sin(a) * k; lo, hi = (k, hi) if (abs(x) / w) ** e + (abs(y - m) / (t - m if y > m else m - b)) ** e < 1 else (lo, k)
        return np.array((max(C0[0] + math.cos(a) * lo, 0), C0[1] + math.sin(a) * lo))
    r = (q - g) / (math.pi - g); yy = t if a > 0 else b; s = 1 if a > 0 else -1
    if r < .4: return np.array((0, yy + (s * RS - yy) * r / .4))
    v = TAU / 4 * (1 - (r - .4) / .6); return np.array((RS * math.cos(v), s * RS * math.sin(v)))
raw('both')
q = grown(.018); B = [border(p) for p in grown(.03)]
w, t, b, m, e = row(ZB)
for c in ((0, t), (0, b), (0, RS), (0, -RS)): B[min(range(len(B)), key=lambda i: np.linalg.norm(B[i] - c))] = np.array(c, float)
R = [[(*(b * .996), ZB + .012) if bowl(*b) > ZB - .004 else (*b, bowl(*b) + .012) for b in B]]
for f in (0, .06, .15, .28, .42, .58, .74, .88, 1): R.append([(*(b + (a - b) * f), bowl(*(b + (a - b) * f))) for a, b in zip(q, B)])
for k in range(1, 7): a = TAU / 4 * k / 6; g = grown(.018 * (1 - math.sin(a))); R.append([(x, y, bowl(x, y) - .003 * math.sin(2 * a) + .024 * (1 - math.cos(a))) for x, y in g])
loft(1, [r + r[:1] for r in R], open=1, crease=.2)
ring = lambda e, dz, z=None: [(x, y, bowl(x, y) + dz if z is None else z) for x, y in grown(e)]
XI = .298; note('duct, first cylinder, baffle')
loft(83, [ring(.0005, .021), ring(-.004, .05), ring(.010, .10), ring(.014, 0, -1.90), ring(.014, 0, -1.76)], crease=.5); loft(86, [ring(.014, 0, -1.76), ring(-.05, 0, -1.755)], caps=2)
lathe(85, [p for k in range(9) for p in ((-.115 + k * .024, .066), (-.111 + k * .024, .092), (-.106 + k * .024, .092), (-.102 + k * .024, .066))], 22, at=(XI, .0, -1.90), axis='x', crease=.7)
tube(83, [(XI - .06, .055, -1.985, .012), (XI - .02, .09, -1.96, .012), (XI + .06, .09, -1.96, .012)], 8)
raw('end')
lathe(83, [(-2.2135, RS + .001), (-2.195, RS - .004), (-2.16, .10), (-2.16, .001)], 40, crease=.6)
note('housing with the filter of the engine air under the chin')
FA, FB = np.array((0, -.292, bowl(0, -.292) - .050)), np.array((0, -.478, -2.095)); FD = norm(FB - FA); FN = norm(np.cross((1, 0, 0), FD)); FN = FN if FN[2] < 0 else -FN; FL = float(np.linalg.norm(FB - FA))
face = lambda x, s, d=0.: FA + FD * s + FN * d + np.array((x, 0, 0))
o = [(.082 - .010, 0), (.082, .010), (.112, FL - .012), (.104, FL), (-.104, FL), (-.112, FL - .012), (-.082, .010), (-.072, 0)]
rr = [[face(x * k, s) + np.array((0, max(0, (s / FL - .2)) * u, v)) for x, s in o] for k, u, v in ((1.08, .03, .30), (1.06, .01, .14), (1.03, -.004, .03), (1, 0, 0))]
i = [(x * .84, .017 + s * (FL - .032) / FL) for x, s in o]; loft(1, rr + [[face(x, s) for x, s in i], [face(x, s, -.022) for x, s in i]], crease=.6); loft(83, [[face(x, s, -.021) for x, s in i], [face(x * .5, FL / 2 + (s - FL / 2) * .5, -.021) for x, s in i]], caps=2)
for k in range(1, 9): s = .017 + (FL - .032) * k / 9; w = (.082 + .030 * s / FL) * .84; bar(85, face(-w, s, -.012), face(w, s, -.012), .0022, .003, up=FN)
for k in range(-4, 5): x = k * .019; bar(85, face(x * .85, .018, -.0125), face(x * 1.12, FL - .016, -.0125), .0022, .003, up=FN)
note('outlet of the cooling air in front of the firewall with its lip, exhaust pipe')
raw('cut -.17 .17 -.7 -.44 -1.215 -1.065')
loft(86, [[(x, belly(x, z), z) for x, z in ((-.17, -1.215), (.17, -1.215), (.17, -1.065), (-.17, -1.065))], [(x, -.42, z) for x, z in ((-.17, -1.215), (.17, -1.215), (.17, -1.065), (-.17, -1.065))]], caps=2, crease=.8)
loft(2, [[(x, belly(x, -1.225) - d * k - t, z) for x, t in ((-.175, 0), (-.1, 0), (0, 0), (.1, 0), (.175, 0), (.175, .006), (.1, .006), (0, .006), (-.1, .006), (-.175, .006))] for z, d, k in ((-1.225, 0, 0), (-1.17, .012, 1), (-1.11, .027, 1), (-1.05, .038, 1))], caps=3, crease=.7)
note('hole in the cowl on the right and the exhaust pipe')
q = [(.185 + .062 * math.cos(a), -1.80 + .095 * math.sin(a)) for a in (TAU * k / 28 for k in range(28))]; loft(86, [[(x, belly(x, z) - .003, z) for x, z in q], [(.185, belly(.185, -1.80) - .003, -1.80)] * 28], crease=.2); loft(1, [[(.185 + (x - .185) * k, belly(.185 + (x - .185) * k, -1.80 + (z + 1.80) * k) - d, -1.80 + (z + 1.80) * k) for x, z in q] for k, d in ((1.10, -.001), (1.07, .004), (1.0, .0045), (.97, .001))], crease=.3)
pipe(87, 86, [(.183, -.36, -1.835), (.185, -.48, -1.82), (.188, -.60, -1.80), (.191, -.70, -1.777)], .034)

block('light and small parts')
note('landing and taxi light: two lamps in the leading edge of the left wing, just outside the strut, under a clear cover')
U = [.74 * (k / 14) ** 2 * (1.6 - .6 * k / 14) for k in range(6)]; X0, X1, ZL = 2.70, 3.06, -.350; K0 = 3; LZ = lambda x: WING.at(x)[1]; LC = lambda x: WING.at(x)[2]  # the wing has corners at these places
raw('cut %s %s .9 1.3 -.6 %s' % (num(-X1), num(-X0), num(ZL))); q = {}
for x in (X0, X1): f = ((ZL - LZ(x)) / LC(x) - U[K0]) / (U[K0 + 1] - U[K0]); q[x] = [WING.y(x, U[K0], sd) * (1 - f) + WING.y(x, U[K0 + 1], sd) * f for sd in (-1, 1)]
put('quad 83', [(-X1, q[X1][0], ZL - .0005), (-X0, q[X0][0], ZL - .0005), (-X0, q[X0][1], ZL - .0005), (-X1, q[X1][1], ZL - .0005)])
edge = lambda x, i=0.: [(-x, q[x][1] - i, ZL)] + [(-x, WING.y(x, U[k], 1) - i, LZ(x) + LC(x) * U[k] + i) for k in range(K0, -1, -1)] + [(-x, WING.y(x, U[k], -1) + i, LZ(x) + LC(x) * U[k] + i) for k in range(1, K0 + 1)] + [(-x, q[x][0] + i, ZL)]
for x, d in ((X1, .002), (X0, -.002)): loft(85, [edge(x), [(a + d, b, c) for a, b, c in edge(x)]], caps=3)
loft(84, [edge(x) for x in (X1, X0)], open=1)
ym = (sum(q[X0]) + sum(q[X1])) / 4
for x in (-X0 - .105, -X1 + .105): lathe(85, [(.030, .020), (.012, .038), (-.004, .044), (-.006, .040)], 20, at=(x, ym, ZL - .026), crease=.5); lathe(14, [(-.003, .041), (-.007, .028), (-.009, .001)], 20, at=(x, ym, ZL - .026))
note('caps of the tanks, air scoops for the cabin in the leading edge, antennas on the fin')
raw('both')
x = 1.42; z = WING.z(x, .27); y = WING.y(x, .27, 1); lathe(85, [(-.006, .052), (.002, .052), (.004, .048), (.004, .020), (.009, .017), (.010, .001)], 24, at=(x, y, z), axis='y', crease=.6)
for x, w, h in ((.86, .026, .016), (.68, .014, .014)): loft(83, [[(x + w * k * math.cos(a), WING.y(x, .0, 1) - .012 + h * k * math.sin(a), WING.z(x, 0) + .012 * k * math.sin(a) ** 2 - .003) for a in (TAU * j / 16 for j in range(16))] for k in (1, .5)], caps=2)
tube(83, [(.012, 1.575, 5.06, .008), (.05, 1.585, 5.09, .005), (.40, 1.60, 5.42, .003)], 6)
note('two whip antennas over the cabin')
y = WING.y(.33, .80, 1); put('foils 1 0 1', [(.33, y - .012, .80, .12, .20), (.33, y + .045, .84, .07, .22), (.33, y + .10, .885, .030, .5)], upright=1); tube(1, [(.33, y + .09, .90, .006), (.33, y + .46, 1.13, .0035)], 6)
raw('end')
put('foils 1 0 1', [(0, belly(0, 1.0) + .01, .95, .11, .10), (0, belly(0, 1.0) - .085, .99, .06, .09)], upright=1)
note('pitot tube under the left wing')
x = 2.05; y = WING.under(x, -.18); tube(1, [(-x, y + .01, -.18, .012), (-x, y - .085, -.18, .012), (-x, y - .10, -.195, .011), (-x, y - .10, -.36, .010), (-x, y - .10, -.40, .005)], 10)

block('cabin outside')
def on(P, d, w=None, step=.05):  # points along a line of (z, y) on the hull, right side, d in front of the skin
    o = []
    for (z0, y0), (z1, y1) in zip(P, P[1:]): n = max(1, math.ceil(math.hypot(z1 - z0, y1 - y0) / step)); o += [(z0 + (z1 - z0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    return o + [P[-1]]
def line(mat, P, w, d=.0022, both=True, sg=1):  # flat strip w wide along (z, y)
    P = np.array(on(P, d)); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.c_[-D[:, 1], D[:, 0]] * w / 2; loft(mat, [[(sg * side(y, z, d), y, z) for z, y in Q] for Q in (P + N, P - N)], open=1)
def rnd(P, r, n=4):  # closed outline with round corners
    q = corners(P, [r] * len(P) if not isinstance(r, (list, tuple)) else r, n, 1); return [tuple(x) for x in q] + [tuple(q[0])]
note('post between windscreen and door: the windscreen of the real one ends here, on the side of the hull')
raw('both')
Y = np.linspace(.355, .872, 12); f0 = lambda y: -.395 + .055 * (y - .355) / .52; f1 = lambda y: -.275 + .045 * (y - .355) / .52
loft(1, [[(side(y, z, d), y, z) for z, d in ((f0(y), -.004), (f0(y) + .002, .003), (f0(y) + .006, .0045), ((f0(y) + f1(y)) / 2, .0045), (f1(y) - .006, .0045), (f1(y) - .002, .003), (f1(y), -.004))] for y in Y], open=1, crease=.3)
for g, s in ((f0, -1), (f1, 1)): line(83, [(g(y) + s * .004, y) for y in (.40, .845)], .007, .0015)
note('gap round the door, its hinges, handle and lock, window frame')
line(83, rnd([(-.375, -.30), (-.355, -.435), (.548, -.435), (.548, .885), (-.262, .885), (-.300, .40)], [.3, .07, .07, .06, .06, .3]), .0055)
for y in (.315, -.27): z = -.395 if y > 0 else -.385; loft(1, [[(side(y + a, z + b, h), y + a, z + b) for a, h in ((-w, -.001), (-w * .8, .006), (0, .011), (w * .8, .006), (w, -.001))] for b, w in ((-.055, .012), (-.05, .018), (0, .018), (.03, .014), (.13, .006), (.135, .003))], open=1, crease=.3); tube(1, [(side(y - .024, z, .008), y - .024, z, .007), (side(y + .024, z, .008), y + .024, z, .007)], 8)
z = .43; put('quad 83', [(side(.30 + a, b, .0025), .30 + a, b) for a, b in ((-.017, .365), (-.017, .505), (.017, .505), (.017, .365))]); loft(85, [[(side(.30, b, h) , .30 + a * w, b) for a, h in ((-1, .002), (-.8, k), (.8, k), (1, .002))] for b, w, k in ((.375, .011, .010), (.40, .011, .015), (.47, .010, .014), (.488, .018, .011), (.496, .018, .004))], caps=3, crease=.5); lathe(85, [(0, .009), (.002, .008), (.0025, .001)], 14, at=(side(.30, .335), .30, .335), axis='x')
note('handle in front of the windscreen, step at the cowl')
z = -1.13; y = .315; tube(1, [(side(y, z), y, z, .006), (side(y, z, .030), y, z + .004, .006), (side(y, z + .13, .030), y + .008, z + .126, .006), (side(y, z + .13), y + .008, z + .13, .006)], 8)
bar(83, (side(-.40, -.79) + .034, -.402, -.79), (side(-.40, -.68) + .034, -.402, -.68), .075, .005)
note('split of the cowl between upper and lower half, its screws')
line(83, [(-1.985, .010), (-1.07, .030)], .0035)
for k in range(8): z = -1.93 + .115 * k; y = .022 + .02 * k / 8; lathe(85, [(0, .006), (.0015, .005), (.002, .001)], 10, at=(side(y, z, .0008), y, z), axis='x')
raw('end')
note('door of the baggage area, only on the left')
line(83, rnd([(.86, -.33), (1.32, -.33), (1.32, .27), (.86, .27)], .05), .005, sg=-1); lathe(85, [(-.0025, .001), (-.002, .009), (0, .010)], 14, at=(-side(-.02, 1.27), -.02, 1.27), axis='x')
note('bar in the middle of the rear window')
top = lambda x, z: max(p[1] for p in hull(z)) if abs(x) < .001 else float(np.interp(x, *zip(*sorted(p for p in hull(z) if p[1] > row(z)[3])))); loft(1, [[(x, top(x, z) + d, z) for x, d in ((-.024, -.003), (-.021, .004), (0, .0045), (.021, .004), (.024, -.003))] for z in np.linspace(1.27, 2.16, 16)], open=1, crease=.3)

block('struts')
note('wing struts in their fairings, main gear legs, brake lines, steps')
A, B = np.array((.548, -.452, -.440)), np.array((2.50, 0, -.13)); B[1] = WING.under(2.50, -.13) - .03; D = norm(B - A)
U = norm(np.cross(D, (0, 0, 1))); V = np.array((0, 0, 1.)); V = norm(V - D * D[2]); strut = lambda a, r, k: [A + D * a + U * (math.cos(t) * r) + V * (math.sin(t) * r * k) for t in (TAU * i / 24 for i in range(24))]; T = np.linalg.norm(B - A)
loft(1, [strut(T * f, .031, 2.3) for f in (.075, .15, .3, .45, .6, .75, .9, .97)])
def flare(P, r, k, foot, m=24):  # fairing: from the ring round the strut at P (distances along it) to the outline `foot` on the skin
    a, b = P; s = [np.array(p) for p in strut(a, r, k)]; e = [np.array(foot(t)) for t in (TAU * i / m for i in range(m))]; d = D * (b - a); R = [strut(a - math.copysign(.004, b - a), r * .985, k), s]
    for q in (.15, .32, .5, .68, .84, .95, 1): R.append([x * (1 - w) + y * w for x, y in ((p + d * q, z) for p, z in zip(s, e)) for w in (q ** 2.6,)])
    loft(1, R, crease=.2)
flare((.225, .02), .0335, 2.25, lambda t: (lambda y, z: (side(y, z, .002), y, z))(-.420 - .066 * math.cos(t), -.445 + (.125 if math.sin(t) < 0 else .15) * math.sin(t)))
flare((T - .16, T + .02), .0335, 2.25, lambda t: (lambda x, z: (x, WING.under(x, z) - .002, z))(2.50 + .085 * math.cos(t), -.115 + (.17 if math.sin(t) < 0 else .24) * math.sin(t)))
for sg in (-1, 1): lathe(85, [(-.010, .013), (0, .012), (.001, .001)][::1] if sg > 0 else [(-.001, .001), (0, .012), (.010, .013)], 12, at=tuple(A + D * (T - .10) + V * .0 + np.array((0, 0, 0)) + np.array((0, 0, sg * .080))))
G = np.array(((.595, -.555, .3925), (.645, -.592, .389), (.90, -.800, .360), (1.215, -1.060, .328))); L = [(*p, r) for p, r in zip(G, (.030, .030, .027, .022))]; put('tube 1', curve(L, 5), seg=20, asp=2.05)
n = norm(G[2] - G[1]); u1 = norm(np.cross(n, (0, 0, 1))); v1 = np.array((0, 0, 1.)); rg = lambda c, r, k: [c + u1 * r * math.cos(t) + v1 * r * k * math.sin(t) for t in (TAU * i / 24 for i in range(24))]
c = np.array((.645, -.592, .389)); ft = lambda t: (lambda y, z: (side(y, z, .002), y, z))(-.468 - .056 * math.cos(t), .425 + (.13 if math.sin(t) < 0 else .235) * math.sin(t)); s = rg(c, .0322, 2.05); e = [np.array(ft(t)) for t in (TAU * i / 24 for i in range(24))]
if np.linalg.norm(e[0] - s[0]) > np.linalg.norm(e[12] - s[0]): e = [np.array(ft(math.pi - t)) for t in (TAU * i / 24 for i in range(24))]
loft(1, [rg(c + n * .004, .0305, 2.05), s] + [[(p - n * .15 * k) * (1 - k ** 2.4) + z * k ** 2.4 for p, z in zip(s, e)] for k in (.15, .32, .5, .68, .84, .95, 1)], crease=.2)
hose([(.62, -.585, .458), (.75, -.690, .445), (.98, -.872, .418), (1.16, -1.02, .398), (1.20, -1.06, .385)], .005)
bar(83, (.83, -.722, .305), (.83, -.722, .435), .085, .010); bar(85, (.83, -.765, .372), (.83, -.725, .372), .03, .05, up=(0, 0, 1))

block('corrugations')
note('beads in the skin of flaps, ailerons and elevators')
def beads(part, w, x0, x1, n, s0, s1, e=.0032):
    CUR.append('part ' + part)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + .5) / n
        for sd in (1, -1): loft(1, [[(x + a, w(x, s, sd) + sd * b, wz(w, x, s)) for a, b in ((-.007, -.0006), (0, h), (.007, -.0006))] for s, h in ((s0, .0002), (s0 + .02, e), ((s0 + s1) / 2, e), (s1 - .012, e * .9), (s1, .0002))], open=1, crease=.2)
TT = table(sys.argv[1], 'wing T'); TAIL = Wing(sys.argv[1], 'T')
def wz(w, x, s): return (WING if w == WING.y else TAIL).z(x, s)
raw('both'); beads('flap%', WING.y, .62, 2.50, 22, .75, .985); beads('ail%', WING.y, 2.62, 5.10, 28, .79, .985); raw('end')
raw('both'); beads('elev', TAIL.y, .14, 1.66, 17, .68, .985, .0026); raw('end'); CUR.append('part body')

block('dorsal fin')
note('long fillet from the rear window into the front edge of the fin')
F = table(sys.argv[1], 'fin F'); le = lambda h: F[0][2] + (F[1][2] - F[0][2]) * (h - F[0][0]) / (F[1][0] - F[0][0]); R = []
for z, h in ((2.30, 0), (2.42, .022), (2.7, .042), (3.0, .066), (3.3, .094), (3.55, .124), (3.75, .160), (3.92, .212), (4.05, .262), (4.16, .330), (4.26, .415), (4.34, .500), (4.42, .595)):
    y0 = max(p[1] for p in hull(z)); w = .030 + .018 * (z - 2.3) / 2; f = .4 if h < .01 else 1; t = .006 + .014 * min(1, max(0, (z - 3.7) / .5)); R.append([(s * (w * (1 - k) ** 1.6 + t * k ** .5 * (1 if k < 1 else .15)) * f, y0 - .012 + (h + .012) * k, z) for s, ks in ((1, (0, .1, .25, .45, .7, .92, 1)), (-1, (.92, .7, .45, .25, .1, 0))) for k in ks])
loft(2, R, caps=1, crease=.25)

block('propeller')
note('spinner with its bulkhead, metal propeller')
lathe(85, [(-2.222, .10), (-2.222, .1535), (-2.226, .1555)], 48, crease=.6)
lathe(1, [(-2.226, .1575)] + [(-2.226 - .415 * a, .1575 * (1 - a ** 1.42) ** .86) for a in (.06, .14, .23, .32, .41, .5, .59, .68, .76, .84, .90, .95, .98, .995)] + [(-2.6415, .001)], 48)  # a long cone with slightly curved sides
for k in range(8): a = TAU * (k + .5) / 8; tube(85, [(.1555 * math.cos(a), .1555 * math.sin(a), -2.238, .0055), (.1585 * math.cos(a), .1585 * math.sin(a), -2.239, .0045)], 8)
put('prop 11 .952 -2.32 2', metal=1)
note('white tips over the ends of the blades')
def lerp(a, b, t): return a + (b - a) * t
def sm(a, b, x): return smoothstep(a, b, x)
def blade2(f0, f1, n, grow, mat):  # the same sums as in the game for `prop ... metal=1`
    R = []; r1 = .952; G = 9
    for j in range(n + 1):
        u = j / n; f = f0 + (f1 - f0) * (math.sin(u * TAU / 4) if f1 == 1 else u); r = lerp(.06, r1, f); rd = math.sqrt(max(1 - min(max((f - .93) / .07, 0), 1) ** 2, .02)); c = (.098 + .052 * sm(.08, .50, f) - .034 * sm(.60, .96, f)) * rd + grow * 2; t = (.056 - .036 * sm(.02, .34, f) - .0135 * sm(.34, 1, f)) * (.3 + .7 * rd); a = math.atan2(1.35, TAU * r) + .05; bl = sm(.05, .30, f); C, S = math.cos(a), math.sin(a); r += grow * (f == 1); o = []
        def pt(x, y): o.append((x * C - y * S, r, -2.32 - (x * S + y * C)))
        for g in range(G + 1): w = g / G * math.pi; x = -math.cos(w); h = math.sqrt(max(1 - x * x, 0)); pt(x * c / 2, lerp(h * .5, h * (.86 + .22 * x) * .80 - .10, bl) * t + grow)
        for g in range(G - 1, 0, -1): w = g / G * math.pi; x = -math.cos(w); h = math.sqrt(max(1 - x * x, 0)); pt(x * c / 2, -lerp(h * .5, h ** .5 * .10 + .10, bl) * t - grow)
        R.append(o)
    for q in (1, -1): loft(mat, [[(x * q, y * q, z) for x, y, z in o] for o in R], caps=2, crease=.5)
blade2(.868, 1, 10, .0006, 1)

# ---------------------------------------------------------------- wheels in fairings
def spat(cx, wy, wz, R, w, z0, L, W, yc, up, dn, n=22, m=26):  # fairing from z0, L long, W half its width, and the wheel in its open bottom
    def sec(q): f = max((1 - (1 - min(q / .40, 1)) ** 2.3) ** .56 if q < .40 else 1 - .60 * ((q - .40) / .60) ** 1.55, .02); c = yc + .030 * max(q - .35, 0); return W * f, c + up * f, c - dn * f ** .75
    def low(x, z): a, t, b = sec((z - z0) / L); return (t + b) / 2 - (t - b) / 2 * max(0, 1 - (abs(x) / a) ** 2.5) ** .4
    S = np.linspace(wz - R * .97, wz + R * .97, 11); half = lambda z: min(w / 2 + .014, sec((z - z0) / L)[0] * .86)
    def full(z): a, t, b = sec((z - z0) / L); return [(cx + x, y, zz) for x, y, zz in rail(z, a, t, b, m, .80)]
    def above(z):  # the same section without the opening
        a, t, b = sec((z - z0) / L); w0 = math.asin(min(1, ((abs((low(half(z), z) - (t + b) / 2)) / ((t - b) / 2)) ** 1.25))); o = []
        for k in range(m): p = -w0 + (math.pi + 2 * w0) * k / (m - 1); c, q = math.cos(p), math.sin(p); o.append((cx + math.copysign(abs(c) ** .8, c) * a, (t + b) / 2 + math.copysign(abs(q) ** .8, q) * (t - b) / 2, z))
        return o
    F = [z0 + L * (k / n) ** 1.45 for k in range(n + 1)]; A = [z for z in F if z < S[0] - .008] + [S[0]]; B = [S[-1]] + [z for z in F if z > S[-1] + .008]
    tuck = lambda z: [(cx + (x - cx) * .985, yc + (y - yc) * .985, zz) for x, y, zz in full(z)]  # a little further in, so that no slit shows at the joint
    loft(1, [full(z) for z in A] + [tuck(S[0] + .015)], caps=1, crease=.2); E = [(cx + (x - cx) * .93, y + (sum(sec(1)[1:]) / 2 - y) * .10, z + .010) for x, y, z in full(B[-1])]; loft(1, [tuck(S[-1] - .015)] + [full(z) for z in B] + [E], caps=2, crease=.5); loft(1, [above(z) for z in S], open=1, crease=.2)
    o = [(half(z), z) for z in S] + [(half(S[-1]) * u, S[-1]) for u in (.6, .2, -.2, -.6)] + [(-half(z), z) for z in S[::-1]] + [(half(S[0]) * u, S[0]) for u in (-.6, -.2, .2, .6)]; loft(86, [[(cx + x, low(x, z), z) for x, z in o], [(cx + x, yc + .04, z) for x, z in o], [(cx + x * .6, yc + .10, wz + (z - wz) * .7) for x, z in o]], caps=2, crease=.8)
    h = w / 2; rim = R * .42; H = R - rim; T = [(.80, .00), (.95, .14), (1.0, .36), (.98, .58), (.90, .76), (.74, .90), (.46, .975), (.18, .998)]; T = [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]]; lathe(79, [(x * h, rim + H * y) for x, y in T], 40, at=(cx, wy, wz), axis='x', crease=.3); lathe(78, [(-h * .8, rim), (-h * .4, rim * .8), (0, .001)], 20, at=(cx, wy, wz), axis='x')
block('nose gear')
note('wheel in its fairing, strut with polished piston, torque links, damper, steering rods')
spat(0, -1.12, -1.35, .18, .13, -1.67, .76, .110, -1.070, .150, .160)
tube(82, [(0, -.40, -1.291, .040), (0, -.52, -1.303, .040), (0, -.53, -1.304, .050), (0, -.575, -1.308, .050), (0, -.585, -1.309, .041), (0, -.70, -1.320, .041), (0, -.708, -1.321, .049), (0, -.742, -1.324, .049), (0, -.748, -1.3245, .034)], 20)
tube(80, [(0, -.74, -1.324, .0275), (0, -.90, -1.338, .0275)], 18, step=.06); tube(82, [(0, -.872, -1.3365, .038), (0, -.885, -1.338, .044), (0, -.96, -1.342, .046)], 18)
scissors((0, -.724, -1.275), (0, -.80, -1.195), (0, -.888, -1.292), .034, .013)
for s in (-1, 1): tube(85, [(s * .050, -.555, -1.300, .006), (s * .115, -.47, -1.18, .006)], 8)
tube(82, [(-.075, -.605, -1.362, .010), (-.072, -.605, -1.362, .015), (.030, -.605, -1.362, .015), (.033, -.605, -1.362, .010)], 10); tube(80, [(.03, -.605, -1.362, .006), (.085, -.605, -1.362, .006)], 8)
block('main gear')
spat(1.27, -1.105, .32, .195, .15, -.06, .87, .122, -1.050, .165, .170)
write(sys.argv[1])
