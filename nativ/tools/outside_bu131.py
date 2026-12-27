# Outside of the Bücker, read by shape_bu131.py after interior_bu131.py (whose helpers it uses): cowling and engine, skin of the hull, wings, struts, wires, tail, propeller, landing gear.
# Drawn after photos of planes with the Hirth HM 504 or its Spanish twin: tall air inlet in the left half of the nose, round hole and slit in the right one, exhaust below on the right, no louvres, two plain struts
# between the wings with crossed wires, boots of leather over every fitting, landing gear with large sheet fairings and a frame of tubes in the middle.
import outside_kit as K
step01 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clamp((x - a) / (b - a), 0, 1))
def kit(f_, *a, **o): K.block('x'); K.CUR.clear(); f_(*a, **o); w(list(K.CUR)) # lines of a shape of outside_kit
def disc(p, n, prof, mat, seg=8, sx=1): # turned part standing on a surface: profile radius, height
    n = norm(n); u = norm(cross(n, (0, 1, 0) if abs(n[1]) < .8 else (0, 0, 1))); v = cross(n, u); w(sheet3([[add(p, add(mul(n, h), add(mul(u, r * sx * math.cos(a)), mul(v, r * math.sin(a))))) for a in [2 * math.pi * i / seg for i in range(seg)]] for r, h in prof], mat, .5, True, 2))
SCREW = [(.0052, -.0005), (.0050, .0009), (.0030, .0017)]
def bar(mat, a, b, wa, ta, wb=None, tb=None, up=(0, 1, 0)): kit(K.bar, mat, a, b, wa, ta, wb, tb, up)
# ---------------------------------------------------------------- cowling: round nose, joints as grooves
NOSE = Hull([(-1.815, .212, .122, -.468, -.10, 2.25, 2.6), (-1.70, .230, .158, -.490, -.10, 2.25, 2.65), (-1.60, .243, .188, -.505, -.09, 2.3, 2.7), (-1.45, .257, .222, -.525, -.08, 2.35, 2.8)] + [r for r in hull.rows if r[0] > -1.4]); ZN, RN, DN = -1.815, .078, .150
class Cowl: # section of NOSE, drawn in towards the front on a quarter of an ellipse
    def at(self, z): a, t, b, m, et, eb = NOSE.at(z); q = clamp((z - ZN) / DN, 0, 1); d = RN * (1 - math.sqrt(1 - (1 - q) ** 2)); return a - d, t - d * .55, b + d, m, et, eb
    def point(self, z, ph, g=0.0):
        a, t, b, m, et, eb = self.at(z); s, c = math.sin(ph), math.cos(ph); e = 2 / (et if c > 0 else eb); return (math.copysign(abs(s) ** e, s) * (a + g), m + math.copysign(abs(c) ** e, c) * ((t - m if c > 0 else m - b) + g), z)
CW = Cowl()
def normal(H, z, ph): e = .004; n = norm(cross(sub(H.point(z + e, ph), H.point(z - e, ph)), sub(H.point(z, ph + e), H.point(z, ph - e)))); p = H.point(z, ph); return n if n[0] * p[0] + n[1] * (p[1] + .05) > 0 else mul(n, -1)
SEAM = [97 * D, 150 * D]; SEAM += [-a for a in SEAM]; ZS1, ZE = -1.575, -.950
groove = lambda d: -.0032 if abs(d) < 1e-9 else 0
PH = sorted([(k / 72 * 2 * math.pi - math.pi, 0) for k in range(72) if min(abs(k / 72 * 2 * math.pi - math.pi - s) for s in SEAM) > .03] + [(s + o * .0022 / .28, 0 if o else 1) for s in SEAM for o in (-1.6, -1, 0, 1, 1.6)])
def cring(z, g=0.0, seams=1): return [CW.point(z, a, g - .0035 * k * seams) for a, k in PH]
zc = [ZN + DN * (1 - math.cos(math.pi / 2 * i / 9)) for i in range(10)]; zc = [z for z in zc if z < ZS1 - .01]; face = cring(ZN, 0, 0)
R_ = [[mix((0, -.15, ZN), p, k) for p in face] for k in (.45, .8)] + [cring(z, 0, 0) for z in zc] + [cring(ZS1 - .0025, 0, 0), cring(ZS1, -.0035, 0), cring(ZS1 + .0025)]; n_ = 15
R_ += [cring(lerp(ZS1 + .0025, ZE - .004, i / n_)) for i in range(1, n_ + 1)] + [cring(ZE, -.0004), cring(ZE, -.004)]
w('# outside: cowling', sheet3(R_, 60, .55, True, 1))
def front(x, y): # z of the nose at x, y
    lo, hi = ZN, -1.3
    def inside(z): a, t, b, m, et, eb = CW.at(z); return (abs(x) / a) ** (et if y > m else eb) + (abs(y - m) / (t - m if y > m else m - b)) ** (et if y > m else eb) <= 1
    if inside(lo): return lo
    for _ in range(40): q = (lo + hi) / 2; lo, hi = (lo, q) if inside(q) else (q, hi)
    return hi
def inlet(cx, cy, hw, hh, cr, tail, lip=1): # opening in the nose with a rolled lip and its duct; tail: rows grow, z, shift in x
    st = 6
    for k in range(st): a = (k + .5) / st * math.pi / 2; dx, dy = hw + .004 - cr * (1 - math.cos(a)), hh + .004 - cr * (1 - math.sin(a)); w('cut ' + nums(cx - dx, cx + dx, cy - dy, cy + dy, -2, -1.62))
    q = K.rounded(2 * hw, 2 * hh, cr, 8); o = []
    for k, (a, b) in enumerate(zip(q, q[1:] + q[:1])): o += [(a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4) for i in range(4)] if k % 9 == 8 else [a]
    def ring(e, dz, z=None, sx=0): return [(cx + x * (hw + e) / hw + sx, cy + y * (hh + e) / hh, front(cx + x * (hw + e) / hw, cy + y * (hh + e) / hh) + dz if z is None else z) for x, y in o]
    L = [ring(e * lip, d * lip) for e, d in ((.020, .003), (.016, -.0032), (.010, -.0070), (.004, -.0076), (-.001, -.0045), (-.004, .003), (-.005, .016))]; n = len(o) // 2
    w(sheet3([r[:n + 1] for r in L], 2, .2), sheet3([r[n:] + r[:1] for r in L], 2, .2)); w(sheet3([ring(-.005 * lip, .016 * lip), ring(-.003 * lip, .035)] + [ring(e, 0, z, s) for e, z, s in tail], 83, .5, True, 2))
