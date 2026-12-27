# Both cockpits of the Bücker, read by shape_bu131.py: rims, windscreens, headrest, centre section, steel tube frame, seats (all in [shape], also seen from outside), then the fittings of the rear seat ([cockpit])
def num(v, d=4):
    s = ('%.*f' % (d, v)).rstrip('0').rstrip('.'); s = s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s; return '0' if s in ('', '-0', '-') else s
def sheet3(rs, mat, crease=.35, closed=False, caps=0, d=4): # loft with short numbers
    return ['loft %s%s%s crease=%s' % (mat, '' if closed else ' open=1', ' caps=%d' % caps if caps else '', f(crease))] + [' '.join(num(v, d) for p in r for v in p) for r in rs]
def twist(pts): # where the statement tube turns its rings over, it takes another reference where a path becomes steep in z
    n = len(pts); last = None
    for i in range(n):
        d = norm(sub(pts[min(i + 1, n - 1)], pts[max(i - 1, 0)])); q = norm(cross(d, (1, 0, 0) if abs(d[2]) > .8 else (0, 0, 1)))
        if last and sum(a * b for a, b in zip(q, last)) < .75: return i
        last = q
    return 0
def hose(pts, r, seg): # rings of a tube that follow the path without turning
    n = len(pts); T_ = [sub(pts[min(i + 1, n - 1)], pts[max(i - 1, 0)]) for i in range(n)]; T_ = [norm(t if math.hypot(*t) > 1e-7 else sub(pts[-1], pts[0])) for t in T_]; q = norm(cross(T_[0], (0, 0, 1) if abs(T_[0][2]) < .7 else (0, 1, 0))); rs = []
    for p, t, a in zip(pts, T_, r): q = norm(sub(q, mul(t, sum(x * y for x, y in zip(q, t))))); v = cross(q, t); rs.append([add(p, add(mul(q, a * math.cos(k)), mul(v, a * math.sin(k)))) for k in [2 * math.pi * j / seg for j in range(seg)]])
    return rs
def pipe(pts, r, mat, seg=12, asp=1, caps=1, d=4):
    r = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    if asp == 1 and len(pts) > 2 and twist(pts): return sheet3(hose(pts, r, seg), mat, .45, True, 3 if caps else 0)
    return ['tube %s seg=%d%s%s' % (mat, seg, ' asp=' + f(asp) if asp != 1 else '', '' if caps else ' caps=0')] + [' '.join(num(v, d) for v in (*p, q)) for p, q in zip(pts, r)]
def curve(P, n): # smooth line through points of any dimension, n steps per piece
    N = len(P); o = []; g = lambda i: P[max(0, min(N - 1, i))]
    for i in range(N - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, e)))
    return o + [tuple(P[-1])]
def spread(line, n, k=.6): # n + 1 points of a line: the share k goes where it bends, the rest is even
    N = len(line); A = [0]; B = [0]
    for i in range(1, N):
        A.append(A[-1] + math.dist(line[i - 1], line[i])); t = 0
        if 1 < i < N - 1: u, v = norm(sub(line[i], line[i - 1])), norm(sub(line[i + 1], line[i])); t = math.acos(clamp(sum(p * q for p, q in zip(u, v)), -1, 1))
        B.append(B[-1] + t)
    S_ = [(1 - k) * a / A[-1] + k * b / (B[-1] or 1) for a, b in zip(A, B)]; o = []; j = 0
    for i in range(n + 1):
        while j < N - 2 and i / n > S_[j + 1]: j += 1
        o.append(mix(line[j], line[j + 1], clamp((i / n - S_[j]) / (S_[j + 1] - S_[j] or 1), 0, 1)))
    return o
def surf(z, x, g=0.0): # height of the hull above, half width of the hull
    a, t, b, m, et, eb = hull.at(z); return m + (t - m + g) * max(0, 1 - (abs(x) / (a + g)) ** et) ** (1 / et)
def side(z, y, g=0.0):
    a, t, b, m, et, eb = hull.at(z); u, e = (t - m, et) if y > m else (m - b, eb); return (a + g) * max(0, 1 - (abs(y - m) / (u + g)) ** e) ** (1 / e)
def phi(z, y, g=0.0): # angle of the hull point at the height y
    lo, hi = 0.0, math.pi
    for _ in range(40):
        m = (lo + hi) / 2
        if hull.point(z, m, g)[1] > y: lo = m
        else: hi = m
    return lo
def up(p): # normal of the hull above
    e = .002; x, z = p[0], p[2]; return norm(((surf(z, abs(x - e)) - surf(z, abs(x + e))) / (2 * e), 1, (surf(z - e, x) - surf(z + e, x)) / (2 * e)))
def frame(line, i, flip=1): # outwards along the skin, normal of the skin
    a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]; t = norm(sub(b, a))
    if abs(line[i][0]) < .001: t = (1 if i < 3 else -1, 0, 0) # both halves meet without an edge
    n = up(line[i]); return mul(norm(cross(n, t)), flip), n
def swept(line, sec, mat, crease=.3, flip=1, closed=False, caps=0): # section (outwards, up) along a line on the skin
    rs = []
    for i, p in enumerate(line):
        o, n = frame(line, i, flip); k = sec(i) if callable(sec) else sec; rs.append([(lambda q: (max(q[0], 0) if abs(p[0]) < 1e-6 else q[0], q[1], q[2]))(add(p, add(mul(o, u), mul(n, v)))) for u, v in k])
    return sheet3(rs, mat, crease, closed, caps)
