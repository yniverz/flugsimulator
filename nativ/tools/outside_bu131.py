# Outside of the Bücker, read by shape_bu131.py after interior_bu131.py (whose helpers it uses): cowling and engine, skin of the hull, wings, struts, wires, tail, propeller, landing gear.
# No drawing or photo was at hand. The outline comes from the tables in shape_bu131.py; which side the air inlet and the exhaust are on, the fittings and all small parts are drawn from what I know of a Bü 131 B.
import outside_kit as K
step01 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clamp((x - a) / (b - a), 0, 1))
def kit(f_, *a, **o): K.block('x'); K.CUR.clear(); f_(*a, **o); w(list(K.CUR)) # lines of a shape of outside_kit
def disc(p, n, prof, mat, seg=8, sx=1): # turned part standing on a surface: profile radius, height
    n = norm(n); u = norm(cross(n, (0, 1, 0) if abs(n[1]) < .8 else (0, 0, 1))); v = cross(n, u); w(sheet3([[add(p, add(mul(n, h), add(mul(u, r * sx * math.cos(a)), mul(v, r * math.sin(a))))) for a in [2 * math.pi * i / seg for i in range(seg)]] for r, h in prof], mat, .5, True, 2))
SCREW = [(.0052, -.0005), (.0050, .0009), (.0030, .0017)]
def bar(mat, a, b, wa, ta, wb=None, tb=None, up=(0, 1, 0)): kit(K.bar, mat, a, b, wa, ta, wb, tb, up)
# ---------------------------------------------------------------- cowling: round nose, joints as grooves
NOSE = Hull([(-1.815, .200, .186, -.350, -.03, 2.25, 2.45), (-1.70, .226, .208, -.408, -.03, 2.25, 2.55), (-1.60, .243, .225, -.443, -.03, 2.3, 2.7), (-1.45, .259, .240, -.479, -.035, 2.35, 2.8)] + [r for r in hull.rows if r[0] > -1.4]); ZN, RN, DN = -1.815, .062, .095
class Cowl: # section of NOSE, drawn in towards the front on a quarter of an ellipse
    def at(self, z): a, t, b, m, et, eb = NOSE.at(z); q = clamp((z - ZN) / DN, 0, 1); d = RN * (1 - math.sqrt(1 - (1 - q) ** 2)); return a - d, t - d, b + d, m, et, eb
    def point(self, z, ph, g=0.0):
        a, t, b, m, et, eb = self.at(z); s, c = math.sin(ph), math.cos(ph); e = 2 / (et if c > 0 else eb); return (math.copysign(abs(s) ** e, s) * (a + g), m + math.copysign(abs(c) ** e, c) * ((t - m if c > 0 else m - b) + g), z)
CW = Cowl()
def normal(H, z, ph): e = .004; n = norm(cross(sub(H.point(z + e, ph), H.point(z - e, ph)), sub(H.point(z, ph + e), H.point(z, ph - e)))); p = H.point(z, ph); return n if n[0] * p[0] + n[1] * (p[1] + .05) > 0 else mul(n, -1)
SEAM = [0, 74 * D, 137 * D]; SEAM += [-a for a in SEAM[1:]]; ZS1, ZE = -1.665, -.950
groove = lambda d: -.0032 if abs(d) < 1e-9 else 0
PH = sorted([(k / 72 * 2 * math.pi - math.pi, 0) for k in range(72) if min(abs(k / 72 * 2 * math.pi - math.pi - s) for s in SEAM) > .03] + [(s + o * .0022 / .28, 0 if o else 1) for s in SEAM for o in (-1.6, -1, 0, 1, 1.6)])
def cring(z, g=0.0, seams=1): return [CW.point(z, a, g - .0035 * k * seams) for a, k in PH]
zc = [ZN + DN * (1 - math.cos(math.pi / 2 * i / 9)) for i in range(10)]; zc = [z for z in zc if z < ZS1 - .01]; face = cring(ZN, 0, 0)
R_ = [[mix((0, -.06, ZN), p, k) for p in face] for k in (.45, .8)] + [cring(z, 0, 0) for z in zc] + [cring(ZS1 - .0025, 0, 0), cring(ZS1, -.0035, 0), cring(ZS1 + .0025)]; n_ = 15
R_ += [cring(lerp(ZS1 + .0025, ZE - .004, i / n_)) for i in range(1, n_ + 1)] + [cring(ZE, -.0004), cring(ZE, -.004)]
w('# outside: cowling', sheet3(R_, 60, .55, True, 1))
def front(x, y): # z of the nose at x, y
    lo, hi = ZN, -1.3
    def inside(z): a, t, b, m, et, eb = CW.at(z); return (abs(x) / a) ** (et if y > m else eb) + (abs(y - m) / (t - m if y > m else m - b)) ** (et if y > m else eb) <= 1
    if inside(lo): return lo
    for _ in range(40): q = (lo + hi) / 2; lo, hi = (lo, q) if inside(q) else (q, hi)
    return hi