def cylinder(z, seg, fins): kit(K.lathe, 85, [p for k in range(fins) for p in ((-.118 + k * .0125, .046), (-.1172 + k * .0125, .064), (-.1150 + k * .0125, .064), (-.1142 + k * .0125, .046))], seg, at=(.012, -.215, z), axis='y', crease=.7)
w('# air inlet on the left, the hanging cylinders stand in its duct; round hole and slit on the right')
inlet(-.098, -.236, .063, .116, .056, [(.006, -1.70, .004), (.020, -1.62, .020), (.026, -1.35, .044), (.03, -1.12, .05)], .7); inlet(.088, -.205, .034, .034, .0335, [(.002, -1.68, 0), (0, -1.60, 0)], .6); inlet(.104, -.345, .0072, .052, .0070, [(0, -1.70, 0), (0, -1.66, 0)], .22)
cylinder(-1.605, 26, 13); cylinder(-1.455, 18, 13); w(pipe([(-.062, -.145, -1.690), (-.070, -.185, -1.672), (-.050, -.24, -1.665)], .0065, 83, 8))
kit(K.lathe, 86, [(ZN + .004, .076), (ZN - .0012, .075), (ZN - .0012, .001)], 40); kit(K.lathe, 85, [(ZN - .001, .058), (ZN - .010, .056), (ZN - .011, .044), (-1.86, .042)], 28)
for z, k in ((ZS1 - .016, 22), (ZE - .016, 26)):
    for i in range(k): a = (i + .5) / k * 2 * math.pi; min(abs((a - s + math.pi) % (2 * math.pi) - math.pi) for s in SEAM) > .05 and disc(CW.point(z, a), normal(CW, z, a), SCREW, 85, 8)
for s in (-1, 1): w(pipe([add(CW.point(z, s * SEAM[0]), (s * .0004, 0, 0)) for z in [lerp(ZS1 + .01, ZE - .01, i / 9) for i in range(10)]], .0030, 60, 6)) # hinges of the upper cover
for s in (-1, 1):
    for z in (-1.43, -1.04): # latches of the cover
        a = s * 88 * D; p, n = CW.point(z, a), normal(CW, z, a); t = norm(cross(n, (0, 0, s))); q = lambda u, h: add(p, add(mul(t, u), mul(n, h)))
        w(sheet3([[add(q(u, h if abs(b) < .009 else -.001), (0, 0, b)) for b in (-.010, -.008, .008, .010)] for u, h in ((-.024, .0005), (-.022, .0042), (-.004, .0052), (.010, .0066), (.022, .0050), (.024, .0010))], 85, .5)); disc(q(-.013, .0038), n, [(.0055, 0), (.0050, .0025), (.003, .0032)], 4, 10)
w('# exhaust stubs of the four hanging cylinders, below on the right')
for z in (-1.535, -1.385, -1.295, -1.155):
    a = 153 * D; p, n = CW.point(z, a), normal(CW, z, a); disc(p, n, [(.030, -.001), (.0295, .0018), (.024, .0024), (.0235, .0006), (.012, .0002)], 87, 24, 1.1)
    kit(K.pipe, 87, 86, [add(p, (-.006, .040, -.010)), add(p, (0, .008, -.002)), add(p, (.004, -.030, .009)), add(p, (.006, -.062, .020))], .0205, .0020, 18, .07, 3)
w('# outlet of the cooling air below')
und = lambda x, z: (lambda q: q[3] - (q[3] - q[2]) * max(0, 1 - (abs(x) / q[0]) ** q[5]) ** (1 / q[5]))(CW.at(z)); X_ = (-.15, -.09, 0, .09, .15); za, zb = -1.115, -1.000
w('cut -.15 .15 -.7 -.40 %s %s' % (f(za), f(zb))); E_ = [(x, za) for x in X_] + [(x, zb) for x in X_[::-1]]; w(sheet3([[(x, und(x, z), z) for x, z in E_], [(x, -.40, z) for x, z in E_]], 86, .8, True, 2))
w(sheet3([[(x, und(x, za) - d * (1 if abs(x) < .14 else .25) - t, z) for x, t in [(x, 0) for x in X_] + [(x, .0025) for x in X_[::-1]]] for z, d in ((za - .012, 0), (za + .02, .008), (za + .05, .018), (za + .078, .026))], 2, .7, True, 3))
# ---------------------------------------------------------------- hull: sheet metal in front, behind it cloth that sinks in between the stringers
YS = (-.060, -.245, -.425); ANG = {}
def lines(z): # angles of the stringers; behind the cockpit they run together towards the tail
    z = min(z, 1.74); k = round(z, 5)
    if k not in ANG: q = [phi(z, y) for y in (YL_, *YS)]; ANG[k] = q + [lerp(q[-1], math.pi, .52), math.pi]
    return ANG[k]
UP = [0, .10, .20, .31, .42, .52, .60, .66, .74, .84, .94, 1]
FOLDS = [0, .42, .74, 1] # behind the cockpit the cloth is stretched flat from stringer to stringer
def hring(z, g=0.0):
    a = hull.edge(z); L = lines(z); fl = .94 * step01(1.70, 2.15, z); fs = max(fl, .85 * step01(-.55, -.10, z)); d = .0022 * step01(-.50, -.40, z) * (1 - .45 * step01(2.6, 4.1, z)); h = []
    for u in UP: v = d * step01(2.90, 3.05, z) * 4 * (u / .6) * (1 - u / .6) if u < .6 else d * step01(1.90, 2.2, z) * 6.25 * 4 * (u - .6) * (1 - u) / 1.0; i = max(j for j in range(3) if FOLDS[j] <= u); h.append((lerp(a, L[0], u), v, lerp(a, L[0], FOLDS[i]), lerp(a, L[0], FOLDS[i + 1]), (u - FOLDS[i]) / (FOLDS[i + 1] - FOLDS[i]), fl))
    for j_, (p, q) in enumerate(zip(L, L[1:])): h += [(lerp(p, q, t), d * 4 * t * (1 - t), p, q, t, fs if j_ < 2 else fl) for t in (.09, .35, .65, .91, 1)]
    c = .019 * step01(.70, 1.05, z) * (1 - step01(1.24, 1.55, z)); r = [mix(hull.point(z, p, g - s + c * math.exp(-((hull.point(z, p)[1] + .475) / .050) ** 2) * (p > 1.6)), mix(hull.point(z, a_, g - s), hull.point(z, b_, g - s), t_), f_) for p, s, a_, b_, t_, f_ in h]; # c: room for the corner of the floor
    return r + [(-x, y, z_) for x, y, z_ in r[-2::-1]]