STEEL, FABRIC, SHEET, WOOD, HIDE, ALU, WEB = 46, 40, 46, 63, 64, 34, 7
# ---------------------------------------------------------------- padded edge of the openings: leather over a roll, with a welt and stitches
def lip(o, n):
    c, h = (o.z0 + o.z1) / 2, (o.z1 - o.z0) / 2; q = [(o.w * abs(math.cos(a)) ** (2 / o.e), c + math.copysign(abs(math.sin(a)) ** (2 / o.e), a) * h) for a in [math.pi * (i / 900 - .5) for i in range(901)]]; q[0] = (0, o.z0); q[-1] = (0, o.z1)
    L = [(x, surf(z, x), z) for x, z in spread(q, n, .55)]; return [L[0], (.0008, surf(L[0][2], .0008), L[0][2])] + L[1:-1] + [(.0008, surf(L[-1][2], .0008), L[-1][2]), L[-1]] # the short pieces avoid an edge where both halves meet
ROLL = [(.0275, .0005), (.0262, .0062), (.0205, .0135), (.012, .0190), (.002, .0212), (-.008, .0190), (-.0155, .0125), (-.0190, .0030), (-.0180, -.0075), (-.0120, -.0155), (-.0030, -.0190), (.006, -.0185)]
def rim(o, n, stitch):
    L = lip(o, n); wob = lambda i: 1 + .022 * math.sin(clamp(i, 1, n + 1) * 1.9) * math.sin(clamp(i, 1, n + 1) * .37 + 1); w('both', swept(L, lambda i: [(u * wob(i), v * wob(i)) for u, v in ROLL], HIDE))
    D_ = lip(o, 700); w(pipe([add(D_[i], add(mul(a, .0285), mul(b, .0015))) for i in [round(700 * k / 40) for k in range(41)] for a, b in [frame(D_, i)]], .0022, HIDE, 6))
    if stitch: # one thread, thick where it lies on the leather and thin where it goes through
        s = -.004; pts = []; last = D_[0]; k = 0
        for i in range(1, 700):
            s += math.dist(D_[i], last); last = D_[i]
            if last[2] > o.z1 - .16: break
            if s >= .0045: s -= .0045; a, b = frame(D_, i); k += 1; h, r = ((.0174, .0010), (.0174, .0010), (.0160, .0003), (.0160, .0003))[k % 4]; pts.append((add(last, add(mul(a, -.0105), mul(b, h))), r))
        while pts: k = twist([p for p, r in pts]) or len(pts); k > 1 and w(pipe([p for p, r in pts[:k]], [r for p, r in pts[:k]], 51, 5)); pts = pts[k:]
    w('end')
rim(R2, 44, True); rim(R1, 34, False)
# ---------------------------------------------------------------- windscreens: one bent pane, frame of thin metal, two slim posts
def wscreen(z0, hw, h):
    y0 = surf(z0, 0); k = hw / .235; m = 8
    B = curve([(0, 0), (.06, .001), (.115, .008), (.168, .030), (.208, .074), (.228, .120), (.235, .170)], m); B = [(x * k, surf(z0 + dz, x * k), z0 + dz) for x, dz in B]
    T = curve([(0, h, .085), (.06, h * .995, .086), (.115, h * .975, .091), (.165, h * .90, .112), (.205, h * .775, .148), (.226, h * .64, .180), (.2345, h * .50, .203)], m); T = [(x * k, y0 + y, z0 + dz) for x, y, dz in T]
    G = lambda i, v: add(mix(B[i], T[i], v), mul(norm((B[i][0], 0, -.25)), .010 * 4 * v * (1 - v))); ii = spread([(i, 0) for i in range(len(B))], 24, 0); ii = [min(len(B) - 1, round(i)) for i, _ in ii]; E_ = lambda L: [(L[0][0], L[0][1], L[0][2]), mix(L[0], L[1], .02)] + L[1:]
    end = [G(len(B) - 1, v) for v in (.93, .8, .55, .3, .05)]
    edge = spread(T + end, 90, 0)
    for _ in range(18): edge = edge[:1] + [mix(mix(a, c_, .5), b, .5) for a, b, c_ in zip(edge, edge[1:], edge[2:])] + edge[-1:] # rounds the upper corner
    edge = spread(edge, 34, .6)
    w('both', sheet3([[mix(G(0, v), G(ii[1], v), .02) if i < 0 else G(i, v) for v in (0, .25, .5, .75, 1)] for i in [0, -1] + ii[1:]], 61, .3), pipe(E_(edge), .0048, ALU, 10), pipe([G(16, v) for v in (0, .25, .5, .75, 1)], .0042, ALU, 8, 1.5),
      swept(E_([B[i] for i in ii]), [(.015, -.001), (.0145, .0022), (.006, .0032), (.0035, .0075), (.003, .016), (-.003, .016), (-.0035, .0075), (-.006, .0032), (-.0125, .0022), (-.013, -.001)], ALU, .5, 1))
    for i in (4, 12, 20, 28, 36, 44): o, n = frame(B, i); p = add(B[i], mul(o, .0105)); w(pipe([p, add(p, mul(n, .0036)), add(p, mul(n, .0044))], [.0026, .0026, .0014], 4, 8))
    w('end')
