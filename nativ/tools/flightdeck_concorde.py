# Lining, window frames, seats and other fixed things of the Concorde's flight deck, read by cockpit_concorde.py. No functions in here.
# What is the same on both sides goes to [shape] into the part cabin (D), because only [shape] can mirror; the rest goes to [cockpit] (w).
# Numbers have no more digits than the eye can tell: r4 for small smooth shapes, r3 for the rest.
D, SIDE = [], []   # lines for [shape]: once as written, and mirrored
def rn(v, k):
    s = ('%.*f' % (k, v)).rstrip('0').rstrip('.'); s = s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s; return '0' if s in ('-0', '', '-', '.', '-.') else s
def pts(ps, k): return ' '.join(rn(v, k) for p in ps for v in p)
def lo(o, rings, mat, shut=0, caps=0, crease=.3, k=4): # a loft needs three points in a row: thin strips are turned round
    if len(rings[0]) == 2: rings = [[r[i] for r in rings] for i in (0, 1)]
    if len(rings[0]) == 2: o.append('quad %s' % mat); o.extend(pts([p], k) for p in (rings[0][0], rings[0][1], rings[1][1], rings[1][0])); return
    o.append('loft %s%s%s crease=%s' % (mat, '' if shut else ' open=1', ' caps=%d' % caps if caps else '', rn(crease, 2))); o.extend(pts(r, k) for r in rings)
def tu(o, ps, r, mat, seg=10, caps=1, k=4): o.append('tube %s seg=%d%s' % (mat, seg, '' if caps else ' caps=0')); r = r if isinstance(r, (list, tuple)) else [r] * len(ps); o.extend(pts([p], k) + ' ' + rn(q, 4) for p, q in zip(ps, r))
def rb(o, c, s, mat, r=.2): o.append('rbox %s %s round=%s' % (mat, pts([c, s], 4), rn(r, 2)))
def cl(rings, mat, shut=0, caps=0, crease=.3, k=4): w('loft %d %d %s %d %d %s' % (len(rings), len(rings[0]), ' '.join(pts(r, k) for r in rings), mat, caps + (0 if shut else 4), rn(crease, 2))) # the same for [cockpit]
def ct(ps, r, mat, seg=10, caps=1, k=4): r = r if isinstance(r, (list, tuple)) else [r] * len(ps); w('tube %d %s %s %d %d 1 %d' % (len(ps), pts(ps, k), ' '.join(rn(q, 4) for q in r), mat, seg, caps))
def spline(ps, n): # smooth line through points of any dimension, n steps between two of them
    o = []; P_ = [tuple(2 * a - b for a, b in zip(ps[0], ps[1]))] + list(ps) + [tuple(2 * a - b for a, b in zip(ps[-1], ps[-2]))]
    for i in range(1, len(P_) - 2):
        for j in range(n): t = j / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*P_[i - 1:i + 3])))
    return o + [tuple(ps[-1])]
def rrect(hx, hy, r, n=4): # rounded rectangle, anticlockwise
    return [(sx * (hx - r) + r * math.cos((q + i / n) * math.pi / 2), sy * (hy - r) + r * math.sin((q + i / n) * math.pi / 2)) for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for i in range(n + 1)]