def inlet(cx, cy, hw, hh, cr, tail): # opening in the nose with a rolled lip and its duct; tail: rows grow, z, shift in x
    st = 6
    for k in range(st): a = (k + .5) / st * math.pi / 2; dx, dy = hw + .004 - cr * (1 - math.cos(a)), hh + .004 - cr * (1 - math.sin(a)); w('cut ' + nums(cx - dx, cx + dx, cy - dy, cy + dy, -2, -1.62))
    q = K.rounded(2 * hw, 2 * hh, cr, 8); o = []
    for k, (a, b) in enumerate(zip(q, q[1:] + q[:1])): o += [(a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4) for i in range(4)] if k % 9 == 8 else [a]
    def ring(e, dz, z=None, sx=0): return [(cx + x * (hw + e) / hw + sx, cy + y * (hh + e) / hh, front(cx + x * (hw + e) / hw, cy + y * (hh + e) / hh) + dz if z is None else z) for x, y in o]
    L = [ring(e, d) for e, d in ((.020, .003), (.016, -.0032), (.010, -.0070), (.004, -.0076), (-.001, -.0045), (-.004, .003), (-.005, .016))]; n = len(o) // 2
    w(sheet3([r[:n + 1] for r in L], 2, .2), sheet3([r[n:] + r[:1] for r in L], 2, .2)); w(sheet3([ring(-.005, .016), ring(-.003, .035)] + [ring(e, 0, z, s) for e, z, s in tail], 83, .5, True, 2))
def cylinder(z, seg, fins): kit(K.lathe, 85, [p for k in range(fins) for p in ((-.118 + k * .0125, .046), (-.1172 + k * .0125, .064), (-.1150 + k * .0125, .064), (-.1142 + k * .0125, .046))], seg, at=(.012, -.215, z), axis='y', crease=.7)
w('# air inlet on the left, the hanging cylinders stand in its duct; small inlet for the generator on the right')
inlet(-.058, -.206, .088, .074, .038, [(.006, -1.70, 0), (.006, -1.35, .01), (.0, -1.12, .02)]); inlet(.092, -.208, .026, .026, .0255, [(.002, -1.70, 0), (0, -1.66, 0)])
cylinder(-1.615, 26, 13); cylinder(-1.465, 18, 13); w(pipe([(-.052, -.145, -1.690), (-.060, -.185, -1.672), (-.050, -.23, -1.665)], .0065, 83, 8), pipe([(-.140, -.262, -1.665), (-.03, -.268, -1.665), (.03, -.266, -1.665)], .0055, 88, 8))
kit(K.lathe, 86, [(ZN + .004, .118), (ZN - .0012, .117), (ZN - .0012, .001)], 40); kit(K.lathe, 85, [(ZN - .001, .072), (ZN - .012, .070), (ZN - .013, .050), (-1.86, .048)], 28)
for z, k in ((ZS1 - .016, 22), (ZE - .016, 26)):
    for i in range(k): a = (i + .5) / k * 2 * math.pi; min(abs((a - s + math.pi) % (2 * math.pi) - math.pi) for s in SEAM) > .05 and disc(CW.point(z, a), normal(CW, z, a), SCREW, 85, 8)