wscreen(-.46, .235, .180); wscreen(.575, .235, .165)
# sheet of the deck between the cockpits, screwed on
DK = [.449, .4505, .50, .545, .60, .655, .7065, .708]; dx = [.150, .149, .12, .09, .06, .03]
w(sheet3([[(x, surf(z, x) + (0 if abs(x) > .1495 or i in (0, len(DK) - 1) else .0014), z) for x in [-x for x in dx] + [0] + dx[::-1]] for i, z in enumerate(DK)], 60, .6))
w('both', *[pipe([(x, surf(z, x) + .001, z), (x, surf(z, x) + .0024, z), (x, surf(z, x) + .0030, z)], [.0026, .0025, .0014], 4, 8) for x, z in ((.140, .460), (.140, .545), (.140, .625), (.075, .460), (.012, .460))], 'end')
# ---------------------------------------------------------------- headrest and its fairing
def bell(z, a, h, n=12): # half section from the ridge down to the skin with a small fillet
    r = [(a * math.sin(t), h * math.cos(t) ** .92 if t < 1.5707 else 0) for t in [math.pi / 2 * i / n for i in range(n)]]; return [(x, surf(z, x) + y - .001, z) for x, y in r + [(a * 1.004, h * .055 + .001), (a * 1.03 + .003, .0025 + h * .008), (a * 1.05 + .012, -.0005)]]
FR = curve([(1.700, .113, .143), (1.80, .127, .156), (1.95, .128, .150), (2.15, .112, .123), (2.35, .089, .088), (2.55, .062, .052), (2.75, .035, .022), (2.92, .012, .004)], 2)
both_ = lambda h: [(-x, y, z) for x, y, z in h[:0:-1]] + h
w(sheet3([both_(bell(*q)) for q in [(1.7035, .100, .130), (1.6985, .103, .133), (1.6965, .109, .139)] + FR], 60, .3))
pad = lambda k, z: [(.107 * k * abs(math.sin(t)) ** .82 if i else 0, surf(1.70, 0) + .058 + (.080 if math.cos(t) > 0 else .072) * k * math.copysign(abs(math.cos(t)) ** .82, math.cos(t)), z) for i in range(24) for t in [math.pi * i / 23]]; full = lambda h: h + [(-x, y, z) for x, y, z in h[-2:0:-1]]
w(sheet3([full(pad(k, z)) for k, z in ((.02, 1.6400), (.18, 1.6385), (.42, 1.6375), (.66, 1.6390), (.84, 1.6445), (.95, 1.6535), (1, 1.6670), (.985, 1.678), (.94, 1.686), (.93, 1.705))], HIDE, .3, True, 1), pipe([(x, y, 1.6845) for x, y, z in full(pad(1.0, 0)) + pad(1.0, 0)[:2]], .0030, HIDE, 6))
# ---------------------------------------------------------------- centre section of the upper wing with its cut-out, cabane struts down to the hull
row = lambda x: (lambda c_: nums(x, YU, U0, c_, .11 * CH / c_, .03 * CH / c_, 0))(CH * lerp(.80, 1, (lambda t: t * t * (3 - 2 * t))(clamp((abs(x) - .20) / .22, 0, 1))))
w('foils 60 0 1', *[row(s * x) for s, x in [(-1, x) for x in (.42, .395, .37, .345, .32, .295, .27, .245, .22, .19)] + [(1, x) for x in (0, .19, .22, .245, .27, .295, .32, .345, .37, .395, .42)]])
def brace(a, b, r, asp=2.5): d = norm(sub(b, a)); return pipe([a, mix(a, b, .07), mix(a, b, .93), b], [r * .62, r, r, r * .62], 60, 20, asp)
feet = [(.300, surf(-.62, .300) - .008, -.62), (.318, surf(-.05, .318) - .008, -.05)]
w('both', brace(feet[0], cu[0], .0125), brace(feet[1], cu[1], .0125), brace(feet[1], cu[0], .0105))
for p, q in ((feet[0], cu[0]), (feet[1], cu[1])): # shoes on the hull, forks under the wing
    n = up(p); d = norm(sub(q, p)); w(sheet3([[add(add(p, mul(n, h)), (math.cos(t) * r * .75, -math.cos(t) * r * .75 * n[0] / n[1], math.sin(t) * r * 1.5)) for t in [2 * math.pi * i / 16 for i in range(16)]] for r, h in ((.034, .006), (.033, .0105), (.024, .0125), (.0155, .022), (.0125, .036))], 60, .3, True), pipe([sub(q, mul(d, .034)), sub(q, mul(d, .030)), add(q, mul(d, .010))], [.010, .0135, .0135], ALU, 12))
w('end')
# ---------------------------------------------------------------- fuselage from inside: fabric over stringers below, sheet metal above, formers of plywood
YL_, IN = .12, -.012; ZS = [-.54, -.45, -.30, -.10, .10, .30, .50, .72, .90, 1.08, 1.26, 1.44, 1.62, 1.78]
def arc(z, a, b, n, g): return [hull.point(z, lerp(a, b, i / n), g) for i in range(n + 1)]
zu_ = sorted({z for o in (R1, R2) for z in o.stations() if o.z0 < z < o.z1} | {R1.z0 - .001, R1.z1 + .001, R2.z0 - .001, R2.z1 + .001, -.54, -.42, .53, .64, 1.72, 1.78})
w('both', sheet3([arc(z, phi(z, YL_, IN), math.pi, 14, IN) for z in ZS], FABRIC, .3), sheet3([arc(z, hull.edge(z), phi(z, YL_ - .012, IN + .001), 6, IN + .001) for z in zu_], SHEET, .3))
def rib(z, y0, y1, dp, b, mat, n): # former along the skin
    a0 = phi(z, y0, IN) if y0 is not None else max(hull.edge(z), .0001); a1 = phi(z, y1, IN); w(sheet3([[(x, y, z + dz) for dz, g in ((-b, IN), (-b, IN - dp), (b, IN - dp), (b, IN)) for x, y, _ in [hull.point(z, lerp(a0, a1, i / n), g)]] for i in range(n + 1)], mat, .7, d=3))