Z_ = [z for z in hull.stations(.08) if z > ZE + .02]; i0 = [i for i, z in enumerate(Z_) if abs(z - R1.z0) < 1e-6][0]; i1 = [i for i, z in enumerate(Z_) if abs(z - R2.z1) < 1e-6][0]; Z_[0:0] = [ZE - .012]
w('# hull', *[sheet3([hring(z)[:-1] if cl_ else hring(z) for z in q], 60, cr_, cl_, c_) for q, cl_, c_, cr_ in ((Z_[:i0 + 2], True, 0, .35), (Z_[i0 + 1:i1 + 2], False, 0, .35), (Z_[i1 + 1:], True, 2, .972))])
def disc_h(z, y, prof, mat, s, seg=24): a = s * phi(z, y); disc(hull.point(z, a), normal(hull, z, a), prof, mat, seg)
disc((0, hull.at(-.80)[1], -.80), up((0, 0, -.80)), [(.054, -.004), (.053, .0012), (.041, .0020), (.040, .0060), (.0375, .0065), (.0375, .0120), (.0365, .0200), (.031, .0225), (.012, .0232)], 85, 32); w(pipe([(0, hull.at(-.80)[1] + dy_, -.80 + dz_) for dy_, dz_ in ((.0225, -.028), (.0260, 0), (.0225, .028))], [.0035, .0045, .0035], 85, 8)) # filler of the tank
for s in (-1, 1): disc_h(3.46, .035, [(.050, -.002), (.0495, .0014), (.047, .0020)], 60, s); [disc_h(3.46 + .040 * math.cos(a), .035 + .040 * math.sin(a), [(.0042, .0012), (.004, .0026), (.002, .0030)], 85, s, 6) for a in (.8, 2.4, 3.9, 5.5)]
w('# doors of the cockpits, hinged below, open downwards'); w('both')
for o in (R1, R2):
    zd = [lerp(o.z0 + .035, o.z1 - .012, i / 12) for i in range(13)]; YD = .085; E_ = lambda z, k, g: (lambda a, b: hull.point(z, lerp(a, b, k), g))(hull.edge(z), phi(z, YD)); K_ = (.10, .11, .35, .65, .95, .96)
    w(sheet3([[E_(z, k, -.001 if i in (0, 5) or z_ in (0, 14) else .0024) for i, k in enumerate(K_)] for z_, z in enumerate([zd[0], zd[0] + .002] + zd[1:-1] + [zd[-1] - .002, zd[-1]])], 60, .8))
    w(pipe([add(hull.point(z, phi(z, YD), .0022), (0, 0, 0)) for z in zd], .0034, 60, 8)); [disc(hull.point(z, phi(z, .118)), normal(hull, z, phi(z, .118)), [(.0052, .001), (.0050, .0040), (.0030, .0050)], 85, 8) for z in (zd[1], zd[-2])]
w('end')
ZV = -.62; q = (side(ZV, .0) + .060, .0, ZV); kit(K.lathe, 82, [(.0, .020), (-.050, .0225), (-.066, .0240), (-.0685, .0225), (-.066, .0205), (-.030, .0115), (0, .0095), (.050, .0140), (.105, .0195), (.1062, .0205), (.105, .0212), (.045, .0172), (0, .020)], 24, at=q, crease=.5) # venturi of the turn indicator
for z in (-.030, .030): bar(82, (q[0] - .012, q[1], q[2] + z), (side(q[2] + z, .0) - .004, .0, q[2] + z), .022, .004, .034, .004, (0, 1, 0))
w(pipe([(q[0] - .012, -.012, ZV), (q[0] - .035, -.024, ZV + .002), (side(ZV + .01, -.03) - .004, -.030, ZV + .01)], .0042, 83, 8))
w('# step and handle on the left', pipe(curve([(-.255, -.478, .983), (-.325, -.585, .990), (-.352, -.655, 1.000), (-.356, -.668, 1.030), (-.356, -.668, 1.090), (-.352, -.655, 1.120), (-.325, -.585, 1.130), (-.255, -.478, 1.137)], 4), .0095, 82, 12), pipe([(-.356, -.668, 1.010), (-.356, -.668, 1.014), (-.356, -.668, 1.106), (-.356, -.668, 1.110)], [.0100, .0135, .0135, .0100], 83, 14))
hx = lambda z, g: (lambda a: add(hull.point(z, a), mul(normal(hull, z, a), g)))(-phi(z, .245)); w(pipe(curve([hx(1.735, -.006), hx(1.738, .018), hx(1.752, .032), hx(1.80, .036), hx(1.848, .032), hx(1.862, .018), hx(1.865, -.006)], 4), .0065, 82, 10))
for z in (1.735, 1.865): a = -phi(z, .245); disc(hull.point(z, a), normal(hull, z, a), [(.017, -.001), (.0165, .0018), (.010, .0028), (.007, .006)], 82, 16)
# ---------------------------------------------------------------- wings and tail: sections with a round front edge, cloth sunk in between the ribs
RIB, SINK = .278, .0042
def naca(t, x): return 5 * t * (.2969 * math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4)
def cam(m, x): return (m / .16 * (.8 * x - x * x) if x < .4 else m / .36 * (.2 + .8 * x - x * x)) if m else 0
def sag(x, s, k=1): return SINK * k * (1 - math.cos(2 * math.pi * x / RIB)) / 2 * step01(.05, .22, s) * (1 - .55 * step01(.80, 1, s))
def pt(S, s, d, upright, g=0.0): # point of a section: S = across, height, front edge, chord, thickness, camber; d +1 above, -1 below
    x, y, z, c, t, m = S[:6]; sk = (S[6] if len(S) > 6 else 1); h = (cam(m, s) + d * max(naca(t, s), .0013)) * c + d * (g - min(sag(x, s, sk), naca(t, s) * c * .35)); return (y + h, x, z + s * c) if upright else (x, y + h, z + s * c)
def skin(secs, s1, mat, upright=0, n=17, wall=.0, caps=3): # from the front edge to s1 (share of the chord, one number or one per section)
    R = []; W_ = []
    for i, S in enumerate(secs):
        e = s1[i] if isinstance(s1, list) else s1; q = [e * (j / n) ** 2.05 for j in range(n + 1)]; R.append([pt(S, s, 1, upright) for s in q[::-1]] + [pt(S, s, -1, upright) for s in q[1:]])
        v = e - (0 if wall is None else wall[i] if isinstance(wall, list) else wall); a, b = pt(S, v, 1, upright), pt(S, v, -1, upright); W_.append([mix(a, b, k) for k in (.02, .5, .98)])
    w(sheet3(R, mat, .5, wall is None, caps)); wall is not None and w(sheet3(W_, 86, .5))
def flapskin(secs, nose, mat, upright=0, n=9, end=lambda S: 1): # movable surface: nose(S) gives the points of the round front
    R = []
    for S in secs: a, F_, b = nose(S); e = end(S); R.append([pt(S, a + (e - a) * (1 - j / n) ** 1.1, 1, upright) for j in range(n)] + F_ + [pt(S, b + (e - b) * (j / n) ** 1.1, -1, upright) for j in range(1, n + 1)])
    w(sheet3(R, mat, .5, True, 3))
def across(a, b, st=RIB / 4): # stations between a and b, on the ribs and between them
    return [a] + [k * st for k in range(int(a / st), int(b / st) + 2) if a + .012 < k * st < b - .012] + [b]
UW = lambda x: (x, yu(x), zu(x), CH, .11, .03); LW = lambda x: (x, yl(x), zl(x), CH, .11, .03)
def tipsec(F): # rounded tip, 13 sections
    o = []
    for j in range(13):
        u = math.sin(math.pi / 2 * j / 12); x = 3.36 + .343 * u; k = min(1 - max(1 - u ** 2.2, 0) ** .42, .955); _, y, z, *_r = F(x); o.append((x, y, z + k * CH * .42, CH * (1 - k), .11 * (1 - k * .55), .03 * (1 - k), 1 - k))
    return o