w(pipe([add(CW.point(z, 0), (0, .0006, 0)) for z in [lerp(ZS1 + .01, ZE - .01, i / 9) for i in range(10)]], .0030, 85, 6)) # hinge of the two upper flaps
for s in (-1, 1):
    for z in (-1.52, -1.31, -1.10): # latches of the flaps
        a = s * 74 * D; p, n = CW.point(z, a), normal(CW, z, a); t = norm(cross(n, (0, 0, s))); q = lambda u, h: add(p, add(mul(t, u), mul(n, h)))
        w(sheet3([[add(q(u, h if abs(b) < .009 else -.001), (0, 0, b)) for b in (-.010, -.008, .008, .010)] for u, h in ((-.024, .0005), (-.022, .0042), (-.004, .0052), (.010, .0066), (.022, .0050), (.024, .0010))], 85, .5)); disc(q(-.013, .0038), n, [(.0055, 0), (.0050, .0025), (.003, .0032)], 4, 10)
def louvre(z, a0, l, b, h): # pressed out of the sheet, open to the back
    r = .27; R = []; S_ = [-1, -.96, -.86, -.68, -.4, 0, .4, .68, .86, .96, 1]
    for u in S_: a = a0 + u * l / 2 / r; e = (1 - abs(u) ** 4) ** .5; n = normal(CW, z, a); R.append([add(CW.point(z + b * v, a), mul(n, h * k * e - .0004)) for v, k in ((0, 0), (.18, .10), (.45, .52), (.75, .90), (1, 1))])
    w(sheet3(R, 60, .3), sheet3([[mix(CW.point(z + b, a0 + u * l / 2 / r), r_[-1], k) for k in (0, .5, .93)] for u, r_ in zip(S_, R)], 86, .3))
for s in (-1, 1):
    for i in range(6): louvre(-1.43 + i * .066, s * 57 * D, .115, .034, .0095)
for i in range(7): louvre(-1.45 + i * .058, 97 * D, .100, .032, .0090)
w('# exhaust stubs of the four hanging cylinders on the right, in their collars')
for i in range(4):
    z = -1.52 + i * .155; a = 118 * D; p, n = CW.point(z, a), normal(CW, z, a); disc(p, n, [(.041, -.001), (.040, .0022), (.031, .0030), (.030, .0006), (.012, .0002)], 87, 24, 1.12); [disc(add(p, (0, c * .034 * -n[0], d * .034)), n, [(.0045, .002), (.0045, .0050), (.002, .0052)], 85, 6) for c, d in ((.7, .8), (-.7, .8), (.7, -.8), (-.7, -.8))]
    kit(K.pipe, 87, 86, [add(p, mul(n, -.03)), add(p, mul(n, .012)), add(add(p, mul(n, .042)), (0, -.010, .012)), add(add(p, mul(n, .060)), (0, -.034, .040)), add(add(p, mul(n, .066)), (0, -.056, .075))], .0215, .0022, 18, .08, 3)
w('# outlet of the cooling air below')
und = lambda x, z: (lambda q: q[3] - (q[3] - q[2]) * max(0, 1 - (abs(x) / q[0]) ** q[5]) ** (1 / q[5]))(CW.at(z)); X_ = (-.15, -.09, 0, .09, .15); za, zb = -1.115, -1.000
w('cut -.15 .15 -.7 -.40 %s %s' % (f(za), f(zb))); E_ = [(x, za) for x in X_] + [(x, zb) for x in X_[::-1]]; w(sheet3([[(x, und(x, z), z) for x, z in E_], [(x, -.40, z) for x, z in E_]], 86, .8, True, 2))
w(sheet3([[(x, und(x, za) - d * (1 if abs(x) < .14 else .25) - t, z) for x, t in [(x, 0) for x in X_] + [(x, .0025) for x in X_[::-1]]] for z, d in ((za - .012, 0), (za + .02, .008), (za + .05, .018), (za + .078, .026))], 2, .7, True, 3))
# ---------------------------------------------------------------- hull: sheet metal in front, behind it cloth that sinks in between the stringers
YS = (.035, -.055, -.150, -.245, -.335, -.425); ANG = {}
def lines(z): # angles of the stringers; behind the cockpit they run together towards the tail
    z = min(z, 1.74); k = round(z, 5)
    if k not in ANG: q = [phi(z, y) for y in (YL_, *YS)]; ANG[k] = q + [lerp(q[-1], math.pi, .52), math.pi]
    return ANG[k]