for z in (.02, .30, 1.00, 1.32, 1.62): rib(z, YL_ + .01, -.49, .010, .0055, WOOD, 9)
for z in (.02, .30, .58, 1.00, 1.32, 1.62): rib(z, None, YL_ + .012, .009, .010, STEEL, 6)
for y in (.035, -.055, -.150, -.245, -.335): # stringers
    w(sheet3([[(side(z, y + a, IN) - b, y + a, z) for a, b in ((-.007, -.002), (-.006, .0095), (-.004, .0115), (.004, .0115), (.006, .0095), (.007, -.002))] for z in ZS], WOOD, .6, d=4))
w('end')
def bulk(z, mat, y0=-9, g=-.010, n=36): r = [p for p in Hull(hull.rows).ring(z, g, n)[:-1] if p[1] > y0]; return sheet3([r, [add(p, (0, 0, .004)) for p in r]], mat, .8, True, 3)
w(bulk(-.54, SHEET), bulk(1.77, SHEET), bulk(.7405, 44, .10), bulk(-.296, 44, .10)) # the last two close the gap behind the instrument boards
# ---------------------------------------------------------------- welded frame of steel tube
UPR = lambda z: (side(z, YL_, IN) - .024, YL_, z); LOW = lambda z: (side(z, -.425, IN) - .024, -.425, z)
ND = [-.50, .06, .64, 1.20, 1.74]
w('both', pipe([UPR(z) for z in ZS[:-1] + [1.765]], .0100, STEEL, 14), pipe([LOW(z) for z in ZS[:-1] + [1.765]], .0110, STEEL, 14))
def web(a, b, r=.0080): # tube with beads of weld at its ends
    d = norm(sub(b, a)); l = math.dist(a, b); w(pipe([a, b], r, STEEL, 12, caps=0)); [w(pipe([add(p, mul(d, s * .0095)), add(p, mul(d, s * .0125)), add(p, mul(d, s * .0160))], [r + .0022, r + .0020, r], STEEL, 12, caps=0)) for p, s in ((a, 1), (b, -1))]
for z in ND: web(LOW(z), UPR(z))
web(LOW(ND[0]), UPR(ND[1])); web(LOW(ND[2]), UPR(ND[1])); web(LOW(ND[2]), UPR(ND[3])); web(LOW(ND[4]), UPR(ND[3]))
def gusset(p, a, b, l=.045): # plate in the corner between two tubes
    u, v = mul(norm(a), l), mul(norm(b), l); n = (.0015, 0, 0); q = [p, add(p, u), add(p, add(mul(u, .55), mul(v, .55))), add(p, v)]; w(sheet3([[sub(x, n) for x in q], [add(x, n) for x in q]], STEEL, .9, True, 3))
for z in ND[1:4]:
    for s in (-1, 1): gusset(UPR(z), sub(UPR(z + s * .1), UPR(z)), sub(LOW(z), UPR(z))); gusset(LOW(z), sub(LOW(z + s * .1), LOW(z)), sub(UPR(z), LOW(z)))
w('end')
for z in ND: a, b = LOW(z), LOW(z); w(pipe([(-a[0], a[1], z), (a[0], a[1], z)] if z > 1 else [(-a[0], a[1] - .045, z), (a[0], a[1] - .045, z)], .0090, STEEL, 12))
w(pipe([(-.302, -.105, 1.090), (-.306, -.108, 1.20), (-.272, -.10, 1.74)], .0013, 4, 6), pipe([(-.302, -.075, 1.094), (-.306, -.078, 1.20), (-.272, -.08, 1.74)], .0013, 4, 6)) # trim
a = UPR(1.74); w(pipe([(-a[0], a[1], 1.74), (a[0], a[1], 1.74)], .0100, STEEL, 12)) # the shoulder straps hang on this one
# ---------------------------------------------------------------- floor: boards on both sides, the torque tube of the sticks in the open channel between them
FY = -.462
def plank(x0, x1, z0, z1): q = [(x0, FY - .010), (x0, FY - .0015), (x0 + .0015, FY), (x1 - .0015, FY), (x1, FY - .0015), (x1, FY - .010)]; return sheet3([[(x, y, z) for x, y in q] for z in (z0, z1)], WOOD, .8, True, 3)
w('both')
for z0, z1 in ((-.49, .03), (.034, .615), (.62, 1.19)):
    for i in range(3): w(plank(.052 + i * .0755, .052 + i * .0755 + .0725, z0, z1))
    for z in (z0 + .025, z1 - .025):
        for i in range(3): w(pipe([(.088 + i * .0755, FY - .001, z), (.088 + i * .0755, FY + .0007, z), (.088 + i * .0755, FY + .0011, z)], [.0042, .0040, .0022], 4, 8))
for dz in (0, -1.13): # heel plates with ribs
    w(sheet3([[(x, y, z + dz) for x, y in ((.105, FY), (.107, FY + .002), (.225, FY + .002), (.227, FY))] for z in (.845, 1.035)], 41, .8))
    for i in range(7): z = .862 + i * .026 + dz; w(sheet3([[(x, FY + y, z + e) for e, y in ((-.0045, .0018), (-.002, .0040), (.002, .0040), (.0045, .0018))] for x in (.114, .218)], 41, .3))
