# The cockpit of the Me 262, read by shape_me262.py after the instrument panel P: hood, windscreen and canopy frames, consoles, seat, floor, controls.
# What is the same on both sides goes to [shape] into the part cabin (D once, SIDE mirrored), because only [shape] can mirror; the rest goes to [cockpit] (w).
# The outside lies in the part body and is not touched: the frames here are laid around its bars, the floor above the skin of the wing that runs through the hull.
# The arrangement of the consoles, the breakers, the stick, the gunsight and the frames of the canopy follows photos of preserved aircraft; places of levers one can click stay where the game has them. Metres; lengths in lines of 'plate' in millimetres.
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
def AR(z): i = max(0, min(3, sum(z > r[0] for r in AT) - 1)); a, b = AT[i], AT[i + 1]; return mix(a[1:], b[1:], clamp((z - a[0]) / (b[0] - a[0]), 0, 1)) # straight in between, like the glass
def bow(z, n=26): # right half of the arch from the top to the foot with its normals: denser where it bends
    hw, yb, yt = AR(z); C_ = lambda a: (abs(math.sin(a)) ** .80 * hw, yb + (yt - yb) * abs(math.cos(a)) ** .72, z); F_ = [C_(i / 600 * math.pi / 2) for i in range(600)] + [(hw, yb, z)]
    a_ = [0]
    for i in range(1, 601):
        d = math.dist(F_[i], F_[i - 1]); v0 = sub(F_[i], F_[i - 1]); v1 = sub(F_[min(i + 1, 600)], F_[i]) if i < 600 else v0; b = abs(math.atan2(v0[0] * v1[1] - v0[1] * v1[0], v0[0] * v1[0] + v0[1] * v1[1])); a_.append(a_[-1] + d / .75 + min(b, .05) / 1.57)
    F_ = [(p[0], p[1], bend(z, p[1])) for p in F_]; ix = [min(range(601), key=lambda j: abs(a_[j] - a_[-1] * i / n)) for i in range(n + 1)]; o = []
    for k, j in enumerate(ix): a, b = F_[max(j - 4, 0)], F_[min(j + 4, 600)]; t = norm(sub(b, a)); o.append((F_[j], (-t[1], t[0], 0) if 0 < j < 600 else ((0, 1, 0) if j == 0 else (1, 0, 0))))
    return o + [((hw, yb - .012, bend(z, yb - .012)), (1, 0, 0))]
def hoop(z, z0, z1, r0, r1, r, mat, n=26, m=2): # frame from z0 to z1, r0 inside and r1 outside of the arch at z
    pr = rrect(z0, z1, r0, r1, r, m); lo(SIDE, [[(p[0] + v * q[0], p[1] + v * q[1], bend(z, p[1] + v * q[1]) + u - z) for u, v in pr] for p, q in bow(z, n)], mat, 1, crease=.6)
def rivets(z, dz, r, m, every=.055, skip=.05): # heads along the inside of a frame
    B_ = bow(z, 60); s = 0; nx = skip
    for (p, _), (q, qn) in zip(B_, B_[1:-1]):
        s += math.dist(p, q)
        if s >= nx: nx += every; bolt(SIDE, (q[0] + r * qn[0], q[1] + r * qn[1], bend(z, q[1]) + dz), mul(qn, -1), .0027, .0016, m)
hoop(-1.10, -1.137, -1.0815, -.0215, .017, .005, L40); hoop(-1.10, -1.0785, -1.036, -.0245, .018, .006, L40); hoop(-1.10, -1.090, -1.070, -.0165, .010, .003, 3, 22, 1)
rivets(-1.10, .038, -.0245, 52)
hoop(CR, CR - .036, CR - .0035, -.0245, .018, .006, L40); hoop(CR, CR - .0005, CR + .040, -.0215, .018, .006, L40); hoop(CR, CR - .012, CR + .008, -.0165, .010, .003, 3, 22, 1); rivets(CR, -.012, -.0245, 52)
hoop(CT, CT - .020, CT + .016, -.0145, .014, .005, L40, 12, 1)
TP_ = [(bend(a[0], a[3]), a[3]) for a in AT]; TOP = [(0, smooth_table(TP_[:4], z)[0], z) for z in [lerp(-1.07, TP_[3][0], i / 30) for i in range(31)]] + [(0, *mix(TP_[3][::-1], TP_[4][::-1], i / 6)) for i in range(1, 7)] # frame along the top: follows the ridge of the glass, whose rear bow leans, as a smooth curve a few millimetres off its straight pieces
lo(D, sweep(TOP, rrect(-.017, .017, -.0175, .012, .005), (0, 1, 0)), L40, 1, crease=.6)
# rail: padded edge of the cockpit, on it the lower frame of the canopy
SZ_ = [-1.16, -1.10, -1.0, -.9, -.8, -.7, -.6, -.5, -.4, -.3, -.2, -.1, 0, .08, .16, .24, CR, .37, .44, .51, .58, .65, CT - .01]
def rail_(prof, zs, out=0): return [[(AR(z)[0] + (dx), AR(z)[1] + dy, z) for dx, dy in prof] for z in zs]
PAD = -.70 # behind this the edge is padded, in front of it bare metal
lo(SIDE, rail_([(.003, .0100), (.003, .0174), (-.003, .0176), (-.0080, .0168), (-.0128, .0137), (-.0160, .0088), (-.0174, .003), (-.0170, -.003), (-.0140, -.0100), (-.0085, -.0170), (.002, -.0305), (.024, -.062)], [z for z in SZ_ if z <= PAD]), L40, crease=.3, k=4)
lo(SIDE, rail_([(.003, .0100), (.003, .0174), (-.003, .0176), (-.0080, .0168), (-.0128, .0137), (-.0160, .0088), (-.0174, .003), (-.0170, -.003), (-.0140, -.0100), (-.0085, -.0170), (.002, -.0305), (.024, -.062)], [z for z in SZ_ if z >= PAD]), 9, crease=.3, k=4)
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
lo(SIDE, [[pane(x, Q1 + .012, .045) for x in (0, .05, .10, .150)], [(x, hb(x) - .004, bend(-1.10, hb(x)) - .012) for x in (0, .05, .10, .150)]], L40)
ws = [(.322, .381, -1.13), (.315, .385, -1.17), (.145, .505, -1.66), (.135, .512, -1.69)]; lo(SIDE, sweep(ws, rrect(-.020, .020, -.050, .0175, .006), (0, 1, 0)), L40, 1, crease=.6)
# ---------------------------------------------------------------- hood over the instruments: grows out of the arched deck in front of it, rolled edge towards the pilot
HP = spline([(0, .500), (.05, .4995), (.10, .4972), (.15, .4900), (.200, .4745), (.239, .4480), (.267, .4140), (.295, .3760), (.319, .3320), (.337, .2850)], 2); N_ = len(HP)
wx = lambda z: lerp(.145, .315, (z + 1.66) / .49)
def deck(z, g=.021):
    X_ = wx(min(z, -1.17)) + .006; lo_, hi = 0, 1.5
    for _ in range(40): m = (lo_ + hi) / 2; lo_, hi = (m, hi) if hull.point(z, m, g)[0] < X_ else (lo_, m)
    k = sm(-1.27, -1.06, z); return [(lerp(q[0], h[0], k), lerp(q[1], h[1], k), z) for h, q in zip(HP, [hull.point(z, lo_ * i / (N_ - 1), g) for i in range(N_)])]
lo(SIDE, [deck(-1.31), [(p[0], .35, -1.31) for p in deck(-1.31)]], L44) # bulkhead under the deck: between board and tube one looks as far as here
HN = [norm((a[1] - b[1], b[0] - a[0], 0)) for a, b in zip([HP[0]] + HP[:-1], HP[1:] + [HP[-1]])]; HN[0] = (0, 1, 0)
lip = lambda z, d: [(x - d * n[0], y - d * n[1], z) for (x, y), n in zip(HP, HN)]
lo(SIDE, [deck(z) for z in (-1.70, -1.62, -1.54, -1.46, -1.38, -1.31, -1.26, -1.22, -1.18, -1.14, -1.10, -1.06)] + [lip(-1.020, 0)], L44, crease=.3)
tu(SIDE, lip(-1.0250, -.0055), .0183, L40, 18, 0) # the welded tube over the instruments, from rail to rail
for i in (4, 12):
    p, q = lip(-1.0250, -.0055)[i], lip(-1.0250, -.0055)[i + 1]; tu(SIDE, [p, mix(p, q, .5), q], .0200, L40, 18) # clips