# ---------------------------------------------------------------- lining: a smooth skin GI inside the hull, a second one GO just below the metal, so that no sun gets between them
GI, GO, TOP, BOT, AE = -.050, -.008, HEAD_Y + .045, SILL - .040, 1.90
def onh(az, y, g=GI): p = onhull(max(abs(az), 1e-4), y, g); return (0 if abs(az) < 1e-4 else math.copysign(p[0], az), p[1], p[2])
def phi_of(z, y, g): _, t, _, m, e, _ = B.at(z); return math.acos(clamp((y - m) / (t + g - m), 0, 1) ** (e / 2))
def sect(z, phi, g=GI): hw, t, _, m, e, _ = B.at(z); return (abs(math.sin(phi)) ** (2 / e) * (hw + g), m + abs(math.cos(phi)) ** (2 / e) * (t + g - m), z)
AZ = [0, .50, 1.03, 1.48, AE]; HALF = [.018, .019, .019, .019, .020]
REAR_EDGE = lambda y: 1.846 - .18 * (clamp(y, .70, 1.46) - .70) # rear edge of the last window: the hull ends its painted window on this slant ([paint] panes2), behind it neither sun nor sky comes in
def pane_(k, d, n=(8, 5, 12), r=.045): # ring around window k in angle and height, d outside the edge of the opening; d None: the edge of its field, halfway across the posts
    y0, y1, g = SILL + .012, HEAD_Y - .018, GI; c = []
    for q, (right, top) in enumerate(((1, 1), (0, 1), (0, 0), (1, 0))): # corners, anticlockwise from the upper right one
        a0, h, s = (AZ[k + 1], HALF[k + 1], -1) if right else (AZ[k], HALF[k], 1); dy = V_(sub(onh(a0, 1.12, g), onh(a0, 1.04, g))) / .08; mg = ((TOP - y1) if top else (y0 - BOT)) * dy
        dirs = [(abs(math.cos(p)) + 1e-9, abs(math.sin(p)) + 1e-9) for p in [(q + i / n[0]) * math.pi / 2 for i in range(n[0] + 1)]]; sharp = min(range(1, n[0]), key=lambda i: abs((h + r) / dirs[i][0] - (r + mg) / dirs[i][1])) # this point goes into the corner of the field
        for i, (x, y) in enumerate(dirs):
            R_ = r + d if d is not None else min((h + r) / x, (r + mg) / y); x, y = (0, -mg / dy) if d is None and i == sharp else (h + r - R_ * x, (r - R_ * y) / dy)
            y = clamp(y1 - y if top else y0 + y, BOT, TOP); u_ = V_(sub(onh(a0 + .01, y, g), onh(a0 - .01, y, g))) / .02; a = a0 + s * x / u_
            if k == 3 and right: a -= (a0 - h / u_ - REAR_EDGE(y)) * (1 if d is not None else clamp(x / (h + r), 0, 1)) # x 0: edge of the field, stays where it is
            c.append((a, y))
    o = []; N = n[0] + 1
    for i, p in enumerate(c):
        o.append(p); q = c[(i + 1) % len(c)]
        if i % N == n[0]: m = n[1] if (i // N) % 2 == 0 else n[2]; o += [mix(p, q, j / (m + 1)) for j in range(1, m + 1)]
    return o
def pane(k, d, g, t=0): # the same on the skin g; t: this far on the way to the edge of the field
    c = pane_(k, d); return [onh(a, y, g) for a, y in (c if not t else [mix(p, q, t) for p, q in zip(c, pane_(k, None))])]
def V_(a): return math.sqrt(sum(x * x for x in a))
for k in range(4): # frames in the paint of the panels, black seal, metal behind
    wide_ = (.75, .5, .25) if k == 3 else (.5,)
    lo(SIDE, [pane(k, None, GI)] + [pane(k, .018, GI, t) for t in wide_] + [pane(k, d, GI + h) for d, h in ((.018, 0), (.0165, -.0005), (.0162, -.003), (.0155, -.007), (.0145, -.0093), (.0125, -.0105), (.006, -.0105), (.0035, -.0095), (.002, -.0075), (0, -.001), (.001, .012))], 52, 1, crease=.2)
    lo(SIDE, [pane(k, .001, GI + .010), pane(k, -.005, GI + .013), pane(k, -.005, GI + .018), pane(k, .003, GI + .022)], 3, 1, crease=.2)
    lo(SIDE, [pane(k, .001, GI + .020), pane(k, .008, GO - .001), pane(k, .012, GO)] + [pane(k, .012, GO, 1 - t) for t in wide_[:-1]] + [pane(k, None, GO)], 44, 1, crease=.5, k=3)
    end = lambda y: REAR_EDGE(y) + .004 if k == 3 else AZ[k + 1] - (.006 if k == 0 else .008); a0 = AZ[k] + (.008 if k else .006); m = 8 if k < 2 else 6
    lo(SIDE, [[onh(lerp(a0, end(y), i / m), y, GI + .0155) for i in range(m + 1)] for y in span(SILL + .008, HEAD_Y - .014, 6)], 61, crease=.2) # glass, seen from inside; its edge lies in the seal
tu(SIDE, [onh(AE, lerp(BOT, TOP, i / 28), GI - .0005) for i in range(29)], .0045, 52, 8, 0) # bead over the joint with the lining behind the windows
FZ, FEZ = -26.25, (-24.375, -23.045)
def low(g, ys, azs): # wall below the windows, from the front bulkhead to the end of the last window
    o = []
    for a in azs: o.append([(side(FZ, y, g), y, FZ) if onh(a, y, g)[2] < FZ else onh(a, y, g) for y in ys])
    return o
YL = [BOT + .010, BOT - .001, BOT - .012, .55, .42, .28, .12, -.04, FLOOR - .02]; AL = [0, .3, .5, .62, .76, .9, 1.05, 1.2, 1.35, 1.5, 1.65, 1.78, 1.885, AE]
q_ = low(GI, YL, AL); lo(SIDE, [[(p[0] + .003, p[1], p[2])] + r[1:] for r in q_ for p in r[:1]], 50); lo(SIDE, low(GO, YL[::3] + [YL[-1]], AL[::2] + [AE]), 44, k=3)
def fan(g, azs, n): # roof above the windows: a line from the head of the windows to the middle for every direction
    o = []
    for a in azs: _, _, z = onh(a, TOP, g); p = phi_of(z, TOP, g); o.append([onh(a, TOP, g)] + [sect(z, p * (1 - t), g) for t in n])
    return o
RT = [.04, .2, .37, .55, .74, .97, 1]
def quilt(a, t): # stitched padding: how far it bulges
    e = clamp(t / .10, 0, 1) * clamp((1 - t) / .12, 0, 1) * clamp((a - .12) / .10, 0, 1) * clamp((AE - a) / .08, 0, 1); u, v = a * .62 / .105, t * .86 / .105; return .009 * e * (abs(math.sin(math.pi * (u + v)) * math.sin(math.pi * (u - v))) ** .55)
lo(SIDE, [[(fan(GI - quilt(a, t), [a], [t])[0][1]) for t in [0] + [.04 + .96 * j / 34 for j in range(35)]] for a in [0, .02] + [.05 + (AE - .05) * i / 66 for i in range(67)]], 46, crease=.2); lo(SIDE, fan(GO, [0, .3, .6, .9, 1.2, 1.5, AE], [.25, .5, .75, 1]), 44, k=3)
def aft(g, z0, z1, ts, y0=None, y1=None, n=17, sx=1): # wall and roof behind the windows; z0 None: begins at the last window, a t below 0 lies as a tongue behind its frame, so that the joint is not black
    o = []
    for t in ts:
        r = []; zz_ = lerp(onh(AE, TOP, g)[2] if z0 is None else z0, z1, t); top_y = B.at(zz_)[3]; ps = []
        if y0 is None: ps += [('y', y) for y in (FLOOR - .02, -.04)]
        hi = math.pi / 2 if y0 is None or y0 < top_y + .02 else phi_of(zz_, y0, g); lo_ = 0 if y1 is None else phi_of(zz_, y1, g); ps += [('p', lerp(hi, lo_, i / n)) for i in range(n + 1)]
        if y1 is None: ps.insert(-1, ('p', .012))
        for q, v in ps:
            z = zz_
            if z0 is None:
                y = v if q == 'y' else sect(zz_, v, g)[1]
                if y < TOP: z = lerp(onh(AE, y, g)[2], z1, t)
            h_ = g + (.004 if t < 0 else 0); p = (side(z, v, h_), v, z) if q == 'y' else sect(z, v, h_); r.append((p[0] * sx, p[1], p[2]))
        o.append(r)
    return o
TS = [0, .02, .12, .26, .42, .58, .74, .88, 1]; ZR = lerp(onh(AE, TOP)[2], REAR, 0); SZ = [lerp(ZR, REAR, q) for q in TS]
cl(aft(GI, None, REAR, [-.008] + TS, sx=-1), 46); cl(aft(GO, None, REAR + .06, [0, .33, .66, 1], n=8, sx=-1), 44, k=3)
YF = 1.42 # the panel of the flight engineer is built into the right wall: the lining ends above it and beside it
cl(aft(GI, None, FEZ[0], [-.045, 0, .05, .5, 1]), 46); cl(aft(GI, FEZ[0], FEZ[1], [0] + [(z - FEZ[0]) / (FEZ[1] - FEZ[0]) for z in SZ if FEZ[0] < z < FEZ[1]] + [1], YF, None, 9), 46); cl(aft(GI, FEZ[1], REAR, [0, .5, 1]), 46)
cl([[(side(z, y, GI), y, z) for y in (FLOOR - .02, -.04, .12, .28, .46)] for z in (FEZ[0], -23.9, -23.5, FEZ[1])], 50)
XP = lambda y: .70 + .22 * (1.40 - y) # front of that panel
def right(z, y): # skin outside that panel; the first row follows the edge of the last window
    if z is None: p = onh(AE, min(y, TOP), GO); return p if y < TOP else (side(p[2], y, GO), y, p[2])
    return (max(side(z, y, GO), XP(y) + .048), y, z)
cl([[right(z, y) for y in (FLOOR - .02, .1, .5, .66, .8, .95, 1.1, 1.25, 1.38, TOP)] + [sect(z or -24.72, phi_of(z or -24.72, 1.52, GO) * (1 - i / 5), GO) for i in range(6)] for z in (None, -24.40, -24.0, -23.5, REAR + .06)], 44, k=3)
for z in FEZ: cl([[(XP(y) - .004, y, z) for y in (.42, .6, .8, 1.0, 1.2, 1.3, 1.405)] + [(side(z, YF, GI), YF, z)], [(side(z, y, GI) + (.004 if side(z, y, GI) > XP(y) else -.004), y, z) for y in (.42, .6, .8, 1.0, 1.2, 1.3, 1.405)] + [(side(z, YF, GI) + .002, YF, z)]], 40, crease=.9)
cl([[(side(z, YF, GI), YF, z), (lerp(side(z, YF, GI), .682, .5), 1.411, z), (.680, 1.403, z), (.676, 1.398, z), (.677, 1.392, z), (.683, 1.390, z), (.704, 1.392, z)] for z in (FEZ[0], -24.0, -23.5, FEZ[1])], 52, crease=.2) # stays inside the metal skin of the hull
for a in AZ: # strips outside the joints of these pieces
    ys = [BOT - .02, .80, .95, 1.10, 1.25, 1.38, TOP + .015]; st_ = [[onh(a + d, y, GO + .003) for y in ys] for d in (-.012, .012)]; lo(SIDE if a else D, st_, 44, k=3)
for y in (BOT, TOP): lo(SIDE, [[onh(a, y + d, GO + .003) for a in AL[:-1:2] + [1.92]] for d in (-.012, .012)], 44, k=3)
lo(SIDE, [[(side(-24.60 + d, y, GO + .003), y, -24.60 + d) for y in (FLOOR - .03, .1, .4, BOT)] for d in (-.10, .10)], 44, k=3); lo(SIDE, [[sect(-24.72 + d, phi_of(-24.72, TOP - .02, GO) * (1 - i / 6), GO + .003) for i in range(7)] for d in (-.03, .03)], 44, k=3)
lo(D, [[(x, y, z) for x in (-.012, 0, .012)] for _, y, z in [sect(z, 0, GO + .003) for z in (-25.36, -25.2, -25.0, -24.7)]], 44, k=3)
# floor, front bulkhead behind the pedals, rear bulkhead
FW_ = [-26.27, -26.0, -25.6, -25.2, -24.8, -24.3, -23.7, -23.2, REAR + .07]
for y, m in ((FLOOR, 49), (FLOOR - .05, 44)): cl([[(-side(z, y, GI) - .012, y, z), (0, y, z), (side(z, y, GI) + .012, y, z)] for z in FW_], m, k=3)
for z, m in ((REAR + .05, 44),): cl([[(x * (side(z, y, 0)), y, z) for x in (-1, 0, 1)] for y in (FLOOR - .05, .1, .5, .9, 1.2, 1.45, 1.6, 1.7, 1.78)], m, k=3)
# ---------------------------------------------------------------- coaming: felt over the instruments with a round padded lip, runs into the walls
def hx(z, y0): return side(z, y0, GI) + .008
XS = [0, .012, .1, .2, .3, .4, .5, .6, .7, .8, .88, .94, 1]
HR = [(-26.53, .48, .58), (-26.46, .585, .655), (-26.25, .650, .702), (-26.1, .690, .735), (-25.9, .722, .770), (-25.72, .745, .795), (-25.63, .7495, .7995), (-25.607, .7495, .7995), (-25.594, .746, .796), (-25.587, .739, .789), (-25.586, .732, .782), (-25.592, .7275, .7775), (-25.606, .7265, .7765), (-25.66, .722, .748), (-25.70, .722, .735)]
hr = lambda z, y0, y1, d=0: [(x * hx(z, y0), lerp(y0, y1, 1 - x ** 3) + d, z) for x in XS]
lo(SIDE, [[onh(a, BOT + .012, GO + .001) for a in (0, .1, .2, .3, .4, .5, .6, .7)], [onh(a, BOT - .012, GI) for a in (0, .1, .2, .3, .4, .5, .6, .7)], [(p[0], .50, p[2] + .12) for p in [onh(a, BOT, GI) for a in (0, .1, .2, .3, .4, .5, .6, .7)]]], 9); lo(SIDE, [hr(*r) for r in HR], 9, crease=.2); tu(SIDE, hr(-25.5868, .7355, .7855)[1:], .0028, 3, 6, 0)
lo(SIDE, [hr(z, y0, y1, -.012) for z, y0, y1 in HR[:7:2]], 44, k=3)
lo(D, [[(x, y, -25.72 + z) for x, y in rrect(.2875 - i, .0425 - i, .009)] for z, i in ((0, 0), (.128, 0), (.1335, .0015), (.135, .005))], 52, 1, 2, crease=.4)
D[-4:] = [' '.join(rn(v + (.801 if j % 3 == 1 else 0), 4) for j, v in enumerate(map(float, l.split()))) for l in D[-4:]]
lo(D, [[(-.279, .8435 + .0, -25.70), (-.279, .79, -25.80)], [(.279, .8435, -25.70), (.279, .79, -25.80)]], 52); lo(SIDE, [[(.2785, .8435, -25.70), (.2785, .79, -25.80)], [(.2875, .835, -25.70), (.2875, .76, -25.80)], [(.2875, .76, -25.70), (.2875, .74, -25.80)]], 52)
# moulded shield round the strip of the autopilot: a shoulder beside it, further out a face with ribs against reflections
YT = lambda x: smooth_table([(.28, .866), (.33, .866), (.40, .848), (.47, .826), (.56, .816), (.72, .803), (.86, .787), (.97, .765)], x)[0]
hf = lambda z, x: [lerp(y0, y1, 1 - (x / hx(z, y0)) ** 3) for q, y0, y1 in HR if q == z][0]
XG = [.289, .295, .33, .36, .40, .44, .47, .52, .56, .62, .68, .74, .80, .86, .92, .955]
lo(SIDE, [[(x, y(x), z) for x in XG] for y, z in ((lambda x: hf(-25.586, x) + .004, -25.5865), (lambda x: hf(-25.587, x) + .010, -25.5855), (lambda x: YT(x) - .010, -25.600), (lambda x: YT(x) - .002, -25.606), (lambda x: YT(x), -25.616), (lambda x: YT(x) - .002, -25.66), (lambda x: lerp(YT(x), hf(-25.9, x), .55), -25.80), (lambda x: hf(-25.9, x) - .002, -25.91))], 46, crease=.3)
lo(SIDE, [[(.289, y, z) for y, z in ((.738, -25.5865), (YT(.289) - .010, -25.600), (YT(.289), -25.616))], [(.289, y, z) for y, z in ((.735, -25.91), (.75, -25.80), (YT(.289) - .002, -25.66))]], 46, crease=.9)
fz = lambda x, t: (lerp(hf(-25.587, x) + .011, YT(x) - .011, t), lerp(-25.5855, -25.600, t)) # point on the face
for i in range(9): x = .47 + i * .048; lo(SIDE, [[(x + d + (t - .5) * .02, fz(x, t)[0], fz(x, t)[1] + h) for d, h in ((-.0022, 0), (-.0012, .011 * (1 - .35 * t)), (.0012, .011 * (1 - .35 * t)), (.0022, 0))] for t in (.02, .5, .98)], 46, crease=.8)
for t in (.20, .50, .80): lo(SIDE, [[(x, fz(x, t)[0] + d, fz(x, t)[1] + h) for d, h in ((-.0018, 0), (-.0010, .009), (.0010, .009), (.0018, 0))] for x in (.45, .55, .65, .75, .865)], 46, crease=.8)
# instrument board from wall to wall with a rolled lower edge, below it the wells of the pedals
def wide(rows, m, crease=.3, dx=.006): lo(SIDE, [[(x * (side(z, y, GI) + dx), y, z) for x in (0, .2, .4, .6, .8, .93, 1)] for y, z in rows], m, crease=crease)
wide([(.735, -25.669), (.55, -25.637), (.350, -25.602), (.341, -25.602), (.332, -25.606), (.326, -25.614), (.325, -25.624), (.327, -25.70)], 40)
wide([(.327, -25.69), (.34, -25.95), (.36, FZ - .01)], 44); wide([(y, FZ) for y in (FLOOR - .01, 0, .2, .4)], 44)
lo(SIDE, [[(x * hx(FZ, .65), y if y else lerp(.65, .702, 1 - x ** 3) - .002, FZ + .001) for x in XS] for y in (.38, .5, 0)], 44, k=3)
lo(SIDE, [[(x * (side(FZ - .04, y, GI) + .02), y, FZ - .04) for x in (0, .5, 1)] for y in (FLOOR - .05, 0, .3, .6)], 44, k=3); lo(SIDE, [[(.17, y, z), (.155, y, z + .012), (0, y, z + .012)] for y, z in ((FLOOR, -25.70), (.33, -25.62))], 44); lo(SIDE, [[(.17, y, z) for y in (FLOOR, .34)] for z in (FZ, -25.62)], 44)
for i in range(7): rb(SIDE, (.45, FLOOR + .004, -25.88 + i * .045), (.34, .008, .014), 44, .2) # ribbed heel plate
# ---------------------------------------------------------------- side consoles with a rounded edge
XI = .775; CP_ = [(.045, FLOOR), (.045, -.085), (.036, -.074), (0, -.070), (0, .345), (.0035, .358), (.013, .3675), (.026, .371)]
def cons(z): return [(XI + a, y, z) for a, y in CP_] + [(side(z, .371, GI) + .01, .371, z)]
lo(SIDE, [cons(z) for z in (-25.61, -25.35, -25.1, -24.85, -24.6, -24.44)], 40, crease=.5); lo(SIDE, [cons(-24.44), [(max(p[0], XI + .02) if i < 8 else p[0], min(p[1], .355), -24.425) for i, p in enumerate(cons(-24.44))]], 40, crease=.3)
q_ = cons(-24.426); lo(SIDE, [[(p[0], min(p[1], .357), p[2]) for p in q_], [(q_[-1][0], min(p[1], .357), p[2]) for p in q_]], 40)
for z in (-25.24, -24.86): lo(SIDE, [[(XI - .0012, y, z + d) for y in (-.06, .335)] for d in (-.0015, .0015)], 44) # joints of the doors
for z in (-25.05, -24.65): tu(SIDE, [(XI, .27, z - .035), (XI - .014, .27, z - .030), (XI - .014, .27, z + .030), (XI, .27, z + .035)], .0035, 4, 8)
rb(SIDE, (.868, .385, -24.565), (.125, .036, .17), 46, .12); rb(SIDE, (.868, .404, -24.565), (.09, .004, .035), 18, .1) # box of the oxygen mask
tu(SIDE, [(.835, .371, -24.72), (.835, .376, -24.72)], [.036, .034], 3, 24); tu(SIDE, [(.835, .3745, -24.72), (.835, .3775, -24.72)], .027, 44, 20) # cup holder
rb(SIDE, (.915, .374, -24.76), (.05, .008, .075), 4, .15) # ashtray
tu(SIDE, [(.835, .371, -25.31), (.835, .378, -25.31), (.835, .381, -25.31)], [.030, .029, .022], 52, 20, k=4); tu(SIDE, [(.835, .37, -25.31), (.835, .412, -25.31)], .009, 4, 12) # steering of the nose wheel
tu(SIDE, [(.812, .418, -25.31), (.818, .421, -25.31), (.835, .423, -25.31), (.858, .421, -25.31), (.866, .417, -25.31)], [.008, .014, .017, .015, .008], 3, 18) # handle across the post
for s in (-1, 1): # audio, oxygen and lamp panel on the console, without function
    P_ = Pl((.785 if s > 0 else -.900, .3735, -25.215), X3, (0, 0, 1), 115, 330, 320 if s > 0 else 0, 2200, 2.5); w('paint 330 %s 0' % BG, 'face 0 0 115 330 0 42', 'block 0 0 115 330 -6 -.2 40 40')
    for y, h, t_ in ((8, 128, 'AUDIO'), (142, 86, 'OXYGEN'), (234, 88, 'MAP LIGHT')): w('frame 6 %d 103 %d %s .6' % (y, h, LINE)); P_.text(t_, 57.5, y + 8, 4)
    for i in range(6): x, y = 24 + i % 3 * 33, 38 + i // 3 * 34; P_.text(('VHF1', 'VHF2', 'HF', 'INT', 'NAV1', 'NAV2')[i], x, y - 13, 2.8); w('knob %s %d 46 3 1.2 5 45' % (nums(x, y, 7, 10), i * 47 % 120 - 60))
    for i in range(3): P_.button(24 + i * 33, 108, ('MIC', 'SPKR', 'CALL')[i], '', '', 22, 13, 3.2)
    P_.text('NORM', 32, 170, 2.8).text('100%', 82, 170, 2.8).button(82, 188, 'TEST', '', '', 22, 13, 3.2); w('knob 32 190 11 13 30 46 3 1.2 7 45', 'knob 32 284 9 12 -40 46 3 1.2 6 45', 'knob 82 284 9 12 20 46 3 1.2 6 45'); P_.text('BRIGHT', 32, 264, 2.8).text('FLOOD', 82, 264, 2.8)
    for x in (4, 111):
        for y in (4, 326): w('screw %d %d 1.8' % (x, y))
w('mesh cabin')
# ---------------------------------------------------------------- walls: joints, screws, air outlets, handle of the sliding window, grab handles
def seam(ps, m=44): lo(SIDE, ps, m, k=4)
def strip(f_, a, b, n, g=-.0022, h=.0014): return [[f_(lerp(a, b, i / n), s * h, GI + g) for s in (-1, 1)] for i in range(n + 1)]
for a in (1.03, 1.48): seam(strip(lambda y, d, g: onh(a + d, y, g), BOT - .014, .378, 8))
seam([[onh(a, .515 + s * .0014, GI - .0022) for s in (-1, 1)] for a in AL[5:]])
def disc(p, n, r, m, h=.002, seg=8, o=SIDE): tu(o, [p, add(p, mul(n, h))], [r, r * .8], m, seg)
def nrm(a, y): return norm(cross(sub(onh(a, y + .02), onh(a, y - .02)), sub(onh(a + .02, y), onh(a - .02, y))))
for a in (.92, 1.14, 1.37, 1.59, 1.80):
    for y in (.625, .530): disc(onh(a, y), mul(nrm(a, y), -1 if nrm(a, y)[0] > 0 else 1), .0038, 4)
a, y = 1.26, .575; n_ = nrm(a, y); n_ = mul(n_, -1) if n_[0] > 0 else n_; p = onh(a, y); tu(SIDE, [p, add(p, mul(n_, .006)), add(p, mul(n_, .009)), add(p, mul(n_, .006)), add(p, mul(n_, .001))], [.034, .033, .029, .024, .022], 52, 24, 0); tu(SIDE, [add(p, mul(n_, z)) for z in (0, .006, .012, .015)], [.021, .019, .013, .006], 3, 20)
p = [onh(1.215, .672, GI - .010), onh(1.215, .672, GI - .030), onh(1.24, .673, GI - .036), onh(1.32, .676, GI - .036)]; tu(SIDE, spline(p, 4), .0055, 4, 10); tu(SIDE, [onh(a, .675 + (a - 1.27) * .02, GI - .036) for a in (1.27, 1.28, 1.345, 1.355)], [.006, .0095, .0095, .006], 18, 12)
p = [onh(.80, 1.497, GI - .008), onh(.80, 1.490, GI - .040), onh(.86, 1.488, GI - .052), onh(1.0, 1.488, GI - .052), onh(1.14, 1.488, GI - .052), onh(1.20, 1.490, GI - .040), onh(1.20, 1.497, GI - .008)]; tu(SIDE, spline(p, 3), .0085, 3, 12)
for z in (SZ[3], SZ[5], SZ[7]): lo(SIDE, [[sect(z + s * .0015, .02 + i / 16 * (phi_of(z, YF + .02, GI) - .02), GI - .005) for i in range(17)] for s in (-1, 1)], 44)
# ---------------------------------------------------------------- rear bulkhead with a door
DW, DT = .31, 1.58
def doorway(d, z, r=.07, n=5): r += d; return [(DW + d, y, z) for y in (FLOOR, .3, .8, 1.2)] + [(DW + d - r + r * math.cos(i / n * math.pi / 2), DT + d - r + r * math.sin(i / n * math.pi / 2), z) for i in range(n + 1)] + [(DW * k, DT + d, z) for k in (.4, 0)]
def bulk(z, g=GI): o = []; top = B.at(z)[1] + g + .008; return [(side(z, y, g) + .008, y, z) for y in (FLOOR, .3, .8, 1.2)] + [(sect(z, phi_of(z, 1.35, g) * (1 - i / 7), g + .008)[:2] + (z,)) for i in range(8)]
lo(SIDE, [bulk(REAR - .002), doorway(.034, REAR - .002)], 50, crease=.5)
lo(SIDE, [doorway(d, REAR + z) for d, z in ((.036, 0), (.035, -.012), (.030, -.016), (.008, -.016), (.002, -.012), (0, -.004), (0, .03))], 52, crease=.2)
lo(SIDE, [doorway(0, REAR + .018), doorway(-.10, REAR + .018), [(x * .6, y, z) for x, y, z in doorway(-.12, REAR + .018)], [(0, y, z) for _, y, z in doorway(-.12, REAR + .018)]], 41, crease=.9)
for y0, y1 in ((.02, .62), (.74, 1.44)): lo(D, [[(x, (y0 + y1) / 2 + y, REAR + .018 - h) for x, y in rrect(.235 - i, (y1 - y0) / 2 - i, .03)] for i, h in ((0, 0), (.003, .004), (.010, .004), (.014, .001))], 41, 1, 2, crease=.5)
tu(D, spline([(.262, .70, REAR + .018), (.262, .70, REAR - .030), (.250, .70, REAR - .038), (.17, .70, REAR - .038)], 3), .0075, 4, 10); disc((.262, .70, REAR + .017), (0, 0, -1), .022, 4, .006, 20, D); disc((0, 1.38, REAR + .015), (0, 0, -1), .010, 3, .006, 16, D)
for i in range(6): rb(D, (0, .10 + i * .035, REAR + .013), (.36, .012, .008), 44, .15)
tu(D, [(.56, y, REAR - .075) for y in (.12, .135, .15, .47, .50, .515)], [.045, .056, .06, .06, .045, .02], 18, 24); tu(D, [(.56, .51, REAR - .075), (.56, .55, REAR - .075)], .012, 4, 12); tu(D, spline([(.56, .545, REAR - .085), (.60, .55, REAR - .09), (.635, .48, REAR - .085), (.63, .36, REAR - .08)], 5), .008, 3, 10); rb(D, (.56, .33, REAR - .06), (.128, .02, .13), 4, .12)
rb(D, (-.56, .62, REAR - .06), (.30, .62, .12), 40, .06); rb(D, (-.56, .80, REAR - .124), (.27, .22, .012), 41, .07); rb(D, (-.56, .53, REAR - .124), (.27, .26, .012), 41, .07)
for y in (.72, .63): rb(D, (-.56, y, REAR - .134), (.06, .014, .012), 4, .3)
# ---------------------------------------------------------------- seats: shell, cushions, sheepskin, harness, rails. M places a point (right, up, back) of the seat in the plane
def seat(o, M, full=1):
    CL, SL = math.cos(.20), math.sin(.20); K = lambda x, v, q=0: M(x, .34 + v * CL + q * SL, .20 + v * SL - q * CL) # along the back rest, q in front of it
    lo(o, [[K(x * .98, v, y - .052) for x, y in rrect(h, .020 - i, .016 - i, 4)] for v, h, i in spline([(-.03, .17, .006), (-.02, .20, 0), (.06, .228, 0), (.3, .236, 0), (.5, .228, 0), (.62, .212, 0), (.69, .186, 0), (.715, .16, .003), (.724, .12, .010)], 2)], 46, 1, 3, crease=.2)
    lo(o, [[K(x, v, y + .006) for x, y in rrect(h, .044 - i, .034 - i, 5)] for v, h, i in spline([(.012, .188, .022), (.018, .205, .008), (.04, .217, 0), (.3, .225, 0), (.5, .217, 0), (.61, .203, 0), (.67, .182, .004), (.688, .165, .014), (.692, .15, .026)], 2)], 51, 1, 3, crease=.2)
    lo(o, [[M(x, y + c, z) for x, y in rrect(h, e, min(e - .001, .036), 5)] for z, h, c, e in spline([(-.262, .190, .352, .018), (-.256, .212, .355, .034), (-.236, .228, .358, .048), (-.19, .235, .362, .055), (0, .236, .359, .053), (.16, .235, .358, .052), (.20, .222, .358, .040)], 3)], 51, 1, 3, crease=.2)
    X_ = (-1, -.96, -.84, -.55, -.2, .2, .55, .84, .96, 1); hi = lambda x: 1 - x ** 6
    lo(o, [[K(x * (.172 - .02 * max(0, v - .4)), v, .040 + e * (.026 * hi(x) + .018 * math.exp(-((v - .2) / .13) ** 2) * (1 - x * x)) - .014 * (abs(x) == 1)) for x in X_] for v, e in ((.045, 0), (.052, .6), (.075, 1), (.18, 1), (.3, 1), (.44, 1), (.57, 1), (.625, 1), (.65, .6), (.656, 0))], 51, crease=.2)
    lo(o, [[M(x * .185, y + e * .024 * hi(x) - .016 * (abs(x) == 1), z) for x in X_] for z, y, e in ((-.262, .36, .2), (-.258, .392, .5), (-.235, .403, .8), (-.18, .412, 1), (-.05, .408, 1), (.08, .406, .9), (.15, .404, .6), (.165, .400, 0))], 51, crease=.2)
    for s in (-1, 1): tu(o, [K(.062 * s, .66, -.045), K(.062 * s, .80, -.018)], .0065, 4, 8)
    lo(o, [[K(x, .785 + v * k, q * k - .008) for v, q in rrect(.084, .040, .036, 6)] for x, k in [(s * .134 * a, b) for s, q_ in ((-1, 1), (1, -1)) for a, b in ((1, .3), (.998, .42), (.992, .54), (.980, .645), (.965, .73), (.94, .81), (.91, .872), (.87, .924), (.82, .962), (.75, .988), (.65, 1))[::q_]]], 46, 1, 3, crease=.2)
    c, d = M(0, .275, -.02), M(1, .275, -.02); turned = abs(c[0] - d[0]) < .5; box = lambda x, y, z, a, b, e, m, r=.1: rb(o, M(x, y, z), (e, b, a) if turned else (a, b, e), m, r)
    box(0, .285, -.02, .44, .060, .42, 46, .08); box(0, .225, -.02, .26, .07, .30, 44, .08); tu(o, [M(0, FLOOR + .03, -.02), M(0, .20, -.02)], .052, 52, 20); box(0, FLOOR + .045, -.02, .32, .040, .36, 44, .1)
    for s in (-1, 1): box(.13 * s, FLOOR + .011, -.02, .034, .022, .80 if full else .5, 4, .06)
    st = lambda ps, wd=.021: lo(o, [[add(p, mul(e, -wd)), add(p, mul(n, .0025)), add(p, mul(e, wd))] for p, e, n in [(q_[:3], norm(q_[3:6]), norm(q_[6:])) for q_ in spline([a + tuple(b) + tuple(c) for a, b, c in ps], 3)]], 19, crease=.2); R1, FR_, UP_ = norm(sub(M(1, 0, 0), M(0, 0, 0))), norm(sub(K(0, 0, 1), K(0, 0, 0))), (0, 1, 0)
    for s in (-1, 1):
        st([(K(x * s, v, q), R1, n) for x, v, q, n in ((.105, .52, -.076, mul(FR_, -1)), (.105, .70, -.078, mul(FR_, -1)), (.104, .727, -.060, UP_), (.103, .731, -.02, UP_), (.102, .712, .030, UP_), (.10, .675, .060, FR_), (.095, .62, .071, FR_), (.08, .44, .073, FR_), (.062, .24, .092, FR_), (.045, .12, .090, FR_), (.030, .085, .108, UP_))])
        st([(M(x * s, y, z), norm(sub(M(0, 0, -1), M(.25 * s, 0, 0))), UP_) for x, y, z in ((.241, .33, .10), (.240, .40, .09), (.225, .420, .085), (.18, .431, .07), (.10, .437, .045), (.03, .440, .03))])
        if full: # arm rests on their hinges
            lo(o, [[M(.285 * s + x * k, .565 + y * k, z) for x, y in rrect(.026, .019, .015, 5)] for z, k in ((-.150, .45), (-.1485, .64), (-.145, .80), (-.139, .91), (-.131, .98), (-.121, 1), (.17, 1), (.181, .97), (.189, .88), (.194, .74), (.196, .5))], 51, 1, 3, crease=.2); tu(o, spline([M(.235 * s, .47, .262), M(.265 * s, .50, .245), M(.284 * s, .545, .20), M(.285 * s, .553, .13)], 3), .011, 46, 10)
            tu(o, spline([M(.225 * s, .29, -.16), M(.255 * s, .285, -.17), M(.262 * s, .275, -.25)], 3), .005, 4, 8); tu(o, [M(.262 * s, .276, -.25), M(.262 * s, .273, -.275)], .009, 3, 10)
    tu(o, [M(0, .432, .02), M(0, .447, .018), M(0, .451, .018)], [.027, .027, .020], 4, 20)
seat(SIDE, lambda x, y, z: (.45 + x, y, -24.78 + z)); seat(D, lambda x, y, z: (.16 - z, y, -23.75 + x)); seat(D, lambda x, y, z: (-.66 + x, y, -23.42 + z), 0)
# ---------------------------------------------------------------- frames round panels, circuit breakers above and behind the captain, lamps
def inside(p, g): h = side(p[2], p[1], g); return h > abs(p[0]) > -1 and h > 0
def frame(P_, W_, H_, deep, m=40, r=16, e=16): # moulding round a plate, deep mm to the back or until it leaves the lining
    N = [(W_ / 2 + x, H_ / 2 + y) for x, y in rrect(W_ / 2, H_ / 2, 1.5, 3)]; O = [(W_ / 2 + x, H_ / 2 + y) for x, y in rrect(W_ / 2 + e, H_ / 2 + e, r, 3)]; rs = [[P_.at(*mix(a, b, k), z) for a, b in zip(N, O)] for k, z in ((-.06, -2), (-.06, 5), (.1, 8), (.6, 8), (.9, 5), (1, -2))]; bk = []
    for b in O:
        z = 40
        while z < deep and inside(P_.at(*b, -z), GI): z += 3
        bk.append(P_.at(*b, -z))
    cl(rs + [bk], m, 1, crease=.4)
frame(O_, 660, 760, 150)
def breakers(P_, W_, H_, rows, names, dx=26): # circuit breakers in rows: rings of the lettering font, and names
    w('paint %d %s 0' % (H_, BG), 'face 0 0 %d %d 0 42' % (W_, H_), 'block 0 0 %d %d -50 -.2 40 40' % (W_, H_)); n = int((W_ - 60) / dx); y = 26
    for i in range(rows):
        if i % 3 == 0: P_.text(names[i // 3 % len(names)], W_ / 2, y, 7, '#c9cec9'); w('line %s .7 2 20 %s %s %s' % (LINE, f(y + 9), f(W_ - 20), f(y + 9))); y += 26
        P_.text(' '.join(('O' * 6 + '  ')[(i + j) % 8] if i % 3 else 'O' for j in range(n)), W_ / 2, y, 12, '#0c0d0e'); P_.text(' '.join('%d' % (j % 10) for j in range(n)), W_ / 2, y + 12, 3.4, '#bcc1bc'); y += (H_ - 40 - 26 * ((rows + 2) // 3)) / rows
    for x in (10, W_ - 10):
        for q in (10, H_ - 10): w('screw %s 3' % nums(x, q))
C1 = Pl((-.30, 1.572, -23.93), X3, (0, -.09, -1), 600, 560, 900, 1560, 1.6); breakers(C1, 600, 560, 9, ('BUS 1  ESSENTIAL', 'BUS 2  MAIN', 'RADIO  NAVIGATION')); frame(C1, 600, 560, 130)
q_ = [(-side(z, y, GI) + .004, y, z) for y, z in ((1.20, -23.05), (1.20, -24.10), (.76, -23.60))]; u_ = norm(sub(q_[1], q_[0])); m_ = mix(q_[0], q_[1], .52); d_ = sub(q_[2], m_); d_ = norm(sub(d_, mul(u_, sum(a * b for a, b in zip(d_, u_)))))
o_ = q_[0]; n_ = norm(cross(d_, u_)); n_ = n_ if n_[0] > 0 else mul(n_, -1)
while not all(inside(add(add(o_, mul(u_, a)), mul(d_, b)), GI - .004) for a in (-.016, .3, .6, 1.056) for b in (-.016, .15, .3, .456)): o_ = add(o_, mul(n_, .002))
C2 = Pl(o_, u_, d_, 1040, 440, 2250, 1370, 1.5); breakers(C2, 1040, 440, 6, ('FUEL PUMPS  1 - 4', 'HYDRAULICS  GREEN - YELLOW - BLUE', 'AIR INTAKES  ENGINES')); frame(C2, 1040, 440, 90)
frame(F_, 1300, 960, 50); w('mesh cabin')
rb(D, (0, 1.665, -23.55), (.15, .05, .52), 41, .06); rb(D, (0, 1.640, -23.55), (.11, .012, .47), 45, .1) # ceiling lamp
for z in (-24.62, -23.35): # reading lamps: ball in a ring
    p = sect(z, phi_of(z, YF, GI) * .72, GI); n_ = norm((-.45, -1, 0)); tu(SIDE, [add(p, mul(n_, q)) for q in (-.004, .006, .010, .008)], [.038, .037, .031, .026], 52, 22, 0); tu(SIDE, [add(p, mul(n_, q)) for q in (0, .016, .026, .034, .036)], [.027, .026, .022, .016, .014], 3, 20); tu(SIDE, [add(p, mul(n_, q)) for q in (.035, .0368)], .0125, 45, 14)
# desk of the flight engineer, cupboard below it, telephone
rb(D, (.735, .430, -23.71), (.41, .030, 1.27), 50, .05); rb(D, (.5345, .430, -23.71), (.012, .036, 1.275), 3, .12)
lo(D, [[(x, y, z) for x, y in ((.80, FLOOR), (.80, -.09), (.775, -.08), (.775, .418), (1.10, .418))] for z in (FEZ[0] + .01, -23.71, FEZ[1] - .01)], 40, crease=.9)
for z in (-24.05, -23.71, -23.37): lo(D, [[(.7738, y, z + q) for y in (-.07, .40)] for q in (-.0016, .0016)], 44)
for z in (-24.21, -23.88, -23.54, -23.2): tu(D, [(.775, .36, z - .04), (.761, .36, z - .035), (.761, .36, z + .035), (.775, .36, z + .04)], .0035, 4, 8)
# ---------------------------------------------------------------- inside of the visor: dark lining and round covers over its frames. They hang on the visor (part vis) and move with it
VIS = []
for k in (1, 0): lo(VIS, ends(-.006, k, 3), 52, crease=.2, k=3)
for q, h in BARS: lo(VIS, band(q, h, FI_V), 52, crease=.5, k=3)