w('end')
w(pipe([(0, -.440, -.22), (0, -.440, 1.13)], .0135, STEEL, 16))
for z in (-.20, .45, .98, 1.12): w(sheet3([[(x, y, z + s) for x, y in ((-.050, FY - .012), (-.050, FY - .004), (-.026, FY - .002), (-.022, -.436), (-.014, -.424), (0, -.4195), (.014, -.424), (.022, -.436), (.026, FY - .002), (.050, FY - .004), (.050, FY - .012))] for s in (-.013, .013)], 44, .5, True, 3)) # bearings
# ---------------------------------------------------------------- seats: bucket of sheet metal with a rolled edge, cushions of leather, harness with four straps
SP = curve([(1.150, -.238, .186, .012), (1.180, -.243, .189, .024), (1.235, -.248, .193, .056), (1.31, -.250, .197, .092), (1.385, -.249, .200, .116), (1.450, -.240, .202, .128), (1.505, -.212, .203, .130), (1.540, -.160, .202, .125), (1.562, -.080, .200, .112), (1.580, .020, .196, .092), (1.597, .130, .190, .068), (1.612, .235, .180, .040), (1.620, .298, .166, .018)], 2) # z, y, half width, how far the sides stand up
def shell(i, u): # u 0 ... 1 from the middle to the edge of the side
    z, y, a, h = SP[i]; q = SP[max(i - 1, 0)], SP[min(i + 1, len(SP) - 1)]; ang = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]); ang = clamp(ang, 0, 1.45) * .92; dz, dy = -math.sin(ang), math.cos(ang); R = min(.055, h * .9); fl = a - R; L1, L2, L3 = fl, R * math.pi / 2, h - R; s = u * (L1 + L2 + L3)
    if s < L1: x, k = s, 0
    elif s < L1 + L2: t = (s - L1) / R; x, k = fl + R * math.sin(t), R * (1 - math.cos(t))
    else: x, k = a + (s - L1 - L2) * .06, R + s - L1 - L2
    return (x, y + dy * k, z + dz * k)
def seat(o, fine):
    N = len(SP); at = lambda p: (p[0], p[1], p[2] + o); ii = range(N) if fine else range(0, N, 2); U = (0, .3, .5, .62, .7, .78, .88, 1) if fine else (0, .45, .65, .8, 1)
    edge = [at(shell(i, 1)) for i in ii]; frontl = [at(shell(0, u)) for u in (0, .4, .75)]; back = [at(shell(N - 1, u)) for u in (.75, .4, 0)]
    w('both', sheet3([[at(shell(i, u)) for u in U] for i in ii], 41, .2), pipe(frontl + edge + back, .0048, 41, 8, caps=0))
    pan = lambda x, z: -.206 + .040 * (max(0, 1 - (abs(x) / .172) ** 5) * max(0, 1 - (abs((z - 1.325) / .165)) ** 5)) ** .42 - .0085 * abs(math.cos(math.pi * clamp(x / .0573, -3, 3))) ** 9 * (abs(x) < .165) - .018 * math.exp(-((x / .11) ** 2 + ((z - 1.36) / .11) ** 2))
    X_ = [0, .0006, .010, .0285, .047, .0573, .0675, .086, .1045, .1146, .125, .145, .158, .166, .1705, .172] if fine else [0, .06, .115, .15, .167, .172]; Z_ = [1.160, 1.1615, 1.166, 1.176, 1.195, 1.23, 1.28, 1.33, 1.38, 1.42, 1.455, 1.474, 1.484, 1.4885, 1.490] if fine else [1.160, 1.166, 1.19, 1.26, 1.36, 1.45, 1.484, 1.490]
    w(sheet3([[at((x, pan(x, z) if 1.1601 < z < 1.4899 and x < .1719 else -.238, z)) for x in X_] for z in Z_], HIDE, .2))
    bk = [(1.512, -.150), (1.538, -.060), (1.557, .040), (1.573, .140), (1.590, .245)]
    def rest(x, v): # cushion on the back, v 0 ... 1 upwards
        c_ = curve(bk, 6); j = clamp(v, 0, 1) * (len(c_) - 1); a = int(min(j, len(c_) - 2)); z, y = mix(c_[a], c_[a + 1], j - a); hw = .165 - .02 * v; t = .034 * (max(0, 1 - (abs(x) / hw) ** 5) * max(0, 1 - abs(2 * v - 1) ** 7)) ** .42 - .0075 * abs(math.cos(math.pi * clamp(x / .055, -3, 3))) ** 9 * (abs(x) < hw * .95); return (x, y + t * .17, z - t + .010)
    XB = [0, .0006, .010, .0275, .045, .055, .065, .0825, .100, .110, .120, .134, .142] if fine else [0, .06, .11, .138]; VB = [0, .006, .025, .07, .16, .3, .45, .6, .75, .87, .94, .978, .994, 1] if fine else [0, .02, .1, .35, .65, .9, .98, 1]
    w(sheet3([[at(rest(x * k, v)) for x in XB for k in [(.165 - .02 * v) / .165]] + [at(rest(.165 - .02 * v, v))] for v in VB], HIDE, .2))
    def strap(P, b, n, across): # belt: lies flat along the points, across = direction of its width
        c_ = curve(P, n); rs = []
        for i, p in enumerate(c_): t = norm(sub(c_[min(i + 1, len(c_) - 1)], c_[max(i - 1, 0)])); a_ = across(i / (len(c_) - 1)) if callable(across) else across; s = norm(sub(a_, mul(t, sum(x * y for x, y in zip(a_, t))))); m = norm(cross(s, t)); rs.append([at(add(p, add(mul(s, e), mul(m, g)))) for e, g in ((-b, 0), (-b * .8, .0016), (b * .8, .0016), (b, 0), (b * .8, -.0016), (-b * .8, -.0016))])
        return sheet3(rs, WEB, .5, True, 3)
    bz, bx = 1.285, .036; by = pan(.03, bz) + .006; F_ = lambda x, v, e=.005: (lambda p: (p[0], p[1] + e * .2, p[2] - e))(rest(x, v)); n = 4 if fine else 2
    lapE = shell(16, .86); w(strap([(.205, -.150, 1.500), (.196, -.150, 1.470), (.165, pan(.150, 1.44) + .010, 1.440), (.12, pan(.12, 1.385) + .006, 1.385), (.075, pan(.075, 1.325) + .006, 1.325), (bx, by, bz)], .0215, n, lambda t: (.45, 0, -1)),
      strap([(.085, .125, 1.735), (.083, .230, 1.690), (.080, .312, 1.640), (.078, .305, 1.606), (.076, rest(.076, .93)[1] + .004, rest(.076, .93)[2] - .008), F_(.074, .78), F_(.071, .55), F_(.066, .32), F_(.060, .13), (.050, pan(.05, 1.44) + .012, 1.452), (.044, pan(.044, 1.38) + .006, 1.38), (.030, by + .003, bz + .012)], .0190, n, (1, 0, 0)))
    if fine: # adjusters on the straps
        for v, x in ((.62, .072),): p = F_(x, v, .0085); q = F_(x, v + .035, .0085); w(sheet3([[at(add(p_, (e, 0, -g))) for e, g in ((-.0235, -.001), (-.0235, .0022), (-.0215, .0036), (.0215, .0036), (.0235, .0022), (.0235, -.001))] for p_ in (p, q)], 19, .5, True, 3))
        w(sheet3([[at((.100 + .009 * s + a * .0145, pan(.11, 1.36) + .010 + g, 1.357 + .011 * s - a * .0185)) for a, g in ((-1, -.001), (-1, .0025), (-.85, .004), (.85, .004), (1, .0025), (1, -.001))] for s in (-1, 1)], 19, .5, True, 3))
    w('end')
    w(sheet3([[at((r * math.cos(t), by + .004 + h, bz + r * .82 * math.sin(t))) for t in [2 * math.pi * i / 20 for i in range(20)]] for r, h in ((.036, -.004), (.0365, .003), (.034, .0062), (.022, .0072), (.021, .0125), (.0185, .0145), (.004, .0150))], 19, .4, True, 2)) # lock in the middle