def wpt(F, x, s, d, g=0.0): return pt(F(x), s, d, 0, g)
def aileron(F): # the slit runs slanting and ends at the wall in the wing, or the sun would shine through; the front edge is round, the hinge is above
    def nose(S): a, b = pt(S, .769, 1, 0), pt(S, .784, -1, 0); m = (a[0], (a[1] + b[1]) / 2, S[2] + .7420 * S[3]); return .769, [mix(mix(a, m, t), mix(m, b, t), t) for t in (.08, .2, .38, .56, .74, .9)], .784
    flapskin([F(x) for x in across(1.708, 3.352)], nose, 60)
def tipat(F, x): u = clamp((x - 3.36) / .343, 0, 1); _, y, z, *_r = F(x); k = min(1 - max(1 - u ** 2.2, 0) ** .42, .955); return (x, y, z + k * CH * .42, CH * (1 - k), .11 * (1 - k * .55), .03 * (1 - k), 1 - k)
def hole(S_, cx, cz, hx, hz, slant=0): # hole for the hand through a wing: S_(x) section, middle, half length and half width
    n = 28; o = [(cx + hx * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), cz + hz * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) + slant * hx * math.cos(a)) for a in [2 * math.pi * i / n for i in range(n)]]; m = 14; y0 = S_(cx)[1]
    for i in range(m): x0, x1 = cx - hx + 2 * hx * i / m, cx - hx + 2 * hx * (i + 1) / m; c_ = min(abs(x0 - cx), abs(x1 - cx)) / hx; q = hz * max(1 - c_ ** 2.5, 0) ** .4; z_ = cz + slant * ((x0 + x1) / 2 - cx); w('cut ' + nums(min(x0, x1) - 1e-4, max(x0, x1) + 1e-4, y0 - .12, y0 + .12, z_ - q, z_ + q))
    def P(x, z, d, g): S = S_(x); return pt(S, clamp((z - S[2]) / S[3], .01, .985), d, 0, g)
    def ring(d, e, g): return [P(cx + (x - cx) * (1 + e / hx), cz + (z - cz) * (1 + e / hz), d, g) for x, z in o]
    w(sheet3([ring(1, .0075, .0002), ring(1, .0055, .0024), ring(1, .0005, .0030), ring(1, -.0030, -.0020), ring(-1, -.0030, -.0020), ring(-1, .0005, .0030), ring(-1, .0055, .0024), ring(-1, .0075, .0002)], 60, .4, True))
def middle(x): c_ = CH * lerp(.775, 1, (lambda t: t * t * (3 - 2 * t))(clamp((abs(x) - .10) / (XJ - .10), 0, 1))); return (x, YU, U0, c_, .11 * CH / c_, .03 * CH / c_)
w('# wings, the centre section with its cut-out and the two holes to hold on'); xm = [XJ * i / 14 for i in range(15)]
skin([middle(x) for x in [-x for x in xm[:0:-1]] + xm], 1, 60, wall=None, n=22)
for s in (-1, 1): hole(middle, s * .385, U0 + .845 * middle(.385)[3], .075, .026, s * .25)
def seal(S, x, b=.010): # strip of rubber over the joint of two wing sections
    q = [(1 - j / 16) ** 2.05 for j in range(17)]; r = lambda x_, g: [pt((x_,) + S[1:], s, 1, 0, g) for s in q] + [pt((x_,) + S[1:], s, -1, 0, g) for s in q[-2::-1]]; w(sheet3([r(x - b, -.001), r(x - b * .7, .0022), r(x + b * .7, .0022), r(x + b, -.001)], 83, .5))
w('both'); seal(UW(XJ), XJ); seal(LW(.436), .436)
for F, x0 in ((UW, XJ), (LW, .355)): skin([F(x) for x in across(x0, 1.70)], 1, 60, wall=None); skin([F(x) for x in across(1.70, 3.36)], .7600, 60, wall=.003); skin(tipsec(F), 1, 60, wall=None)
for F in (UW, LW): # brackets of the ailerons
    for x in (1.946, 2.502, 3.058): a, b = wpt(F, x, .735, -1, -.004), wpt(F, x, .800, -1, -.004); bar(82, add(a, (0, -.006, 0)), add(b, (0, -.006, 0)), .0050, .016, .0050, .012); w(pipe([add(b, (-.009, -.007, -.006)), add(b, (.009, -.007, -.006))], .0045, 85, 8))
R_ = []; W0 = lambda s, d: wpt(LW, .43, s, d) # fillet between the lower wing and the hull
for s, d in [((1 - j / 17) ** 2.05, 1) for j in range(18)] + [((j / 17) ** 2.05, -1) for j in range(1, 18)]:
    p = W0(s, d); a, b = W0(min(s + .004, 1), d), W0(max(s - .004, 0), d); n = norm((0, (a[2] - b[2]) * d, -(a[1] - b[1]) * d)) if s > 0 else (0, .1, -1); p2 = wpt(LW, .372, s, d); q = add(p2, mul(n, .040 * (1 - .8 * step01(.80, 1, s)))); h = side(q[2], q[1]) - .0024; h2 = max(side(p2[2], p2[1]), .356); c_ = (h2 + .0005, p2[1] + n[1] * .002, p2[2] + n[2] * .002); R_.append([mix(mix((p[0], p[1] + n[1] * .0008, p[2]), c_, t), mix(c_, (h, q[1], q[2]), t), t) for t in (0, .15, .32, .5, .68, .85, 1)] + [(.345, (W0(s, 1)[1] + W0(s, -1)[1]) / 2, p[2] + .03 * (1 - s))]) # the last point lies in the wing: it tells the game which side is out
w(sheet3(R_, 60, .4, True)); w(sheet3([[wpt(LW, x, s, 1, .0022 if 0 < i < 5 else -.001) for i, x in enumerate((.445, .4465, .52, .58, .6285, .630))] for s in [.10 + .80 * j / 12 for j in range(13)]], 83, .6)) # and the strip to step on
w('end')
# struts between the wings: section of a drop, forks at the ends
def drop(a, b, c, t, mat, ends=(.05, .05), n=11, foot=.55): # c: depth, t: thickness
    d = norm(sub(b, a)); s = norm(cross(d, (0, 0, 1))); u = cross(s, d); u = u if u[2] > 0 else mul(u, -1); L = math.dist(a, b); R = []
    T_ = [(t, lerp(foot, 1, step01(0, 1, t))) for t in (0, .12, .28, .45, .62, .8, 1)]
    for l, k in [(ends[0] * 2 * t, k) for t, k in T_] + [(L * q, 1) for q in (.25, .42, .58, .75)] + [(L - ends[1] * 2 * t, k) for t, k in T_[::-1]]:
        p = add(a, mul(d, l)); q = [((1 - math.cos(math.pi * j / n)) / 2) for j in range(n + 1)]; h = lambda v: max(naca(.5, v) * t * 2, t * .05); kc = 1 if k > .9 else lerp(k, 1, .25)
        R.append([add(p, add(mul(u, (v - .38) * c * kc), mul(s, h(v) * k))) for v in q] + [add(p, add(mul(u, (v - .38) * c * kc), mul(s, -h(v) * k))) for v in q[::-1]])
    w(sheet3(R, mat, .4, True, 3)); return d, s, u
