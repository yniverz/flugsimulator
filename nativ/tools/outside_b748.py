#!/usr/bin/env python3
# Engines (GEnx-2B), pylons, landing gear and wheel wells of the 747-8 for [shape]: writes the lines between "# outside NAME" and "# outside NAME end".
# Usage: python3 tools/outside_b748.py flugzeuge/b748.flugzeug
# Sizes from the real one where I know them: fan about 2.66 m with 18 wide blades, tyres 50 to 52 inches. The rest is fitted to the outline the plane already had (cowlz, cowlr, core and pylon in [paint]).
from outside_kit import *
WING, HULL, BELLY = Wing(sys.argv[1], 'W'), Hull(sys.argv[1], 'H'), bulge(-16.2, 10.9, -1.45, 3.50, 1.60, .30, .66)
ENG = {'a': (11.93, -2.42, 1.15), 'b': (21.18, -1.32, 9.76)}; TIP = 1.322; TEETH, HOT = 18, 10  # teeth of the fan nozzle and of the core nozzle

# ---------------------------------------------------------------- engine, all z relative to `at`
# drawn on a surface S(u, v) -> point: joints and edges of covers as narrow dark strips, discs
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
def disc(mat, S, u, v, a, b, n=16): loft(mat, [[S(u + a * k * math.cos(TAU * i / n), v + b * k * math.sin(TAU * i / n)) for i in range(n)] for k in (.05, .5, 1)])
RIBS = .5  # rings of a rib in a well: this far apart
LZ, HR = -9.6, 1.425  # front of the lip, its radius there
def cowl(z): return HR + .26 * math.sqrt(max(0, 1 - ((LZ + 2 - min(z, LZ + 2)) / 2) ** 2))
def prof(P):  # smooth curve r(z) through points
    q = np.array(smooth(P, .02)); return lambda z: float(np.interp(z, q[:, 0], q[:, 1]))
def nozzle(mat, r, inner, z0, zv, deep, teeth, AT, per=8, rows=6, zi=None, t=.010):  # end of a nozzle with teeth: round valleys at zv, sharp tips `deep` behind them; outside, edge and inside in one piece
    n = teeth * per; ze = [zv + deep * abs(2 * ((j / per) % 1) - 1) ** 1.65 for j in range(n)]; A = [TAU / 4 + TAU * j / n for j in range(n)]; R = []
    def ring(f, z): return [(f(z[j]) * math.cos(A[j]), f(z[j]) * math.sin(A[j]), z[j]) for j in range(n)]
    for k in range(rows + 1): q = k / rows; R.append(ring(r, [z0 + (e - z0) * q for e in ze]))
    R.append(ring(lambda z: r(z) - t * .5, [e + .004 for e in ze])); R.append(ring(lambda z: r(z) - t, ze))
    zi = zi if zi is not None else z0
    for k in range(1, rows): q = k / rows; R.append(ring(inner, [e + (zi - e) * q for e in ze]))
    R.append(ring(inner, [zi] * n)); loft(mat, R, crease=.45, at=AT)
FAN = prof([(-6.54, 1.660), (-6.0, 1.625), (-5.4, 1.545), (-4.72, 1.4105), (-4.30, 1.3065), (-4.0, 1.23)]); FIN = prof([(-6.0, 1.45), (-5.4, 1.42), (-5.0, 1.385), (-4.72, 1.348), (-4.30, 1.285), (-4.0, 1.21)])
CORE = [(-4.95, 1.045), (-4.75, 1.035), (-4.45, .985), (-4.15, .920), (-3.95, .870)]
JET = prof([(-3.98, .752), (-3.8, .742), (-3.55, .712), (-3.30, .672), (-3.1, .635)]); JIN = prof([(-4.1, .72), (-3.8, .715), (-3.55, .692), (-3.30, .655), (-3.1, .62)])
def engine(AT):
    q = [k / 6 for k in range(7)]; inner = [(z, 2 * HR - r) for z, r in ell(LZ, HR, .42, .112, lambda x: x * TAU / 4 * .86, q)]; outer = ell(LZ, HR, 2, .26, lambda x: x * .62, [k / 6 for k in range(7)]); Z1, ze = inner[-1][0], outer[-1][0]
    lathe(71, inner[::-1] + outer[1:], 96, at=AT, crease=.2)
    lathe(33, [(z, cowl(z)) for z in np.linspace(ze, -7.6, 7)] + [(-7.1, 1.6825), (-6.55, 1.66), (-6.55, 1.635)], 96, at=AT)
    note('lining, strip the blades run in, lining of the fan duct')
    lathe(70, smooth([(Z1, inner[-1][1]), (-8.9, 1.314), (-8.43, 1.3265)], .16), 96, at=AT); lathe(76, [(-8.405, 1.345), (-8.40, 1.3275), (-8.15, 1.3285), (-7.96, 1.3295)], 96, at=AT, crease=.6)
    lathe(70, smooth([(-7.961, 1.3305), (-7.73, 1.336), (-7.3, 1.375), (-6.9, 1.42), (-6.53, 1.44)], .3), 60, at=AT); lathe(76, [(-6.56, 1.64), (-6.56, 1.40)], 60, at=AT)
    note('splitter, inlet of the core, outlet guide vanes of the fan')
    lathe(76, [(-7.30, .655), (-7.52, .668), (-7.655, .685), (-7.668, .697)] + smooth([(-7.65, .710), (-7.45, .755), (-7.0, .845), (-6.3, .965), (-5.7, 1.030)], .5), 48, at=AT, crease=.3); lathe(37, [(-5.7, 1.030), (-5.35, 1.044), (-5.1, 1.050), (-4.94, 1.046)], 48, at=AT)
    lathe(76, [(-7.80, .470), (-7.55, .505), (-7.30, .530)], 48, at=AT); lathe(86, [(-7.32, .528), (-7.27, .657)], 48, at=AT)
    vanes(85, 48, .492, .678, -7.60, -7.42, 14, 3, .005, AT); vanes(76, 50, .790, 1.418, -7.28, -6.92, 13, 0, .020, AT)
    note('cowl: covers, drain, small vents'); C = lambda w, z: ((cowl(z) + .004) * math.cos(w / 1.69), (cowl(z) + .004) * math.sin(w / 1.69), z); C2 = lambda w, z: tuple(np.array(C(w, z)) + np.array(AT))
    for s in (0, 1):
        F = (lambda w, z: C2(w, z)) if not s else (lambda w, z: C2(TAU / 2 * 1.69 - w, z))
        cover(F, .55, -7.45, .75, .55, .05); disc(37, F, .12, -6.85, .05, .085, 12); disc(37, F, 2.15, -7.1, .05, .085, 12); cover(F, -1.75, -7.9, .30, .30, .14); cover(F, -1.2, -7.55, .22, .16)
    K = prof(CORE); Q = lambda w, z: (AT[0] + (K(z) + .004) * math.cos(w / .97), AT[1] + (K(z) + .004) * math.sin(w / .97), AT[2] + z)
    for w in (-.42, TAU / 2 * .97 + .42): cover(Q, w, -4.27, .26, .20, .01, .016)
    for k in range(10): w = (-.30 + k * .62 if k % 2 else -.62 + k * .62); disc(37, Q, w, -4.12, .022, .045, 8)
    outline(Q, dense([(-.95, -4.02), (.6, -4.02)], .15, False), .010, closed=False); outline(Q, dense([(TAU / 2 * .97 - .6, -4.02), (TAU / 2 * .97 + .95, -4.02)], .15, False), .010, closed=False)
    note('cowl of the core with its ring of bare metal, gap, hot nozzle with wide teeth, plug with the vent pipe')
    q = smooth(CORE, .13); k = next(i for i, v in enumerate(q) if v[0] > -4.62); lathe(37, q[:k + 1], 72, at=AT); lathe(76, q[k:], 72, at=AT);  # its front lies in the shade of the duct, dark in every photo
    lathe(85, [(-3.952, .866), (-3.950, .873), (-3.85, .840), (-3.752, .802), (-3.745, .795), (-3.752, .786), (-3.86, .800)], 72, at=AT, crease=.4)
    lathe(86, [(-3.86, .801), (-3.93, .800), (-3.94, .750)], 60, at=AT); nozzle(72, JET, JIN, -3.96, -3.56, .25, HOT, AT, 12, 4, -4.08)
    lathe(86, [(-4.07, .73), (-4.08, .50)], 48, at=AT); vanes(73, 14, .50, .715, -4.06, -3.86, 6, 0, .035, AT, 13)
    lathe(73, smooth([(-4.09, .490), (-3.75, .500), (-3.42, .478), (-3.36, .468), (-2.75, .275), (-2.16, .088)], .2) + [(-2.155, .078), (-2.02, .076), (-2.00, .070), (-2.02, .064)], 44, at=AT, crease=.35); lathe(86, [(-2.02, .064), (-2.14, .060), (-2.142, .001)], 24, at=AT)
def cascades(AT):
    note('cascades of the reverser: rows of curved vanes between frames, only drawn when the sleeve has slid back')
    for k in range(9): z = -6.50 + k * .066; lathe(85, [(z, 1.475), (z + .024, 1.508), (z + .032, 1.560), (z + .036, 1.558), (z + .008, 1.473)], 56, at=AT, crease=.4)
    for k in range(16): w = TAU * (k + .5) / 16; c, s_ = math.cos(w), math.sin(w); loft(82, [[(r * c - s_ * x, r * s_ + c * x, z) for r, x in ((1.47, .022), (1.572, .022), (1.572, -.022), (1.47, -.022))] for z in (-6.55, -5.90)], caps=3, crease=.8, at=AT)
    lathe(86, [(-6.55, 1.46), (-5.90, 1.46)], 48, at=AT); lathe(82, [(-5.92, 1.46), (-5.92, 1.575), (-5.88, 1.575), (-5.88, 1.46)], 64, at=AT, crease=.8)
def sleeve(AT):
    lathe(33, [(-6.54, 1.635)] + [(z, FAN(z)) for z in np.linspace(-6.54, -4.95, 9)], 96, at=AT)
    note('teeth: painted as the cowl, grey inside'); nozzle(33, FAN, lambda z: FAN(z) - .012, -4.96, -4.68, .34, TEETH, AT, 8, 4, -4.80)
    nozzle(37, lambda z: FAN(z) - .014, FIN, -4.90, -4.695, .33, TEETH, AT, 8, 3, -5.0)
    lathe(76, smooth([(-6.53, 1.44), (-6.1, 1.452), (-5.7, 1.437)], .4), 60, at=AT); lathe(37, [(-5.7, 1.437), (-5.4, 1.420), (-4.99, FIN(-4.99))], 60, at=AT); lathe(76, [(-6.535, 1.44), (-6.537, 1.64)], 60, at=AT)
    note('fairing of the latches below: it stays level while the cowl gets narrower, and ends in a point'); R = []
    for z, w, u, d in ((-6.9, .10, -1.60, -1.672), (-6.5, .22, -1.55, -1.690), (-6.0, .30, -1.50, -1.700), (-5.5, .33, -1.42, -1.690), (-5.0, .33, -1.34, -1.640), (-4.7, .29, -1.31, -1.565), (-4.5, .22, -1.30, -1.490), (-4.37, .13, -1.29, -1.420), (-4.30, .04, -1.30, -1.355)): R.append(rail(z, w, u, d, 20, .75))
    loft(33, R, caps=3, crease=.3, at=AT)