seat(0, True); seat(-1.22, False)
w('both') # tubes that carry the seats
for o in (0, -1.22): w(pipe([(.150, -.470, 1.18 + o), (.150, -.262, 1.25 + o)], .0085, STEEL, 10, caps=0), pipe([(.150, -.470, 1.61 + o), (.150, -.262, 1.44 + o)], .0085, STEEL, 10, caps=0))
w('end', pipe([(-.16, -.262, 1.25), (.16, -.262, 1.25)], .008, STEEL, 10), pipe([(-.16, -.262, 1.44), (.16, -.262, 1.44)], .008, STEEL, 10))
# ---------------------------------------------------------------- cables of rudder and elevator along the walls, over pulleys
RC = [(.232, -.352, .86), (.245, -.350, 1.20), (.232, -.345, 1.74)]
def pulley(c_, r, mat=3): return pipe([add(c_, (e, 0, 0)) for e in (-.006, -.006, -.0045, -.0015, .0015, .0045, .006, .006)], [.004, r, r, r - .004, r - .004, r, r, .004], mat, 18, caps=0)
w('both', pipe(RC, .0016, 4, 6), pipe([(.252, -.352, -.27), (.262, -.350, .55), (.262, -.350, .84), (.262, -.345, 1.74)], .0016, 4, 6))
for p in ((.245, -.363, 1.20), (.262, -.363, .55)): w(pulley(p, .0125), pipe([add(p, (-.010, 0, 0)), add(p, (.014, 0, 0))], .0032, 4, 8), sheet3([[add(p, (s * .0085 + e, y, z)) for y, z in ((.004, -.008), (-.062, -.012), (-.062, .012), (.004, .008))] for s, e in ((1, -.001), (1, .001))], STEEL, .9, True, 3))
w('end')
# ---------------------------------------------------------------- fittings of the rear seat, called by shape_bu131.py for [cockpit]
def cl(rs, mat, flags=0, crease=.45, d=4): return 'loft %d %d ' % (len(rs), len(rs[0])) + ' '.join(num(v, d) for r in rs for p in r for v in p) + ' %d %d %s' % (mat, flags, f(crease))
def ct(pts, r, mat, seg=12, asp=1, caps=1): r = r if isinstance(r, (list, tuple)) else [r] * len(pts); return cl(hose(pts, r, seg), mat, 3 if caps else 0) if asp == 1 and len(pts) > 2 and twist(pts) else 'tube %d ' % len(pts) + ' '.join(num(v) for p in pts for v in p) + ' ' + ' '.join(num(v) for v in r) + ' %d %d %s %d' % (mat, seg, f(asp), caps)
def turned(a, b, prof, mat, seg=16): return ct([mix(a, b, t) for t, r in prof], [r for t, r in prof], mat, seg) # turned part on the axis a b, profile: share of the way, radius
BALL = lambda r, n=8, neck=.4: [(0, r * neck)] + [(.5 - .5 * math.cos(math.pi * t), r * math.sin(math.pi * t) ** .85) for t in [.12 + .86 * i / n for i in range(n + 1)]]
def sector(py, pz, r, deg, x0=-.3096, x1=-.3072, foot=.024, mat=41): # plate behind a lever: arc above, round foot around the pivot
    q = [(py + r * math.cos(a), pz + r * math.sin(a)) for a in [deg * D * (i / 9 - 1) for i in range(19)]] + [(py - foot * math.cos(a), pz + foot * math.sin(a)) for a in [80 * D * (1 - i / 5) for i in range(11)]]
    k = lambda s, x: [(x, py + (y - py) * s, pz + (z - pz) * s) for y, z in q]
    return [cl([k(1, x0), k(1, x1 - .0006), k(.985, x1)], mat, 2, .6), ct([(x1 - .0002, py + (r - .008) * math.cos(a), pz + (r - .008) * math.sin(a)) for a in [deg * .93 * D * (i / 8 - 1) for i in range(17)]], .0018, 3, 8)] + [turned((x1 - .001, py + (r - .008) * math.cos(a), pz + (r - .008) * math.sin(a)), (x1 + .006, py + (r - .008) * math.cos(a), pz + (r - .008) * math.sin(a)), [(0, .0042), (.8, .0042), (1, .003)], 4, 10) for a in (-deg * .93 * D, deg * .93 * D)]