def fork(p, q, r=.011): # lug from the strut end p into the surface behind q, with its bolt
    d = norm(sub(q, p)); s = norm(cross(d, (0, 0, 1))); bar(85, add(p, mul(d, -.020)), add(q, mul(d, .012)), .006, .030, up=(0, 0, 1)); m = mix(p, q, .45); w(pipe([add(m, mul(s, -.014)), add(m, mul(s, -.013)), add(m, mul(s, .013)), add(m, mul(s, .014))], [.0045, .0065, .0065, .0045], 85, 8))
def plate(F, x, s, d): p = wpt(F, x, s, d); disc(p, (0, d, 0), [(.036, -.003), (.0355, .0014), (.033, .0022), (.012, .0026)], 60, 22, 1.5)
TURN = lambda l: [(0, .0034), (.004, .0062), (.022, .0062), (.024, .0040), (.034, .0040), (.036, .0070), (.044, .0074), (.050, .0060), (.070, .0060), (.076, .0074), (.084, .0070), (.086, .0040), (.110, .0036)]
def tie(a, b, turn=1): # streamlined wire with eyes, a turnbuckle at the lower end
    d = norm(sub(b, a)); w(pipe([add(a, mul(d, .02)), mix(a, b, .5), sub(b, mul(d, .02))], .0042, 4, 10, 1.35))
    for p, s, on in ((a, 1, turn), (b, -1, 0)): w(pipe([add(p, mul(d, s * l)) for l, r in (TURN(0) if on else TURN(0)[:4] + [(.05, .0042)])], [r for l, r in (TURN(0) if on else TURN(0)[:4] + [(.05, .0042)])], 85, 10))
def lug(p, q): bar(85, q, add(p, mul(norm(sub(p, q)), .008)), .005, .026, .005, .016, (0, 0, 1))
def boot(p, d, l, a, b, a1, b1, tie_=1): # cuff of leather from the surface at p along d, half axes along the wing (a) and across (b)
    d = norm(d); u = norm(sub((0, 0, 1), mul(d, d[2]))); s = cross(d, u); R = []
    for t, k in ((-.10, 1.10), (0, 1.16), (.06, 1.12), (.16, .86), (.30, .58), (.46, .34), (.62, .16), (.80, .06), (.92, .02), (1, 0)):
        x, y = lerp(a1, a, k), lerp(b1, b, k); R.append([add(add(p, mul(d, t * l)), add(mul(u, x * math.cos(q) * (1 + .035 * math.sin(3 * q + 9 * t))), mul(s, y * math.sin(q) * (1 + .05 * math.sin(4 * q + 7 * t))))) for q in [2 * math.pi * i / 18 for i in range(18)]])
    w(sheet3(R, 64, .3, True, 2))
    if tie_: w(pipe([add(p, mul(d, l * .86 + h)) for h in (-.003, -.0015, .0015, .003)], [b1 + .001, b1 + .003, b1 + .003, b1 + .001], 51, 14, a1 / b1))
w('# struts and wires'); w('both')
SF, SR = .125, .585; ST_ = {}
for s in (SF, SR): # two plain struts, both ends in cuffs
    a, b = wpt(LW, X, s, 1), wpt(UW, X, s, -1); d = norm(sub(b, a)); ST_[s] = (a, b); drop(add(a, mul(d, .010)), sub(b, mul(d, .010)), .070, .040, 60, (.02, .02), 11, .9); boot(a, d, .125, .056, .034, .0375, .0225); boot(b, mul(d, -1), .125, .056, .034, .0375, .0225); plate(LW, X, s, 1); plate(UW, X, s, -1)
def wire(a, b, ba=0, bb=0, r=.0042): # with eye and turnbuckle where it is not hidden in a cuff
    d = norm(sub(b, a)); w(pipe([add(a, mul(d, .02)), mix(a, b, .5), sub(b, mul(d, .02))], r, 4, 10, 1.35))
    for p, s, on in ((a, 1, ba), (b, -1, bb)):
        if on == 2: boot(p, mul(d, s), .150, .050, .022, .0095, .0085, 0)
        elif on < 2: T_ = TURN(0) if on else TURN(0)[:4] + [(.05, .0042)]; w(pipe([add(p, mul(d, s * l)) for l, q in T_], [q for l, q in T_], 85, 10))
p0 = (.405, wpt(LW, .405, .115, 1)[1] + .012, zl(.405) + .115 * CH); LO, UPP = [], []
for i, s in enumerate((SF, SR)): # lifting wires: from one fitting at the root of the lower wing to the tops of both struts
    p = add(p0, (0, 0, .020 * i)); q = wpt(UW, X - .085, s, -1, .004); wire(p, q, 1, 2); lug(p, (.350, p[1] - .014, p[2])); LO.append((p, q))
for i, (c_, e) in enumerate(((cu[0], .030), (cu[1], .030))): # landing wires: from the centre section to the foot of the front strut
    p = add(c_, (.036, .004, e)); q = wpt(LW, X - .085, SF + .035 * i, 1, .004); wire(q, p, 2, 0); lug(p, add(p, (-.002, .022, 0))); UPP.append((p, q))
def nearest(A, B): # points where two straight wires pass each other
    (p, a), (q, b) = A, B; u, v, r = sub(a, p), sub(b, q), sub(p, q); dot = lambda x, y: sum(i * j for i, j in zip(x, y)); A_, B_, C_, D_, E2 = dot(u, u), dot(u, v), dot(v, v), dot(u, r), dot(v, r); den = A_ * C_ - B_ * B_; return mix(p, a, (B_ * E2 - C_ * D_) / den), mix(q, b, (A_ * E2 - B_ * D_) / den)
c1, c2 = (mix(*nearest(LO[i], UPP[i]), .5) for i in (0, 1)); d = norm(sub(c2, c1)); L_ = math.dist(c1, c2); u = norm(cross(d, (0, 1, 0))) # one long stick of ash holds the four wires where they cross
w(sheet3([[add(add(c1, mul(d, l)), add(mul(u, x * k), mul(cross(d, u), y * k))) for x, y in ((.007, .013), (-.007, .013), (-.010, 0), (-.007, -.013), (.007, -.013), (.010, 0))] for l, k in ((-.115, .25), (-.10, .6), (-.05, .95), (L_ * .5, 1), (L_ + .05, .95), (L_ + .10, .6), (L_ + .115, .25))], 63, .5, True, 3))
for i in (0, 1): [w(pipe([add(p, mul(d, -.010)), add(p, mul(d, .010))], .0065, 85, 8)) for p in nearest(LO[i], UPP[i])]
(a, b), (a2, b2) = ST_[SF], ST_[SR]; q = lambda p, dy, dz: add(p, (-.004, dy, dz)); X1, X2 = (q(a, .050, .050), q(b2, -.050, -.050)), (q(b, -.050, .050), q(a2, .050, -.050)); wire(*X1, 0, 0, .0036); wire(*X2, 0, 0, .0036) # crossed wires between the struts, a disc where they meet
m = mix(*nearest(X1, X2), .5); disc(add(m, (.004, 0, 0)), (1, 0, 0), [(.026, -.0095), (.027, -.0075), (.027, -.0005), (.026, .0015)], 63, 20); w('end'); w('# wing roots of the cabane'); w('both')
feet = [(side(-.890, -.045) - .010, -.045, -.890), (side(-.315, .115) - .006, .115, -.315)] # cabane: from the rear edge of the cowling back to the front spar, from the upper tube of the frame to both spars
for p, q in ((feet[0], cu[0]), (feet[1], cu[0]), (feet[1], cu[1])):
    d = norm(sub(q, p)); q = add(q, (0, 0, .028 if p is feet[1] and q is cu[0] else -.012)); drop(p, q, .058, .036, 60, (.02, .02), 9, .85); w(pipe([add(q, mul(d, -.020)), add(q, mul(d, -.016)), add(q, mul(d, .010)), add(q, mul(d, .022))], [.0115, .0150, .0150, .011], 85, 12)); disc(add(q, add(mul(d, -.004), (.016, 0, 0))), (1, 0, 0), [(.0075, -.002), (.0075, .0035), (.004, .005)], 85, 6)