for n, AT in ENG.items(): block('engine ' + n); engine(AT); block('sleeve ' + n); sleeve(AT); block('cascades ' + n); cascades(AT)

block('fan'); note('fan: 18 wide, swept blades of carbon fibre with a metal edge; seen from the front all four turn clockwise, so nothing is mirrored here (at=)')
K = np.array([(.40, .46, 12, 62, .046, -.005, 7), (.58, .50, 24, 46, .037, .005, -1.2), (.70, .54, 32, 34, .031, .010, -1.7), (.86, .57, 40, 24, .025, .014, -.8), (1.0, .590, 47, 16, .020, .013, .7), (1.15, .600, 54, 10, .0155, .012, 1.3), (TIP, .560, 60, 5, .0105, .018, 0)])
S = []
for r in (.40, .50, .60, .70, .80, .90, 1.0, 1.1, 1.2, 1.27, TIP): c, st, cam, t, z, le = (float(np.interp(r, K[:, 0], K[:, i])) for i in range(1, 7)); S.append((r, c, st, cam, t, z, le + math.degrees(.5 * c * math.sin(math.radians(st)) / r)))
loft(75, [[(x, -y, z) for x, y, z in ring] for ring in blade(S, 6, .0018)], caps=2, crease=.3, around=TEETH, at=(0, 0, 0))
note('bare metal edge of the blades, as wide at the tip as at the root')
def sheath(ring, w=.068, off=.0035):  # both faces of a section from its front edge on for the width w, a little outside the blade
    P = [np.array(p) for p in ring]; i0 = min(range(len(P)), key=lambda i: P[i][2]); P = P[i0:] + P[:i0]
    def go(Q, d):
        for a, b in zip(Q, Q[1:]):
            l = float(np.linalg.norm(b - a))
            if d <= l: return a + (b - a) * (d / l)
            d -= l
    A, B = P, [P[0]] + P[:0:-1]; a, b = [[go(q, d) for d in (w * .985, w * .55, w * .18)] for q in (A, B)]; n = lambda p, q: p + (p - q) / max(np.linalg.norm(p - q), 1e-6) * off
    m = (a[0] + b[0]) / 2; tip = P[0] + (P[0] - m) / np.linalg.norm(P[0] - m) * off; return [tuple(v) for v in [n(p, q) for p, q in zip(a, b)] + [tip] + [n(q, p) for p, q in zip(a, b)][::-1]]
loft(74, [sheath([(x, -y, z) for x, y, z in ring]) for ring in blade(S, 6, .0018)], caps=2, crease=.3, open=1, around=TEETH, at=(0, 0, 0))
note('cone: the white comma only at its point'); CONE = smooth([(-.742, .001), (-.738, .020), (-.722, .052), (-.68, .106), (-.60, .176), (-.50, .243), (-.40, .299), (-.31, .345), (-.235, .378)], .05)
lathe(39, [q for q in CONE if q[1] < .19], 56, crease=.45, at=(0, 0, 0)); raw('uvxy'); lathe(39, [q for q in CONE if q[1] >= .165] + [(-.222, .381)], 56, crease=.45, at=(0, 0, 0))
note('ring of the hub with its bolts'); lathe(85, [(-.224, .379), (-.222, .390), (-.10, .402)], 56, crease=.5, at=(0, 0, 0)); lathe(39, [(-.10, .402), (0, .418), (.17, .444), (.20, .446), (.20, .30)], 56, crease=.45, at=(0, 0, 0))
tube(85, [(0, .366, -.262, .007), (0, .366, -.275, .007)], 6, around=36, at=(0, 0, 0))
for q in ('a L', 'a R', 'b L', 'b R'): OUT['fan ' + q] = OUT['fan']
del OUT['fan']

# ---------------------------------------------------------------- pylons: rows relative to the engine
def slab(z, w, t, b, wb=None, n=7):  # section of a pylon: straight sides, width w above and wb below, rounded edges
    wb = w if wb is None else wb; o = []; h = t - b; e = min(.05, h * .25)
    for k in range(n + 1): q = k / n; y = b + e + (h - 2 * e) * q; o.append((wb + (w - wb) * min(1, q * 1.6) ** .8, y))
    P = [(wb * .55, b)] + o + [(w * .7, t)]; return [(x, y, z) for x, y in P] + [(-x, y, z) for x, y in P[::-1]]
def pylon(n, AT):
    X, Y, Z = AT; W = lambda z: WING.under(X, Z + z) - Y; end = 2.75 if n == 'a' else 1.05; le = WING.at(X)[1] - Z; ly = WING.y(X, 0, 1) - Y
    ww = lambda z: float(np.interp(z, (-7.7, -7.4, -7.0, -6.4, -5.7, -5.0, -4.2, -2.5, -.8, end * .5, end - .3, end), (.01, .06, .13, .205, .265, .300, .318, .318, .290, .200, .075, .012)))
    front = prof([(-7.75, 1.675), (-7.4, 1.735), (-6.9, 1.835), (-6.3, 1.93), (-5.6, 2.03), (-5.0, 2.11), (-4.3, 2.18), (-3.6, 2.2)]); low = prof([(-3.75, 1.07), (-3.5, 1.05), (-3.2, .97), (-2.8, .85), (-2.3, .745), (-1.7, .727), (-1.1, .717), (-.70, .710), (-.45, .702)])  # lower edge of the paint: just inside the heat shield, so that none of it lies in the dark below
    arc = lambda z: .70 + (W(end) - .02 - .70) * max(0, (z + .45) / (end + .45)) ** 1.9
    note('pylon: from the top of the cowl into the wing; behind the nozzle its lower edge rises in a bow to the wing'); R = []
    for z in (-7.75, -7.4, -7.0, -6.6, -6.2, -5.7, -5.2, -4.7, -4.4, -4.1, -3.7, -3.4, -3.1, -2.75, -2.4, -1.8, -1.2, -.7, -.45) + tuple(-.45 + (end + .45) * q for q in (.1, .2, .32, .45, .58, .72, .85, .94, .985)):
        t = min(front(z), ly - .03 - .10 * max(0, min(1, (z - le + .5) / .5))) if z < le + .2 else W(z) + (.14 if Z + z < WING.z(X, .70) - .15 or n == 'a' else .035); b = max(1.40, FAN(max(z, -6.54)) - .10) if z < -4.9 else 1.30 if z < -4.55 else 1.06 if z < -3.7 else low(z) if z <= -.45 else arc(z)
        if z < -6.6: b = min(b + .1, t - .02)
        b = min(b, t - .03); R.append([(X + x, Y + y, Z + zz) for x, y, zz in slab(z, ww(z), t, b, ww(z) if z < -.7 else ww(z) * float(np.interp(z, (-.7, -.2, .3), (1, .5, .12))))])
    loft(31, R, caps=3, crease=.5)
    note('its heat shield of bare metal above the hot jet'); R = []
    for z, t, b, k in ((-4.0, 1.08, .855, 1), (-3.75, 1.09, .79, 1), (-3.50, 1.07, .70, 1.0), (-3.2, .99, .60, 1), (-2.8, .87, .515, 1), (-2.3, .765, .47, .98), (-1.7, .745, .47, .85), (-1.1, .735, .49, .62), (-.70, .725, .52, .40), (-.40, .690, .565, .24), (-.10, .660, .595, .12), (.10, .645, .622, .05)): R.append(slab(z, ww(z) + .012, t, b, (ww(z) + .012) * k))
    loft(85, R, caps=3, crease=.5, at=AT)
    note('it goes on inside the fan duct, a second wall stands at the bottom')
    loft(76, [rail(z, w, 1.52, b) for z, w, b in ((-6.86, .015, .84), (-6.75, .07, .85), (-6.4, .13, .90), (-5.7, .22, .98), (-4.9, .285, 1.00), (-4.3, .300, .93), (-3.99, .29, .87))], caps=1, crease=.5, at=AT)
    loft(37, [rail(z, w, -.80, -1.47 if z < -5.4 else -1.36) for z, w in ((-6.86, .015), (-6.75, .055), (-6.2, .095), (-5.8, .10), (-5.4, .085), (-5.1, .05), (-4.95, .012))], caps=3, crease=.5, at=AT)
def pylondetails(n, AT):
    note('side of the pylon: joints, round and square covers, louvre towards the fuselage, light ovals on the heat shield'); X, Y, Z = AT; PW = lambda z: float(np.interp(z, (-5.0, -4.2, -2.5, -.8, 0), (.300, .318, .318, .290, .268)))
    low = lambda z: float(np.interp(z, (-4.9, -4.5, -3.75, -3.2, -2.3, -.7, -.4), (1.62, 1.60, 1.12, 1.02, .79, .75, .76))); up = lambda z: WING.under(X, Z + z) - Y - .05 if z > WING.at(X)[1] - Z + .6 else 2.0
    for s in (-1, 1):
        S = lambda z, y: (X + s * (PW(z) + .004), Y + y, Z + z)
        for z in (-4.35, -3.3, -2.2, -1.1, -.45): outline(S, dense([(z, low(z)), (z, up(z))], .4, False), .007, closed=False)
        outline(S, dense([(-4.3, 1.42), (-1.1, 1.34)], .3, False), .007, closed=False)
        for z in (-4.78, -3.98, -3.62): outline(S, [(z + .125 * math.cos(TAU * k / 18), 1.66 + .125 * math.sin(TAU * k / 18)) for k in range(18)], .008)
        [cover(S, *q, lw=.008) for q in ((-2.75, 1.62, .22, .34), (-1.65, 1.52, .16, .24), (-2.75, 1.10, .20, .20))]
        if s < 0: disc(3, S, -1.62, 1.86, .10, .16, 12); [outline(S, [(-1.62 + x, 1.73), (-1.62 + x, 1.99)], .018, 82, False) for x in (-.05, 0, .05)]
        H = lambda z, y: (X + s * (PW(z) + .017), Y + y, Z + z)
        for z in (-3.42, -2.95) if n == 'a' else (-3.30,): disc(82, H, z, .86 if z < -3.2 else .76, .085, .070)
block('pylons')  # parts of their own: they move with the engines when the wing bends
for n, a in ENG.items(): part('py%s%%' % n); pylon(n, a); pylondetails(n, a)
part('body')
TR = ((6.1, -1.45, 5.35, .36, .74), (9.0, .30, 6.60, .35, .70), (15.1, 4.25, 9.90, .31, .60), (18.5, 6.65, 11.95, .29, .55)); SPLIT = (.42, .42, .28, .28)  # where the moving rear part begins
def track(x, z0, z1, wd, h, a, b, n=10, mat=31):  # fairing of a flap track between the shares a and b of its length: pointed in front, hangs from the lower side of the wing, ends in a point behind it
    te = WING.z(x, .97); R = []; f = lambda t: math.sin(min(t / .50, 1) * TAU / 4) ** .82 if t < .50 else 1 - ((t - .50) / .50) ** 2.1
    for k in range(n):
        t = a + (b - a) * (k / (n - 1)) ** (1.4 if a == 0 else 1); z = z0 + (z1 - z0) * t; g = max(f(t), .012); u = WING.under(x, min(z, te)); over = max(z - te, 0); top = u + min(h * .3, .16) * min(1, t * 6) * (1 if a == 0 else max(0, 1 - (t - a) * 6)) - over * .10
        R.append([(x + p, y, z) for p, y, _ in rail(z, wd * g, top, min(u - h * g - over * .10, top - .006), 16, .8)])
    loft(mat, R, caps=3, crease=.35)
