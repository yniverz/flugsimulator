# The cockpit of the Me 262, read by shape_me262.py after the instrument panel P: hood, windscreen and canopy frames, consoles, seat, floor, controls.
# What is the same on both sides goes to [shape] into the part cabin (D once, SIDE mirrored), because only [shape] can mirror; the rest goes to [cockpit] (w).
# The outside lies in the part body and is not touched: the frames here are laid around its bars, the floor above the skin of the wing that runs through the hull.
# Placement follows descriptions of the A-1a; shapes and lettering of the consoles are drawn from memory. Metres; lengths in lines of 'plate' in millimetres.
D, SIDE = [], []; EYE = (0, .765, -.37)
def rn(v, k):
    s = ('%.*f' % (k, v)).rstrip('0').rstrip('.') if k else '%d' % v; s = s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s; return '0' if s in ('-0', '', '-', '.', '-.') else s
def pts(ps, k=3): return ' '.join(rn(v, k) for p in ps for v in p)
def lo(o, rings, mat, shut=0, caps=0, crease=.3, k=3): # a loft needs three points in a row: thin strips are turned round
    if len(rings[0]) == 2: rings = [[r[i] for r in rings] for i in (0, 1)]
    if len(rings[0]) == 2: o.append('quad %s' % mat); o.extend(pts([p], k) for p in (rings[0][0], rings[0][1], rings[1][1], rings[1][0])); return
    o.append('loft %s%s%s crease=%s' % (mat, '' if shut else ' open=1', ' caps=%d' % caps if caps else '', rn(crease, 2))); o.extend(pts(r, k) for r in rings)
def tu(o, ps, r, mat, seg=10, caps=1, k=4): r = r if isinstance(r, (list, tuple)) else [r] * len(ps); o.append('tube %s seg=%d%s' % (mat, seg, '' if caps else ' caps=0')); o.extend(pts([p], k) + ' ' + rn(q, 4) for p, q in zip(ps, r))
def cl(rings, mat, shut=0, caps=0, crease=.3, k=4): w('loft %d %d %s %d %d %s' % (len(rings), len(rings[0]), ' '.join(pts(r, k) for r in rings), mat, caps + (0 if shut else 4), rn(crease, 2))) # the same for [cockpit]
def ct(ps, r, mat, seg=10, caps=1, k=4): r = r if isinstance(r, (list, tuple)) else [r] * len(ps); w('tube %d %s %s %d %d 1 %d' % (len(ps), pts(ps, k), ' '.join(rn(q, 4) for q in r), mat, seg, caps))
def spline(ps, n): # smooth line through points of any dimension, n steps between two of them
    o = []; P_ = [tuple(2 * a - b for a, b in zip(ps[0], ps[1]))] + list(ps) + [tuple(2 * a - b for a, b in zip(ps[-1], ps[-2]))]
    for i in range(1, len(P_) - 2):
        for j in range(n): t = j / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*P_[i - 1:i + 3])))
    return o + [tuple(ps[-1])]
def rrect(x0, x1, y0, y1, r, n=2): # rounded rectangle, anticlockwise from the right
    return [(cx + r * math.cos((q + i / n) * math.pi / 2), cy + r * math.sin((q + i / n) * math.pi / 2)) for q, (cx, cy) in enumerate(((x1 - r, y1 - r), (x0 + r, y1 - r), (x0 + r, y0 + r), (x1 - r, y0 + r))) for i in range(n + 1)]
def sweep(ps, prof, up): # section prof (sideways, along up) carried along ps
    o = []; n = len(ps)
    for i, p in enumerate(ps):
        t = norm(sub(ps[min(i + 1, n - 1)], ps[max(i - 1, 0)])); u = up[i] if isinstance(up, list) else up; a = norm(cross(u, t)); b = cross(t, a); q = prof[i] if isinstance(prof[0], list) else prof
        o.append([add(p, add(mul(a, x), mul(b, y))) for x, y in q])
    return o
def bx(o, c, s, r, mat, k=3, both_=0): # box on its foot c, size s, upper edges rounded
    x, y, z = c; a, h, b = s; R_ = min(a, b) * .22 if r > min(a, b) * .22 else r * 1.3; lv = [(0, 0), (h - r, 0), (h - .3 * r, .3 * r), (h, r)]
    if both_: lv = [(0, r), (.3 * r, .3 * r), (r, 0)] + lv[1:]
    lo(o, [[(x + px, y + dy, z + pz) for px, pz in rrect(-a / 2 + i, a / 2 - i, -b / 2 + i, b / 2 - i, max(R_ - i, .0008))] for dy, i in lv], mat, 1, 3 if both_ else 2, .6, k)
def knob(o, x, y, z, r, h, mat, seg=16): tu(o, [(x, y, z), (x, y + h * .75, z), (x, y + h * .93, z), (x, y + h, z)], [r, r * .94, r * .86, r * .66], mat, seg)
def bolt(o, p, n, r=.0032, h=.002, mat=44): tu(o, [p, add(p, mul(n, h * .5)), add(p, mul(n, h))], [r, r * .94, r * .5], mat, 8)
def side(z, y, g): # half width of the hull at a height
    hw, t, b, m, et, eb = hull.at(z); e = et if y > m else eb; c = clamp(abs(y - m) / ((t - m) if y > m else (m - b)), 0, 1) ** (e / 2); return (1 - c * c) ** (1 / e) * hw + g
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clamp((x - a) / (b - a), 0, 1))
L40, L44 = 40, 44
# ---------------------------------------------------------------- canopy: frames around the bars of the outside. AR: half width, foot, top of the glass at z
AT = [(-1.10, .305, .385, .985), (-.60, .312, .385, 1.005), (-.02, .305, .39, .985), (.40, .262, .40, .885), (.98, .115, .50, .615)]
def AR(z): i = max(0, min(3, sum(z > r[0] for r in AT) - 1)); a, b = AT[i], AT[i + 1]; return mix(a[1:], b[1:], clamp((z - a[0]) / (b[0] - a[0]), 0, 1)) # straight in between, like the glass
def bow(z, n=26): # right half of the arch from the top to the foot with its normals: denser where it bends
    hw, yb, yt = AR(z); C_ = lambda a: (abs(math.sin(a)) ** .80 * hw, yb + (yt - yb) * abs(math.cos(a)) ** .72, z); F_ = [C_(i / 600 * math.pi / 2) for i in range(600)] + [(hw, yb, z)]
    a_ = [0]
    for i in range(1, 601):
        d = math.dist(F_[i], F_[i - 1]); v0 = sub(F_[i], F_[i - 1]); v1 = sub(F_[min(i + 1, 600)], F_[i]) if i < 600 else v0; b = abs(math.atan2(v0[0] * v1[1] - v0[1] * v1[0], v0[0] * v1[0] + v0[1] * v1[1])); a_.append(a_[-1] + d / .75 + min(b, .05) / 1.57)
    ix = [min(range(601), key=lambda j: abs(a_[j] - a_[-1] * i / n)) for i in range(n + 1)]; o = []
    for k, j in enumerate(ix): a, b = F_[max(j - 4, 0)], F_[min(j + 4, 600)]; t = norm(sub(b, a)); o.append((F_[j], (-t[1], t[0], 0) if 0 < j < 600 else ((0, 1, 0) if j == 0 else (1, 0, 0))))
    return o + [((hw, yb - .03, z), (1, 0, 0))]