UP = [0, .10, .20, .31, .42, .52, .60, .66, .74, .84, .94, 1]
def hring(z, g=0.0):
    a = hull.edge(z); L = lines(z); d = .0030 * step01(-.50, -.40, z) * (1 - .45 * step01(2.6, 4.1, z)); h = []
    for u in UP: v = d * step01(2.90, 3.05, z) * 4 * (u / .6) * (1 - u / .6) if u < .6 else d * step01(1.90, 2.2, z) * 6.25 * 4 * (u - .6) * (1 - u) / 1.0; h.append((lerp(a, L[0], u), v))
    for p, q in zip(L, L[1:]): h += [(lerp(p, q, t), d * 4 * t * (1 - t)) for t in (.09, .35, .65, .91, 1)]
    c = .019 * step01(.70, 1.05, z) * (1 - step01(1.24, 1.55, z)); r = [hull.point(z, p, g - s + c * math.exp(-((hull.point(z, p)[1] + .475) / .050) ** 2) * (p > 1.6)) for p, s in h]; # c: room for the corner of the floor
    return r + [(-x, y, z_) for x, y, z_ in r[-2::-1]]
Z_ = [z for z in hull.stations(.08) if z > ZE + .02]; i0 = [i for i, z in enumerate(Z_) if abs(z - R1.z0) < 1e-6][0]; i1 = [i for i, z in enumerate(Z_) if abs(z - R2.z1) < 1e-6][0]; Z_[0:0] = [ZE - .012]
w('# hull', *[sheet3([hring(z)[:-1] if cl_ else hring(z) for z in q], 60, .35, cl_, c_) for q, cl_, c_ in ((Z_[:i0 + 2], True, 0), (Z_[i0 + 1:i1 + 2], False, 0), (Z_[i1 + 1:], True, 2))])
def disc_h(z, y, prof, mat, s, seg=24): a = s * phi(z, y); disc(hull.point(z, a), normal(hull, z, a), prof, mat, seg)
disc((0, hull.at(-.80)[1], -.80), up((0, 0, -.80)), [(.054, -.004), (.053, .0012), (.041, .0020), (.040, .0060), (.0375, .0065), (.0375, .0120), (.0365, .0200), (.031, .0225), (.012, .0232)], 85, 32); w(pipe([(0, .344, -.828), (0, .3475, -.80), (0, .344, -.772)], [.0035, .0045, .0035], 85, 8)) # filler of the tank
for s in (-1, 1): disc_h(3.46, .035, [(.050, -.002), (.0495, .0014), (.047, .0020)], 60, s); [disc_h(3.46 + .040 * math.cos(a), .035 + .040 * math.sin(a), [(.0042, .0012), (.004, .0026), (.002, .0030)], 85, s, 6) for a in (.8, 2.4, 3.9, 5.5)]
for y in (.09, .03): disc_h(-.80, y, [(.028, -.001), (.0275, .0016), (.024, .0026), (.010, .0030)], 85, 1, 20)
q = (side(-.36, .02) + .055, .02, -.36); kit(K.lathe, 82, [(.0, .020), (-.050, .0225), (-.066, .0240), (-.0685, .0225), (-.066, .0205), (-.030, .0115), (0, .0095), (.050, .0140), (.105, .0195), (.1062, .0205), (.105, .0212), (.045, .0172), (0, .020)], 24, at=q, crease=.5) # venturi of the turn indicator
for z in (-.030, .030): bar(82, (q[0] - .012, q[1], q[2] + z), (side(q[2] + z, .02) - .004, .02, q[2] + z), .022, .004, .034, .004, (0, 1, 0))
w(pipe([(q[0] - .012, .008, -.36), (q[0] - .035, -.004, -.358), (side(-.35, -.01) - .004, -.010, -.35)], .0042, 83, 8))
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
w('# wings'); w('both')
for F, x0 in ((UW, .42), (LW, .355)): skin([F(x) for x in across(x0, 1.70)], 1, 60, wall=None); skin([F(x) for x in across(1.70, 3.36)], .7600, 60, wall=.003); skin(tipsec(F), 1, 60, wall=None)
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
w('# struts and wires'); w('both')
for (s0, s1), c, t in (((.13, .13), .078, .029), ((.66, .66), .078, .029), ((.66, .13), .060, .023)):
    dz = .034 if s0 != s1 else 0; a, b = wpt(LW, X, s0, 1), wpt(UW, X, s1, -1); a, b = add(a, (0, 0, -dz)), add(b, (0, 0, dz)); d = norm(sub(b, a)); a1, b1 = add(a, mul(d, .022)), sub(b, mul(d, .022)); drop(a1, b1, c, t, 60); fork(a1, a); fork(b1, b)