note('front parts of the fairings of the flap tracks'); [track(*q, 0, c, 11) for q, c in zip(TR, SPLIT)]
for k, q in enumerate(TR): block('track %d' % (k + 1)); note('rear part, turns down with the flap'); track(*q, SPLIT[k] + .001, 1, 13)
block('flap shells'); note('upper skin of the wing above the front of the flaps, thin at its rear edge: the flaps slide out from below it')
for x0, x1, a, b, n in ((3.40, 10.90, .765, .842, 14), (13.30, 22.90, .705, .800, 14)):
    R = []
    for x in np.linspace(x0, x1, n + 1): c = np.linspace(a, b, 5); R.append([(x, WING.y(x, q, 1), WING.z(x, q)) for q in c] + [(x, WING.y(x, q, 1) - .012 - .022 * (b - q) / (b - a), WING.z(x, q)) for q in c[::-1]])
    loft(31, R, caps=3, crease=.7)
def krueger(spans, s0, s1):  # leading edge flaps as they are when they are out: curved panel with a thick round nose. Drawn as it would lie folded below the wing, [move] turns it out
    for a, b in spans:
        R = []
        for x in np.linspace(a, b, max(3, math.ceil((b - a) / .8) + 1)):
            z0, z1 = WING.z(x, s0), WING.z(x, s1); L = z1 - z0; g = min(.055, L * .07); P0, P1 = np.array((WING.under(x, z0), z0)), np.array((WING.under(x, z1), z1)); u = norm(P1 - P0); v = np.array((-u[1], u[0])); v = v * (1 if v[0] < 0 else -1); f = lambda t, d: tuple(P0 + u * L * t + v * d); bow = lambda t: L * .085 * math.sin(math.pi * min(t, 1) ** .8)
            T = np.linspace(0, 1 - g / L, 8); o = [f(t, bow(t) + .004) for t in T]; e, m = bow(T[-1]) + .004 - g, L * T[-1]
            o += [f((m + g * math.sin(w)) / L, e + g * math.cos(w)) for w in np.linspace(0, math.pi, 7)[1:]] + [f(1 - 3 * g / L, bow(1 - 3 * g / L) - .032)] + [f(t, bow(t) - .026) for t in T[:-2:2][::-1]]; R.append([(x, *q) for q in o])
        loft(31, R, caps=3, crease=.6)
for n, q in (('a', (((4.8, 6.8), (6.85, 9.1), (9.15, 10.7)), .03, .125)), ('b', (((12.8, 15.3), (15.35, 17.6), (17.65, 19.8)), .03, .15)), ('c', (((21.9, 24.3), (24.35, 26.7), (26.75, 29), (29.05, 30.9)), .03, .16))): block('krueger ' + n); krueger(*q)
block('pylons 2')
note('strakes on the side of the hull')
for n, a in ENG.items(): part('py%s%%' % n); strake(33, a, 145, cowl, -8.7, -7.35, .26, .028)
part('body')
note('probes on the nose')
for y, z in ((.15, -33.6), (-.20, -33.4)): x = HULL.side(y, z); bar(85, (x - .03, y, z), (x + .15, y - .02, z - .05), .085, .018, .045, .012); tube(85, [(x + .15, y - .02, z + .01, .012), (x + .15, y - .02, z - .20, .009)], 8)

block('details'); note('landing lights in the front edge of the wing root: lens, reflector, clear cover that follows the wing')
def nosepatch(mat, x0, x1, s0, s1, off, caps=0, n=6, k=9):  # piece of the front edge of the wing between x0 and x1, from s0 below to s1 above (shares of the chord, square root spread)
    R = []
    for i in range(n + 1):
        a = TAU / 2 * i / n; x = (x0 + x1) / 2 - (x1 - x0) / 2 * math.cos(a); h = max(math.sin(a), .04); o = []
        for j in range(k + 1): q = -s0 + (s1 + s0) * (.5 + (j / k - .5) * h); t = math.copysign(q * q, q); y, z = WING.y(x, abs(t), 1 if t > 0 else -1), WING.z(x, abs(t)); d = np.array((y - WING.y(x, .02, 0), (z - WING.z(x, .02)))); d = d / np.linalg.norm(d) * off; o.append((x, y + d[0], z + d[1]))
        R.append(o)
    loft(mat, R, open=1)
for x in (4.22, 4.86):
    nosepatch(85, x - .205, x + .205, .057, .087, .008, n=14); nosepatch(3, x - .19, x + .19, .050, .080, .012, n=14); nosepatch(80, x - .135, x + .135, .028, .058, .016, n=12); nosepatch(85, x - .06, x + .06, .001, .030, .020, n=10); nosepatch(14, x - .048, x + .048, -.004, .025, .023, n=10)
note('air inlets of the air conditioning in the front of the belly fairing: sunk triangles with a lip at the wide end'); SK = lambda x, z: min(BELLY(x, z), HULL.under(x, z))
for x, z in ((.95, -12.35), (1.95, -12.15)):
    q = [(k / 6, .035 + .235 * (k / 6) ** 1.6) for k in range(7)]; loft(3, [[(x + w * u, SK(x + w * u, z + .85 * t) - .006, z + .85 * t) for u in np.linspace(-1, 1, 7)] for t, w in q], open=1)
    bar(31, (x - .29, SK(x - .29, z + .87) - .012, z + .87), (x + .29, SK(x + .29, z + .87) - .012, z + .87), .06, .045)
note('fairing below: joints, doors of the air conditioning bay, outlets with slats'); Bs = lambda x, z: (x, SK(x, z) - .011, z)
for z in (-11.3, -7.1, -3.1, 4.6): outline(Bs, dense([(.02, z), (3.05, z)], .25, False), .012, closed=False)
for x in (1.62, 2.75): outline(Bs, dense([(x, -11.3), (x, -1.35)], .35, False), .012, closed=False)
cover(Bs, .86, -9.2, 1.30, 3.9, .06); cover(Bs, .86, -5.1, 1.30, 3.7, .06); cover(Bs, 2.18, -9.6, .80, 1.1, .06); cover(Bs, 2.18, -5.4, .70, .9, .06); cover(Bs, 1.0, 6.2, .5, .7, .06)
for z in (-4.4, -7.9):
    disc(3, Bs, 2.18, z, .30, .24, 24); cover(Bs, 2.18, z, .66, .54, .10, .03, 85)
    for k in range(6): q = -.17 + k * .068; w = .27 * math.sqrt(1 - (q / .24) ** 2); bar(31, (2.18 - w, SK(2.18 - w, z + q) - .012, z + q), (2.18 + w, SK(2.18 + w, z + q) - .012, z + q), .034, .012)
note('square plates in front of the fairing, covers and joints of the hull below'); Hs = lambda x, z: (x, HULL.under(x, z) - .010, z)
for x, z in ((.0, -17.6), (.95, -17.4), (.55, -16.9)): cover(Hs, x, z, .26, .22, .02, .012)
cover(Hs, .0, -24.2, .75, .85, .08); cover(Hs, 1.0, -26.0 + .9, .5, .4, .05); cover(Hs, .85, 14.9, .5, .6, .06); cover(Hs, .0, 18.4, .6, .8, .06)
for z in (17.2,): cover(Hs, 1.35, z, .42, .62, .03, .022, 85); disc(3, Hs, 1.35, z, .17, .27, 16)
note('masts for waste water and small aerials below')
for x, z, h in ((.62, -21.5, .26), (.55, 12.6, .24)): y = HULL.under(x, z); loft(31, [[(x + a * w, y + .02 - h * t, z + l * t + b) for a, b in ((0, -.13 * k), (1, 0), (0, .13 * k), (-1, 0))] for t, w, k, l in ((0, .022, 1, 0), (.8, .016, .75, .10), (1, .008, .55, .13))], caps=3, crease=.6)

note('lamps in the tailplane that light the fin'); TAIL = Wing(sys.argv[1], 'T'); LX, LS = 3.1, .20; LZ_ = TAIL.z(LX, LS)
lg = lambda k, h: [(LX + .11 * k * math.cos(TAU * i / 24), TAIL.y(LX + .11 * k * math.cos(TAU * i / 24), LS + .17 * k * math.sin(TAU * i / 24) / TAIL.at(LX)[2], 1) + h, LZ_ + .17 * k * math.sin(TAU * i / 24)) for i in range(24)]
loft(85, [lg(1.15, -.004), lg(1.1, .012), lg(1.0, .015)], crease=.6); loft(84, [lg(1.0, .014), lg(.8, .022), lg(.4, .027), lg(.01, .028)])
block('wipers')
note('windscreen wipers, parked along the lower edge; only drawn from outside: the pilot sees those of [cockpit]')
W0, W1_, W3 = (np.array(p) for p in ((.104, 3.731, -31.113), (.925, 3.665, -30.747), (.125, 4.064, -30.704)))  # lower corners and upper inner corner of pane1
WU = (W1_ - W0) / np.linalg.norm(W1_ - W0); WN = np.cross(WU, W3 - W0); WN = WN / np.linalg.norm(WN); WN = WN if WN[2] < 0 else -WN; WV = (W3 - W0) - (W3 - W0) @ WU * WU; WV = WV / np.linalg.norm(WV)
UP_ = np.array([r[:9] for r in table(sys.argv[1], 'hull H')])
def upper(y, z): t, w, m = (float(np.interp(z, UP_[:, 0], UP_[:, i])) for i in (2, 6, 7)); return w * math.sqrt(max(0, 1 - ((y - m) / (t - m)) ** 2)) if y < t else -1  # half width of the upper lobe
def onhull(p):  # moves p along the normal of the pane until it lies on the skin
    a, b = -.3, .3
    for _ in range(40): m = (a + b) / 2; q = p + WN * m; a, b = (m, b) if abs(q[0]) < upper(q[1], q[2]) else (a, m)
    return p + WN * a