def fittings(P, O):
    o = []; e = o.extend; A = o.append
    # rounded frame of the instrument board, drop of cables behind it
    A(ct([P.at(x, y, 1.5) for x, y in O + O[:2]], .0048, 44, 10, 1, 0))
    for x, e_, z1 in ((-.075, -.036, .58), (.012, .028, .61), (.095, .042, .56)): A(ct(curve([(x, .20, .752), (x + .004, .10, .742), (x + .012, -.02, .715), (x + .02, -.18, .68), (lerp(x, e_, .8), -.40, z1 + .02), (e_, -.535, z1)], 4), .0046, 3, 8))
    # left wall: throttle, second lever, trim, fuel cock
    e(sector(.06, 1.06, .112, 33)); e(sector(-.09, 1.06, .080, 36)); e(sector(.06, .955, .074, 30, foot=.018))
    A(cl([[(x, y, z) for y, z in ((.05, 1.042), (.05, 1.078), (-.11, 1.078), (-.11, 1.042))] for x in (-.3110, -.3085)], 41, 3, .9))
    for y, z in ((.105, 1.10), (.105, 1.02), (.105, .955), (-.115, 1.06), (-.0, 1.09)): A(ct([(-.309, y, z), (-.309 - .022, y, z)], .005, STEEL, 8))
    for y in (.06, -.09): A(turned((-.2945, y, 1.06), (-.2835, y, 1.06), [(0, .0125), (.75, .0125), (.8, .0115), (.8, .006), (1, .005)], 3 if y > 0 else 4, 18))
    A(ct([(-.3065, .06, .955), (-.301, .06, .955)], .009, 4, 12)); A(ct([(-.303, .06, .955), (-.301, .098, .941), (-.299, .128, .930)], .0036, STEEL, 8)); A(turned((-.2993, .124, .9315), (-.2978, .146, .9235), BALL(.0092), 3, 14))
    A(ct([(-.304, .040, 1.055), (-.309, .034, .95), (-.312, .030, .45)], .0030, 4, 8)) # rod to the engine
    fc = (-.306, -.045, .905); A(turned(add(fc, (-.020, 0, 0)), add(fc, (.012, 0, 0)), [(0, .020), (.45, .020), (.5, .015), (.9, .015), (1, .012)], 44, 16)); A(cl([[(fc[0] + x, fc[1] + a * .0052 * k, fc[2] + b) for a, x in ((-1, .010), (-1, .017), (-.6, .0195), (.6, .0195), (1, .017), (1, .010))] for b, k in ((-.031, .55), (-.029, .9), (-.020, 1), (0, 1.5), (.020, 1), (.029, .9), (.031, .55))], 18, 3, .5))
    A(ct(curve([(-.318, -.060, .905), (-.322, -.10, .905), (-.322, -.17, .890), (-.320, -.21, .84), (-.318, -.215, .74), (-.316, -.22, .25)], 4), .0048, 4, 10)); A(ct(curve([(-.318, -.045, .888), (-.322, -.045, .84), (-.324, -.04, .74), (-.324, -.04, .42)], 3), .0048, 4, 10))
    # right wall: hand pump for starting, pocket with a map
    hp = (.300, .030, .93); A(turned(hp, add(hp, (.004, 0, -.12)), [(0, .0085), (.03, .0125), (.10, .0125), (.10, .0105), (.95, .0105), (1, .007)], 41, 16)); A(turned(add(hp, (0, 0, .030)), hp, [(0, .004), (.06, .011), (.22, .0135), (.42, .012), (.5, .0035), (1, .0035)], 3, 16))
    for z in (.905, .835): A(cl([[(x, y, z + s) for x, y in ((.340, .022), (.340, .040), (.312, .0445), (.292, .040), (.292, .020), (.312, .0155))] for s in (-.004, .004)], STEEL, 3, .5))
    A(ct(curve([(.304, .030, .81), (.310, .028, .785), (.318, .0, .77), (.320, -.12, .74), (.318, -.26, .62), (.314, -.30, .20)], 4), .0028, 4, 8))
    pk = lambda y, z, t: (side(z, max(y, -.40), IN) - .016 - t, y, z); Zp = [.955, .960, .975, 1.01, 1.06, 1.11, 1.145, 1.160, 1.165]
    bulge_ = lambda i, y: .030 * max(0, 1 - abs(2 * i / 8 - 1) ** 4) ** .5 * (.35 + .65 * clamp((-.10 - y) / .10, 0, 1)) * max(0, 1 - clamp((-.24 - y) / .07, 0, 1) ** 2) ** .5
    A(cl([[pk(y, z, bulge_(i, y) + .002) for y in (-.095, -.100, -.13, -.17, -.21, -.25, -.28, -.30, -.308, -.311)] for i, z in enumerate(Zp)], HIDE, 4, .3)); A(ct([pk(-.095, z, bulge_(i, -.095) + .0025) for i, z in enumerate(Zp)], .0030, HIDE, 8))
    for k, (z0, z1, y1) in enumerate(((.985, 1.125, -.052), (1.00, 1.14, -.066))): A(cl([[pk(y, z, .003 + .003 * k) for y in (y1, -.12)] for z in (z0, (z0 + z1) / 2, z1)], 45 if k else 41, 4, .5))
    # post of the rudder bar
    A(turned((0, -.468, .86), (0, -.374, .86), [(0, .036), (.05, .036), (.07, .018), (.9, .0165), (1, .0165)], STEEL, 16))
    # small plates with lettering
    A('art 512 #17191b')
    def plate(i, c, uv_, w_, h_, *t): # c: upper left corner on the left wall
        A('plate %d %s 0 0 -1 0 -1 0 %d %d %d %d 5 0' % (i, ' '.join(num(v) for v in c), w_, h_, *uv_)); A('frame 1 1 %d %d #b9b7a6 .5' % (w_ - 2, h_ - 2)); [A(s) for s in t]
        q = [(0, 0), (w_, 0), (w_, h_), (0, h_)]; A('quaduv ' + ' '.join(num(v) for x, y in q for v in (c[0], c[1] - y / 1000, c[2] - x / 1000)) + ' 42 ' + ' '.join('%.5f %.5f' % ((uv_[0] + x * 5) / 512, (uv_[1] + y * 5) / 512) for x, y in q))
    plate(1, (-.3066, .118, 1.090), (4, 4), 60, 15, 'text "LEER" 4 7.8 6.4 #f0eedc 1 .15', 'text "VOLL" 57 7.8 6.4 #f0eedc 2 .15')
    plate(2, (-.3066, -.107, 1.085), (4, 90), 50, 11, 'text "TRIMMUNG" 25 5.8 5 #f0eedc 0 .15')
    A(cl([[(x, y, z) for y, z in ((-.071, .932), (-.071, .876), (-.087, .876), (-.087, .932))] for x in (-.330, -.3062)], 44, 3, .9)); plate(3, (-.3060, -.072, .931), (4, 170), 54, 14, 'text "BRANDHAHN" 27 7.3 5.2 #f0eedc 0 .15')
    return o