for s in (.13, .66): plate(LW, X, s, 1); plate(UW, X, s, -1)
LO, UPP = [], []
for z0, s in ((L0 + .14 * CH, .14), (L0 + .20 * CH, .18), (L0 + .66 * CH, .64)): p = (.392, wpt(LW, .392, (z0 - zl(.392)) / CH, 1)[1] + .016, z0); q = wpt(UW, X - .06, s, -1, .014); tie(p, q); lug(p, (.350, p[1] - .012, z0)); lug(q, add(q, (.004, .024, 0))); LO.append((p, q))
for c_, s in ((cu[0], .155), (cu[1], .64)): p = add(c_, (.022, -.014, 0)); q = wpt(LW, X - .06, s, 1, .014); tie(q, p); lug(p, add(c_, (.012, .016, 0))); lug(q, add(q, (.004, -.024, 0))); UPP.append((p, q))
def nearest(A, B): # points where two straight wires pass each other
    (p, a), (q, b) = A, B; u, v, r = sub(a, p), sub(b, q), sub(p, q); dot = lambda x, y: sum(i * j for i, j in zip(x, y)); A_, B_, C_, D_, E2 = dot(u, u), dot(u, v), dot(v, v), dot(u, r), dot(v, r); den = A_ * C_ - B_ * B_; return mix(p, a, (B_ * E2 - C_ * D_) / den), mix(q, b, (A_ * E2 - B_ * D_) / den)
for A_, B_ in ((LO[0], UPP[0]), (LO[1], UPP[0]), (LO[2], UPP[1])): # small spreaders of wood where the wires cross
    p, q = nearest(A_, B_); d = norm(sub(q, p)); w(pipe([add(p, mul(d, -.012)), add(p, mul(d, -.006)), mix(p, q, .5), add(q, mul(d, .006)), add(q, mul(d, .012))], [.004, .0075, .0085, .0075, .004], 63, 10))
x = 3.60; z = zu(x) + .24; kit(K.lathe, '12/13', [(-.030, .004), (-.026, .010), (-.014, .0155), (.004, .017), (.022, .0165)], 18, at=(3.690, yu(3.68) + .004, z)); kit(K.lathe, 85, [(.020, .0172), (.028, .0170), (.055, .011), (.072, .002)], 18, at=(3.690, yu(3.68) + .004, z)) # lights at the tips
w('end')
a, b = [mix(wpt(LW, X, .13, 1), wpt(UW, X, .13, -1), k) for k in (.60, .02)]; m = lambda p: (-p[0], p[1], p[2] - .030); q = m(a); w('# pitot tube on the left front strut', pipe([add(q, (0, 0, .01)), add(q, (0, 0, -.05)), add(q, (0, .0, -.16))], .0075, 82, 12), pipe([add(q, (0, 0, -.158)), add(q, (0, 0, -.235)), add(q, (0, 0, -.250))], [.0050, .0050, .0036], 85, 12), pipe([add(q, (0, .022, -.03)), add(q, (0, .022, -.135)), add(q, (0, .022, -.142))], [.0042, .0042, .002], 85, 10), pipe([add(q, (0, -.004, .002)), m(b)], .0032, 85, 6))
bar(82, add(q, (0, .028, -.02)), add(q, (0, -.012, -.02)), .012, .010, up=(0, 0, 1))
# ---------------------------------------------------------------- tail, elevator cut back for the rudder; the hinges lie where [move] turns the surfaces
ZH = (lambda q: q[1] + .54 * q[2])(hs(1.2)) # the axis of the elevator is straight and goes through its hinge line at x = 1.2
def tsec(x): # tailplane with its round end
    y, z, c, t, _, _ = hs(x); zh = ZH; u = clamp((abs(x) - 1.10) / .217, 0, 1); k = min(1 - max(1 - u ** 2.3, 0) ** .42, .90); a, b = lerp(z, zh - .01, k * .95), lerp(z + c, zh + .03, k * .95); return (x, y, a, b - a, t * (1 - .35 * k), 0, .55 * (1 - k)), (zh - a) / (b - a)