def hoop(z, z0, z1, r0, r1, r, mat, n=26, m=2): # frame from z0 to z1, r0 inside and r1 outside of the arch at z
    pr = rrect(z0, z1, r0, r1, r, m); lo(SIDE, [[(p[0] + v * q[0], p[1] + v * q[1], p[2] + u - z) for u, v in pr] for p, q in bow(z, n)], mat, 1, crease=.6)
def rivets(z, dz, r, m, every=.055, skip=.05): # heads along the inside of a frame
    B_ = bow(z, 60); s = 0; nx = skip
    for (p, _), (q, qn) in zip(B_, B_[1:-1]):
        s += math.dist(p, q)
        if s >= nx: nx += every; bolt(SIDE, (q[0] + r * qn[0], q[1] + r * qn[1], z + dz), mul(qn, -1), .0027, .0016, m)
hoop(-1.10, -1.127, -1.0815, -.0215, .017, .005, L40); hoop(-1.10, -1.0785, -1.046, -.0245, .018, .006, L40); hoop(-1.10, -1.090, -1.070, -.0165, .010, .003, 3, 22, 1)
rivets(-1.10, .038, -.0245, 52)
hoop(-.02, -.054, -.0215, -.0245, .018, .006, L40); hoop(-.02, -.0185, .022, -.0215, .018, .006, L40); hoop(-.02, -.030, -.010, -.0165, .010, .003, 3, 22, 1); rivets(-.02, -.018, -.0245, 52)
hoop(.40, .382, .418, -.0155, .014, .005, L40, 20); hoop(.98, .960, .996, -.0145, .014, .005, L40, 12, 1)
rg = [(0, AR(z)[2], z) for z in (-.02, .05, .12, .19, .26, .33, .40, .50, .60, .70, .80, .90, .98)]; lo(D, sweep(rg, rrect(-.017, .017, -.0175, .012, .005), (0, 1, 0)), L40, 1, crease=.6)
# rail: padded edge of the cockpit, on it the lower frame of the canopy
SZ_ = [-1.16, -1.10, -1.0, -.9, -.8, -.7, -.6, -.5, -.4, -.3, -.2, -.1, 0, .08, .16, .24, .32, .40, .48, .56, .64, .72, .80, .88, .97]
def rail_(prof, zs, out=0): return [[(AR(z)[0] + (dx), AR(z)[1] + dy, z) for dx, dy in prof] for z in zs]
lo(SIDE, rail_([(.003, .0100), (.003, .0174), (-.003, .0176), (-.0080, .0168), (-.0128, .0137), (-.0160, .0088), (-.0174, .003), (-.0170, -.003), (-.0140, -.0100), (-.0085, -.0170), (.002, -.0305), (.024, -.062)], SZ_), 9, crease=.3, k=4)
lo(SIDE, rail_([(.0008, .0120), (.0008, .0195), (.0014, .0211), (.0030, .0219), (.0080, .0221), (.0260, .0205), (.0285, .0192), (.0297, .0165), (.0305, -.03)], SZ_), L40, crease=.75, k=4)
for i in range(13):
    z = -1.0 + i * .075; h = AR(z); bolt(SIDE, (h[0] + .017, h[1] + .0213, z), (0, 1, 0), .003, .0018, 52)
# ---------------------------------------------------------------- windscreen: posts, block of armoured glass in its frame, side frames
def pane(x, q, d=0): return (x, .505 + .6324 * q - .775 * d, -1.66 + .775 * q + .6324 * d) # sideways, up the front pane, from it towards the pilot
xp = lambda q: .145 - .0069 * q
lo(SIDE, [[pane(xp(q) + a, q, d) for a, d in rrect(-.021, .021, -.016, .044, .006)] for q in (.04, .38, .716)], L40, 1, crease=.6)
Q0, Q1 = .205, .684
def glass(i, d): # outline of the block, i inwards
    b, t = .1265 - i, .1225 - i; r = .024 - i * .6; q0, q1 = Q0 + i, Q1 - i; o = []
    for k, (sx, top) in enumerate(((1, 1), (-1, 1), (-1, 0), (1, 0))):
        for j in range(6): a = (k + j / 5) * math.pi / 2; x = (t if top else b) - r + abs(math.cos(a)) * r; q = (q1 - r + abs(math.sin(a)) * r) if top else (q0 + r - abs(math.sin(a)) * r); o.append(pane(sx * x, q, d))
    return o
lo(D, [glass(i, d) for d, i in ((-.004, -.008), (-.004, .005), (-.001, .0075), (.004, .0075), (.006, .005))], L40, 1, crease=.5, k=4); lo(D, [glass(.0055, d) for d in (.004, .043)], L44, 1, crease=.5, k=4)
lo(D, [glass(i, d) for d, i in ((.040, .003), (.041, .0085), (.044, .011), (.048, .011), (.051, .0085), (.052, .005), (.052, -.016), (.0505, -.0195), (.040, -.0205))], L40, 1, crease=.5, k=4)
for x, q in [(.134, .25 + i * .082) for i in range(5)] + [(x, Q1 + .007) for x in (.03, .09)] + [(x, Q0 - .007) for x in (.03, .09)]: bolt(SIDE, pane(x - (.0069 * (q - .2)), q, .0515), (0, -.775, .6324), .0036, .0025, 52)
hb = lambda x: AR(-1.10)[1] + .6 * (1 - (x / .305) ** 2.5) ** .36 # the arch over x
lo(SIDE, [[pane(x, Q1 + .012, .045) for x in (0, .05, .10, .150)], [(x, hb(x) - .004, -1.112) for x in (0, .05, .10, .150)]], L40)
ws = [(.322, .381, -1.13), (.315, .385, -1.17), (.145, .505, -1.66), (.135, .512, -1.69)]; lo(SIDE, sweep(ws, rrect(-.020, .020, -.050, .0175, .006), (0, 1, 0)), L40, 1, crease=.6)
# ---------------------------------------------------------------- hood over the instruments: grows out of the arched deck in front of it, rolled edge towards the pilot
HP = spline([(0, .500), (.05, .4995), (.10, .4972), (.15, .4900), (.200, .4745), (.239, .4480), (.267, .4140), (.295, .3760), (.319, .3320), (.337, .2850)], 2); N_ = len(HP)
wx = lambda z: lerp(.145, .315, (z + 1.66) / .49)
def deck(z, g=.021):
    X_ = wx(min(z, -1.17)) + .006; lo_, hi = 0, 1.5
    for _ in range(40): m = (lo_ + hi) / 2; lo_, hi = (m, hi) if hull.point(z, m, g)[0] < X_ else (lo_, m)
    k = sm(-1.27, -1.06, z); return [(lerp(q[0], h[0], k), lerp(q[1], h[1], k), z) for h, q in zip(HP, [hull.point(z, lo_ * i / (N_ - 1), g) for i in range(N_)])]