for p in feet: a_ = phi(p[2], p[1]); disc(hull.point(p[2], a_), normal(hull, p[2], a_), [(.050, -.002), (.0495, .0012), (.046, .0020), (.020, .0026)], 60, 22)
for c_ in cu: disc(add(c_, (.0, .008, .008)), (0, -1, 0), [(.052, -.004), (.0515, .0012), (.048, .0020), (.020, .0024)], 60, 22)
x = 3.60; z = zu(x) + .24; kit(K.lathe, '12/13', [(-.030, .004), (-.026, .010), (-.014, .0155), (.004, .017), (.022, .0165)], 18, at=(3.690, yu(3.68) + .004, z)); kit(K.lathe, 85, [(.020, .0172), (.028, .0170), (.055, .011), (.072, .002)], 18, at=(3.690, yu(3.68) + .004, z)) # lights at the tips
w('end')
a, b = [mix(wpt(LW, X, SF, 1), wpt(UW, X, SF, -1), k) for k in (.60, .12)]; m = lambda p: (-p[0], p[1], p[2] - .030); q = m(a); w('# pitot tube on the left front strut', pipe([add(q, (0, 0, .01)), add(q, (0, 0, -.05)), add(q, (0, .0, -.16))], .0075, 82, 12), pipe([add(q, (0, 0, -.158)), add(q, (0, 0, -.235)), add(q, (0, 0, -.250))], [.0050, .0050, .0036], 85, 12), pipe([add(q, (0, .022, -.03)), add(q, (0, .022, -.135)), add(q, (0, .022, -.142))], [.0042, .0042, .002], 85, 10), pipe([add(q, (0, -.004, .002)), m(b)], .0032, 85, 6))
bar(82, add(q, (0, .028, -.02)), add(q, (0, -.012, -.02)), .012, .010, up=(0, 0, 1))
# ---------------------------------------------------------------- tail, elevator cut back for the rudder; the hinges lie where [move] turns the surfaces
ZH = (lambda q: q[1] + .54 * q[2])(hs(1.2)) # the axis of the elevator is straight and goes through its hinge line at x = 1.2
def round_(u, e): return max(1 - clamp(u, 0, 1) ** e, 0) ** .5
def tsec(x): # tailplane: almost straight front edge, large round ends
    x = abs(x); y = hs(0)[0]; k = max(round_((x - .52) / .825, 2.5), .05); a, b = ZH - (ZH - lerp(3.50, 3.525, x / 1.34)) * k, ZH + .485 * max(round_((x - .60) / .745, 2.6), .05); return (x, y, a, b - a, .07 * lerp(1.25, 1, k), 0, k), (ZH - a) / (b - a)
ZR = 4.07; FINL = [(.05, 3.500), (.26, 3.515), (.50, 3.530), (.71, 3.562), (.86, 3.632), (.96, 3.725), (1.02, 3.835), (1.05, 3.955), (1.058, 4.045)]; RUDT = [(-.176, 4.170), (-.168, 4.290), (-.144, 4.400), (-.100, 4.495), (-.030, 4.580), (.050, 4.628), (.120, 4.650), (.200, 4.660), (.365, 4.632), (.560, 4.578), (.766, 4.497), (.900, 4.415), (.985, 4.320), (1.035, 4.215), (1.058, 4.095)]
def fsec(y): # fin and rudder: height, front and rear edge as measured, the hinge stands upright
    a = smooth_table(FINL, clamp(y, FINL[0][0], FINL[-1][0]))[0]; b = smooth_table(RUDT, y)[0]; return (y, 0, a, b - a, .062, 0, 1), (ZR - a) / (b - a)
def half(S, h): return max(naca(S[4], h) * S[3], .004)
def tailskins(sec, xs, mat, upright): q = [sec(x) for x in xs]; skin([S for S, h in q], [h - .013 / S[3] for S, h in q], mat, upright, wall=[max(half(S, h) - .007, .002) / S[3] for S, h in q])
def tailflap(sec, xs, mat, upright, end=lambda S: 1):
    q = [sec(x) for x in xs]; H_ = {S: h for S, h in q}
    def nose(S): h = H_[S]; r = half(S, h) - .0010; z = S[2] + h * S[3]; return h + .004 / S[3], [(lambda u, v: (S[1] + v, S[0], z + u) if upright else (S[0], S[1] + v, z + u))(-r * math.sin(a), r * math.cos(a)) for a in [math.pi * k / 9 for k in range(10)]], h + .004 / S[3]
    flapskin([S for S, h in q], nose, mat, upright, 8, end)
ends = lambda a, b, n=10: [lerp(a, b, math.sin(math.pi / 2 * j / n)) for j in range(1, n + 1)]
w('# tail'); xt = across(0, .95) + ends(.95, 1.343, 14); tailskins(tsec, [-x for x in xt[:0:-1]] + xt, 60, 0); yt = [.05] + [k * RIB / 4 for k in range(1, 12) if .06 < k * RIB / 4 < .79] + [.80] + ends(.80, 1.057, 12); tailskins(fsec, yt, 60, 1)
w('both'); a = (.021, .660, ZR - .030); b = (.660, .080 + .030, ZH - .035); wire(b, a, 1, 0, .0034); disc((.0185, *a[1:]), (1, 0, 0), [(.013, 0), (.012, .003), (.005, .007)], 85, 10); disc((b[0], .080 + .020, b[2]), (0, 1, 0), [(.016, -.004), (.015, .003), (.006, .010)], 85, 10) # one wire above and one below on each side
a = (.022, -.140, ZR - .055); b = (.660, .080 - .030, ZH - .035); wire(a, b, 1, 0, .0034); disc((.0150, *a[1:]), (1, 0, 0), [(.016, 0), (.015, .004), (.006, .009)], 85, 10); disc((b[0], .080 - .020, b[2]), (0, -1, 0), [(.016, -.004), (.015, .003), (.006, .010)], 85, 10)
for x in (.20, .66, 1.08): S, h = tsec(x); z = S[2] + h * S[3]; bar(82, (x, S[1], z - .055), (x, S[1], z + .006), .006, .018, .006, .014); w(pipe([(x - .010, S[1], z), (x + .010, S[1], z)], .007, 85, 8)) # hinges
w('end')
for y in (-.11, .17, .56, .96): S, h = fsec(y); z = S[2] + h * S[3]; bar(82, (0, y, z - .055), (0, y, z + .006), .018, .006, .014, .006); w(pipe([(0, y - .010, z), (0, y + .010, z)], .007, 85, 8))
SHAPE_BODY = out; out = []
# ---------------------------------------------------------------- moving parts, put in by shape_bu131.py
for F, n in ((UW, 'au'), (LW, 'al')): w('part %s%%' % n); aileron(F)
for n, u, l in (('ailf', -.090, -.090), ('ailw', .062, .062)): # two cables join the ailerons, one in front of the hinges and one behind them
    w('part %s%%' % n); a, b = wpt(LW, 2.65, .77 + l / CH, 1, -.004), wpt(UW, 2.65, .77 + u / CH, -1, -.004); wire(a, b, 1, 0, .0022)