lo(SIDE, [[pane(x, Q0 - .012, .050) for x in (0, .05, .10, .16)], [add(pane(x, Q0 - .012, .050), (0, -.055, -.004)) for x in (0, .05, .10, .16)]], L40)
# ---------------------------------------------------------------- board beside the instruments, floor, bulkheads
pw = [(258, 66), (262, 140), (266, 200), (266, 260), (262, 322), (324, 324), (324, 420), (324, 560)]
lo(SIDE, [[P.at(370 + x - 7, y, -8), P.at(370 + x + 25, y, -8), (lambda q: (side(q[2], q[1], -.018), q[1], q[2]))(P.at(370 + x, y, -8))] for x, y in pw], L40)
FY = -.247; flo = lambda z: FY if z > -.86 else FY - (-.86 - z) ** 1.35 * .245
FZ_ = [.33, -.86, -.92, -.98, -1.05, -1.12, -1.20, -1.27, -1.335]; lo(SIDE, [[(0, flo(z), z), (.16, flo(z), z), (.34 if z > -1.0 else .52, flo(z), z)] for z in FZ_], L40)
for z in (-.60, -.835): lo(SIDE, [[(x, FY + dy, z + dz) for x in (0, .16, .312)] for dz, dy in ((-.016, -.001), (-.011, .007), (.011, .007), (.016, -.001))], L40, crease=.8, k=4)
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
lo(SIDE, [rear(z) for z in (.096, .12, .15, .18, .21, .24, .27, .30, .34, .40, .48, .56, .64, .74)], L40)
for i in (2, 5): lo(SIDE, sweep([add(rear(z)[i], (0, -.001, 0)) for z in (.30, .36, .43, .5, .58, .68)], [(-.009, 0), (-.007, .007), (.007, .007), (.009, 0)], (0, 1, 0)), 52, crease=.8)
# ---------------------------------------------------------------- consoles
CS = [(.327, -.36), (.327, -.10), (.327, .055), (.3278, .0605), (.3302, .0655), (.334, .0692), (.339, .0705), (.36, .0705), (.42, .0705)]
cons = lambda zs_, cs=CS: [[(x, y, z) for x, y in cs] + [(side(z, .0705, -.018), .0705, z)] for z in zs_]
mir = lambda rs: [[(-p[0], p[1], p[2]) for p in r] for r in rs]; lo(SIDE, cons((-1.04, -.70, -.35, 0, .105)), L40, crease=.75, k=4)
for z in (-.905, -.585, -.235): lo(SIDE, [[(.3262, y, z + d) for y in (-.235, .045)] for d in (-.0014, .0014)], 3) # joints of the side panels
for z in (-.98, -.83, -.66, -.51, -.31, -.16, -.02):
    for y in (.035, -.225): bolt(SIDE, (.327, y, z), (-1, 0, 0), .0032, .0018, 52)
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
BQ = [(-1.158, .528), (-1.158, .590), (-1.150, .596), (-1.055, .597), (-1.043, .588), (-1.040, .540), (-1.047, .526)]; bx(D, (0, .497, RZ), (.050, .034, .070), .003, L44)
lo(D, [[(x, lerp(.561, y, k), lerp(-1.099, z, k)) for z, y in BQ] for x, k in ((-.0335, .955), (-.0325, .985), (-.031, 1), (.031, 1), (.0325, .985), (.0335, .955))], L40, 1, 3, .75) # cast grey housing
for x in (-.0337, .0337): lo(D, [[(x + d, y, -1.092) for y in (.530, .560, .5945)] for d in (0,)] + [[(x, y, -1.0912) for y in (.530, .560, .5945)]], 3, k=4) # joint between the two halves
tu(D, [(0, .5955, RZ - .012), (0, .5985, RZ - .012), (0, .5995, RZ - .012)], [.0290, .0290, .0270], 3, 32, 0); tu(D, [(0, .5970, RZ - .012), (0, .5992, RZ - .012), (0, .6004, RZ - .012)], [.0268, .0215, .0100], 46, 28) # lens
tu(D, [(-.020, .586, -1.046), (.020, .586, -1.046)], .0080, L44, 16); lo(D, [[(-.0215 + a, .586 + b, -1.0385 - h) for a, b in rrect(-.0030, .0030, -.0220, .0080, .0028, 2)] for h in (.004, 0)], L44, 1, 3, .7, 4) # lever for the brightness
tu(D, [(.0335, .566, -1.100), (.0365, .566, -1.100)], .0085, L44, 16); lo(D, [[(.0368 + d, y, z) for y, z in ((.572, -1.100), (.560, -1.100), (.547, -1.130), (.547, -1.166), (.566, -1.172), (.570, -1.168), (.558, -1.160), (.558, -1.132))] for d in (0, .0026)], L44, 1, 3, .9, 4) # arm of the dark glass, which is folded to the front
lo(D, [[(x, y, -1.164 - d) for x, y in ((-.020, .520), (.020, .520), (.031, .533), (.031, .556), (.020, .568), (-.020, .568), (-.031, .556), (-.031, .533))] for d in (0, .003)], 64, 1, 3, .9, 4)
bx(D, (-.0215, .597, -1.052), (.009, .002, .016), .0008, 3); lo(D, [[(-.0215 + a, .598 + b, -1.050 + d) for a, b in ((-.0035, 0), (.0035, 0), (.0035, .018), (0, .022), (-.0035, .018))] for d in (0, .0016)], 3, 1, 3, .9, 4) # emergency sight
for q in ((-.026, -1.056), (.026, -1.056), (.027, -1.148), (-.027, -1.148)): bolt(D, (q[0], .5962, q[1]), (0, 1, 0), .0026, .0012, 4)
tu(D, spline([(-.028, .532, RZ - .012), (-.048, .531, RZ - .018), (-.062, .518, RZ - .030), (-.070, .500, RZ - .050), (-.074, .485, RZ - .075)], 3), .004, 3, 8) # cable
GL = lambda x, t: (x, .610 + .080 * t, -1.115 + .060 * t) # the glass stands where it always stood
def rgl(i, d): return [add(GL(x, (y + .05) / .1), (0, -.6 * d, .8 * d)) for x, y in rrect(-.034 - i, .034 + i, -.05 - i, .05 + i, .009, 4)]
lo(D, [rgl(-.0004, -.002), rgl(.0014, -.002), rgl(.0014, .002), rgl(-.0004, .002), rgl(-.0004, -.002)], 46, 1, crease=.6, k=4)
lo(D, [[GL(x, t) for x in (-.0342, .0342)] for t in (-.004, 1.004)], 61); lo(SIDE, [[(.0355 + dx, y, z) for y, z in ((.566, RZ - .014), (.566, RZ + .014), (.600, RZ + .010), (.640, RZ + .017), (.644, RZ + .010), (.612, RZ - .020))] for dx in (0, .003)], 3, 1, 3, .9, 4); bx(SIDE, (.0305, .566, RZ), (.013, .012, .026), .002, 3); bolt(SIDE, (.0385, .622, RZ - .004), (1, 0, 0), .004, .003, 4)
# ================================================================ [cockpit]: lettered plates, instruments of the consoles, levers
w('mesh cabin', 'art 4096 #1b1d1f')
# board of the instruments: grey painted sheets over the dark picture of the panel, open where there are gauges and lettering (these stay as black label plates), black flanges with four screws, blank covers
def pq(z, *q): w('quad ' + ' '.join(rn(v, 4) for x, y in q for v in P.at(x, y, z)) + ' 40')
def span(o, y): # from left to right of a convex outline at a height
    c = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(o, o[1:] + o[:1]) if a[1] != b[1] and min(a[1], b[1]) - 1e-9 <= y <= max(a[1], b[1]) + 1e-9]; return min(c), max(c)