HN = [norm((a[1] - b[1], b[0] - a[0], 0)) for a, b in zip([HP[0]] + HP[:-1], HP[1:] + [HP[-1]])]; HN[0] = (0, 1, 0)
lip = lambda z, d: [(x - d * n[0], y - d * n[1], z) for (x, y), n in zip(HP, HN)]
lo(SIDE, [deck(z) for z in (-1.70, -1.62, -1.54, -1.46, -1.38, -1.31, -1.26, -1.22, -1.18, -1.14, -1.10, -1.06)] + [lip(-1.020, 0)], L44, crease=.3)
lo(SIDE, [lip(-1.0215, -.0015), lip(-1.0135, -.0012), lip(-1.0085, .0012), lip(-1.0065, .0050), lip(-1.0075, .0092), lip(-1.0115, .0122), lip(-1.020, .0130), lip(-1.050, .0130)], 9, crease=.2, k=4)
lo(SIDE, [[pane(x, Q0 - .012, .050) for x in (0, .05, .10, .16)], [add(pane(x, Q0 - .012, .050), (0, -.055, -.004)) for x in (0, .05, .10, .16)]], L40)
for x, i in ((.05, 2), (.15, 6), (.232, 10), (.287, 14)): p, n = HP[i], HN[i]; bolt(SIDE, (p[0], p[1], -1.032), n, .0034, .002, 52)
# ---------------------------------------------------------------- board beside the instruments, floor, bulkheads
pw = [(322, 110), (331, 190), (339, 260), (345, 330), (350, 400), (352, 470), (352, 560)]
lo(SIDE, [[P.at(370 + x - 7, y, -8), P.at(370 + x + 25, y, -8), (lambda q: (side(q[2], q[1], -.018), q[1], q[2]))(P.at(370 + x, y, -8))] for x, y in pw], L40)
FY = -.247; flo = lambda z: FY if z > -.86 else FY - (-.86 - z) ** 1.35 * .245
FZ_ = [.33, -.86, -.92, -.98, -1.05, -1.12, -1.20, -1.27, -1.335]; lo(SIDE, [[(0, flo(z), z), (.16, flo(z), z), (.34 if z > -1.0 else .52, flo(z), z)] for z in FZ_], 52)
lo(SIDE, [[(x * side(-1.332, y, -.012), y, -1.332) for x in (0, .5, 1)] for y in (-.36, -.1, .1, .25, .38)], L44)
lo(SIDE, [[(x, y, .098) for x in (0, .15, .30, side(.1, y, -.015))] for y in (FY - .01, -.05, .10, .25)] + [[(x, .385, .098) for x in (0, .15, .30, .33)]], L40)
for x in (.045, .295): tu(SIDE, [(x, flo(z) + .001, z) for z in (.08, -.86, -.95, -1.05, -1.15, -1.30)], .007, 52, 8) # stringers
bx(SIDE, (.172, FY - .001, -.80), (.125, .005, .20), .0015, 19)
for i in range(8): z = -.715 - i * .024; lo(SIDE, [[(.172 + sx * .054, FY + .004 + dy, z + dz) for sx in (-1, 0, 1)] for dz, dy in ((.005, -.001), (.0025, .003), (-.0025, .003), (-.005, -.001))], 19, k=4) # ribs of the heel plate
for x, z in ((.116, -.712), (.228, -.712), (.116, -.888), (.228, -.888)): bolt(SIDE, (x, FY + .0035, z), (0, 1, 0), .004, .002, 4)
R_ = [(.112, 0), (.112, .006), (.109, .0095), (.101, .010), (.0965, .007), (.0965, -.010)]; lo(D, [[(r * math.cos(i / 32 * 2 * math.pi), FY + dy, -.72 + r * math.sin(i / 32 * 2 * math.pi)) for i in range(32)] for r, dy in R_], L44, 1, crease=.3) # ring around the boot of the stick
for i in range(4): a = (i + .5) * math.pi / 4 - math.pi / 2; bolt(SIDE, (.105 * math.cos(a), FY + .0095, -.72 + .105 * math.sin(a)), (0, 1, 0), .003, .002, 4)
# deck behind the pilot, up to the arched hull below the rear glass
def rear(z):
    k = sm(.11, .33, z); hw, yb, _ = AR(z); X_ = hw + .004; lo_, hi = 0, 1.5
    for _ in range(40): m = (lo_ + hi) / 2; lo_, hi = (m, hi) if hull.point(z, m, .016)[0] < X_ else (lo_, m)
    return [(lerp(X_ * i / 8, h[0], k), lerp(.384, h[1], k), z) for i in range(9) for h in [hull.point(z, lo_ * i / 8, .016)]]