AIL = out; out = []; w('both'); tailflap(tsec, [.055, .095, .135, .175, .22, .27, .33, .39, .44] + across(.46, .95) + ends(.95, 1.343, 14), 60, 0, lambda S: min(1, (ZH + .05 + (S[0] - .055) * 1.15 - S[2]) / S[3])); R_ = [(x, (lambda S: S[2] + S[3])(tsec(x)[0])) for x in (.47, .55, .63, .71, .79, .86)]; w(sheet3([[(x, .080 + y, z + dz) for y, dz in ((.0022, -.022), (.0014, .042), (-.0014, .042), (-.0022, -.022))] for x, z in R_], 2, .9, True, 3)) # trim tab, set on the ground
w('end', pipe([(-.06, .080, ZH), (.06, .080, ZH)], .012, 82, 14)); ELEV = out; out = []
tailflap(fsec, [-.176, -.173, -.166, -.153, -.133, -.108, -.075, -.035, .015] + yt[1:], 2, 1); S, h = fsec(.86); z = S[2] + S[3]; w(pipe([(0, .860, z - .012), (0, .860, z + .006)], .0085, 82, 14)); kit(K.lathe, 14, [(0, .0095), (.010, .0100), (.020, .0080), (.026, .0040), (.0272, .001)], 16, at=(0, .860, z + .005)); RUD = out; out = []
# ---------------------------------------------------------------- propeller of glued wood, front edge and tip in brass, spinner on its plate
ZP, RP = -1.90, .98
def blade(q): # q 0 ... 1 from the root to the tip: radius, chord, thickness, angle, share of the profile
    fr = q if q < .86 else .86 + .14 * math.sin((q - .86) / .14 * math.pi / 2); r = lerp(.055, RP, fr); e = clamp((fr - .915) / .085, 0, 1); rd = math.sqrt(max(1 - e ** 2.4, .012)); c = (.098 + .058 * step01(.10, .46, fr) - .044 * step01(.55, 1, fr)) * rd; t = (.070 - .044 * step01(.04, .40, fr) - .0165 * step01(.40, 1, fr)) * (.35 + .65 * rd); return r, c, t, math.atan2(1.35, 2 * math.pi * r) + .05, step01(.10, .36, fr)
def bpt(B, x, d, g=0.0): # x -1 back edge ... 1 front edge, d +1 front
    r, c, t, a, bl = B; h = math.sqrt(max(1 - x * x, 0)); y = d * lerp(h * .5, h * (.86 + .22 * x) * .72 if d > 0 else h ** .6 * .16, bl) * t + d * g * min(1, h * 3); X_ = x * c / 2 + (g if x > .97 else 0); return (X_ * math.cos(a) - y * math.sin(a), r, ZP - X_ * math.sin(a) - y * math.cos(a))
turnz = lambda p, b: (p[0] * b, p[1] * b, p[2]); w('part prop')
for b in (1, -1):
    G = [-math.cos(math.pi * j / 12) for j in range(13)]; w(sheet3([[turnz(bpt(blade(q), x, 1), b) for x in G] + [turnz(bpt(blade(q), x, -1), b) for x in G[-2:0:-1]] for q in [i / 30 * .86 for i in range(31)] + [.86 + .14 * i / 12 for i in range(1, 13)]], 63, .5, True, 2)); R_ = []
    for i in range(27): q = .50 + .024 * i if i < 15 else .836 + .1634 * (i - 14) / 12; x0 = lerp(.80, .62, (q - .5) * 2) - .9 * step01(.93, .985, q); s = [1 - (1 - x0) * (1 - j / 6) ** 1.7 for j in range(7)]; R_.append([turnz(bpt(blade(q), x, 1, .0009), b) for x in s] + [turnz(bpt(blade(q), x, -1, .0009), b) for x in s[-2::-1]])
    w(sheet3(R_, 88, .4)); [disc(turnz(bpt(blade(q), .80, 1, .0009), b), (0, 0, -1), [(.0028, -.0004), (.0024, .0008), (.001, .0010)], 88, 6) for q in [.53 + .05 * i for i in range(9)]]