def fsec(y): # fin
    q = ((.06, 3.52, 1.05, .07), (.45, 3.67, .92, .07), (.95, 3.96, .56, .06)); i = 0 if y < .45 else 1; k = (y - q[i][0]) / (q[i + 1][0] - q[i][0]); z, c, t = [lerp(q[i][j], q[i + 1][j], k) for j in (1, 2, 3)]
    zh = lerp(4.0745, 4.2204, (y - .1) / .7); u = clamp((y - .70) / .262, 0, 1); k = min(1 - max(1 - u ** 2.3, 0) ** .42, .90); a, b = lerp(z, zh - .01, k * .92), lerp(z + c, zh + .06, k * .92); return (y, 0, a, b - a, t * (1 - .3 * k), 0, .55 * (1 - k)), (zh - a) / (b - a)
def half(S, h): return max(naca(S[4], h) * S[3], .004)
def tailskins(sec, xs, mat, upright): q = [sec(x) for x in xs]; skin([S for S, h in q], [h - .013 / S[3] for S, h in q], mat, upright, wall=[max(half(S, h) - .007, .002) / S[3] for S, h in q])
def tailflap(sec, xs, mat, upright, end=lambda S: 1):
    q = [sec(x) for x in xs]; H_ = {S: h for S, h in q}
    def nose(S): h = H_[S]; r = half(S, h) - .0010; z = S[2] + h * S[3]; return h + .004 / S[3], [(lambda u, v: (S[1] + v, S[0], z + u) if upright else (S[0], S[1] + v, z + u))(-r * math.sin(a), r * math.cos(a)) for a in [math.pi * k / 9 for k in range(10)]], h + .004 / S[3]
    flapskin([S for S, h in q], nose, mat, upright, 8, end)