lo(SIDE, [rear(z) for z in (.096, .12, .15, .18, .21, .24, .27, .30, .34, .42, .55, .70, .85, 1.0)], L40)
for i in (2, 5): lo(SIDE, sweep([add(rear(z)[i], (0, -.001, 0)) for z in (.30, .36, .45, .6, .75, .95)], [(-.009, 0), (-.007, .007), (.007, .007), (.009, 0)], (0, 1, 0)), 52, crease=.8)
# ---------------------------------------------------------------- consoles
CS = [(.327, -.36), (.327, -.10), (.327, .055), (.3278, .0605), (.3302, .0655), (.334, .0692), (.339, .0705), (.36, .0705), (.42, .0705)]
cons = lambda zs_, cs=CS: [[(x, y, z) for x, y in cs] + [(side(z, .0705, -.018), .0705, z)] for z in zs_]
ZT = (-.4465, -.2735); mir = lambda rs: [[(-p[0], p[1], p[2]) for p in r] for r in rs]; lo(D, cons((-1.04, -.70, -.35, 0, .105)), L40, crease=.75, k=4)
for q in ((-1.04, -.70, ZT[0]), (ZT[1], 0, .105)): lo(D, mir(cons(q)), L40, crease=.75, k=4) # on the left there is a notch for the trim wheel
lo(D, mir([[(x, y, z) for x, y in ((.327, -.36), (.327, -.10), (.327, .026), (.3285, .028))] for z in ZT]), L40, crease=.75, k=4)
lo(D, mir([[(x, y, z) for x, y in ((.3285, .028), (.3560, .028), (.3560, .0705))] for z in ZT]), 3, crease=.9, k=4); lo(D, mir([[(x, .0705, z) for x in (.3560, .40)] + [(side(z, .0705, -.018), .0705, z)] for z in ZT]), L40, k=4)
for z in ZT: lo(D, mir([[(x, y, z) for y in (.026, .0540, .0690)] for x in (.3275, .3560)]), 3)
for z in (-.905, -.585, -.235): lo(SIDE, [[(.3262, y, z + d) for y in (-.235, .045)] for d in (-.0014, .0014)], 3) # joints of the side panels
for z in (-.98, -.83, -.66, -.51, -.31, -.16, -.02):
    for y in (.035, -.225): bolt(SIDE, (.327, y, z), (-1, 0, 0), .0032, .0018, 52)
tu(SIDE, spline([(.318, -.12, -1.03), (.318, -.12, -.6), (.318, -.115, -.2), (.318, -.15, .0), (.318, -.2, .08)], 2), .0065, 3, 8) # cable along the side, with clips
for z in (-.86, -.5, -.18): bx(SIDE, (.319, -.129, z), (.017, .018, .016), .003, 52)
for z in (-1.20, -.86, -.52, -.18, .05): # ribs of the tub above the consoles
    q = [(side(z, y, -.0215), y, z) for y in (.075, .13, .19, .25, .31)]; lo(SIDE, [[add(p, (-a, 0, b)) for p in q] for a, b in ((0, -.012), (.024, -.010), (.026, -.008), (.026, .008), (.024, .010), (0, .012))], 52, crease=.7)
# ---------------------------------------------------------------- seat: bucket with a rolled rim, parachute pack, back pad, armour and headrest
zs = lambda y: -.180 + (y + .24) * .257 # back plate, just in front of the plain seat of the outside
PB = -.112
RIM = spline([(.236, -.058, -.640), (.250, -.030, -.575), (.254, .010, -.470), (.256, .045, -.360), (.257, .078, -.270), (.257, .130, -.205), (.257, .220, -.160), (.254, .320, -.128), (.247, .420, -.092), (.228, .505, -.050), (.190, .560, -.016), (.130, .588, .010), (.060, .596, .018), (0, .597, .019)], 3)
def fold(p): # where the side meets the seat pan or the back plate
    x = min(.226, p[0] * .93); t = sm(-.29, -.20, p[2]); y = lerp(PB, max(p[1] - .012, PB), t); return (x, y, lerp(min(p[2], -.17), zs(y), t))
S_ = []
for p in RIM: q = fold(p); m = mix(p, q, .5); o_ = (.012 * sm(0, .15, p[0]), -.006 * (1 - sm(-.29, -.2, p[2])), .008 * sm(-.29, -.2, p[2])); S_.append([p, add(mix(p, q, .33), o_), add(mix(p, q, .72), o_), q, (q[0] * .85, q[1], q[2]), (0, q[1], q[2])])
lo(SIDE, S_, L40, crease=.3); tu(SIDE, [(0, -.060, -.6465), (.12, -.060, -.6465), (.200, -.0605, -.6455)] + RIM, .0055, L40, 8, 0); lo(SIDE, [[(x, PB, -.638) for x in (0, .12, .219)], [(x, -.086, -.645) for x in (0, .12, .228)], [(x, -.060, -.646) for x in (0, .12, .236)]], L40)
lo(SIDE, [[(.17, FY, z), (.17, PB + .001, z)] for z in (-.56, -.14)], L44); lo(SIDE, [[(0, FY, -.56), (0, PB + .001, -.56)], [(.17, FY, -.56), (.17, PB + .001, -.56)]], L44)
sgn = lambda a: (a > 0) - (a < 0); ef = lambda u, e=7, q=.40: max(1 - abs(u) ** e, 0) ** q
ct_ = lambda x, z: -.104 + .073 * ef(x / .218) * ef((z + .410) / .216) + .012 * abs(x / .2) ** 3 * ef(x / .218) # top of the parachute pack
US = [0, .3, .55, .72, .83, .90, .95, .98, 1]; lo(SIDE, [[(u * .218, ct_(u * .218, -.410 + v * .216), -.410 + v * .216) for u in US] for v in [-u for u in US[:0:-1]] + US], 52, crease=.15)
bf0 = lambda y: smooth_table([(-.06, -.244), (.02, -.239), (.10, -.208), (.18, -.172), (.26, -.133), (.34, -.103), (.42, -.079), (.50, -.050), (.56, -.028)], y)[0]
bw = lambda y: (.196 - .03 * sm(.2, .56, y)) * (1 - .16 * min(1, abs((y - .235) / .322)) ** 9) # half its width, corners rounded
bf = lambda x, y: lerp(zs(y) - .004, bf0(y), ef(x / bw(y)) * ef((y - .235) / .322)) # front of the back pad
lo(SIDE, [[(bw(y) * u, y, bf(bw(y) * u, y)) for u in US] for y in [.235 + .322 * v for v in [-u for u in US[:0:-1]] + [.15] + US[1:]]], 64, crease=.15)
for y in (.12, .20, .28, .36, .44): tu(SIDE, [(x, y, bf(x, y) - .0002) for x in (0, .05, .10, .14, .162)], .0016, 3, 5, 0) # seams
for x in (.075, .150): tu(SIDE, [(x, ct_(x, z) - .0002, z) for z in (-.612, -.59, -.55, -.48, -.41, -.34, -.27, -.23, -.208)], .0016, 3, 5, 0)
tu(SIDE, [(.2145, -.072, z) for z in (-.60, -.22)], .0022, 3, 5)
za = lambda y: .000 + (y - .44) * .140
HA = [(.215, .44), (.213, .52), (.207, .60), (.197, .68), (.181, .75), (.158, .806), (.128, .848), (.092, .876), (.050, .890), (0, .894)]; HA = HA[:3] + spline(HA[3:], 2); ring = lambda i: [(x - i * (x > 0), y - i * (y > .7), 0) for x, y in HA]; ring2 = lambda i, d: (lambda h: [(x, y, za(y) + d) for x, y, _ in h] + [(-x, y, za(y) + d) for x, y, _ in reversed(h[:-1])])(ring(i))
lo(D, [ring2(.004, .010), ring2(0, .008), ring2(0, .002), ring2(.0025, 0)], 52, 1, 3, .6)
UP = [0, .25, .5, .7, .83, .91, .96, .985, 1]; ph = lambda u, v: (u * .105 * (1 - .10 * abs(v) ** 6), .690 + v * .075 * (1 - .10 * abs(u) ** 6), za(.690 + v * .075) - .001 - .046 * ef(u, 5, .34) * ef(v, 5, .34))
lo(SIDE, [[ph(u, v) for u in UP] for v in [-u for u in UP[:0:-1]] + UP], 64, crease=.15)
for x, y in ((.185, .60), (.165, .75), (.085, .865), (.190, .50)): bolt(SIDE, (x, y, za(y)), (0, 0, -1), .006, .004, L44)
tu(SIDE, [(.150, .74, .062), (.235, .420, .235)], .010, L44, 10) # struts of the armour
# harness: sound webbing, laid on the pads
def strap(ps, up, wd=.044, th=.0022, mat=7): lo(SIDE, sweep(ps, [(-wd / 2, 0), (-wd / 2, th), (wd / 2, th), (wd / 2, 0)], up), mat, 1, 3, .9, 4)
def fitting(c, u, v, a, b, mat=4): # metal frame, a wide along u and b along v
    n = norm(cross(u, v)); n = n if sum(x * y for x, y in zip(n, sub(EYE, c))) > 0 else mul(n, -1)
    lo(SIDE, [[add(c, add(add(mul(u, x), mul(v, y)), mul(n, h))) for x, y in rrect(-a / 2 - i, a / 2 + i, -b / 2 - i, b / 2 + i, .004)] for h, i in ((0, 0), (.004, 0), (.005, -.001), (.005, -.006), (.0035, -.007))], mat, 1, crease=.6, k=4)
    lo(SIDE, [[add(c, add(add(mul(u, x), mul(v, y)), mul(n, h))) for x in (-a / 2 + .004, 0, a / 2 - .004)] for y, h in ((-.003, .003), (-.0025, .0055), (.0025, .0055), (.003, .003))], mat, crease=.6, k=4)