def lever(a, b, r, knob, mat, seg=16): return [ct([a, mix(a, b, .1), b], [r * 1.25, r, r * .85], STEEL, 10), ct([add(a, (-.004, 0, 0)), add(a, (.0045, 0, 0))], r * 2.1, 4, 14), turned(knob[0], knob[1], knob[2], mat, seg)]
def grip(z0, fine=1): # stick with fork and rubber grip, foot at (0, -.44, z0)
    a = curve([(0, .070, .0410), (0, .20, .070)], 1); g_ = [(0, .0130), (.03, .0160), (.07, .0168), (.10, .0150), (.16, .0150), (.24, .0166), (.32, .0156), (.40, .0170), (.48, .0160), (.56, .0174), (.64, .0166), (.74, .0182), (.84, .0189), (.91, .0176), (.96, .0141), (.99, .0080), (1, .0006)]
    s = [ct(curve([(0, -.420, z0 + .001), (0, -.05, z0 + .02), (0, .085, z0 + .045)], 4), .0115, STEEL, 14), turned((0, a[0][1], z0 + a[0][2]), (0, a[1][1], z0 + a[1][2]), g_ if fine else g_[::3] + [g_[-1]], 3, 18)]
    return s + ([turned((0, -.4245, z0), (0, -.375, z0 + .004), [(0, .017), (.1, .019), (.55, .019), (.7, .0135), (1, .0125)], STEEL, 16), ct([(-.021, -.44, z0), (.021, -.44, z0)], .0215, STEEL, 18)] if fine else [])
def rudderbar():
    o = [ct([(x, -.36, .86) for x in (-.19, -.186, -.05, .05, .186, .19)], [.006, .0105, .0115, .0115, .0105, .006], STEEL, 14, 1), turned((0, -.379, .86), (0, -.341, .86), [(0, .020), (.06, .0225), (.9, .0225), (1, .020)], STEEL, 18), turned((0, -.342, .86), (0, -.334, .86), [(0, .010), (.8, .010), (1, .008)], 4, 6)]
    for s in (-1, 1):
        c = (.17 * s, -.32, .86); q = [(a, b) for a, b in ((-.0425, -.044), (-.0405, -.048), (.0405, -.048), (.0425, -.044), (.0425, .040), (.034, .049), (-.034, .049), (-.0425, .040))]
        o.append(cl([[(c[0] + a * k, c[1] + b * k, c[2] + z) for a, b in q] for z, k in ((-.007, 1), (.003, 1), (.0045, .97))], STEEL, 3, .6))
        for i in range(6): y = c[1] - .036 + i * .0145; o.append(cl([[(c[0] + x, y + b, c[2] + z) for b, z in ((-.0042, .0044), (-.0022, .0085), (.0022, .0085), (.0042, .0044))] for x in (-.036, .036)], 3, 7, .3))
        S_ = curve([(-.044, -.020, -.002), (-.046, -.014, .020), (-.036, .004, .046), (0, .016, .060), (.036, .004, .046), (.046, -.014, .020), (.044, -.020, -.002)], 3)
        o.append(cl([[(c[0] + x * g_, c[1] + y + b, c[2] + z * g_) for b, g_ in ((-.013, .985), (-.013, 1.015), (.013, 1.015), (.013, .985))] for x, y, z in S_], HIDE, 3, .7)) # strap over the toes
        o.append(ct([(.232 * s, -.352, .862), (.196 * s, -.358, .860), (.180 * s, -.36, .86)], .0030, 4, 8))
    return o