def board(o, z, holes, plates, th): # sheet with round holes and rectangular openings, z in front of the panel
    H_ = [(x - r - .6, y - r - .6, x + r + .6, y + r + .6) for x, y, r in holes] + plates; ys = sorted({p[1] for p in o} | {v for h in H_ for v in (h[1], h[3])}); lo_, hi = min(p[1] for p in o), max(p[1] for p in o); run = {}
    def flush(k): a = run.pop(k); pq(z, (k[0], a[0]), (k[1], a[0]), (k[1], a[1]), (k[0], a[1]))
    for y0, y1 in zip(ys, ys[1:]):
        if y0 < lo_ - 1e-9 or y1 > hi + 1e-9 or y1 - y0 < 1e-6: continue
        (l0, r0), (l1, r1) = span(o, y0 + 1e-7), span(o, y1 - 1e-7); bl = sorted((h[0], h[2]) for h in H_ if h[1] < (y0 + y1) / 2 < h[3]); x = None; new = []
        for a, b in bl + [(None, None)]:
            if x is None or a is None: pq(z, (l0, y0) if x is None else (x, y0), (r0, y0) if a is None else (a, y0), (r1, y1) if a is None else (a, y1), (l1, y1) if x is None else (x, y1))
            elif a - x > 1e-6: new.append((x, a))
            x = b
        for k in list(run):
            if k not in new: flush(k)
        for k in new: run[k] = (run[k][0] if k in run else y0, y1)
    for k in list(run): flush(k)
    for x, y, r in holes:
        A_ = [i / 40 * 2 * math.pi for i in range(40)]; e = r + .6; cl([[P.at(x + r * math.cos(a), y + r * math.sin(a), z) for a in A_], [P.at(x + e * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), y + e * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a))), z) for a in A_]], 40, 1, crease=.9)
    for q in [o] + [[(h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3])] for h in plates]:
        for a, b in zip(q, q[1:] + q[:1]): w('quad ' + ' '.join(rn(v, 4) for x, y, d in ((*a, z), (*b, z), (*b, z - th), (*a, z - th)) for v in P.at(x, y, d)) + ' 40')
def slot_(x, y, z, r=2.2, m=4, a=.6): # slotted screw
    n = 9; cl([[P.at(x + q * math.cos(i / n * 2 * math.pi), y + q * math.sin(i / n * 2 * math.pi), z + h) for i in range(n)] for q, h in ((r, 0), (r * .95, .7), (r * .55, 1.15))], m, 1, 2, .5); c, s = math.cos(a), math.sin(a)
    w('quad ' + ' '.join(rn(v, 4) for u, v_ in ((-.9, -.17), (.9, -.17), (.9, .17), (-.9, .17)) for v in P.at(x + (u * c - v_ * s) * r, y + (u * s + v_ * c) * r, z + 1.3)) + ' 3')
def flange(x, y, r, z, wave=0, wide=0): # black flange of an instrument with its four lugs
    a = r + .5; O_ = [(a + max(0, -math.cos(4 * t)) ** 1.3 * a * .235, t) for t in [i / 48 * 2 * math.pi for i in range(48)]]; ro = lambda k, zz: [P.at(x + (q - k) * math.cos(t), y + (q - k) * math.sin(t), zz) for q, t in O_]
    cl([ro(0, z), ro(0, z + 1.5), ro(.7, z + 2.1), [P.at(x + (r - 1.2) * math.cos(t), y + (r - 1.2) * math.sin(t), z + 2.1) for _, t in O_]], 3, 1, crease=.7)
    for i in range(4): t = math.pi / 4 + i * math.pi / 2; slot_(x + a * 1.115 * math.cos(t), y + a * 1.115 * math.sin(t), z + 2, 2.3, 4, .5 + i * 1.9 + x)
    if wide: cl([[P.at(x + (R_ + k * math.cos(18 * t)) * math.cos(t), y + (R_ + k * math.cos(18 * t)) * math.sin(t), h) for t in [i / 144 * 2 * math.pi for i in range(144)]] for R_, k, h in ((a + wide - .4, 1.3, z + 1), (a + wide, 1.3, 5), (a + wide - 1.2, 1.1, 6), (a + 2, 0, 6), (r - 1.6, 0, 5.4))], 3, 1, crease=.75) # wide ring of the horizon
    if wave: cl([[P.at(x + (R_ + k * math.cos(wave * t)) * math.cos(t), y + (R_ + k * math.cos(wave * t)) * math.sin(t), h) for t in [i / 120 * 2 * math.pi for i in range(120)]] for R_, k, h in ((a + 2.6, .9, z + 2), (a + 2.6, .9, 5.2), (a + 1.6, .7, 5.9), (r - 1.6, 0, 5.9))], 3, 1, crease=.75) # knurled ring to turn
G1 = [(*SPD, RS), (*HOR, RH), (*VSI, RM), (*ALT, RM), (*CMP, RM), (*AFN, 23)]; G2 = [(*q, 33) for q in (RP1, RP2)] + [(*q, RK) for q in (GT1, GT2, IP1, IP2, OL1, OL2, FU1, FU2, CLK)]; hl = lambda g_: [(x, y, r + 3.1) for x, y, r in g_]
BF = [mm(*q) for q in ((640, 32), (985, 36), (1200, 92), (1395, 185), (1428, 225), (1440, 300), (1336, 890), (1322, 920), (1295, 935), (395, 931), (362, 918), (345, 885), (192, 330), (196, 270), (238, 160), (300, 118))]
LB = [(x - 19, y + 26.4, x + 19, y + 32.4) for x, y in (GT1, GT2, IP1, IP2)] + [((FU1[0] + FU2[0]) / 2 - 22, FU1[1] + 26, (FU1[0] + FU2[0]) / 2 + 22, FU1[1] + 32)]
bc = mm(1150, 700); ins = [(bc[0] + (x - bc[0]) * .993, bc[1] + (y - bc[1]) * .993) for x, y in O]; board(ins, 1.3, hl(G1 + G2) + [(*LFU, 4.6)], LB, 1.3); board(BF, 3.0, hl(G1), [], 1.7)
for x, y, r in G1: flange(x, y, r + 3.4, 3.0, 20 if (x, y) == CMP else 0, 11 if (x, y) == HOR else 0)
for x, y, r in G2: flange(x, y, r + 3.4, 1.3)
for i, q in enumerate(((560, 108), (1064, 108), (1275, 890), (400, 885))): slot_(*mm(*q), 3.0, 3, 40, .4 + i)
def pturn(x, y, rows, m, n=20, cap=2): cl([[P.at(x + r * math.cos(i / n * 2 * math.pi), y + r * math.sin(i / n * 2 * math.pi), z) for i in range(n)] for z, r in rows], m, 1, cap, .5) # turned part on the board
def pbox(x, y, a, b, z0, z1, m, r=1.6): cl([[P.at(x + px, y + py, z) for px, py in rrect(-a / 2 + i, a / 2 - i, -b / 2 + i, b / 2 - i, r, 1)] for z, i in ((z0, 0), (z1 - .4, 0), (z1, .4))], m, 1, 2, .7)
for (x, y), a, b in ((mm(1473, 722), 48, 50), (mm(2165, 722), 46, 50), (mm(228, 955), 56, 48), (mm(565, 1155), 74, 68)): # blank covers
    pbox(x, y, a, b, 1.3, 2.8, 44)
    for i, (px, py) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): slot_(x + px * (a / 2 - 5), y + py * (b / 2 - 5), 2.7, 2, 4, x + i)