Wp = lambda r, s_, h: onhull(W0 + WU * r + WV * s_) + WN * h
WH = Wp(.10, -.085, 0); b0, b1 = Wp(.24, -.045, .012), Wp(.72, -.035, .012); bl = lambda t, h: tuple(b0 + (b1 - b0) * t + WN * h)
tube(3, [(*(WH - WN * .01), .024), (*(WH + WN * .032), .024), (*(WH + WN * .040), .016)], 16, 2)
tube(1, [(*(WH + WN * .028), .016), (*Wp(.18, -.075, .040), .013), (*Wp(.34, -.055, .048), .0105), (*bl(.5, .040), .009)], 10, 3)
tube(1, [(*bl(.43, .034), .012), (*bl(.57, .034), .012)], 8, 3); tube(3, [(*bl(0, .014), .005), (*bl(.25, .024), .007), (*bl(.5, .028), .008), (*bl(.75, .024), .007), (*bl(1, .014), .005)], 8, 3); tube(83, [(*bl(-.01, .006), .006), (*bl(1.01, .006), .006)], 6, 3)
WMOVE = 'move wipo%% R %s %s wipe 1' % (' '.join(num(x, 4) for x in WH), ' '.join(num(x, 5) for x in np.cross(WU, WV)))
block('right side'); raw('part holeG'); note('cargo doors, only on the right: the front one measured from a photo, the rear ones by what is known of the type'); Fs = lambda z, y: (HULL.side(y, z) + .016, y, z)
for z0, z1, y0, y1 in ((-23.45, -20.75, -2.42, -.22), (13.9, 16.55, -2.30, -.20), (19.4, 20.5, -1.45, -.15)):
    z = (z0 + z1) / 2; cover(Fs, z, (y0 + y1) / 2, z1 - z0, y1 - y0, .07, .022, step=.16)
    if z1 - z0 > 2: [cover(Fs, z + q, y1 - .5, .19, .19, .02, .03) for q in (-.68, .70)]; cover(Fs, z, y0 + .32, .34, .14, .02, .012)
    else: cover(Fs, z, y1 - .45, .16, .16, .02, .02)

note('cabin doors: joint, sill, recessed handle; edge of the radome, static ports')
SEC_ = {}
def section(z):  # right half of the cross-section at z as (y, x), from below upwards: two ellipses and what is stretched around them
    k = round(z, 3)
    if k not in SEC_:
        hw, top, bot, mid, _, uw, um, lt = (float(np.interp(z, UP_[:, 0], UP_[:, i])) for i in range(1, 9)); A_ = np.linspace(-math.pi / 2, math.pi / 2, 181)
        P = [(mid + ((lt if math.sin(a) > 0 else mid + 0) - mid if math.sin(a) > 0 else mid - bot) * math.sin(a), hw * math.cos(a)) for a in A_] + ([(um + (top - um) * math.sin(a), uw * math.cos(a)) for a in A_] if uw > .01 else []); P.sort(); H_ = []
        for q in P:  # outer line
            while len(H_) > 1 and (H_[-1][0] - H_[-2][0]) * (q[1] - H_[-2][1]) - (H_[-1][1] - H_[-2][1]) * (q[0] - H_[-2][0]) >= 0: H_.pop()
            H_.append(q)
        SEC_[k] = np.array(H_)
    return SEC_[k]
def hx(y, z): q = section(z); return float(np.interp(y, q[:, 0], q[:, 1]))
for e in (-1, 1):
    Ds = lambda z, y: (e * (hx(y, z) + .010), y, z); Dt = lambda z, y: (e * (hx(y, z) + .014), y, z)
    for z, y, h in [(z, .97, 1.95) for z in (-26.2, -12.8, -1, 10.6, 25.1)] + [(-20.43, 3.62, 1.78)]:
        cover(Ds, z, y, 1.13, h, .13, .016, step=.12); outline(Dt, dense([(z - .50, y - h / 2 + .005), (z + .50, y - h / 2 + .005)], .12, False), .030, 85, closed=False)
        g_ = -1 if z < 0 else 1; cover(Dt, z - .22 * g_, y - .16, .30, .12, .03, .010); outline(Dt, [(z - .33 * g_, y - .16), (z - .13 * g_, y - .16)], .030, 85, closed=False)
    for z, y in ((-19.6, -.30), (-19.6, -.62), (-27.6, -.45)): outline(Ds, [(z + .085 * math.cos(TAU * i / 24), y + .085 * math.sin(TAU * i / 24)) for i in range(24)], .008); disc(85, Ds, z, y, .035, .035, 14)