sb = [(.072, .600, .010), (.072, .572, -.014)] + [(.072, y, bf(.072, y) - .0025) for y in (.545, .52, .48, .42, .36, .30, .24, .18, .12, .07)] + [(.070, .028, -.243), (.066, -.006, -.256), (.060, -.022, -.276)] + [(x, ct_(x, z) + .0025, z) for x, z in ((.050, -.30), (.040, -.335), (.030, -.365))]
strap(sb, [norm((0, .25 + .9 * sm(.07, -.022, p[1]), -1 + sm(.05, -.022, p[1]) * .95)) for p in sb]); fitting((.072, .33, bf(.072, .33) - .0045), (1, 0, 0), norm((0, .92, .38)), .054, .030)
lb = [(.231, -.095, -.256), (.2305, -.066, -.258), (.226, -.044, -.263), (.215, -.033, -.270)] + [(x, ct_(x, z) + .0025, z) for x, z in ((.200, -.278), (.170, -.292), (.130, -.312), (.090, -.336), (.055, -.360), (.030, -.378))]
strap(lb, [norm((3 * sm(.205, .2305, p[0]) ** 2, 1 - sm(.205, .2305, p[0]), 0)) for p in lb]); fitting((.140, ct_(.140, -.307) + .0045, -.307), norm((.86, 0, .5)), norm((-.5, 0, .86)), .034, .054)
bx(D, (0, ct_(0, -.38) + .001, -.382), (.070, .014, .050), .004, 4); bx(D, (0, ct_(0, -.38) + .014, -.382), (.030, .005, .036), .002, 18)
# ---------------------------------------------------------------- Revi 16 B on its folding arm, with the pad for the forehead
RZ = -1.10
bx(D, (0, .497, RZ), (.066, .012, .120), .003, L44); tu(D, [(0, .505, RZ), (0, .520, RZ), (0, .522, RZ), (0, .556, RZ), (0, .5585, RZ), (0, .561, RZ)], [.020, .020, .0335, .0335, .0325, .029], 3, 32); tu(D, [(0, .560, RZ), (0, .588, RZ), (0, .5885, RZ), (0, .598, RZ), (0, .600, RZ)], [.026, .026, .029, .029, .0275], 44, 32); tu(D, [(0, .598, RZ), (0, .6008, RZ)], .023, 46, 28)
tu(D, [(0, .540, RZ + .025), (0, .540, RZ + .048), (0, .540, RZ + .052)], [.0135, .0135, .010], 44, 20) # leather pad
tu(D, [(.030, .540, RZ), (.046, .540, RZ), (.047, .540, RZ), (.058, .540, RZ), (.060, .540, RZ)], [.011, .011, .0145, .0145, .012], 3, 20); lo(D, [[(.0605, .540 + a, RZ + b) for a, b in ((-.0015, -.013), (.0015, -.013), (.0015, 0), (-.0015, 0))], [(.061, .540 + a, RZ + b) for a, b in ((-.0015, -.013), (.0015, -.013), (.0015, 0), (-.0015, 0))]], 45, 1, 2, .9, 4)
tu(D, spline([(-.028, .532, RZ - .012), (-.048, .531, RZ - .018), (-.062, .518, RZ - .030), (-.070, .500, RZ - .050), (-.074, .485, RZ - .075)], 3), .004, 3, 8) # cable
GL = lambda x, t: (x, .610 + .080 * t, -1.115 + .060 * t) # the glass stands where it always stood
def rgl(i, d): return [add(GL(x, (y + .05) / .1), (0, -.6 * d, .8 * d)) for x, y in rrect(-.034 - i, .034 + i, -.05 - i, .05 + i, .009, 4)]
lo(D, [rgl(-.0004, -.002), rgl(.0014, -.002), rgl(.0014, .002), rgl(-.0004, .002), rgl(-.0004, -.002)], 46, 1, crease=.6, k=4)
lo(D, [[GL(x, t) for x in (-.0342, .0342)] for t in (-.004, 1.004)], 61); lo(SIDE, [[(.0355 + dx, y, z) for y, z in ((.566, RZ - .014), (.566, RZ + .014), (.600, RZ + .010), (.640, RZ + .017), (.644, RZ + .010), (.612, RZ - .020))] for dx in (0, .003)], 3, 1, 3, .9, 4); bx(SIDE, (.0305, .566, RZ), (.013, .012, .026), .002, 3); bolt(SIDE, (.0385, .622, RZ - .004), (1, 0, 0), .004, .003, 4)
# ================================================================ [cockpit]: lettered plates, instruments of the consoles, levers
w('mesh cabin', 'art 4096 #1b1d1f', 'fbox 0 .526 -1.0375 .08 .038 .026 9 .011 4 0')
INK, PLT = '#c9c8bc', '#43484c'
class Pl: # plate on a console: x0 its left edge, z0 its front edge, millimetres from there to the right and to the back
    n = 0
    def __init__(s, x0, z0, wd, ln, ax, ay): s.x0, s.z0, s.wd, s.ln = x0, z0, wd, ln; w('plate %d %s 1 0 0 0 0 1 %d %d %d %d 8 0' % (Pl.n, nums(x0, .0742, z0), wd, ln, ax, ay), 'paint %d %s 1' % (ln, PLT), 'block 0 0 %d %d -4.5 0 40 42' % (wd, ln)); Pl.n += 1
    def t(s, a, x, y, h=4, al=0): w('text "%s" %s %s %s %s %d .15' % (a, rn(x, 1), rn(y, 1), rn(h, 1), INK, al)); return s
    def scr(s, d=5):
        for x in (d, s.wd - d):
            for y in (d, s.ln - d): w('screw %s %s 2' % (rn(x, 1), rn(y, 1)), 'cylinder %s %s 2.3 1.9 0 1 4 8 1 %s %s' % (rn(x, 1), rn(y, 1), rn(x, 1), rn(y, 1)))
        return s
    def line(s, *a): w('line %s .5 %d %s' % (INK, len(a) // 2, ' '.join(rn(v, 1) for v in a))); return s
def cyl(x, y, r0, r1, z0, z1, m, seg=16, cap=1): w('cylinder %s %d %d %d %s %s' % (' '.join(rn(v, 2) for v in (x, y, r0, r1, z0, z1)), m, seg, cap, rn(x, 2), rn(y, 2)))
W0 = -.474
# left, from the front: fuel cocks, flaps and gear, throttles, trim, rudder trim, plug for helmet and mask
p = Pl(W0, -1.000, 132, 128, 16, 16); p.t('BRANDHAHN', 66, 14, 5).t('LINKS', 40, 26).t('RECHTS', 92, 26).t('AUF', 66, 48, 3.6).t('ZU', 66, 100, 3.6).scr()
for x in (40, 92): w('fill %d 36 7 76 #0a0b0c' % (x - 3), 'frame %d 36 7 76 %s .4' % (x - 3, INK)); mx = W0 + (x + .5) / 1000; cl([[(mx + a, .070 + q * h, -.925 - (h - 0) * .5 + b * k) for a, b in rrect(-.0022, .0022, -.006, .006, .0018, 1)] for h, k, q in ((0, 1, 1), (.036, .8, 1))], 4, 1, 2, .6); w('rbox %s .020 .022 .020 18 .35 0' % nums(mx, .108, -.945))
p = Pl(W0, -.868, 132, 134, 1088, 16); p.t('KLAPPEN', 27, 14, 4.4).t('FAHRWERK', 93, 14, 4.4).t('0°', 40, 48, 3.6).t('20°', 40, 68, 3.6).t('55°', 40, 88, 3.6).t('EIN', 110, 48, 3.6).t('AUS', 110, 92, 3.6).t('400 KM/H', 93, 122, 3.6).scr()
for x in (22, 89): w('fill %s 30 8 78 #0a0b0c' % rn(x - 4, 1), 'frame %s 30 8 78 %s .4' % (rn(x - 4, 1), INK)); [w('block %s 28 2 82 0 2.4 44 44' % rn(x + d, 1)) for d in (-6.5, 4.5)]
p = Pl(W0, -.730, 132, 222, 2160, 16); p.t('GASHEBEL', 79, 12, 4.6).t('VOLL', 20, 60, 3.6).t('LEER', 20, 166, 3.6).t('LINKS', 45, 205, 3.6).t('RECHTS', 108, 205, 3.6).line(34, 60, 40, 60).line(34, 166, 40, 166).scr()
p = Pl(W0, -.503, 104, 262, 16, 1120); p.t('SEITENRUDER', 52, 122, 4.2).t('TRIMMUNG', 52, 129.5, 4.2).t('L', 14, 184, 4.4).t('R', 84, 184, 4.4).t('ENTEISUNG', 52, 14, 4.2).t('AUS', 26, 34, 3.4).t('EIN', 78, 34, 3.4).t('HOEHENFLOSSE', 52, 236, 4).t('KOPFLASTIG ↑', 52, 246, 3.4).scr(); w('arc 34 183 30 -2.4 2.4 %s .5' % INK, 'frame 8 6 88 88 %s .4' % INK)
cyl(34, 183, 20, 18, 0, 8, 19, 24); w('knob 34 183 13 26 0 3 1 3 18 45', 'block 5 180 58 6 24 29 4 4'); cyl(52, 56, 19, 17, 0, 9, 19, 24); w('knob 52 56 14 24 -40 3 1 3 20 45')
p = Pl(W0, -.236, 132, 226, 880, 1120); p.t('FT KOPFHAUBE', 66, 14, 4.2).t('SITZHEIZUNG', 66, 118, 4.2).t('AUS', 36, 176, 3.4).t('EIN', 96, 176, 3.4).scr(); cyl(66, 58, 27, 25, 0, 8, 19, 28); cyl(66, 58, 17, 17, 8, 14, 3, 24); cyl(66, 58, 12, 12, 13.8, 14.4, 4, 20); cyl(66, 150, 13, 12, 0, 6, 3, 20); w('knob 66 150 9 20 30 3 2 2 14 45')
# right, from the front: circuit breakers, radio, oxygen
p = Pl(.342, -1.000, 130, 254, 1968, 1920); p.t('SELBSTSCHALTER', 65, 11, 4.4).scr(4)
NM = ('REVI', 'STAURR.', 'TANKP. L', 'TANKP. R', 'FUG 16', 'FUG 25', 'KENNL.', 'BORDN.', 'WAFFEN')
for i in range(9):
    x, y = 34 + i % 3 * 35 - 1, 38 + i // 3 * 80 - 4; p.t(NM[i], x, y + 39, 3.2); w('block %d %d 27 58 0 7 3 3' % (x - 13, y - 25)); cyl(x, y - 11, 8.5, 8.2, 7, 11, 19, 18); cyl(x, y + 14, 6.5, 6.2, 7, 14, 45 if i in (0, 3) else 18, 16)
p = Pl(.342, -.738, 130, 262, 3040, 1920); p.t('FUG 16 ZY', 65, 12, 5).t('FREQUENZ', 65, 38, 4).t('LAUTST.', 65, 158, 4).t('I', 22, 60, 4).t('II', 20, 92, 4).t('<', 108, 60, 4).t('>', 108, 92, 4).scr(); w('frame 8 26 114 112 %s .5' % INK, 'frame 8 146 114 104 %s .5' % INK, 'arc 68 78 31 -2.3 2.3 %s .5' % INK, 'arc 68 198 31 -2.3 2.3 %s .5' % INK)
for y in (78, 198): cyl(68, y, 25, 23, 0, 7, 19, 28); w('knob 68 %d 17 24 %d 3 1 3 22 45' % (y, -50 if y < 99 else 35))
p = Pl(.353, -.470, 107, 90, 3232, 16); p.t('UV-LEUCHTE', 53, 14, 4).t('AUS', 18, 50, 3.4).scr(); cyl(57, 50, 20, 18, 0, 6, 19, 24); w('knob 57 50 14 22 -90 3 1 3 18 45')
p = Pl(.342, -.374, 130, 92, 880, 2960); p.t('SAUERSTOFF', 65, 13, 4.6).t('AUF', 28, 40, 3.6).t('ZU', 28, 66, 3.6).scr(); cyl(80, 54, 24, 22, 0, 10, 19, 28); cyl(80, 54, 18, 18, 10, 20, 18, 8); cyl(80, 54, 6, 5, 20, 24, 4, 12)
def rg_(o, c, prof, mat, seg=32, crease=.4): lo(o, [[(c[0] + r * math.cos(i / seg * 2 * math.pi), c[1] + h, c[2] + r * math.sin(i / seg * 2 * math.pi)) for i in range(seg)] for r, h in prof], mat, 1, 2, crease)
OX = (.412, .070, -.205); rg_(D, OX, [(.058, 0), (.058, .022), (.0555, .0265), (.051, .028), (.040, .034), (.024, .038), (.022, .038)], 19, 40, .55); rg_(D, OX, [(.022, .037), (.022, .044), (.020, .046), (.012, .047)], 3, 24)
for i in range(8): a = i * math.pi / 4 + .2; bolt(D, (OX[0] + .053 * math.cos(a), .0965, OX[2] + .053 * math.sin(a)), (0, 1, 0), .0035, .003, 4)
hp = spline([(.405, .098, -.150), (.402, .110, -.120), (.398, .108, -.085), (.392, .094, -.040), (.386, .086, .010), (.372, .082, .060)], 8); tu(D, hp, [.0145 if i % 2 else .0125 for i in range(len(hp))], 3, 14) # ribbed hose
# box of the first aid kit on the right side panel, map pocket on the left
bx(D, (.318, -.090, -.41), (.018, .105, .14), .005, 51); tu(D, [(.309, .000, -.478), (.309, .000, -.342)], .003, 52, 6)
for z in (-.45, -.37): bx(D, (.3085, -.035, z), (.003, .034, .016), .001, 52); bx(D, (.3075, -.028, z), (.004, .012, .020), .001, 4)
lo(D, [[(-.327 + a, y, z) for z, a in ((-.80, 0), (-.795, b), (-.70, b * 1.25), (-.605, b), (-.60, 0))] for y, b in ((-.17, .003), (-.165, .009), (-.12, .014), (-.06, .016), (.005, .0165), (.010, .015), (.010, .011))], 51, crease=.4); tu(D, [(-.327 + a, .010, z) for z, a in ((-.80, 0), (-.795, .0155), (-.70, .0195), (-.605, .0155), (-.60, 0))], .003, 52, 6)
# housing of the throttles: a drum with two slots
for x0, x1 in ((-.4375, -.4195), (-.4105, -.3795), (-.3705, -.3525)):
    A_ = [math.pi * (i / 16) for i in range(17)]; lo(D, [[(x, .070 + math.sin(a) * r * .55, -.62 - math.cos(a) * r * 1.35) for a in A_] for x, r in ((x0, .040), (x0, .0455), (x0 + .0012, .0468), (x1 - .0012, .0468), (x1, .0455), (x1, .040))], 52, crease=.6, k=4)
lo(D, [[(x, .070 + math.sin(a) * .0225, -.62 - math.cos(a) * .056) for a in [math.pi * i / 10 for i in range(11)]] for x in (-.4375, -.3525)], 3)
# ---------------------------------------------------------------- controls that move: hinges and click zones as they always were
w('mesh cabin'); KN = lambda x, y, z, s, m: 'rbox %s %d .5 0' % (nums(x, y, z, *s), m)
for n, x in (('thrL', -.415), ('thrR', -.375)):
    w('mesh ' + n); cl([[(x + a, y, -.62 + b) for a, b in rrect(-.0028, .0028, -d, d, .0018, 1)] for y, d in ((.045, .010), (.10, .0085), (.164, .007))], 4, 1, 2, .6); ct([(x - .0158, .180, -.62), (x - .0150, .180, -.62), (x - .0125, .180, -.62), (x, .180, -.62), (x + .0125, .180, -.62), (x + .0150, .180, -.62), (x + .0158, .180, -.62)], [.0145, .0175, .0195, .0202, .0195, .0175, .0145], 19, 28); w('pivot %s %s .02 -.62 1 0 0' % (n, f(x)))
w('hot thr -.395 .18 -.62 .055', 'mesh trimW')
def torus(c, R, r, seg, m, mat): cl([[(c[0] + math.cos(j / m * 2 * math.pi) * r, c[1] + math.cos(i / seg * 2 * math.pi) * (R + math.sin(j / m * 2 * math.pi) * r), c[2] + math.sin(i / seg * 2 * math.pi) * (R + math.sin(j / m * 2 * math.pi) * r)) for j in range(m)] for i in range(seg + 1)], mat, 1, crease=.2)
torus((-.341, .035, -.36), .0775, .0078, 44, 10, 3); w(c_tube([(-.3455, .035, -.36), (-.3365, .035, -.36)], .0765, 44, 40), c_tube([(-.349, .035, -.36), (-.333, .035, -.36)], .014, 4, 18))
for a in range(8): q = (.035 + math.cos(a / 8 * 2 * math.pi) * .062, -.36 + math.sin(a / 8 * 2 * math.pi) * .062); w(c_tube([(-.3375, *q), (-.3335, *q)], .0075, 4 if a else 18, 12))
w('pivot trimW -.34 .035 -.36 1 0 0', 'hot trimw -.33 .06 -.36 .06')
w('mesh flapLv'); ct(spline([(-.452, .062, -.80), (-.450, .100, -.80), (-.442, .125, -.80), (-.436, .140, -.80)], 3), .0036, 4, 8); cl([[(-.434 + a, .134 + h, -.80 + b) for a, b in rrect(-.014 + i, .014 - i, -.0065 + i, .0065 - i, .004, 2)] for h, i in ((0, .002), (.002, 0), (.019, 0), (.0215, .002))], 45, 1, 3, .6); w('pivot flapLv -.455 .04 -.80 1 0 0', 'hot flaps -.455 .13 -.80 .04')
w('mesh gearLv'); ct([(-.385, .062, -.80), (-.385, .135, -.80)], .005, 4, 10); ct([(-.3925, .147, -.80), (-.391, .147, -.80), (-.379, .147, -.80), (-.3775, .147, -.80)], [.0145, .0168, .0168, .0145], 18, 26); w(c_tube([(-.3935, .147, -.80), (-.3765, .147, -.80)], .005, 4, 12), 'pivot gearLv -.385 .04 -.80 1 0 0', 'hot gear -.385 .13 -.80 .035')
sx = P.at(655, 330); w('mesh cabin', c_loft([[P.at(655 + math.cos(i / 32 * 2 * math.pi) * r, 330 + math.sin(i / 32 * 2 * math.pi) * r, z) for i in range(32)] for r, z in ((17, 0), (17, 4), (16, 5))], 3, 2, .4), 'mesh mag', c_loft([[P.at(655 + x, 330 + y, z) for x, y in rrect(-4 + i, 4 - i, -14 + i, 14 - i, 3 - i)] for z, i in ((4, 0), (14.5, 0), (16, 1.2))], 4, 2, .6), 'pivot mag ' + nums(*sx) + ' ' + nums(*P.n), 'hot eng ' + nums(*P.at(655, 330, 8)) + ' .024'); g.append('text "ANLASSER" 655 306 4.4')
# stick: tube in a leather boot (a cap around its hinge, so that it never leaves the ring in the floor), grip KG 13 with trigger and buttons
w('mesh stick'); rv = lambda R_, h, n=28: [(R_ * math.cos(i / n * 2 * math.pi), h, -.72 + R_ * math.sin(i / n * 2 * math.pi)) for i in range(n)]
bp = [(.200 * math.sin(a * D_), -.42 + .200 * math.cos(a * D_)) for D_ in (math.pi / 180,) for a in (50, 40, 32, 25)] + [(.068, -.226), (.062, -.214), (.056, -.214), (.050, -.202), (.044, -.2015), (.039, -.189), (.034, -.188), (.029, -.174), (.0225, -.170), (.0215, -.160), (.0185, -.158)]; cl([rv(*q) for q in bp], 64, 1, crease=.2, k=3); ct([(0, -.166, -.72), (0, -.162, -.72)], .0232, 4, 20)
ct([(0, -.20, -.72), (0, -.05, -.7185), (0, -.02, -.7145), (0, .010, -.7045)], [.0155, .0155, .0150, .0145], L44, 18); ct([(0, .000, -.708), (0, .001, -.7077), (0, .012, -.7043), (0, .013, -.7040)], [.0165, .019, .019, .0165], 4, 20)
gr = spline([(.012, -.7043, .0155, .0185), (.030, -.7000, .0165, .0205), (.055, -.6965, .0172, .0220), (.080, -.6955, .0168, .0205), (.105, -.6975, .0170, .0215), (.130, -.7025, .0175, .0225), (.150, -.7085, .0180, .0225), (.160, -.7120, .0168, .0205), (.1665, -.7145, .0120, .0150)], 2)
cl([[(math.cos(i / 24 * 2 * math.pi) * a, y + math.sin(i / 24 * 2 * math.pi) * b * -.12, z + math.sin(i / 24 * 2 * math.pi) * b + (.0012 * math.cos((y - .035) / .0205 * 2 * math.pi) if .03 < y < .12 and i > 13 and i < 23 else 0)) for i in range(24)] for y, z, a, b in gr], 3, 1, 2, .2)
cl([[(x, y, z) for x in (-.006, 0, .006)] for y, z in ((.152, -.7315), (.146, -.7375), (.134, -.7400), (.118, -.7345), (.112, -.7300), (.116, -.7290), (.134, -.7330), (.146, -.7310), (.152, -.7315))], 18, crease=.5); ct([(-.0185, .143, -.706), (-.0205, .143, -.706)], .0055, 18, 14); ct([(.004, .1655, -.7135), (.005, .1705, -.7140)], .0045, 45, 12)
for n, x in (('pedL', -.17), ('pedR', .17)): # foot plate with ribs and strap, on two arms that come out of the floor
    PQ = lambda q, d, x_=0: (x + x_, -.272 + .905 * q + .42 * d, -1.105 - .42 * q + .905 * d) # up the plate, off it
    w('mesh ' + n); cl([[PQ(q, d, a) for a, q in rrect(-.051 + i, .051 - i, 0 + i, .150 - i, .012, 3)] for d, i in ((-.008, .002), (-.006, 0), (0, 0), (.002, .002))], L44, 1, 3, .6)
    for i in range(6): cl([[PQ(.022 + i * .021 + a, d, s * .044) for s in (-1, 0, 1)] for a, d in ((-.004, .0015), (-.002, .0045), (.002, .0045), (.004, .0015))], 4, crease=.6)
    st = [PQ(.085 + .010 * math.sin(a), .006 + .062 * math.sin(a) ** .7, -.053 * math.cos(a)) for a in [math.pi * i / 14 for i in range(15)]]; cl(sweep(st, [(-.016, 0), (-.016, .003), (.016, .003), (.016, 0)], [norm(sub(p, PQ(.085, -.01))) for p in st]), 64, 1, 3, .8)
    for s in (-.036, .036): ct([PQ(.02, -.012, s), PQ(-.03, -.03, s), PQ(-.09, -.05, s)], .009, L44, 10)
    ct([PQ(.012, -.014, -.045), PQ(.012, -.014, .045)], .010, L44, 12)
shape += ['part cabin'] + D + ['both'] + SIDE + ['end']