x, y = mm(865, 1085); pbox(x, y, 62, 66, 1.3, 9, 3); pbox(x, y, 17, 64, 9, 11, 44) # counters of the ammunition, not connected
for q in (-20.5, 20.5): pbox(x + q, y + 3, 7, 44, 9, 9.6, 44, 1); pbox(x + q, y + 14, 3.2, 20, 9.6, 10, 7, .8); pturn(x + q, y - 25, [(9, 4), (11, 3.6)], 3, 14); pturn(x + q, y + 28.5, [(9, 3), (13, 2.7)], 3, 12)
pbox(x, y - 22, 11, 4, 11, 11.6, 7, 1); pbox(x, y + 24, 11, 4, 11, 11.6, 7, 1); pbox(x, y, 6, 14, 11, 13, 3, 1)
for q in (748, 830, 912, 993): pturn(*mm(q, 1262), [(1.3, 5), (5, 5), (6, 4.2), (6.2, 3.4)], 3); pturn(*mm(q, 1262), [(5.6, 3.6), (7.2, 2.4), (7.6, 1)], 44)
pturn(*LFU, [(1.3, 6.2), (5, 6), (5.6, 5), (1.2, 4.4)], 3, 24, 0)
x, y = mm(2010, 1228); pturn(x, y, [(1.3, 7), (3, 6.4), (3.1, 3.2), (16, 3.2)], 3); cl([[P.at(x + 6 + q * u, y + 7 + b, 15 + h) for q, h, b in [(1, 6 * math.cos(t), 5 * math.sin(t)) for t in [i / 14 * 2 * math.pi for i in range(14)]]] for u in (-24, -23, 0, 23, 24)], 3, 1, 3, .5) # pull handle
INK, PLT = '#c9c8bc', '#4d5156'
class Pl: # plate on a console: x0 its left edge, z0 its front edge, millimetres from there to the right and to the back; black: a box let into the console
    n = 0
    def __init__(s, x0, z0, wd, ln, ax, ay, col=PLT, o=None, d=(0, 0, 1), th=4.5, u=(1, 0, 0), px=8): s.x0, s.z0, s.wd, s.ln = x0, z0, wd, ln; w('plate %d %s %s %s %d %d %d %d %d 0' % (Pl.n, nums(*(o or (x0, .0742, z0))), nums(*u), nums(*d), wd, ln, ax, ay, px), 'paint %d %s 0' % (ln, col), 'block 0 0 %d %d -%s 0 %d 42' % (wd, ln, rn(th, 1), 40 if col == PLT else 3)); Pl.n += 1
    def t(s, a, x, y, h=4, al=0, c=None): w('text "%s" %s %s %s %s %d .15' % (a, rn(x, 1), rn(y, 1), rn(h, 1), c or INK, al)); return s
    def scr(s, d=5):
        for x in (d, s.wd - d):
            for y in (d, s.ln - d): w('screw %s %s 2' % (rn(x, 1), rn(y, 1)), 'cylinder %s %s 2.3 1.9 0 1 4 8 1 %s %s' % (rn(x, 1), rn(y, 1), rn(x, 1), rn(y, 1)))
        return s
    def line(s, *a): w('line %s .5 %d %s' % (INK, len(a) // 2, ' '.join(rn(v, 1) for v in a))); return s
def cyl(x, y, r0, r1, z0, z1, m, seg=16, cap=1): w('cylinder %s %d %d %d %s %s' % (' '.join(rn(v, 2) for v in (x, y, r0, r1, z0, z1)), m, seg, cap, rn(x, 2), rn(y, 2)))
def turn_(c, n, rows, mat, seg=20, cap=2, lobes=0, depth=0, crease=.5): # turned knob on a surface: rows of height and radius, lobes: a star
    n = norm(n); u = norm(cross(n, (0, 0, 1) if abs(n[2]) < .8 else (1, 0, 0))); v = cross(n, u); seg = max(seg, lobes * 8)
    cl([[add(add(c, mul(n, h)), add(mul(u, r * (1 + depth * math.cos(lobes * t)) * math.cos(t)), mul(v, r * (1 + depth * math.cos(lobes * t)) * math.sin(t)))) for t in [i / seg * 2 * math.pi for i in range(seg)]] for h, r in rows], mat, 1, cap, crease)
W0 = -.474
# left, in front: the console rises to the instrument panel. On the slope the red handles of the compressed air (gear in front, flaps behind), oxygen gauge, switch box, oxygen valve
WY, WZ = (.0705, .305), (-.914, -1.032); wz = lambda y: lerp(WZ[0], WZ[1], (y - WY[0]) / (WY[1] - WY[0])); ED = norm((0, WY[0] - WY[1], WZ[0] - WZ[1])); EN = norm((0, -ED[2], ED[1])); EN = EN if EN[2] > 0 else mul(EN, -1)
def edge_(y): return lerp(.327, .296, clamp((y - WY[0]) / (WY[1] - WY[0]), 0, 1)) # inner edge of the slope beside the instrument panel
YS_ = [WY[0] + (WY[1] - WY[0]) * i / 7 for i in range(8)]
cl([[(-lerp(edge_(y), side(wz(y), y, -.016), k), y, wz(y)) for k in (0, .5, 1)] for y in YS_], 40); cl([[(-edge_(y), y, wz(y)) for y in YS_], [(-edge_(y), y, wz(y) - .004 if i else -.99) for i, y in enumerate(YS_)], [(-edge_(y) - .001, y, -1.05) for y in YS_]], 40, crease=.8)
on = lambda x, y, h=0: add((x, y, wz(y)), mul(EN, h))
for x, y, k in ((-.4125, .172, .10), (-.4430, .112, .10)): # red handle in the shape of a rhomb on its hexagonal nut
    turn_(on(x, y), EN, [(0, .0135), (.007, .0135), (.0085, .012), (.0085, .0075), (.018, .0075)], 40, 6, 0, crease=.9); a_ = norm(add(mul(ED, 1), (k, 0, 0))); b_ = cross(EN, a_)
    cl([[add(on(x, y, .018 + h), add(mul(a_, u * q), mul(b_, v * q))) for u, v in ((.031, .0045), (.031, -.0045), (.012, -.0125), (-.012, -.0125), (-.031, -.0045), (-.031, .0045), (-.012, .0125), (.012, .0125))] for h, q in ((0, .93), (.0025, 1), (.011, 1), (.0135, .93))], 18, 1, 3, .6); turn_(on(x, y, .0312), EN, [(0, .0062), (.0008, .006)], 4, 14)
p = Pl(0, 0, 44, 44, 16, 16, '#17181a', on(-.3890, .2235, .0008), ED, 4, (1, 0, 0)); p.scr(4.5); w('circle 22 22 18.5 #0c0d0e #2a2c2e .8', 'line %s 1.1 2 9 24 15.5 23' % INK, *['line %s 1 2 %s' % (INK, ' '.join(rn(v, 1) for v in (22 + 15.5 * math.sin(a), 22 - 15.5 * math.cos(a), 22 + 11.5 * math.sin(a), 22 - 11.5 * math.cos(a)))) for a in (-1.2, -.6, 0, .6, 1.2)], 'fill 17 24.5 3.4 9 #b9b38f', 'fill 23.6 24.5 3.4 9 #b9b38f'); p.t('LEER', 12, 28, 2.4).t('VOLL', 32.4, 28, 2.4).t('SAUERSTOFF', 22, 38, 2.2)
w('line #b9b38f .9 2 22 22 9.5 19', *['cylinder 22 22 %s %s %s %s 3 28 0 22 22' % q for q in ((20.5, 20.5, 0, 2.6), (20.5, 19, 2.6, 3.2), (19, 18.6, 3.2, .3))])
p = Pl(0, 0, 44, 48, 400, 16, '#17181a', on(-.4030, .1600, .0008), ED, 5, (1, 0, 0)); p.scr(4.5); cyl(14, 22, 7, 6, 0, 2.5, 3, 18); w('cylinder 14 22 1.7 1.5 2 15 4 8 0 12 27', 'cylinder 12 27 2.6 3.4 14 20 3 12 1 11 29'); cyl(31, 14, 5.4, 5, 0, 5, 3, 18); w('circle 31 14 3 #38220c #5a5a55 .5'); cyl(30, 31, 8.4, 8.4, 0, 1.6, 4, 22); cyl(30, 31, 7.4, 6.6, 1.6, 6, 3, 22)
turn_(on(-.4120, .0930), EN, [(0, .0105), (.016, .0105)], 40, 18, 0); turn_(on(-.4120, .0930, .016), EN, [(0, .013), (.002, .0165), (.0105, .0165), (.013, .014)], 52, 40, 2, 5, .16); turn_(on(-.4120, .0930, .029), EN, [(0, .0085), (.0008, .008)], 4, 18); turn_(on(-.3680, .0935, .0006), EN, [(0, .0135), (.0002, .0130)], 3, 24)
# in front of the levers: pressure of the compressed air for emergencies, four knurled buttons (flaps and gear), three position lights in black holders
p = Pl(-.44, -1.02, 20, 10, 16, 780, '#a8901a', (-.44, .02, -1.02)); w('fill 0 0 6 10 #a8901a', 'fill 7 0 6 10 #b41c14', 'fill 14 0 6 10 #d6d4c8'); COL = lambda i: 'sq %s 42 ' + '%s %s ' * 4 % (((16 + (3 + 7 * i) * 8) / 4096, 820 / 4096) * 4); YEL = COL(0) # patches of yellow, red and white in the picture, for painted bands
def band(x, y, r, a0, a1, c): # painted mark on the ring of an instrument, degrees from the top
    n = max(2, round((a1 - a0) / 9)); q = lambda a, r_: P.at(x + r_ * math.sin(a * D_), y - r_ * math.cos(a * D_), 6.1)
    for i in range(n): a, b = lerp(a0, a1, i / n), lerp(a0, a1, (i + 1) / n); w(COL(c) % nums(*q(a, r + .7), *q(a, r + 2.7), *q(b, r + 2.7), *q(b, r + .7)) + nums(*P.n, *P.n))
D_ = math.pi / 180
for q in (RP1, RP2): band(*q, 33, -150, -11, 2); band(*q, 33, -11, 128, 1)
for q in (GT1, GT2): band(*q, RK, -70, -4, 2); band(*q, RK, -4, 70, 1)
for q in (IP1, IP2): band(*q, RK, -100, 48, 2); band(*q, RK, 48, 260, 1)
for q in (FU1, FU2): band(*q, RK, -62, -30, 1); band(*q, RK, -30, 62, 2); band(*q, RK, 62, 298, 0)
# needle and ball in the horizon, cut out of the picture of the panel
def cut_(at, src, pts_, k=1): w('quaduv ' + ' '.join(nums(*P.at(at[0] + x * k, at[1] + y * k, z)) for x, y, z in pts_) + ' 8 ' + ' '.join('%.5f %.5f' % P.uv(src[0] + x, src[1] + y) for x, y, _ in pts_))
for i in range(10): a, b = [-.46 + .92 * (i + q) / 10 for q in (0, 1)]; cut_(HOR, TB, [(RH * R_ * math.sin(t), RH * (-.55 + R_ * math.cos(t)), 1.2) for R_, t in ((1.075, a), (1.265, a), (1.265, b), (1.075, b))])
cut_((HOR[0], HOR[1] - RH * .56), TB, [(RH * x, RH * y, 1.2) for x, y in ((-.40, -.70), (.40, -.70), (.40, -.42), (-.40, -.42))], .5)
p = Pl(W0, -.912, 132, 182, 1088, 16, px=6); gx, gy = 34, 27; cyl(gx, gy, 20.5, 20, 0, 3, 52, 28, 0); cyl(gx, gy, 20, 18.4, 3, 3, 52, 28, 0); w('circle %d %d 16.5 #0c0d0e' % (gx, gy), *['line %s .8 2 %s' % (INK, ' '.join(rn(v, 1) for v in (gx + 15.5 * math.sin(a), gy - 15.5 * math.cos(a), gx + 12.5 * math.sin(a), gy - 12.5 * math.cos(a)))) for a in [-2.2 + i * .55 for i in range(9)]], 'line #b9b38f .9 2 %d %d %d %d' % (gx, gy, gx - 2, gy - 13)); p.t('KG/CM2', gx, gy + 10, 2.2).t('80', gx, gy - 10, 2.6).t('40', gx - 8.5, gy - 6.5, 2.6).t('120', gx + 8.5, gy - 6.5, 2.6)
w('face %d %d 36 36 3.2 61' % (gx - 18, gy - 18), *['cylinder %d %d %s %s %s %s 52 28 0 %d %d' % (gx, gy, *q, gx, gy) for q in ((18.5, 18.5, 0, 4.6), (18.5, 17, 4.6, 4.6), (17, 16.6, 4.6, .3))])
tex = lambda x0, z0, h, src, k: lambda x, y: ((x0 + x * k / 1000, h, z0 + y * k / 1000), P.uv(src[0] + x, src[1] + y)) # a piece of the picture of the panel lying on a console
def lay(T_, *q): w('quaduv ' + ' '.join(nums(*T_(*c)[0]) for c in q) + ' 8 ' + ' '.join('%.5f %.5f' % T_(*c)[1] for c in q))
for i in range(3): # position lights of the three wheels: red when up, green when down
    x = 87 + i * 14; w('block %s 5 13 54 0 4 3 3' % rn(x - 6.5, 1)); [cyl(x, y, 1.7, 1.5, 4, 4.8, 4, 8) for y in (9.5, 54.5)]; w('block %s 16 6 32 4 4.2 44 44' % rn(x - 3, 1))
    for y, q in ((21, -12), (43, 12)): lay(tex(W0 + x / 1000, -.912 + y / 1000, .0742 + .0046, (WL_[i][0], WL_[i][1] + q), .9), (-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6))
w('block 82 72 3 24 0 20 40 40', 'block 70 82 27 3 0 1.5 40 40') # guard between the two pairs of buttons
TX_, TY_ = 104, 146; T_ = tex(W0 + TX_ / 1000, -.912 + TY_ / 1000, .0742 + .0022, TRM, 1); n = 24
for i in range(0, n, 2): lay(T_, (0, 0), *[(19.6 * math.cos((i + q) / n * 2 * math.pi), 19.6 * math.sin((i + q) / n * 2 * math.pi)) for q in (0, 1, 2)])
def flp_(x, y, r, z0, z1, m=3): cl([[(W0 + (x + q * math.cos(t)) / 1000, .0742 + h, -.912 + (y + q * math.sin(t)) / 1000) for q, t in [((r + max(0, -math.cos(4 * t)) ** 1.3 * r * .25) * k, t) for t in [i / 48 * 2 * math.pi for i in range(48)]]] for h, k in ((z0, 1), (z1, 1), (z1 + .0006, .97))], m, 1, 2, .6)
flp_(TX_, TY_, 23, 0, .0014); w(*['cylinder %d %d %s %s %s %s 3 30 0 %d %d' % (TX_, TY_, *q, TX_, TY_) for q in ((22.4, 22.4, 0, 5), (22.4, 21, 5, 5.8), (21, 19.6, 5.8, 2.2))]); [cyl(TX_ + 20.6 * a, TY_ + 20.6 * b, 2.4, 2, 2, 3.2, 4, 10) for a in (-1, 1) for b in (-1, 1)]
flp_(54, 150, 14, 0, .003, 52); cyl(54, 150, 11, 10.5, 3, 5, 52, 24); cyl(54, 150, 7.5, 7, 5, 6.5, 4, 20)
p = Pl(0, 0, 66, 7, 16, 880, '#0c0d0e', (-.3415, .0752, -.732), (1, 0, 0), 1, (0, 0, -1), 8); w('frame .5 .5 65 6 %s .4' % INK); p.t('SCHWANZLASTIG←→KOPFLASTIG', 33, 3.6, 2.45)
p = Pl(W0, -.728, 132, 224, 2160, 16); w('fill 121 40 5.4 124 #08090a', 'block 118.6 38 2 128 0 1.2 40 40'); p.t('VOLL', 24, 60, 3.6).t('LEER', 24, 166, 3.6).line(38, 60, 44, 60).line(38, 166, 44, 166)
for x in (59.5, 99.5): w('fill %s 52 11 122 #08090a' % rn(x - 5.5, 1)); [w('block %s 50 2.4 126 0 1.8 40 40' % rn(x + d, 1)) for d in (-8, 5.6)]
w('block 48 40 63 9 0 2.4 40 40', 'block 48 177 63 12 0 2.6 40 40'); [cyl(x, y, 4, 3.6, 2.6, 3.6, 40, 14) for x, y in ((54, 183), (105, 183), (54, 44.5), (105, 44.5))]
for i in range(4): cyl(12 + i % 2 * 108, 24 + i // 2 * 190, 3.6, 3.2, 0, 1.2, 40, 12)
# toothed quadrant that holds the throttles
TQ = [(-.62 + math.sin(a) * r, .040 + math.cos(a) * r) for i in range(61) for a, r in [(-1.0 + i / 60 * 2, .058 - .011 * (.5 + .5 * clamp(3 * math.sin(i / 60 * 2 * math.pi * 7), -1, 1)))]]; cl([[(-.4000, y, z) for z, y in TQ], [(-.3895, y, z) for z, y in TQ]], 40, 0, crease=.6)
for x in (-.4000, -.3895): cl([[(x, y, z) for z, y in TQ], [(x, .060, clamp(z, -.655, -.585)) for z, y in TQ]], 40, 0, crease=.9)
# behind the throttles a bare board: crank wheel and red handwheel. No labels are known for them
p = Pl(W0, -.501, 132, 262, 16, 1120, px=4); w('fill 30 160 26 60 #08090a'); [cyl(x, y, 3.8, 3.2, 0, 2.4, 52, 10) for x, y in ((12, 154), (12, 226), (72, 226), (72, 154), (120, 12), (12, 12), (120, 250))]
turn_((-.430, .0742, -.315), (.10, 1, .16), [(0, .0075), (.030, .0075), (.0301, .010), (.034, .010), (.0345, .033), (.0335, .0355), (.0335, .0375), (.0475, .0375), (.0480, .0360), (.037, .0345), (.0365, .004)], 52, 40, 2, 0, 0, .6)
HN_ = norm((.10, 1, .16)); hp_ = add((-.430, .0742, -.315), mul(HN_, .037)); tu(D, [add(add(hp_, (.004, 0, .022)), mul(HN_, h)) for h in (0, .012, .0125, .034, .036)], [.0035, .0035, .0055, .0068, .005], 4, 14)
p = Pl(W0, -.236, 132, 226, 560, 1120, px=4); [cyl(x, y, 3.6, 3.2, 0, 1.2, 40, 12) for x, y in ((10, 10), (122, 10), (10, 214), (122, 214), (122, 112))]
turn_((-.425, .0742, -.155), (.06, 1, .22), [(0, .021), (.004, .021), (.0045, .017), (.017, .015)], 40, 6, 0, crease=.9); turn_((-.425, .0742, -.155), (.06, 1, .22), [(.016, .011), (.020, .017), (.0205, .032), (.022, .0385), (.0255, .0400), (.0290, .0385), (.0305, .034), (.0295, .017), (.0240, .013), (.0240, .008)], 18, 40, 0, 0, 0, .3); turn_((-.425, .0742, -.155), (.06, 1, .22), [(.0235, .013), (.0285, .008), (.029, .006)], 44, 20)
# red placard on the wall and the seams of rivets beside it
WL = lambda z, y, g_=-.0232: (-side(z, y, g_), y, z); wd_ = norm(sub(WL(-.72, .165), WL(-.72, .240))); p = Pl(0, 0, 118, 62, 16, 2200, '#8e1512', add(WL(-.655, .238), (.002, 0, 0)), wd_, .6, (0, 0, -1), 6); w('frame 4 4 110 54 #d8d2c4 1'); p.t('BEI FAHRWERKS-', 59, 15, 6.5, 0, '#d8d2c4').t('FUNKTIONSUNTERBRECHUNG', 59, 30, 5.6, 0, '#d8d2c4').t('ERST AUS', 59, 45, 7, 0, '#d8d2c4')
for z0, dz in ((-.60, .05), (-.24, .05)):
    for i in range(11):
        for q in (0, .034): y = .092 + i * .021; z = z0 + q + dz * (1 - i / 10); bolt(SIDE, (side(z, y, -.0215), y, z), (-1, .4, 0), .0034, .0018, 40)
for i in range(16): z = -.88 + i * .062; bolt(SIDE, (side(z, .083, -.0215), .083, z), (-1, .4, 0), .0034, .0018, 40)
# right, in front: circuit breakers behind the slots of a stepped cover on the wall
BP = [(.376, .070), (.376, .080), (.396, .081), (.396, .103), (.374, .104), (.3725, .108), (.392, .146), (.356, .154), (.356, .160), (.376, .161), (.376, .181), (.354, .182), (.3525, .186), (.371, .222), (.336, .230), (.336, .236), (.348, .278), (.342, .286)]; ZB = (-.985, -.705)
for a, b, m in ((0, 3, 40), (2, 4, 3), (4, 7, 40), (6, 8, 3), (7, 10, 40), (9, 11, 3), (11, 14, 40), (13, 15, 3), (14, 18, 40)): cl([[(x, y, z) for x, y in BP[a:b]] for z in ZB], m, crease=.8)
for ze, s_ in ((ZB[0], -1), (ZB[1], 1)):
    for a, b in ((.070, .104), (.104, .154), (.154, .182), (.182, .230), (.230, .290)): xi = min(x for x, y in BP if a - 1e-6 <= y <= b + 1e-6) - .003; bx_ = [(xi, a), (xi, b), (side(ze, b, -.012), b), (side(ze, a, -.012), a)]; cl([[(x, y, ze - .0015) for x, y in bx_], [(x, y, ze + .0015) for x, y in bx_]], 40, 1, 3, .9)
for y0, x0, n0 in ((.092, .396, 10), (.171, .376, 11)):
    for i in range(n0):
        z = -.955 + i * .0235 + (.006 if i > 5 else 0); w('rbox %s .016 .019 .019 44 .08 0' % nums(x0 - .004, y0 - .001, z)); turn_((x0 - .012, y0 - .004, z + .003), (-1, .12, 0), [(0, .0052), (.011 if (i * 7 + n0) % 5 else .016, .0052), (.012 if (i * 7 + n0) % 5 else .017, .0044)], 15, 14); turn_((x0 - .012, y0 + .0055, z - .0055), (-1, .12, 0), [(0, .0028), (.005, .0028), (.0055, .0022)], 15, 10)
p = Pl(.330, -.985, 30, 270, 1968, 1920); w('fill 5 118 16 52 #17120b', 'frame 5 118 16 52 #6b5a35 1.4', 'fill 10 123 6 42 #a9a593'); w('block 6 40 16 26 0 1.6 3 3', 'cylinder 14 53 1.8 1.6 1.6 11 4 8 1 14 57')
# radio: two black boxes let into the board; outside of them two brown knobs, behind them two switches with metal wings and two red buttons
p = Pl(.330, -.700, 142, 340, 1100, 1920, px=6); [cyl(x, y, 3.6, 3.2, 0, 1.2, 40, 12) for x, y in ((8, 12), (134, 12), (8, 118), (84, 118), (8, 326), (134, 326), (8, 250), (134, 176))]
for y, ln in ((38, 72), (140, 104)): w('block 13 %d 66 2 0 1.4 40 40' % (y - 2), 'block 13 %d 66 2 0 1.4 40 40' % (y + ln), 'block 11 %d 2 %d 0 1.4 40 40' % (y - 2, ln + 4), 'block 79 %d 2 %d 0 1.4 40 40' % (y - 2, ln + 4), 'fill 13 %d 66 %d #141414' % (y, ln))
p.t('KNOPF', 28, 100, 4.4).t('ZIEHEN', 28, 106.5, 4.4); cyl(24, 52, 7.5, 7.5, 0, 1.2, 4, 20); cyl(24, 52, 6, 6, 1.2, 1.4, 3, 20); cyl(52, 50, 5, 4.4, 0, 9, 45, 14); cyl(70, 96, 3.4, 3, 0, 1.4, 4, 12); cyl(20, 74, 3.4, 3, 0, 1.4, 4, 12)
cyl(46, 80, 12, 11, 0, 3, 3, 24); w('knob 46 80 11 21 35 64 0 13 34 4')
cyl(44, 174, 20, 19, 0, 1.6, 44, 32); cyl(44, 174, 14.5, 13.5, 1.6, 13, 3, 28); w('arc 44 174 26 -2.6 -.7 #cfc48a .8', 'arc 44 174 29.5 -2.6 -.7 #cfc48a .8', *['line #cfc48a 1 2 %s' % ' '.join(rn(v, 1) for v in (44 + 26 * math.sin(a), 174 - 26 * math.cos(a), 44 + 29.5 * math.sin(a), 174 - 29.5 * math.cos(a))) for a in (-2.6, -2.1, -1.6, -1.15, -.7)], 'block 42 157 4 6 13 13.8 45 45', 'block 42 185 4 6 13 13.8 45 45', 'block 35 210 22 26 0 1.4 3 3'); cyl(44, 223, 7, 6, 1.4, 16, 3, 20); cyl(44, 223, 4.6, 4.4, 16, 16.8, 45, 16); w('block 44 213 14 6 9 14 3 3')
flp = lambda x, y, r: cl([[(.330 + (x + q * math.cos(t)) / 1000, .0742 + h, -.700 + (y + q * math.sin(t)) / 1000) for q, t in [((r + max(0, -math.cos(4 * t)) ** 1.3 * r * .25) * k, t) for t in [i / 64 * 2 * math.pi for i in range(64)]]] for h, k in ((0, 1), (.0025, 1), (.0032, .97))], 3, 1, 2, .6)
flp(112, 76, 23); cyl(112, 76, 22, 21, 3, 5.5, 64, 32); w('knob 112 76 14 25 -20 64 0 15 40 64'); [cyl(112 + 21.5 * a, 76 + 21.5 * b, 3, 2.6, 3, 4.2, 4, 10) for a in (-1, 1) for b in (-1, 1)]
cyl(112, 166, 20, 19.5, 0, 1, 52, 28); cyl(112, 166, 16, 16, 1, 1.2, 3, 28); turn_((.442, .0755, -.534), (0, 1, 0), [(.004, .012), (.006, .0165), (.013, .0165), (.0155, .0135)], 64, 40, 2, 8, .10); cyl(112, 166, 3.6, 3.2, 16.5, 17.4, 4, 10)
for y in (206, 292): w('block 104 %d 16 50 0 1.2 52 52' % (y - 30), 'cylinder 112 %d 2.4 2.2 0 16 52 10 0 112 %d' % (y - 2, y + 2)); [w('cylinder 112 %s %s %s %s %s 4 14 1 112 %s' % tuple(rn(v, 1) for v in q)) for q in ((y - 8, 5, 5.4, 16, 21, y - 9), (y + 1, 4, 4.4, 17, 22, y), (y + 10, 5, 5.4, 16, 21, y + 9))]
w('block 88 268 40 64 0 .8 52 52')
for y in (274, 322): cyl(112, y, 9, 8.6, .8, 4, 3, 22); cyl(112, y, 6, 6, 4, 17, 52, 18, 0); cyl(112, y, 6, 5.2, 17, 18.5, 18, 18)
# on the wall above: arched plate with the crank that ends in a red disc, and a round plug
WR = lambda z, y, g_=-.0215: (side(z, y, g_), y, z); ar = [(-.500 + .078 * math.cos(a) * (1 if math.sin(a) > 0 else 1), .150 + .082 * math.sin(a)) for a in [i / 24 * math.pi for i in range(25)]]; ar = [(ar[0][0], .078)] + ar + [(ar[-1][0], .078)]
lo(D, [[add(WR(z, y), (-d, .3 * d, 0)) for z, y in ar] for d in (-.002, .013)], L40, crease=.8, k=4); lo(D, [[add(WR(z, y), (-d, .3 * d, 0)) for z, y in ar] for d in (.013, .0115)], L40, k=4)
for i in range(3, 25, 3): z, y = ar[i]; z, y = lerp(z, -.500, .12), lerp(y, .14, .12); bolt(D, WR(z, y), (-1, .4, 0), .0038, .002, L40)
pv = add(WR(-.470, .112), (-.004, 0, 0)); turn_(pv, (-1, .3, 0), [(-.004, .020), (.006, .019), (.012, .014), (.018, .014)], 40, 24); arm = [add(pv, (-.020, .002, .008)), add(pv, (-.021, .010, -.004)), (.400, .185, -.560), (.392, .212, -.600), (.384, .222, -.640), (.383, .222, -.662)]
lo(D, sweep(spline(arm, 3), rrect(-.003, .003, -.0095, .0095, .001, 1), [(0, .8, .6)] * 16), L40, 1, 3, .7, 4); turn_((.372, .222, -.668), (1, .1, -.1), [(0, .009), (.0002, .017), (.0025, .0195), (.017, .0195), (.0195, .017), (.0196, .008)], 18, 28, 3); turn_((.3715, .222, -.668), (1, .1, -.1), [(0, .007), (.001, .007)], 4, 16)
cp = add(WR(-.255, .165), (-.018, 0, 0)); tu(D, [add(cp, (0, y, 0)) for y in (-.030, -.027, .004, .0045, .009, .0095, .016)], [.013, .016, .016, .0185, .0185, .013, .013], L40, 22); tu(D, [add(cp, (0, y, 0)) for y in (.016, .0185)], .0105, 4, 20)
for q in (-.026, .026): bolt(D, add(WR(-.255 + q, .170), (-.002, 0, 0)), (-1, .4, 0), .008, .006, L40)
for i in range(4): a = i * math.pi / 2; tu(D, [add(cp, (.0048 * math.cos(a), .0186, .0048 * math.sin(a))), add(cp, (.0048 * math.cos(a), .0190, .0048 * math.sin(a)))], .0018, 3, 8)
# flat lever on the side panel on the left
lv = [(-.3245, -.200, -.690), (-.320, -.120, -.700), (-.318, -.045, -.708), (-.318, .010, -.712)]; lo(D, [[add(p, (h, 0, b * q)) for h, b in ((0, -1), (.005, -.8), (.007, 0), (.005, .8), (0, 1))] for p, q in zip(spline(lv, 4), [.017 - .007 * (i / 12) ** 2 for i in range(12)] + [.004])], L40, crease=.3, k=4)
# ---------------------------------------------------------------- controls that move: hinges and click zones as they always were
w('mesh cabin')
for n, x in (('thrL', -.415), ('thrR', -.375)):
    s = -1 if n == 'thrL' else 1; w('mesh ' + n); cl([[(x + a, y, -.62 + b) for a, b in rrect(-.0028, .0028, -d, d, .0018, 1)] for y, d in ((.045, .010), (.10, .0085), (.170, .0085))], 40, 1, 2, .6) # flat arm, on it a turned grip with a yellow band; the cables run up in a grey hose
    for h, m in ((((-.0032, .0150), (-.0030, .0196), (.0030, .0196), (.0032, .0186)), 40), (((.0105, .0186), (.0107, .0200), (.0165, .0200), (.0167, .0190)), 7), (((.0167, .0190), (.0185, .0190), (.0215, .0165), (.0225, .0115)) if s < 0 else ((.0167, .0190), (.0215, .0186), (.0245, .0160), (.0255, .0110), (.0290, .0105), (.0292, .0078)), 3)):
        q = [(x + s * a, .180, -.62) for a, _ in h]; ct(q, [r for _, r in h], m, 28, 0)
    for i in range(28): c_, d_ = [((i + k) / 28 * 2 * math.pi) for k in (0, 1)]; R0 = lambda a, t: (x + s * a, .180 + .0184 * math.cos(t), -.62 + .0184 * math.sin(t)); w(YEL % nums(*R0(.003, c_), *R0(.0107, c_), *R0(.0107, d_), *R0(.003, d_)) + nums(0, math.cos(c_), math.sin(c_), 0, math.cos(d_), math.sin(d_)))
    ct([(x + s * .0224, .180, -.62), (x + s * .0230, .180, -.62)], .0115, 3, 20); ct([(x - s * .0031, .180, -.62), (x - s * .0033, .180, -.62)], .0150, 40, 24)
    if s > 0: ct([(x + .0290, .180, -.62), (x + .0335, .180, -.62), (x + .0345, .180, -.62)], [.0072, .0072, .0055], 4, 20)
    ct(spline([(x + s * .008, .070, -.612), (x + s * .008, .110, -.606), (x + s * .007, .140, -.605), (x + s * .007, .158, -.610)], 3), .0055, 40, 12); ct([(x + s * .007, .156, -.610), (x + s * .008, .172, -.614)], .0022, 3, 8)
    w('pivot %s %s .02 -.62 1 0 0' % (n, f(x)))
w('hot thr -.395 .18 -.62 .055', 'mesh trimW')
al = spline([(-.3505, .050, -.640), (-.3505, .078, -.655), (-.3505, .083, -.690), (-.3508, .088, -.722), (-.3515, .098, -.743), (-.3545, .115, -.752), (-.3570, .132, -.753)], 3); up_ = [norm(cross((1, 0, 0), sub(al[min(i + 1, len(al) - 1)], al[max(i - 1, 0)]))) for i in range(len(al))]
cl(sweep(al, rrect(-.0016, .0016, -.0085, .0085, .0007, 1), up_), 40, 1, 3, .7); ct([(-.3645, .135, -.753), (-.363, .135, -.753), (-.349, .135, -.753), (-.3475, .135, -.753)], [.0145, .0168, .0168, .0145], 18, 30); ct([(-.3475, .135, -.753), (-.3469, .135, -.753)], .0052, 4, 16) # lever of the tailplane: slides in its slot
w('hot trimw -.356 .135 -.753 .024')
# flaps (outer pair) and gear (inner pair), as the pilot's handbook of 1946 numbers them: the red button in front is out and down, the blue one behind it in and up; the one that was pressed last stays in
for nm, x, y, m in (('flapD', 58, 74, 18), ('flapU', 56, 97, 47), ('gearD', 107, 76, 18), ('gearU', 105, 99, 47)):
    x, z = W0 + x / 1000, -.912 + y / 1000; w('mesh ' + nm); ct([(x, .062, z), (x, .0835, z)], .0036, 4, 12, 0); ct([(x, .0835, z), (x, .0842, z), (x, .0958, z), (x, .0965, z)], [.0056, .0063, .0063, .0056], 52, 20); ct([(x, .0964, z), (x, .0970, z)], .0054, m, 20); w('hot %s %s .015' % (nm[:4] + ('dn' if nm[4] == 'D' else 'up'), nums(x, .092, z)))
w('mesh cabin'); x, y = SWI; pbox(x, y, 19, 52, 1.3, 7, 3, 2.5); pbox(x, y + 5, 11, 22, 7, 7.5, 44, 1.2); [slot_(x, y + q, 6.8, 2.6, 4, q) for q in (-20, 21)]; pturn(x, y - 11, [(7, 1.8), (8, 1.5)], 44, 10)
w('mesh mag'); cl([[P.at(x + px, y + 5 - 3 - h * .30 + py, 4 + h) for px, py in rrect(-3.4 * k, 3.4 * k, -3 * k, 3 * k, .8, 1)] for h, k in ((0, 1), (11, 1), (12, .8))], 3, 1, 2, .7); w('pivot mag ' + nums(*P.at(x, y + 5, 4)) + ' ' + nums(*P.u), 'hot eng ' + nums(*P.at(x, y + 4, 9)) + ' .022') # engines on and off
# stick: tube in a boot (a cap around its hinge, so that it never leaves the ring in the floor), grip KG 13 with trigger and buttons
w('mesh stick'); rv = lambda R_, h, n=28: [(R_ * math.cos(i / n * 2 * math.pi), h, -.72 + R_ * math.sin(i / n * 2 * math.pi)) for i in range(n)]
bp = [(.200 * math.sin(a * D_), -.42 + .200 * math.cos(a * D_)) for D_ in (math.pi / 180,) for a in (50, 40, 32, 25)] + [(.068, -.226), (.062, -.214), (.056, -.214), (.050, -.202), (.044, -.2015), (.039, -.189), (.034, -.188), (.029, -.174), (.0225, -.170), (.0215, -.160), (.0185, -.158)]; cl([rv(*q) for q in bp], 44, 1, crease=.2, k=3); ct([(0, -.166, -.72), (0, -.162, -.72)], .0232, 4, 20)
ct([(0, -.20, -.72), (0, -.085, -.7195)], .0135, 3, 18); ct([(0, -.090, -.7195), (0, -.0895, -.7195), (0, -.081, -.7193), (0, -.0805, -.7193), (0, -.020, -.7150), (0, .008, -.7060), (0, .0125, -.7040)], [.0170, .0196, .0196, .0176, .0172, .0168, .0172], 7, 24) # black tube, above it the light casting that carries the grip
ct([(0, .004, -.7070), (0, .012, -.7043)], .0180, 3, 24); ct([(-.014, .002, -.706), (-.034, .002, -.704)], .0098, 3, 20); [ct([(x0, .002, -.704), (x1, .002, -.704)], r, 7 if m else 3, 20) for x0, x1, r, m in ((-.034, -.0385, .0110, 1), (-.0385, -.0405, .0085, 0), (-.0405, -.0450, .0085, 1), (-.0450, -.0500, .0050, 0))] # button on the left below the grip
cl([[(x, y, -.7150 + .0196 + h - (y + .05) * .06) for x, y in rrect(-.0045, .0045, -.072, -.034, .004, 2)] for h in (-.004, .0005)], 7, 1, 2, .8); [ct([(0, y, -.6985), (0, y, -.6942)], .0024, 3, 8) for y in (-.066, -.041)]
gr = spline([(.012, -.7043, .0155, .0185), (.030, -.7000, .0165, .0205), (.055, -.6965, .0172, .0220), (.080, -.6955, .0168, .0205), (.105, -.6975, .0170, .0215), (.130, -.7025, .0172, .0215), (.1395, -.7050, .0168, .0208)], 3)
cl([[(math.cos(i / 24 * 2 * math.pi) * a, y + math.sin(i / 24 * 2 * math.pi) * b * -.12, z + math.sin(i / 24 * 2 * math.pi) * b + (.0012 * math.cos((y - .035) / .0205 * 2 * math.pi) if .03 < y < .12 and i > 13 and i < 23 else 0)) for i in range(24)] for y, z, a, b in gr], 3, 1, 2, .2)
# head: light casting, on top a round black button, in front the fork with the trigger folded over it, on the left a button in a clip
HT = lambda q, y, k=1: [(math.copysign(abs(math.cos(t)) ** .9, math.cos(t)) * .0176 * k * (1 if math.sin(t) > 0 else 1 - .22 * abs(math.sin(t))), y - math.sin(t) * .0034 + (.004 if math.sin(t) < -.5 else 0) * q, -.7055 + (math.sin(t) * (.0212 if math.sin(t) > 0 else .0350)) * k) for t in [i / 28 * 2 * math.pi for i in range(28)]]
cl([HT(0, .139, .97), HT(0, .1395), HT(0, .1580), HT(1, .1625, .95), HT(1, .1645, .82)], 7, 1, 2, .55)
ct([(0, .1625, -.698), (0, .1665, -.6985), (0, .1675, -.6986)], [.0085, .0085, .0072], 3, 22); ct([(0, .1675, -.6986), (0, .1690, -.6988)], .0050, 52, 16)
for x in (-.0125, .0095): cl([[(x + d, .150 + v, -.738 + u) for u, v in ((.004, 0), (-.006, .004), (-.0085, .016), (-.004, .021), (.003, .017), (.012, .012))] for d in (0, .003)], 7, 1, 3, .8)
ct([(-.0135, .1655, -.7430), (.0135, .1655, -.7430)], .0026, 4, 12)
cl([[(x, y, z) for x in (-.006, 0, .006)] for y, z in ((.1685, -.7420), (.1660, -.7475), (.152, -.7490), (.134, -.7440), (.121, -.7360), (.117, -.7325), (.120, -.7310), (.136, -.7395), (.152, -.7440), (.1625, -.7430), (.1685, -.7420))], 3, crease=.5); ct([(-.0165, .143, -.700), (-.0265, .143, -.697), (-.0275, .143, -.6967)], [.0075, .0075, .0062], 44, 18)
cl([[(-.0165 - d, .143 + r * math.cos(t), -.700 + d * .3 + r * math.sin(t)) for t in [math.pi * (i / 12 * 1.3 - .15) for i in range(13)] for r in (.0092,)] for d in (0, .008)], 3, crease=.4)
for n, x in (('pedL', -.17), ('pedR', .17)): # foot plate with ribs and strap, on two arms that come out of the floor
    PQ = lambda q, d, x_=0: (x + x_, -.272 + .905 * q + .42 * d, -1.105 - .42 * q + .905 * d) # up the plate, off it
    w('mesh ' + n); cl([[PQ(q, d, a * (1 - .16 * sm(.05, .15, q))) for a, q in rrect(-.051 + i, .051 - i, 0 + i, .150 - i, .012, 3)] for d, i in ((-.008, .002), (-.006, 0), (0, 0), (.002, .002))], 40, 1, 3, .6)
    for a0 in (-.028, 0, .028): cl([[PQ(.040 + v, .0025, a0 * (1 + .1 * (v < 0)) + u) for u, v in rrect(-.0070, .0070, -.020, .020, .0065, 3)], [PQ(.040 + v, .0030, a0 * (1 + .1 * (v < 0)) + u) for u, v in rrect(-.0068, .0068, -.0198, .0198, .0065, 3)]], 3, 1, 2, .9) # openings
    HC = [math.pi * i / 16 for i in range(17)]; cl([[PQ(.006 - .024 * math.sin(a), d, .052 * math.cos(a)) for a in HC] for d in (-.004, .032)], 40, crease=.3); cl([[PQ(.006 - .0265 * math.sin(a), d, .0545 * math.cos(a)) for a in HC] for d in (.032, -.004)], 40, crease=.3); cl([[PQ(.006 - r * math.sin(a), .032, q * math.cos(a)) for a in HC] for r, q in ((.024, .052), (.0265, .0545))], 40, crease=.3) # cup for the heel
    for i in range(3): cl([[PQ(.108 + i * .013 + a, d, s * .038) for s in (-1, 0, 1)] for a, d in ((-.004, .0015), (-.002, .0040), (.002, .0040), (.004, .0015))], 40, crease=.6)
    st = [PQ(.085 + .010 * math.sin(a), .006 + .062 * math.sin(a) ** .7, -.053 * math.cos(a)) for a in [math.pi * i / 14 for i in range(15)]]; cl(sweep(st, [(-.016, 0), (-.016, .003), (.016, .003), (.016, 0)], [norm(sub(p, PQ(.085, -.01))) for p in st]), 51, 1, 3, .8)
    for s in (-.036, .036): ct([PQ(.02, -.012, s), PQ(-.03, -.03, s), PQ(-.09, -.05, s)], .009, L44, 10)
    ct([PQ(.012, -.014, -.045), PQ(.012, -.014, .045)], .010, L44, 12)
shape += ['part cabin'] + D + ['both'] + SIDE + ['end']