ends = lambda a, b, n=10: [lerp(a, b, math.sin(math.pi / 2 * j / n)) for j in range(1, n + 1)]
w('# tail'); xt = across(0, 1.10) + ends(1.10, 1.315); tailskins(tsec, [-x for x in xt[:0:-1]] + xt, 60, 0); yt = [.05] + [k * RIB / 4 for k in range(1, 10) if .06 < k * RIB / 4 < .69] + [.70] + ends(.70, .960); tailskins(fsec, yt, 60, 1)
w('both'); a, b = (.055, -.055, 3.72), (.86, .150 - .022, 3.80); drop(a, b, .034, .015, 60, (.03, .03), 8); disc(add(b, (0, .004, 0)), (0, -1, 0), [(.018, -.002), (.017, .002), (.008, .003)], 60, 14); disc((.052, -.050, 3.72), (1, -.6, 0), [(.024, -.004), (.023, .002), (.010, .005)], 60, 16)
a, b = (.022, .70, 3.93), (.88, .180, 3.80); tie(b, a); tie((.88, .176, 3.90), (.022, .68, 4.00)); [disc((.88, .168, z), (0, 1, 0), [(.013, 0), (.012, .003), (.006, .010)], 85, 10) for z in (3.80, 3.90)]; [disc((.0165, y, z), (1, 0, 0), [(.013, 0), (.012, .003), (.005, .009)], 85, 10) for y, z in ((.70, 3.93), (.68, 4.00))]
for x in (.20, .66, 1.08): S, h = tsec(x); z = S[2] + h * S[3]; bar(82, (x, S[1], z - .055), (x, S[1], z + .006), .006, .018, .006, .014); w(pipe([(x - .010, S[1], z), (x + .010, S[1], z)], .007, 85, 8)) # hinges
w('end')
for y in (.17, .46, .76): S, h = fsec(y); z = S[2] + h * S[3]; bar(82, (0, y, z - .055), (0, y, z + .006), .018, .006, .014, .006); w(pipe([(0, y - .010, z), (0, y + .010, z)], .007, 85, 8))
SHAPE_BODY = out; out = []
# ---------------------------------------------------------------- moving parts, put in by shape_bu131.py
for F, n in ((UW, 'au'), (LW, 'al')): w('part %s%%' % n); aileron(F)
AIL = out; out = []; w('both'); tailflap(tsec, [.055, .095, .135, .175] + across(.20, 1.10) + ends(1.10, 1.315), 60, 0, lambda S: min(1, (ZH + .06 + (S[0] - .055) / .52 - S[2]) / S[3])); w('end', pipe([(-.06, .150, ZH), (.06, .150, ZH)], .012, 82, 14)); ELEV = out; out = []
tailflap(fsec, [.08] + yt[1:], 2, 1); S, h = fsec(.86); z = S[2] + S[3]; w(pipe([(0, .860, z - .012), (0, .860, z + .006)], .0085, 82, 14)); kit(K.lathe, 14, [(0, .0095), (.010, .0100), (.020, .0080), (.026, .0040), (.0272, .001)], 16, at=(0, .860, z + .005)); RUD = out; out = []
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
kit(K.lathe, 2, [(-1.832, .1355)] + [(-1.832 - .19 * k, .1355 * math.sqrt(1 - k * k * .998) * (1 - .10 * k * k)) for k in (.06, .15, .25, .36, .47, .57, .67, .76, .84, .905, .95, .98)] + [(-2.0225, .0015)], 48, crease=.3)
kit(K.lathe, 85, [(-1.826, .060), (-1.826, .1370), (-1.8275, .1385), (-1.8335, .1385), (-1.8350, .1370), (-1.8350, .1340)], 48, crease=.6); kit(K.put, 'tube 85', [(0, .1335, -1.8480, .0048), (0, .1362, -1.8480, .0044), (0, .1368, -1.8480, .0022)], seg=8, around=(12, 15)); kit(K.put, 'tube 85', [(0, .056, -1.827, .0075), (0, .056, -1.818, .0075)], seg=6, around=(8, 0))
PROP = out; out = []
# ---------------------------------------------------------------- landing gear: leg with a spring strut in a fairing, rear strut, half axle to the middle
AX = (.88, -1.09, -.60); w('both', 'part gear%'); r = .115
kit(K.lathe, 79, [(x * .070, r + .095 * y) for x, y in (lambda T: [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]])([(.74, .00), (.84, .06), (.95, .20), (1.0, .40), (.98, .60), (.89, .79), (.72, .92), (.48, .98), (.18, 1)])], 64, at=AX, axis='x', crease=.3)
kit(K.lathe, 78, [(.046, r + .003), (.057, r + .004), (.061, r - .001), (.059, r - .007), (.050, r - .011), (.049, r - .016), (.053, .080), (.0575, .060), (.0600, .045), (.0610, .0400), (.0660, .0385), (.0740, .0350), (.0775, .0290), (.0790, .0180), (.0795, .001)], 36, at=AX, axis='x', crease=.45)
kit(K.lathe, 78, [(-.046, r + .003), (-.057, r + .004), (-.061, r - .001), (-.059, r - .008), (-.040, r - .014), (-.030, .082)], 36, at=AX, axis='x', crease=.45); kit(K.lathe, 85, [(-.030, .086), (-.062, .084), (-.066, .080), (-.067, .040), (-.075, .034), (-.085, .033), (-.085, .001)], 28, at=AX, axis='x', crease=.5) # brake drum
for k in range(6): a = k * math.pi / 3 + .3; c_ = add(AX, (.0545, .068 * math.cos(a), .068 * math.sin(a))); disc(c_, (1, 0, 0), [(.0058, 0), (.0056, .0045), (.0030, .0055)], 85, 6)
c_ = add(AX, (.049, -.092, .010)); w(pipe([c_, add(c_, (.012, .004, 0))], .0035, 83, 6)) # valve
foot, head = (.800, -1.075, -.602), (.262, -.402, -.769); d = norm(sub(head, foot)); at = lambda l: add(foot, mul(d, l)); Lg = math.dist(foot, head)
w(pipe([(.835, -1.09, -.60), (.832, -1.09, -.60), (.768, -1.09, -.60), (.765, -1.09, -.60)], [.030, .034, .034, .030], 82, 20), pipe([at(-.012), at(.020), at(.050), at(.056)], [.024, .031, .030, .025], 82, 18), pipe([at(.050), at(.10), at(.16)], .0215, 80, 18))
B_ = [(.110, .024)] + [(.118 + .0085 * i, .0345 if i % 2 else .0285) for i in range(11)] + [(.214, .034)]; w(sheet3([[add(at(l), v) for v in [add(mul(norm(cross(d, (0, 0, 1))), q * math.cos(a)), mul(norm(cross(norm(cross(d, (0, 0, 1))), d)), q * math.sin(a))) for a in [2 * math.pi * i / 20 for i in range(20)]]] for l, q in B_], 83, .2, True)) # bellows
drop(at(.205), at(Lg), .148, .066, 60, (.012, .05), 14, .80); w(pipe([at(.200), at(.203), at(.214), at(.217)], [.034, .0365, .0365, .034], 85, 20, 1.15))
drop((.790, -1.085, -.578), (.290, -.500, -.100), .060, .027, 60, (.04, .04)); drop((.775, -1.095, -.600), (.045, -.806, -.551), .056, .026, 60, (.04, .04))
bar(82, (.291, -.505, -.104), (.283, -.470, -.080), .030, .040, up=(0, 0, 1)); w(pipe(curve([at(.03), add(at(.09), (0, 0, .043)), add(at(.20), (0, 0, .070)), add(at(.40), (0, 0, .094)), add(at(.60), (0, 0, .090))], 4), .0045, 83, 7)); w('end') # hose of the brake
w(sheet3([[(x, -.800 + r_ * math.cos(a), -.55 + r_ * 1.25 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(20)]] for x, r_ in ((-.052, .014), (-.050, .021), (-.020, .025), (.020, .025), (.050, .021), (.052, .014))], 82, .4, True, 3), pipe([(0, -.80, -.592), (0, -.80, -.588), (0, -.80, -.512), (0, -.80, -.508)], [.006, .010, .010, .006], 85, 10))
for s in (-1, 1): drop((s * .012, -.800, -.55), (s * .205, -.520, -.662), .044, .020, 60, (.03, .03), 9); bar(82, (s * .203, -.525, -.660), (s * .216, -.490, -.673), .014, .034, up=(0, 0, 1))
GEAR = out; out = []; w('part tailw'); AX = (0, -.215, 4.20)
kit(K.lathe, 79, [(x * .0275, .045 + .040 * y) for x, y in (lambda T: [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]])([(.74, 0), (.92, .12), (1, .38), (.94, .66), (.72, .90), (.30, 1)])], 36, at=AX, axis='x', crease=.3)
for s in (-1, 1): kit(K.lathe, 78, [(s * .020, .046), (s * .024, .0465), (s * .0245, .042), (s * .016, .038), (s * .015, .022), (s * .021, .018), (s * .030, .016), (s * .030, .001)], 24, at=AX, axis='x', crease=.5)
for s in (-1, 1): w(pipe([(s * .029, -.215, 4.20), (s * .046, -.215, 4.20), (s * .049, -.215, 4.20)], [.0095, .0095, .006], 85, 10)); w(sheet3([[add(p, (s * x, 0, z)) for x, z in ((-.0035, -b), (.0035, -b * .8), (.0035, b * .8), (-.0035, b))] for p, b in (((s * .037, -.228, 4.203), .010), ((s * .037, -.215, 4.200), .015), ((s * .037, -.165, 4.182), .014), ((s * .036, -.128, 4.166), .015), ((s * .026, -.108, 4.158), .017), ((0, -.100, 4.154), .019))], 82, .5, True, 3))
w(pipe([(0, -.112, 4.158), (0, -.108, 4.157), (0, -.082, 4.148), (0, -.078, 4.147)], [.018, .024, .024, .018], 82, 18), pipe([(0, -.085, 4.149), (0, .02, 4.112)], .0135, 82, 16)); w(sheet3([[(q * math.cos(a), y, z + q * math.sin(a)) for a in [2 * math.pi * i / 18 for i in range(18)]] for y, z, q in [(-.078 + i * .0065, 4.147 - i * .0023, .0225 if i % 2 else .0175) for i in range(9)]], 83, .2, True))
TAILW = out; out = SHAPE_BODY