note('type name behind the first door, screwed static ports in a broken red ring, screws of the cargo doors, access panels, drain holes, nose wheel door with the end of the registration (photo: the same places on a 747-8)')
words = lambda *a, **o: lettering(outline, *a, **o)
def patch(S, mat, u0, u1, v0, v1, n=3, m=4): loft(mat, [[S(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * k / m) for k in range(m + 1)] for i in range(n + 1)], open=1)
def dash(P_, S_, n_, w_=.010):
    for i in range(n_): outline(S_, P_[i * len(P_) // n_:i * len(P_) // n_ + max(2, len(P_) * 6 // n_ // 10) + 1], w_, 89, False)
HU = lambda x, z: min(BELLY(x, z), HULL.under(x, z))
for e in (-1, 1):
    Ds = lambda z, y: (e * (hx(y, z) + .010), y, z); Dt = lambda z, y: (e * (hx(y, z) + .014), y, z)
    words(Ds, 'BOEING 747-8', -24.55, .20, .155, .026, 2, -e)
    for z, y in ((-19.6, -.30), (-19.6, -.62), (-27.6, -.45)):
        dash([(z + .115 * math.cos(TAU * i / 48), y + .115 * math.sin(TAU * i / 48)) for i in range(48)], Ds, 8)
        for i in range(8): disc(3, Dt, z + .062 * math.cos(TAU * i / 8), y + .062 * math.sin(TAU * i / 8), .0055, .0055, 6)
    for z, y, w_, h_ in ((-31.9, -.45, .34, .30), (-30.3, -.95, .40, .28), (-23.0, -.62, .26, .22), (-15.2, -.55, .30, .24), (12.2, -.35, .30, .26), (18.4, .15, .28, .22), (27.6, .55, .36, .28), (30.4, 1.35, .30, .24), (33.6, 2.05, .40, .32)):
        if e > 0 and z in (-23.0, 18.4): continue  # the cargo doors are there
        cover(Ds, z, y, w_, h_, .03, .007)
        for a_, b_ in rounded(w_ - .06, h_ - .06, .02, 2): disc(3, Dt, z + a_, y + b_, .0050, .0050, 6)
    for z in np.arange(-26.0, -17.0, 1.016).tolist() + np.arange(12.0, 26.0, 1.016).tolist(): disc(3, lambda u, v: (e * v, HU(v, u) - .008, u), z, .14, .008, .008, 6)
note('small plates with writing on the forward cargo door')
Fr = lambda z, y: (HULL.side(y, z) + .020, y, z); Fr2 = lambda z, y: (HULL.side(y, z) + .024, y, z)
for z, y, w_, h_ in ((-22.35, -1.62, .16, .13), (-22.12, -1.64, .12, .13), (-22.32, -1.82, .14, .09), (-21.55, -1.70, .16, .12)):
    patch(Fr, 1, z - w_ / 2, z + w_ / 2, y - h_ / 2, y + h_ / 2, 1, 2)
    for k in range(3): outline(Fr2, [(z - w_ * .38, y + h_ * (.25 - .25 * k)), (z + w_ * (.38 - .1 * (k % 2)), y + h_ * (.25 - .25 * k))], .007, 3, False)
note('strips on the radome that lead lightning away (photo)')
for w in (TAU * (k + .5) / 8 for k in range(8)):
    P = []
    for z in np.linspace(-34.18, -35.12, 10):
        q = section(z); a = w if math.cos(w) >= 0 else TAU / 2 - w; an = np.arctan2(q[:, 0] - .70, np.maximum(q[:, 1], 1e-6)); a = (a + TAU / 2) % TAU - TAU / 2; y = float(np.interp(a, an, q[:, 0])); x = float(np.interp(a, an, q[:, 1])); P.append((math.copysign(x, math.cos(w)), y, z))
    P = np.array(P); n_ = np.array((math.cos(w), math.sin(w), -.45)); n_ /= np.linalg.norm(n_); t_ = np.cross(n_, P[-1] - P[0]); t_ /= np.linalg.norm(t_); loft(85, [[p_ + n_ * .006 + t_ * .006, p_ + n_ * .010, p_ + n_ * .006 - t_ * .006] for p_ in P], open=1)
note('registration below the left wing, read from behind')
Ws = lambda u, v: (-u, WING.under(u, v) - .010, v)
def wingreg(t, x, s_, h, w):  # x: middle, s_: middle as share of the chord, h: height along the flight direction, feet to the rear
    adv = lambda c: WD.get(c, .60) + .30; p = -sum(adv(c) for c in t) * h / 2 + .15 * h; z = WING.z(x, s_); sl = WING.z(x + .5, s_) - WING.z(x - .5, s_)
    for c in t:
        for st in GLY[c]: outline(Ws, dense([(x + p + a * h, z + sl * (p + a * h) + (.5 - b) * h) for a, b in st], .25, False), w, 2, closed=False)
        p += adv(c) * h
wingreg('D-ABNH', 16.5, .40, 1.25, .19)
note('warnings low on both sides of the cowls: red line, plate with the danger area, round prohibition sign (photo)')
for n, AT in ENG.items():
    for sx in (1, -1):
        raw('part eng%s%s' % (n, 'R' if sx > 0 else 'L'))
        for side in (1, -1):
            def Cw(o): return lambda u, v: (sx * AT[0] + side * (cowl(u) + o) * math.cos(v / 1.69), AT[1] + (cowl(u) + o) * math.sin(v / 1.69), AT[2] + u)
            A_, B_, C_ = Cw(.005), Cw(.009), Cw(.013); d = -1 if side > 0 else 1
            outline(B_, dense([(-7.02, -.92), (-6.86, -1.52)], .12, False), .032, 89, False); patch(A_, 1, -7.62, -7.10, -1.20, -.98, 3, 3)
            words(B_, 'WARNING', -7.36, -1.012, .026, .0055, 89, d); [words(B_, l, -7.36, -1.052 - .038 * k, .020, .0042, 3, d) for k, l in enumerate(('STAND CLEAR OF HAZARD', 'AREAS WHILE ENGINE', 'IS RUNNING'))]
            disc(1, A_, -7.86, -1.09, .085, .085, 28); loft(89, [[B_(-7.86 + q * math.cos(TAU * i / 28), -1.09 + q * math.sin(TAU * i / 28)) for i in range(28)] for q in (.066, .085)]); disc(3, B_, -7.86, -1.047, .011, .012, 10); patch(B_, 3, -7.880, -7.840, -1.105, -1.062, 1, 2)
            for q in (-7.872, -7.848): outline(B_, [(q, -1.10), (q, -1.150)], .014, 3, False)
            outline(C_, [(-7.86 - .052, -1.09 + .052), (-7.86 + .052, -1.09 - .052)], .015, 89, False)
raw('part holeG')
def rad_(a): zr = -34.12; q = section(zr); lo, hi = 0., 5.; c_, s_ = math.cos(a), math.sin(a); return zr, q, c_, s_
ring_r = []
for k in range(73):  # joint of the radome: seen from the front every point of the section in the direction a
    a = -math.pi / 2 + math.pi * k / 72; zr, q, c_, s_ = rad_(a); y0 = .72; t = max(range(len(q)), key=lambda j: q[j][1] * c_ + 0 if False else -abs(math.atan2(q[j][0] - y0, max(q[j][1], 1e-6)) - a)); ring_r.append((q[t][1], q[t][0], zr))
for side in (1, -1):
    raw('part holeV' + ('R' if side > 0 else 'L')); words(lambda u, v: (side * v, HULL.under(v, u) - .014, u), 'NH', -27.35, .33, .30, .050, 3, -side)
raw('part holeG')
for e in (-1, 1): loft(83, [[(e * x * (1 + .004), .72 + (y - .72) * 1.004, z + d) for d in (-.006, 0, .006)] for x, y, z in ring_r], open=1)
raw('part body')

# ---------------------------------------------------------------- landing gear
def shaft(mat, rows, x, z, seg=24, caps=None): tube(mat, [(x, y, z(y), r) for y, r in rows], seg, caps)
def sheet(out, inn, P, t=.05, bev=.012):  # flat or slightly twisted panel with thickness, P: corners seen from outside, anticlockwise
    P = np.array(P, float); n = np.zeros(3); c = P.mean(0)
    for a, b in zip(P, np.roll(P, -1, 0)): n += np.cross(a - c, b - c)
    n = norm(n); P = P - np.outer((P - c) @ n, n); R = lambda k, d: [q + norm(c - q) * k + n * d for q in P]
    loft(out, [R(0, -t), R(0, -bev), R(bev, 0), R(bev * 6, 0)], caps=2, crease=.985); loft(inn, [R(0, -t), R(bev, -t - .004)], caps=2, crease=.8)
WY, RT, WT, RIM = -4.64, .66, .53, .335
def rim(c, R, w, F, side, spokes=22, bolts=18):  # tyre and hub: bright flange, slots between narrow spokes, ring of tie bolts, cap with its arm
    h = w / 2; H = R - F; T = [(.70, .00), (.94, .19), (1.0, .42), (.975, .62), (.89, .80), (.74, .92), (.46, .985)]; T = [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]]
    lathe(79, [(x * h, F * .97 + (H + F * .03) * y) for x, y in T], 56, at=c, axis='x', crease=.3); b = h * .74; L = lambda m, rows, n=36, **o: lathe(m, [(x * side, r) for x, r in rows], n, at=c, axis='x', crease=.5, **o)
    L(78, [(b - .02, F * .985), (b + .016, F), (b + .026, F * .985), (b + .024, F * .92), (b + .004, F * .87), (b - .03, F * .85), (b - .05, F * .83), (b - .06, F * .74), (b - .09, F * .72)])
    L(86, [(b - .10, F * .80), (b - .115, F * .30)], 24); L(78, [(b - .10, F * .47), (b - .055, F * .45), (b - .035, F * .40), (b - .02, F * .335), (b + .035, F * .325), (b + .052, F * .30), (b + .056, F * .26), (b + .050, F * .07), (b + .046, .001)], 28)
    loft(78, [[(x, r, (b + z) * side) for x, z in ((.013 * k, -.045), (.013 * k, -.075), (-.013 * k, -.075), (-.013 * k, -.045))] for r, k in ((F * .43, 1.), (F * .60, 1.05), (F * .77, 1.35))], crease=.7, at=c, axis='x', around=spokes)
    tube(85, [(0, F * .80, (b - .055) * side, F * .036), (0, F * .80, (b - .018) * side, F * .036), (0, F * .80, (b - .015) * side, F * .018)], 6, at=c, axis='x', around=bolts)
    loft(78, [[(x, r, (b + z) * side) for x, z in ((k, .060), (k, .030), (-k, .030), (-k, .060))] for r, k in ((F * .05, .030), (F * .28, .034), (F * .50, .020))], caps=3, crease=.7, at=c, axis='x', around=(1, 0.7))
    L(78, [(-b + .02, F * .985), (-b - .016, F), (-b - .024, F * .975), (-b - .01, F * .90), (-b + .05, F * .87), (b - .13, F * .84)])
def leg(x, z, top, za, zb):  # leg of a bogie: z(y), top of the leg, z of the axles
    note('leg with its clamps, lower forging, polished piston')
    shaft(82, [(top, .165), (top - .05, .178), (-3.42, .178), (-3.48, .20), (-3.62, .215), (-3.86, .215), (-3.95, .20), (-4.02, .195), (-4.03, .13)], x, z, 28)
    for k in range(6): y = top - .28 - k * (top - .28 + 3.38) / 5; shaft(85, [(y, .1795), (y, .1835), (y - .028, .1835), (y - .028, .1795)], x, z, 28, 0)
def piston(x, z):  # polished piston and fork over the beam: slides out of the leg in the air
    Z = z(-4.3); shaft(80, [(-3.52, .122), (-4.42, .122)], x, z, 24)
    loft(82, [[(x + w * math.cos(a), y, Z + d * math.sin(a)) for a in (TAU * k / 16 for k in range(16))] for y, w, d in ((-4.33, .135, .135), (-4.40, .175, .19), (-4.52, .185, .23), (-4.66, .185, .20), (-4.76, .13, .12))], caps=3, crease=.4)
def truck(x, za, zb):  # beam with axles and brakes: turns around its middle
    zm = (za + zb) / 2; note('beam between the axles, tow lugs, brakes')
    tube(82, [(x, WY, za - .185, .085), (x, WY, za - .170, .125), (x, WY, za - .15, .138), (x, WY, za + .14, .138), (x, WY, za + .18, .122), (x, WY + .02, zm - .24, .135), (x, WY + .02, zm + .24, .135), (x, WY, zb - .18, .122), (x, WY, zb - .14, .138), (x, WY, zb + .15, .138), (x, WY, zb + .170, .125), (x, WY, zb + .185, .085)], 22)
    for a, d in ((za, -1), (zb, 1)): lathe(82, [(-.03, .035), (-.03, .075), (.03, .075), (.03, .035), (-.03, .035)], 16, at=(x, WY - .155, a + d * .20), axis='y', crease=.6); bar(82, (x, WY - .10, a + d * .08), (x, WY - .155, a + d * .15), .10, .07)
    for a in (za, zb):
        tube(82, [(-.60, WY, a, .070), (-.20, WY, a, .080), (-.18, WY, a, .115), (.18, WY, a, .115), (.20, WY, a, .080), (.60, WY, a, .070)], 16, at=(x, 0, 0))
        for s in (-1, 1):
            brake(x + s * .185, x + s * .54, WY, a, .262, s); d = 1 if a > zm else -1
            for y in (.17, -.17, -.05): tube(82, [(x + s * .215, WY + y, a - d * .02, .052), (x + s * .275, WY + y, a - d * .02, .052)], 10)
            bar(82, (x + s * .235, WY - .10, a - d * .14), (x + s * .235, WY - .33, a - d * .16), .045, .10); tube(82, [(x + s * .235, WY - .30, a - d * .16, .026), (x + s * .20, WY - .26, zm - d * .10, .026)], 10); tube(82, [(x + s * .16, WY - .26, zm - d * .10, .035), (x + s * .24, WY - .26, zm - d * .10, .035)], 8)
def pipes(x, z, top, side, n=4):  # row of thin steel pipes down the leg, hoses from their ends to the axles
    for k in range(n):
        w = math.radians(180 - 100 + k * 13) if side > 0 else math.radians(80 + k * 13); c, s_ = math.cos(w) * .196, math.sin(w) * .196
        hose([(x + c, top - .02, z(top) + s_), (x + c, -2.6, z(-2.6) + s_), (x + c, -3.46, z(-3.46) + s_)], .0095, 85, 6, 2)
def brakehoses(x, za, zb):  # on the piston: down to the pin the bogie turns around, with enough above to reach the leg when it is extended
    zm = (za + zb) / 2; [hose([(x + s * .14, -3.12, zm + g * .19), (x + s * .17, -3.60, zm + g * .20), (x + s * .175, -3.95, zm + g * .20), (x + s * .235, -4.22, zm + g * .24), (x + s * .262, -4.46, zm + g * .10), (x + s * .262, WY, zm + g * .004)], .014, 83, 7, 8) for s in (-1, 1) for g in (-1, 1)]
def truckhoses(x, za, zb):  # on the bogie: from that pin along the beam to the brakes
    zm = (za + zb) / 2
    for a in (za, zb): d = 1 if a > zm else -1; [hose([(x + s * .262, WY, zm + d * .004), (x + s * .255, WY + .10, zm + d * .16), (x + s * .20, WY + .20, (zm + a) / 2 + d * .06), (x + s * .215, WY + .17, a - d * .12), (x + s * .235, WY + .17, a - d * .03)], .014, 83, 7, 5) for s in (-1, 1)]; [tube(85, [(x + s * .247, WY, zm, .030), (x + s * .277, WY, zm, .030)], 12) for s in (-1, 1)]
def wheels(x, zz):
    for a in zz:
        for s in (-1, 1): rim((x + s * .56, WY, a), RT, WT, RIM, s)
def fold(O, ax, deg, P, M, T, name, n=16, ch='swing'):  # a stay of two links that folds while the leg swings by `deg` around ax through O. P: pin on the leg, M: joint, T: pin on the airframe. Gives the lines for [move]
    ax = norm(ax); e1 = norm(np.cross(ax, (0, 1., 0))); e2 = np.cross(ax, e1); f = lambda q: np.array(((np.array(q, float) - O) @ e1, (np.array(q, float) - O) @ e2)); p, m, t = f(P), f(M), f(T); l1, l2 = np.linalg.norm(m - p), np.linalg.norm(t - m); side = np.sign((t - p)[0] * (m - p)[1] - (t - p)[1] * (m - p)[0]); A, B = [], []; o1 = o2 = None
    for k in range(n + 1):
        w = math.radians(deg) * k / n; q = np.array((p[0] * math.cos(w) - p[1] * math.sin(w), p[0] * math.sin(w) + p[1] * math.cos(w))); d = t - q; D = np.linalg.norm(d); D2 = min(max(D, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4)
        if abs(D - D2) > .02: print('fold %s: the links do not reach at %.2f (%.3f, links %.3f %.3f)' % (name, k / n, D, l1, l2))
        a = (l1 * l1 - l2 * l2 + D2 * D2) / 2 / D2; h = math.sqrt(max(l1 * l1 - a * a, 0)); u = d / D; j = q + u * a + side * h * np.array((-u[1], u[0])); g = lambda v, r: math.atan2(r[0] * v[1] - r[1] * v[0], r @ v)
        x1, x2 = g(j - q, m - p) - w, g(j - t, m - t); un = lambda x, o: x if o is None else x + TAU * round((o - x) / TAU); x1, x2 = un(x1, o1), un(x2, o2); o1, o2 = x1, x2; A += [k / n, x1]; B += [k / n, x2]
    global FEND; j = O + e1 * j[0] + e2 * j[1]; FEND = j
    FOLD[name] = ('curve %s_a %s ' % (name, ch) + ' '.join(num(x) for x in A), 'curve %s_b %s ' % (name, ch) + ' '.join(num(x) for x in B))
FOLD = {}
def same(O, ax, P, Q): ax = norm(ax); Q = np.array(Q, float); return Q - ax * ((Q - np.array(P, float)) @ ax)  # Q moved along ax into the plane of P

# ---- wing gear: swings inwards and a little to the rear, because its axis stands across the swept rear spar
GX = 5.5; lz = lambda y: .095 + .07 * min(1, (-1.5 - y) / 2.4); WO, WA = np.array((GX, -1.5, .095)), (.309, 0, .951); WP = np.array((5.24, -3.35, .30)); WM, WTOP = np.array((4.26, -2.50, .30)), np.array((3.50, -1.40, .10))  # measured: joint, place where the stay goes into the wing
block('wing piston'); piston(GX, lz)
block('wing piston'); brakehoses(GX, -.57, .90); block('wing truck'); truck(GX, -.57, .90); truckhoses(GX, -.57, .90)
block('wing gear'); leg(GX, lz, -1.42, -.57, .90)
tube(82, [(GX - WA[0] * .45, -1.5, .095 - WA[2] * .35, .08), (GX - WA[0] * .3, -1.5, .095 - WA[2] * .3, .11), (GX + WA[0] * .4, -1.5, .095 + WA[2] * .4, .11), (GX + WA[0] * .45, -1.5, .095 + WA[2] * .45, .08)], 18)
block('wing gear strut'); note('strut in front of the leg'); tube(82, [(5.56, -1.20, -.60, .085), (5.56, -1.25, -.60, .105), (5.56, -2.75, -.375, .105), (5.56, -2.78, -.37, .118), (5.56, -2.98, -.34, .118), (5.56, -3.02, -.335, .100), (5.55, -3.55, -.255, .095), (5.55, -3.80, -.215, .055)], 20)
for y in (-1.9, -2.3, -2.7): zz = -.60 + (-y - 1.25) * .15; tube(85, [(5.56, y, zz, .1075), (5.56, y - .025, zz + .004, .1075)], 20)
for s in (-1, 1): bar(82, (5.55 + s * .085, -3.60, -.06), (5.55 + s * .085, -3.88, -.225), .05, .17)
tube(85, [(5.42, -3.83, -.205, .05), (5.68, -3.83, -.205, .05)], 14)
block('wing gear'); note('pin of the side stay'); bar(82, (GX - .12, -3.36, .22), tuple(WP + (-.05, 0, 0)), .16, .15); tube(85, [tuple(WP - np.array(WA) * .15) + (.055,), tuple(WP + np.array(WA) * .15) + (.055,)], 14)
block('wing gear links'); note('torque links and damper behind the leg'); bar(73, (GX, -3.80, .20), (GX, -3.98, .98), .30, .10, .16, .10); tube(85, [(GX - .22, -3.80, .22, .075), (GX + .22, -3.80, .22, .075)], 18); tube(86, [(GX - .235, -3.80, .22, .045), (GX + .235, -3.80, .22, .045)], 14)
for s in (-1, 1): bar(73, (GX + s * .07, -3.98, .98), (GX + s * .13, -4.44, .52), .045, .09); bar(73, (GX + s * .06, -3.94, .90), (GX + s * .06, -3.72, 1.10), .04, .16, .04, .10)
tube(85, [(GX - .12, -3.98, .98, .06), (GX + .12, -3.98, .98, .06)], 12); tube(85, [(GX - .09, -3.73, 1.09, .045), (GX + .09, -3.73, 1.09, .045)], 12)
tube(82, [(GX, -3.52, .33, .05), (GX, -3.56, .50, .085), (GX, -3.62, .78, .085), (GX, -3.64, .86, .070), (GX, -3.65, .90, .045)], 16); tube(80, [(GX, -3.65, .90, .030), (GX, -3.70, 1.08, .030)], 12)
hose([(GX - .10, -3.40, .33), (GX - .20, -3.62, .60), (GX - .16, -3.80, .85), (GX - .10, -4.10, .72), (GX - .06, -4.34, .42)], .024, 83, 8, 8)
block('wing gear'); pipes(GX, lz, -1.55, 1); hose([(GX + .17, -2.0, .24), (GX + .185, -2.4, .22), (GX + .19, -3.3, .25)], .022, 83, 8); block_box = ((GX + .175, -3.30, .07), .06, .22, .13)
put('rbox 82 %s round=.12' % ' '.join(num(v) for v in (*block_box[0], *block_box[1:])))
block('wing leg door'); note('door on the leg: upper and lower panel meet in a slanting fold, a lip turned outwards at the end')
DA, DB, DC, DD = (5.76, -1.70, .40), (5.82, -2.50, .29), (6.06, -3.20, -1.00), (5.83, -1.66, -1.05); DE, DG = (6.42, -3.86, .14), (6.50, -3.90, -.80)
sheet(31, 82, [DA, DD, DC, DB][::-1], .045); sheet(31, 82, [DB, DC, DG, DE][::-1], .045); sheet(31, 82, [(6.44, -3.86, .02), (6.51, -3.90, -.78), (6.86, -3.98, -.72), (6.66, -4.01, -.02)][::-1], .03, .006)
for a, b in (((GX + .15, -2.25, .02), (5.80, -2.33, -.05)), ((GX + .15, -3.20, .02), (6.08, -3.36, -.12)), ((GX + .15, -2.25, -.0), (5.86, -2.45, -.45))): tube(82, [(*a, .024), (*b, .024)], 10)
note('bare foil along its front edge')
for A, B, C, D in ((DD, DC, DB, DA), (DC, DG, DE, DB)):
    A, B, C, D = (np.array(v, float) for v in (A, B, C, D)); n = norm(np.cross(B - A, D - A)); n = n * (1 if n[0] > 0 else -1) * .009; loft(85, [[A + (B - A) * t + (D + (C - D) * t - A - (B - A) * t) * u + n for u in (.012, .08, .15)] for t in np.linspace(.004, .996, 6)], open=1)
for n, c, d in (('a', (-4.02, 1.40), (WY + .10, .98)), ('b', (-4.52, 1.27), (-5.60, .78))):
    block('wing rod ' + n); note('arm and rod that hold the bogie: %s' % ('level on the ground' if n == 'a' else 'tilted in the air'))
    for s in (-1, 1): bar(73, (GX + s * .06, -3.74, 1.08), (GX + s * .06, *c), .04, .15, .04, .09)
    tube(85, [(GX - .09, *c, .04), (GX + .09, *c, .04)], 12); tube(82, [(GX, *c, .032), (GX, *d, .032)], 10)
block('wing wheels'); wheels(GX, (-.57, .90))
fold(WO, WA, -90.5, WP, WM, WTOP, 'wst')
def link(a, b, ax, w0, w1, d, mat=82, holes=True):  # flat forged link with raised edges
    a, b, ax = np.array(a, float), np.array(b, float), norm(ax); u = norm(b - a); v = np.cross(ax, u)
    for m, k, q in ((mat, .30, .0), ): loft(m, [[a + (b - a) * t + v * x * (w0 + (w1 - w0) * t) / 2 + ax * y * d * k for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for t in np.linspace(0, 1, 6)], caps=3, crease=.8)
    for s in (-1, 1): loft(mat, [[a + (b - a) * t + v * (s * (w0 + (w1 - w0) * t) / 2 + x) + ax * y for x, y in ((.018, d / 2), (-.018, d / 2), (-.018, -d / 2), (.018, -d / 2))] for t in np.linspace(0, 1, 6)], caps=3, crease=.8)
    for p, w in ((a, w0), (b, w1)): tube(85, [(*(p - ax * d * .75), w * .28), (*(p + ax * d * .75), w * .28)], 14); tube(mat, [(*(p - ax * d * .6), w * .55), (*(p + ax * d * .6), w * .55)], 18)
block('wing stay a'); link(WP, WM, WA, .13, .22, .13, 73)
block('wing stay b'); link(WM, WTOP, WA, .20, .22, .15)
block('wing stay c'); note('link that locks the stay: only drawn while the leg is locked'); J = np.array((5.33, -2.02, .33)); K2 = WM + (J - WM) * .55 + np.array((0, .06, 0)); link(WM + np.array(WA) * .09, K2 + np.array(WA) * .09, WA, .11, .10, .07); link(K2 + np.array(WA) * .09, J, WA, .10, .10, .07)
Q = WP + (WM - WP) * .78; Q2 = WP + (WM - WP) * .30; tube(82, [(*(Q + (.10, .06, 0)), .030), (*(Q2 * .5 + Q * .5 + (.10, .06, 0)), .048), (*(Q2 * .8 + Q * .2 + (.09, .05, 0)), .048), (*(Q2 + (.07, .04, 0)), .025)], 12)

# ---- body gear: swings forwards
BX = 1.92; bz = lambda y: 3.085 + .15 * min(1, (-1.6 - y) / 2.3); BO, BA = np.array((BX, -1.6, 3.085)), (1, 0, 0); BP, BM, BT = np.array((1.80, -3.60, 3.00)), np.array((1.38, -3.31, 2.01)), np.array((.86, -2.70, .90))
block('body piston'); piston(BX, bz)
block('body piston'); brakehoses(BX, 2.50, 3.97); block('body truck'); truck(BX, 2.50, 3.97); truckhoses(BX, 2.50, 3.97)
block('body gear'); leg(BX, bz, -1.52, 2.50, 3.97)
tube(82, [(BX - .52, -1.6, 3.085, .10), (BX - .44, -1.6, 3.085, .135), (BX + .44, -1.6, 3.085, .135), (BX + .52, -1.6, 3.085, .10)], 18)
note('lug of the stay, box on the front, lugs below, steering jack of the bogie behind'); bar(82, (BX - .05, -3.58, 3.10), tuple(BP), .20, .22); tube(85, [(BP[0] - .14, BP[1], BP[2], .055), (BP[0] + .14, BP[1], BP[2], .055)], 14)
put('rbox 85 %s round=.08' % ' '.join(num(v) for v in (BX, -3.37, 2.98, .26, .36, .10))); bar(82, (BX, -3.92, 3.05), (BX, -3.94, 2.93), .16, .10); tube(85, [(BX - .13, -3.94, 2.93, .035), (BX + .13, -3.94, 2.93, .035)], 10)
for s in (-1, 1): tube(82, [(BX + s * .13, -3.86, 3.42, .04), (BX + s * .13, -3.88, 3.60, .075), (BX + s * .13, -3.93, 3.95, .075), (BX + s * .13, -3.95, 4.05, .045)], 14); tube(80, [(BX + s * .13, -3.95, 4.05, .028), (BX + s * .11, -4.02, 4.22, .028)], 10)
bar(82, (BX - .20, -4.05, 4.22), (BX + .20, -4.05, 4.22), .07, .10); bar(82, (BX, -4.06, 4.20), (BX, WY + .10, 4.06), .12, .06, up=(0, 0, 1))
pipes(BX, bz, -1.8, 1); pass
for x, y, r in ((BX + .26, -3.45, .07), (BX + .26, -3.72, .05)): tube(82, [(x, y + .10, 3.10, r), (x, y - .10, 3.10, r)], 12)
block('body wheels'); wheels(BX, (2.50, 3.97))
fold(BO, BA, 96, BP, BM, BT, 'bst', ch='bsw')
def wide(P0, P1, w0, w1, d0, d1):  # stay of the body gear: broad forging with pockets. w: across x, d: height
    a, b = np.array(P0, float), np.array(P1, float); u = norm(b - a); v = norm(np.cross(u, (1, 0, 0))); X = np.array((1., 0, 0)); T = np.linspace(0, 1, 7); f = lambda t, x, y: a + (b - a) * t + X * x * (w0 + (w1 - w0) * t) / 2 + v * y * (d0 + (d1 - d0) * t) / 2
    loft(82, [[f(t, x, y) for x, y in ((1, .3), (-1, .3), (-1, -.3), (1, -.3))] for t in T], caps=3, crease=.8)
    for s in (-1, 1): loft(82, [[f(t, s * x, y) for x, y in ((1.08, 1), (.86, 1), (.86, -1), (1.08, -1))] for t in T], caps=3, crease=.8)
    for t in (.2, .42, .64, .85): loft(82, [[f(t + q, x, y) for x, y in ((.9, 1 - .15), (-.9, 1 - .15), (-.9, -.85), (.9, -.85))] for q in (-.012, .012)], caps=3, crease=.8)
    for p, w, d in ((a, w0, d0), (b, w1, d1)): tube(82, [(p[0] - w * .56, p[1], p[2], d * .62), (p[0] + w * .56, p[1], p[2], d * .62)], 18); tube(85, [(p[0] - w * .68, p[1], p[2], d * .3), (p[0] + w * .68, p[1], p[2], d * .3)], 12)
block('body stay a'); wide(BP, BM, .17, .26, .16, .20)
block('body stay b'); wide(BM, BT, .26, .30, .20, .22)

# ---- nose gear: swings forwards. Common to all 747: leg held by two side struts, drag stay in front, box with the lights, torque links in front
block('nose gear'); nz = lambda y: -27.61 - .35 * min(1, (-1.5 - y) / 2.55); NW = (-4.67, -27.96)
shaft(82, [(-1.44, .155), (-1.5, .165), (-3.28, .165), (-3.34, .185), (-3.62, .185), (-3.68, .20), (-3.80, .20), (-3.84, .165), (-3.88, .150), (-4.30, .150), (-4.34, .165), (-4.40, .165), (-4.41, .11)], 0, nz, 26); shaft(80, [(-4.38, .100), (-4.55, .100)], 0, nz, 20); shaft(82, [(-4.50, .115), (-4.53, .135), (-4.76, .135), (-4.80, .09)], 0, nz, 20)
for y in (-2.2, -2.8): shaft(85, [(y, .1665), (y, .1705), (y - .025, .1705), (y - .025, .1665)], 0, nz, 24, 0)
tube(82, [(-.52, *NW, .066), (-.16, *NW, .072), (-.15, *NW, .11), (.15, *NW, .11), (.16, *NW, .072), (.52, *NW, .066)], 16); tube(82, [(-.55, -1.55, -27.61, .085), (.55, -1.55, -27.61, .085)], 16)
note('side struts, collar with the steering jacks')
for s in (-1, 1): tube(82, [(s * .50, -1.62, -27.62, .055), (s * .48, -1.75, -27.64, .070), (s * .26, -3.25, -27.92, .070), (s * .23, -3.42, -27.94, .050)], 16); bar(82, (s * .12, -3.46, -27.95), (s * .27, -3.44, -27.95), .14, .13); tube(85, [(s * .23, -3.44, -28.05, .035), (s * .23, -3.44, -27.86, .035)], 10)
for s in (-1, 1):
    for y in (-3.70, -3.84): bar(82, (s * .10, y, -27.93), (s * .46, y, -27.88), .22, .025, .14, .025)
    tube(82, [(s * .30, -3.77, -27.90, .07), (s * .32, -3.77, -27.90, .098), (s * .44, -3.77, -27.89, .098), (s * .46, -3.77, -27.89, .072), (s * .60, -3.77, -27.87, .072), (s * .62, -3.77, -27.87, .055)], 16); tube(80, [(s * .16, -3.77, -27.96, .028), (s * .31, -3.77, -27.90, .028)], 10)
note('box with the taxi lights, two more lights above, torque links in front'); loft(82, [[(sx * w, y, z) for sx, y in ((1, -3.36), (1, -3.68), (-1, -3.68), (-1, -3.36))] for z, w in ((-27.98, .17), (-28.10, .15), (-28.24, .10))], caps=3, crease=.8)
def light(c, r, l=.09):  # sealed beam: housing, ring, mirror, bulb in the middle
    lathe(82, [(l, r * .25), (l * .8, r * .62), (l * .3, r * .95), (0, r * 1.06), (-.014, r * 1.06), (-.014, r * .95), (-.006, r * .93)], 24, at=c, crease=.6)
    lathe(80, [(-.006, r * .93), (.014, r * .62), (.024, r * .30)], 24, at=c, crease=.3); lathe(14, [(.024, r * .30), (.008, r * .24), (.002, .001)], 14, at=c)
for s in (-1, 1): light((s * .135, -3.58, -28.20), .080, l=.10); light((s * .165, -3.17, -28.16), .092, l=.12); bar(82, (s * .10, -3.17, -27.98), (s * .15, -3.17, -28.05), .05, .06)
def tri(P, w0, w1, d, holes):  # torque link: two arms that meet in a point
    a, b = np.array(P[0], float), np.array(P[1], float); u = norm(b - a); v = np.cross((1, 0, 0), u); X = np.array((1., 0, 0))
    for s in (-1, 1): loft(82, [[a + (b - a) * t + X * (s * (w0 + (w1 - w0) * t) + x) + v * y for x, y in ((.022, d / 2), (-.022, d / 2), (-.022, -d / 2), (.022, -d / 2))] for t in (0, .33, .66, 1)], caps=3, crease=.8)
    loft(82, [[a + (b - a) * t + X * x * (w0 + (w1 - w0) * t) + v * y for x, y in ((1, .012), (-1, .012), (-1, -.012), (1, -.012))] for t in holes], caps=3, crease=.8); loft(82, [[a + (b - a) * t + X * x * (w0 + (w1 - w0) * t) + v * y for x, y in ((1, .012), (-1, .012), (-1, -.012), (1, -.012))] for t in (.62, .8, 1)], caps=3, crease=.8)
    tube(82, [(*(a - X * w0 * 1.15), d * .55), (*(a + X * w0 * 1.15), d * .55)], 14); tube(85, [(*(b - X * w1 * 1.5), d * .42), (*(b + X * w1 * 1.5), d * .42)], 12)
tri(((0, -3.80, -28.14), (0, -4.26, -28.46)), .15, .045, .085, (.02, .10, .18)); tri(((0, -4.62, -28.06), (0, -4.27, -28.46)), .14, .045, .075, (.02, .10, .2))
note('drag stay with the small plate that closes the gap between the doors'); tube(82, [(0, -3.38, -28.14, .05), (0, -3.30, -28.17, .062), (0, -2.30, -28.72, .062), (0, -2.20, -28.77, .05)], 16); plate(31, 82, rounded(.36, .22, .02, 2), (0, -2.66, -28.60), (1, 0, 0), (0, .86, -.5), .02, .004)
bar(82, (0, WY - .10, -28.08), (0, WY - .14, -28.24), .16, .06); tube(85, [(-.10, WY - .13, -28.22, .026), (.10, WY - .13, -28.22, .026)], 10)
hose([(.13, -3.0, -27.98), (.175, -3.6, -28.02), (.17, -4.1, -28.08), (.20, -4.42, -28.06), (.14, -4.6, -28.04)], .012); hose([(-.13, -2.2, -27.88), (-.172, -3.3, -27.99)], .010, 85)
block('nose wheels')
for s in (-1, 1): rim((s * .457, *NW), .635, .49, .315, s, 20, 16)

# ---------------------------------------------------------------- wheel wells, openings, doors
FR = lambda x: 1.20 + .64 * (min(max(x, .4), 2.42) - .4)  # front edge of the opening the body gear stands in: slanting, the stay comes out at its inner end
X0, X1, X2, X3, X4, Z0, Z1 = .40, 1.75, 2.42, 2.75, 3.20, -1.20, 3.95; SZ = (.35, 2.72); NOSE = {'nose': (0, .70, -31.0, -28.25), 'rear nose': (0, .62, -28.25, -26.55)}
WX0, WX1, WZ = 3.46, 5.86, -.72; WR = lambda x: float(np.interp(x, (3.46, 3.84, 4.2, 5.86), (.03, .27, .37, .70)))  # opening in the wing: x from, to, front edge, slanting rear edge in front of the flap
WXS = list(np.linspace(3.46, 4.2, 13)) + list(np.linspace(4.2, 5.86, 12))[1:]; WTR = lambda x, z: WING.y(x, (z - WING.z(x, 0)) / WING.at(x)[2], 1) - .20
def rib(mat, a, b, w, t, up=(0, 1, 0)):  # plain rib of a well
    a, b = np.array(a, float), np.array(b, float); _, s, u = frame(b - a, np.array(up, float)); n = max(1, math.ceil(np.linalg.norm(b - a) / RIBS)); loft(mat, [[a + (b - a) * k / n + s * x + u * y for x, y in ((w / 2, t / 2), (-w / 2, t / 2), (-w / 2, -t / 2), (w / 2, -t / 2))] for k in range(n + 1)], caps=3, crease=.8)
def cut(x0, x1, y0, y1, z0, z1): raw('cut ' + ' '.join(num(v) for v in (x0, x1, y0, y1, z0, z1)))
def strips(x0, x1, step=.12): n = math.ceil((x1 - x0) / step - .01); q = [x0 + (x1 - x0) * k / n for k in range(n + 1)]; return list(zip(q, q[1:]))
def panel(f, x0, x1, za, zb, t=.03, gap=.012, off=.004, frame=True, nx=None, inner=81):  # door that follows the skin f(x, z); za, zb: numbers or functions of x. Outer sheet, behind it a frame
    A = za if callable(za) else lambda x: za; B = zb if callable(zb) else lambda x: zb; n = nx or max(3, math.ceil((x1 - x0) / .14)); X = np.linspace(x0 + gap, x1 - gap, n + 1); R = []; Q = []; k = 8
    for x in X: a, b = A(x) + gap, B(x) - gap; zz = [a + (b - a) * j / k for j in range(k + 1)]; R.append([(x, f(x, z) - off, z) for z in zz] + [(x, f(x, z) - off + t, z) for z in zz[::-1]])
    loft(31, R, caps=3, crease=.75); zz = np.linspace(0, 1, k + 1); y = lambda x, z: f(x, z) - off + .011
    for e, d in ((A, -1), (B, 1)): loft(83, [[(x, y(x, e(x)), e(x) + d * q) for q in (-.03, -.01, .010)] for x in X], open=1)  # rubber seal below the gap
    for x, d in ((x0, -1), (x1, 1)): loft(83, [[(x + d * q, y(x + min(d * q, 0) if d > 0 else x + max(d * q, 0), z), z) for q in (-.03, -.01, .010)] for z in (A(x) + (B(x) - A(x)) * q for q in zz)], open=1)
    if frame:
        for x in np.linspace(x0 + .06, x1 - .06, max(2, round((x1 - x0) / .40) + 1)): a, b = A(x) + .06, B(x) - .06; Q = [a + (b - a) * j / 5 for j in range(6)]; loft(inner, [[(x + u, f(x, z) - off + t - .004 + v, z) for u, v in ((-.03, 0), (.03, 0), (.03, .055), (-.03, .055))] for z in Q], caps=3, crease=.8)
        for g in (0, .33, .67, 1):
            Q = [(x, A(x) + .07 + (B(x) - A(x) - .14) * g) for x in np.linspace(x0 + .05, x1 - .05, 6)]; loft(inner, [[(x, f(x, z) - off + t - .004 + v, z + u) for u, v in ((-.03, 0), (.03, 0), (.03, .05), (-.03, .05))] for x, z in Q], caps=3, crease=.8)
def wall(A, B, n=4): t = np.linspace(0, 1, n + 1); loft(81, [[np.array(a[0]) + (np.array(a[1]) - a[0]) * k for k in t] for a in (A, B)], open=1)
block('wells'); note('openings for the gear, below the doors; the front edge of the hole for the body gear is slanted')
for a, b in strips(X0, X2): cut(a, b, -4, -1.6, Z0, Z1)
cut(X2, X3, -4, -1.6, Z0, FR(X2)); cut(X3, X4, -4, -1.6, *SZ)
for v in NOSE.values(): cut(v[0], v[1], -3.2, -.4, v[2], v[3])
for x0, x1 in zip(WXS, WXS[1:]): cut(x0, x1, -2.4, -1.25, WZ, WR((x0 + x1) / 2))
note('walls, roof, frames and pipes of the wells')
shell(X0 - .02, X3 + .02, Z0 - .02, Z1 + .02, lambda x, z: BELLY(x, z) + .01, -.05, 7, 2.6)
for v in NOSE.values(): shell(*v, HULL.under, -.22, 3)
note('pocket beside it for the wheels of the wing gear')
for z in SZ: wall(((X3, BELLY(X3, z), z), (X4 + .01, BELLY(X4, z), z)), ((X3, -1.25, z), (X4 - .06, -1.25, z)))
wall(((X4 + .01, BELLY(X4, SZ[0]), SZ[0]), (X4 + .01, BELLY(X4, SZ[1]), SZ[1])), ((X4 - .06, -1.25, SZ[0]), (X4 - .06, -1.25, SZ[1]))); put('quad 81', [(X3, -1.25, SZ[0]), (X4 - .06, -1.25, SZ[0]), (X4 - .06, -1.25, SZ[1]), (X3, -1.25, SZ[1])])
note('hole for the leg of the wing gear: as deep as the wing allows, the roof below its upper skin, ribs, pipes'); X = WXS[::2]
loft(81, [[(x, WTR(x, z), z) for z in np.linspace(WZ, WR(x), 7)] for x in X], open=1)
for f in (lambda x: WZ, WR): loft(81, [[(x, y, f(x)) for y in np.linspace(WING.under(x, f(x)), WTR(x, f(x)), 5)] for x in X], open=1)
loft(31, [[(x, WING.under(x, WR(x) + q) - .003, WR(x) + q) for q in (-.024, .01, .045)] for x in WXS], open=1)
for x in (WX0, WX1): loft(81, [[(x, y, z) for y in np.linspace(WING.under(x, z), WTR(x, z), 5)] for z in np.linspace(WZ, WR(x), 5)], open=1)
for x in (4.0, 4.55, 5.1): rib(81, (x, WTR(x, WZ) - .05, WZ), (x, WTR(x, WR(x)) - .05, WR(x)), .05, .12)
bar(82, (3.52, -1.40, -.08), (3.52, -1.40, .24), .10, .16)
for z, d, r, m in ((-.60, .10, .020, 85), (-.52, .13, .014, 85), (-.45, .16, .018, 83)): hose([(x, WTR(x, z) - d - .03 * (k % 2), z) for k, x in enumerate((3.5, 4.1, 4.7, 5.3, 5.82))], r, m)
for k, (f, r, m) in enumerate(((.10, .024, 85), (.14, .016, 85), (.19, .016, 83), (.80, .020, 85), (.86, .014, 83))): x = X0 + (X4 - X0) * f; L = Z1 - Z0; hose([(x, -.20, Z0 + .04), (x + .03, -.23, Z0 + L * .3), (x - .02, -.20, Z0 + L * .7), (x, -.22, Z1 - .04)], r, m)
for y, r, m in ((-1.0, .020, 85), (-1.25, .015, 83), (-1.7, .02, 85), (-2.1, .012, 85)): hose([(X0 + .05, y, Z0 + .1), (X0 + .06, y + .03, .8), (X0 + .05, y - .04, 2.4), (X0 + .05, y, Z1 - .1)], r, m)
for y in (-.8, -1.5, -2.2, -2.7): rib(81, (X0, y, Z0), (X0, y, Z1), .05, .05)
for z in np.linspace(Z0 + .5, Z1 - .5, 8): rib(81, (X0 + .02, -.10, z), (X0 + .02, -2.95, z), .04, .05, up=(1, 0, 0))
for s in (.30, .52): hose([(s, -.40, -30.9), (s + .02, -.42, -29.5), (s, -.40, -28.4), (s, -.42, -26.7)], .014, 85)
block('door main'); note('big belly door: hinged beside the keel, only open while the gear moves'); panel(BELLY, X0, X2, Z0, FR); panel(BELLY, X2, X3, Z0, FR(X2), nx=3)
block('door side'); note('door in the flank for the wing gear: hinged at its upper edge'); panel(BELLY, X3, X4, *SZ, nx=8)
block('door body in'); note('doors of the body gear: stay open as long as the gear is out'); panel(BELLY, X0, X1, FR, Z1)
block('door body out'); panel(BELLY, X1, X2, FR, Z1, nx=5)
block('door wing'); note('closes the opening in the wing when the gear is in: then the door on the leg lies there')
loft(31, [[(x, WING.under(x, z) + .002, z) for z in np.linspace(WZ - .003, WR(x) + .015, 6)] + [(x, WING.under(x, z) + .02, z) for z in np.linspace(WR(x) + .015, WZ - .003, 6)] for x in [WX0 - .003] + WXS[1:-1:2] + [WX1 + .003]], caps=3, crease=.75)
block('door nose'); note('front doors of the nose gear, closed again when it is out'); panel(HULL.under, .012, .70, -31.0, -28.25)
block('door nose rear'); note('doors beside the leg, open as long as it is out'); panel(HULL.under, .012, .62, -28.25, -26.55)

# ---------------------------------------------------------------- [move] of all this: everything between the same marks there
Rl = lambda o, a: 'R ' + ' '.join(num(v) for v in (*o, *a)); WG = Rl(WO, WA) + ' swing -90.5d'; BG = Rl(BO, BA) + ' bsw 96d'; dn = ' ! gearup .5'
block('track moves'); raw('move holeG ? one 0', WMOVE, *['move tr%d%% T 0 %s 0 flap R %s 1 0 0 flap 1.02' % (k + 1, '-.32' if k < 2 else '-.80', ' '.join(num(v) for v in (0, WING.under(q[0], q[1] + (q[2] - q[1]) * SPLIT[k]) - .05, q[1] + (q[2] - q[1]) * SPLIT[k]))) for k, q in enumerate(TR)])
block('gear moves', ); TW, TB = [' ' + Rl((x, WY, z), (1, 0, 0)) + ' ' + c + ' ' + Rl((x, WY, z), (1, 0, 0)) + ' level -1' for x, z, c in ((GX, .165, 'wtilt 1'), (BX, 3.235, 'btilt 1'))]; EW, EB = ' T 0 -1 0 wout', ' T 0 -1 0 bout'; TW, TB = EW + TW, EB + TB
note('in the air the bogies hang with the rear wheels low: 50 degrees at the wing, 7 at the body; the rear wheels touch first and turn them level')
raw('curve bsw swing ' + ' '.join('%s %s' % (num(a), num(min(1, a / .7) ** 2 * (3 - 2 * min(1, a / .7)))) for a in (0, .07, .14, .21, .28, .35, .42, .49, .56, .63, .7, 1)), 'curve wdr swing 0 0 .35 0 .5 .08 .7 .30 .9 .51 1 .539', 'curve wtilt air ' + ' '.join('%s %s' % (num(.07 + a / .563 * .973), num(math.asin(a / .735))) for a in (0, .1, .2, .3, .4, .5, .563)), 'curve btilt airbody 0 0 .17 .122', 'curve wout air .07 0 1.043 .41', 'curve bout airbody .17 0 .55 .36', *FOLD['wst'], *FOLD['bst'], 'both', 'move gw%' + dn + ' T 0 1 0 comp% ' + WG, 'move gww%' + dn + ' T 0 1 0 comp% ' + WG + TW, 'move gwt%' + dn + ' T 0 1 0 comp% ' + WG + TW, 'move gwp%' + dn + ' T 0 1 0 comp% ' + WG + EW, 'move gbp%' + dn + ' T 0 1 0 bodycomp% ' + BG + EB, 'move gwf% ! swing .999 T 0 1 0 comp% ' + WG, 'move gwl% ! swing .94 T 0 1 0 comp% ' + WG, 'move gwr% ! swing .94 ! air .55 T 0 1 0 comp% ' + WG, 'move gwq% ! swing .94 ? air .55 ' + WG,
  'move gwa%' + dn + ' T 0 1 0 comp% ' + WG + ' ' + Rl(WP, WA) + ' wst_a 1', 'move gwb%' + dn + ' T 0 1 0 comp% ' + Rl(WTOP, WA) + ' wst_b 1', 'move gwd% ! swing .999' + ' T 0 1 0 comp% ' + WG + ' ' + Rl((5.775, -2.529, .331), (.7295, .6655, -.1581)) + ' wdr 1', 'move gwc% ! swing .004 T 0 1 0 comp%',
  'move gb%' + dn + ' T 0 1 0 bodycomp% ' + BG, 'move gbw%' + dn + ' T 0 1 0 bodycomp% ' + BG + TB, 'move gbt%' + dn + ' T 0 1 0 bodycomp% ' + BG + TB, 'move gba%' + dn + ' T 0 1 0 bodycomp% ' + BG + ' ' + Rl(BP, BA) + ' bst_a 1', 'move gbb%' + dn + ' T 0 1 0 bodycomp% ' + Rl(BT, BA) + ' bst_b 1',
  'move engac% ? rev .004', 'move engbc% ? rev .004', 'move dm% ' + Rl((X0, BELLY(X0, .5) + .02, 0), (0, 0, 1)) + ' doors -86d', 'move ds% ' + Rl((X4, BELLY(X4 - .02, 1.2) + .02, 1.5), norm((0, BELLY(X4 - .02, 2.7) - BELLY(X4 - .02, .4), 2.3))) + ' doors 70d',
  'move lidi% ' + Rl((X0, BELLY(X0, 2.5) + .02, 0), (0, 0, 1)) + ' stay -76d', 'move lido% ' + Rl((X2, BELLY(X2, 3.3) + .02, 0), (0, 0, 1)) + ' stay 100d', 'move lidw% ? swing .998',
  'move dF% ' + Rl((.70, HULL.under(.70, -29.6), -29.6), norm((0, HULL.under(.7, -28.3) - HULL.under(.7, -30.9), 2.6))) + ' doors 84d', *['move %s%% ' % n_ + Rl((.62, HULL.under(.62, -27.4), -27.4), norm((0, HULL.under(.62, -26.6) - HULL.under(.62, -28.2), 1.6))) + ' stay 84d' for n_ in ('lidA', 'holeV')], 'end')
write(sys.argv[1])