kit(K.lathe, 63, [(-1.848, .001), (-1.848, .070), (-1.852, .082), (-1.862, .087), (-1.900, .088), (-1.938, .087), (-1.948, .082), (-1.952, .070), (-1.952, .001)], 40, crease=.5) # round middle of the propeller between two flanges
kit(K.lathe, 85, [(-1.826, .046), (-1.826, .066), (-1.829, .072), (-1.846, .072), (-1.849, .070), (-1.849, .040)], 40, crease=.6); kit(K.lathe, 85, [(-1.951, .072), (-1.956, .0735), (-1.960, .072), (-1.960, .030)], 40, crease=.6)
kit(K.put, 'tube 85', [(0, .060, -1.958, .0068), (0, .060, -1.967, .0068), (0, .060, -1.9685, .0045)], seg=6, around=(8, 22)); kit(K.lathe, 2, [(-1.959, .0500), (-1.963, .0515)] + [(-1.963 - .100 * k, .0515 * (1 - k ** 2.1) ** .72) for k in (.08, .18, .30, .43, .56, .68, .79, .88, .95, .985)] + [(-2.063, .0006)], 36, crease=.3) # small cap in front
PROP = out; out = []
# ---------------------------------------------------------------- landing gear: leg with a spring strut in a fairing, rear strut, half axle to the middle
AX = (.78, -1.315, -.50); ax = lambda x, y=0, z=0: add(AX, (x, y, z)); w('both', 'part gear%'); r = .095
kit(K.lathe, 79, [(x * .070, r + .115 * y) for x, y in (lambda T: [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]])([(.74, .00), (.84, .06), (.95, .20), (1.0, .40), (.98, .60), (.89, .79), (.72, .92), (.48, .98), (.18, 1)])], 64, at=AX, axis='x', crease=.3)
kit(K.lathe, 78, [(.046, r + .003), (.057, r + .004), (.061, r - .001), (.059, r - .007), (.050, r - .011), (.049, r - .016), (.0535, .078), (.0560, .060), (.0585, .045), (.0610, .0400), (.0660, .0385), (.0740, .0350), (.0775, .0290), (.0790, .0180), (.0795, .001)], 36, at=AX, axis='x', crease=.45)
kit(K.lathe, 78, [(-.046, r + .003), (-.057, r + .004), (-.061, r - .001), (-.059, r - .008), (-.040, r - .014), (-.030, .079)], 36, at=AX, axis='x', crease=.45); kit(K.lathe, 85, [(-.030, .078), (-.062, .077), (-.066, .074), (-.067, .040), (-.075, .034), (-.085, .033), (-.085, .001)], 28, at=AX, axis='x', crease=.5) # brake drum
for k in range(6): a = k * math.pi / 3 + .3; c_ = add(AX, (.0550, .070 * math.cos(a), .070 * math.sin(a))); disc(c_, (1, 0, 0), [(.0058, 0), (.0056, .0045), (.0030, .0055)], 85, 6)
c_ = add(AX, (.0540, -.072, .010)); w(pipe([c_, add(c_, (.012, .004, 0))], .0035, 83, 6)) # valve
foot, head = ax(-.085, .015), (.385, -.440, -.255); d = norm(sub(head, foot)); at = lambda l: add(foot, mul(d, l)); Lg = math.dist(foot, head); sd = norm(cross(d, (0, 0, 1)))
w(pipe([ax(-.045), ax(-.048), ax(-.112), ax(-.115)], [.030, .034, .034, .030], 82, 20), pipe([at(-.012), at(.015), at(.040), at(.046)], [.024, .031, .030, .025], 82, 18), pipe([at(.040), at(.08), at(.14)], .0215, 80, 18))
B_ = [(.052, .026)] + [(.056 + .0070 * i, .0325 if i % 2 else .0275) for i in range(9)] + [(.120, .032)]; w(sheet3([[add(at(l), add(mul(sd, q * math.cos(a)), mul(cross(sd, d), q * math.sin(a)))) for a in [2 * math.pi * i / 20 for i in range(20)]] for l, q in B_], 83, .2, True)) # bellows
def fair(l): # section of the large sheet fairing: round front edge, both sides flat to the thin rear edge
    k = (l - .112) / (Lg - .112); z0, c, t = lerp(-.040, -.040, k), lerp(.150, .470, k), lerp(.062, .054, k); p = at(l); o = []
    for v in [((1 - math.cos(math.pi * j / 14)) / 2) for j in range(15)]: h = t / 2 * (math.sqrt(max(1 - (1 - v * c / .045) ** 2, 0)) if v * c < .045 else lerp(1, .06, (v * c - .045) / (c - .045))); o.append((v * c + z0, max(h, .0012)))
    return [add(p, add(mul(sd, h), (0, 0, z))) for z, h in o] + [add(p, add(mul(sd, -h), (0, 0, z))) for z, h in o[::-1]]
F_ = [.112 + (Lg - .112) * i / 8 for i in range(9)]; w(sheet3([fair(l) for l in F_], 60, .6, True, 3))
for k in (.30, .66): l = lerp(.112, Lg, k); R_ = fair(l); w(sheet3([[add(p, mul(d, e)) for p in [add(q, mul(sd, g if i < 15 else -g)) for i, q in enumerate(R_)]] for e, g in ((-.008, -.001), (-.005, .0016), (.005, .0016), (.008, -.001))], 60, .5, True)) # stiffening beads
ND_ = (0, -1.030, -.375); drop(ax(-.110, -.005), (.046, ND_[1] - .008, ND_[2] - .004), .050, .030, 60, (.04, .04)); w(pipe(curve([add(at(.03), (0, 0, .040)), add(at(.10), (0, 0, .115)), add(at(.115), mul(sd, -.034)), add(at(.40), mul(sd, -.035)), add(at(.62), mul(sd, -.035))], 4), .0045, 83, 7)); w('end') # half axle to the middle, hose of the brake
w('# frame of tubes in the middle', sheet3([[(x, ND_[1] + r_ * math.cos(a), ND_[2] + r_ * 1.25 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(20)]] for x, r_ in ((-.052, .014), (-.050, .021), (-.020, .025), (.020, .025), (.050, .021), (.052, .014))], 82, .4, True, 3), pipe([(0, ND_[1], ND_[2] - .042), (0, ND_[1], ND_[2] - .038), (0, ND_[1], ND_[2] + .038), (0, ND_[1], ND_[2] + .042)], [.006, .010, .010, .006], 85, 10))
drop((0, ND_[1] + .01, ND_[2] - .012), (0, -.545, -.440), .044, .028, 60, (.03, .03), 9)
for s in (-1, 1): a_ = math.pi - .62; ZP_ = -.190; p = hull.point(ZP_, a_); drop((s * .012, ND_[1], ND_[2] + .012), (s * (p[0] - .006), p[1] + .010, ZP_), .044, .028, 60, (.03, .03), 9); disc((s * p[0], p[1], p[2]), (lambda n_: (s * n_[0], n_[1], n_[2]))(normal(hull, ZP_, a_)), [(.034, -.004), (.033, .0014), (.020, .0024)], 60, 16)
GEAR = out; out = []; w('part tailw'); AX = (0, -.450, 3.71) # small wheel on a trailing fork, the post in a cuff of black leather
kit(K.lathe, 79, [(x * .0275, .045 + .040 * y) for x, y in (lambda T: [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]])([(.74, 0), (.92, .12), (1, .38), (.94, .66), (.72, .90), (.30, 1)])], 36, at=AX, axis='x', crease=.3)
for s in (-1, 1): kit(K.lathe, 78, [(s * .020, .046), (s * .024, .0465), (s * .0245, .042), (s * .016, .038), (s * .015, .022), (s * .021, .018), (s * .030, .016), (s * .030, .001)], 24, at=AX, axis='x', crease=.5)
for s in (-1, 1): w(pipe([(s * .029, *AX[1:]), (s * .046, *AX[1:]), (s * .049, *AX[1:])], [.0095, .0095, .006], 85, 10)); w(sheet3([[add(p, (s * x, 0, z)) for x, z in ((-.0035, -b), (.0035, -b * .8), (.0035, b * .8), (-.0035, b))] for p, b in (((s * .037, -.464, 3.714), .010), ((s * .037, -.450, 3.710), .016), ((s * .037, -.423, 3.676), .018), ((s * .035, -.391, 3.642), .019), ((s * .024, -.369, 3.622), .020), ((0, -.359, 3.612), .021))], 82, .5, True, 3))
w(pipe([(0, -.385, 3.612), (0, -.380, 3.612), (0, -.347, 3.611), (0, -.342, 3.611)], [.020, .026, .026, .021], 82, 18), pipe([(0, -.345, 3.611), (0, -.175, 3.607)], .0145, 82, 16)); w(sheet3([[(q * math.cos(a) * (1 + .05 * math.sin(3 * a + i)), y, 3.609 + q * 1.15 * math.sin(a) * (1 + .05 * math.sin(2 * a + 2 * i))) for a in [2 * math.pi * k / 20 for k in range(20)]] for i, (y, q) in enumerate(((-.357, .024), (-.350, .029), (-.332, .034), (-.314, .031), (-.296, .037), (-.276, .032), (-.256, .039), (-.236, .034), (-.205, .040)))], 83, .2, True, 3))
TAILW = out; out = SHAPE_BODY
