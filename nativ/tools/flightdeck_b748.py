#!/usr/bin/env python3
# Flight deck of the Boeing 747-8: lining, window frames, glareshield, consoles, columns, pedals, seats, rear wall. Usage: python3 tools/flightdeck_b748.py flugzeuge/b748.flugzeug
# Replaces only the lines between the marks "# deck <name>" and "# deck end" of the plane file; panels, instruments, click zones and levers come from panels_b748.py.
# Own coordinates: floor of the deck y = 0, eye (-.55, 1.24, -14.02); the plane file is OFF further up and forward. The right half is described and mirrored.
import sys, re
from math import *
OFF = (0, 2.69, -16.14); EYE = (-.55, 1.24, -14.02)
LIN, SIDE, SEAL, FELT, DARK, TRIM, SKIN, FAB, CARP, GLASS = 53, 53, 3, 9, 44, 52, 48, 57, 56, 61  # lining, consoles and kick panels, rubber, glareshield, dark plastic, dark trim, sheepskin, fabric, carpet
POSTM, SHELL, PAN, COL, SHIELD = 54, 55, 40, 46, 58  # glareshield and headrests last; window posts and sills, shells of the seats, panel paint, columns
# ---------------------------------------------------------------- vectors
def add(a, b, k=1.): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def ln(a): return sqrt(dot(a, a))
def norm(a): l = ln(a); return mul(a, 1 / l) if l > 1e-12 else (0., 0., 0.)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def herm(p0, t0, p1, t1, t): u = t * t; v = u * t; a, b, c, d = 2 * v - 3 * u + 1, v - 2 * u + t, 3 * u - 2 * v, v - u; return tuple(a * p + b * q + c * r + d * s for p, q, r, s in zip(p0, t0, p1, t1))
def rot(v, ax, a): c, s = cos(a), sin(a); k = dot(ax, v) * (1 - c); w = cross(ax, v); return tuple(v[i] * c + w[i] * s + ax[i] * k for i in range(3))
def interp(tab, x):  # smooth curve through (x, value) pairs, value a number or a point
    n = len(tab)
    if x <= tab[0][0]: return tab[0][1]
    if x >= tab[-1][0]: return tab[-1][1]
    i = next(k for k in range(n - 1) if tab[k][0] <= x <= tab[k + 1][0]); w = lambda v: v if isinstance(v, tuple) else (v,); x0, y0 = tab[i][0], w(tab[i][1]); x1, y1 = tab[i + 1][0], w(tab[i + 1][1]); h = x1 - x0
    def m(k):
        if k in (0, n - 1): j = min(k, n - 2); return mul3(subn(w(tab[j + 1][1]), w(tab[j][1])), 1 / (tab[j + 1][0] - tab[j][0]))
        return mul3(subn(w(tab[k + 1][1]), w(tab[k - 1][1])), 1 / (tab[k + 1][0] - tab[k - 1][0]))
    r = herm(y0, mul3(m(i), h), y1, mul3(m(i + 1), h), (x - x0) / h); return r if isinstance(tab[i][1], tuple) else r[0]
def subn(a, b): return tuple(x - y for x, y in zip(a, b))
def mul3(a, k): return tuple(x * k for x in a)
def spline(pts, n=8, closed=False):  # points on a smooth curve through pts (centripetal enough for tubes)
    N = len(pts); out = []; g = lambda i: pts[i % N] if closed else pts[max(0, min(N - 1, i))]
    for i in range(N if closed else N - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); l = ln(sub(c, b)); ta = mul(norm(sub(c, a)), l); tb = mul(norm(sub(d, b)), l)
        out += [herm(b, ta, c, tb, k / n) for k in range(n)]
    return out if closed else out + [pts[-1]]
def bend(pts, r, n=6):  # polyline with rounded corners of radius about r
    o = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = sub(a, b), sub(c, b); k = min(r, ln(u) * .48, ln(v) * .48); A, C = add(b, norm(u), k), add(b, norm(v), k); o += [mix(mix(A, b, i / n), mix(b, C, i / n), i / n) for i in range(n + 1)]
    return o + [pts[-1]]
# ---------------------------------------------------------------- output
OUT = []; SGN = [1]; MESH = ['cabin']
def f4(v): s = ('%.4f' % v).rstrip('0').rstrip('.'); s = '0' if s in ('-0', '') else s; return s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s
def f5(v): s = ('%.5f' % v).rstrip('0').rstrip('.'); return s[1:] if s.startswith('0.') else s
def P(p): return '%s %s %s' % (f4(p[0] * SGN[0] + OFF[0]), f4(p[1] + OFF[1]), f4(p[2] + OFF[2]))
def D(v): return '%s %s %s' % (f4(v[0] * SGN[0]), f4(v[1]), f4(v[2]))
def emit(s): OUT.append(s)
def mesh(n):
    if MESH[0] != n: emit('mesh ' + n); MESH[0] = n
def both(f):
    for q in (1, -1): SGN[0] = q; f(q)
    SGN[0] = 1
def loft(rs, m, cap=0, open_=False, crease=.2): K = len(rs[0]); assert all(len(r) == K for r in rs), [len(r) for r in rs]; emit('loft %d %d %s %d %d %s' % (len(rs), K, ' '.join(P(p) for r in rs for p in r), m, cap | (4 if open_ else 0), f4(crease)))
def tube(pts, r, m, seg=20, caps=1): r = r if isinstance(r, (list, tuple)) else [r] * len(pts); emit('tube %d %s %s %d %d 1 %d' % (len(pts), ' '.join(P(p) for p in pts), ' '.join(f4(x) for x in r), m, seg, caps))
def quad(a, b, c, d, m): emit('quad %s %s %s %s %d' % (P(a), P(b), P(c), P(d), m))
def disc(c, ax, r, h, m, seg=20, bev=None):  # low round button with a rounded rim
    ax = norm(ax); b = min(r, h) * .4 if bev is None else bev; prof = [(r, 0)] + [(r - b * (1 - sin(a)), h - b * (1 - cos(a))) for a in ()] + [(r, h - b), (r - b * .3, h - b * .3), (r - b, h)]; tube([add(c, ax, z) for _, z in prof], [x for x, _ in prof], m, seg)
def frame(rotv=None): I = ((1., 0, 0), (0, 1., 0), (0, 0, 1.)); return I if not rotv else tuple(rot(e, rotv[0], rotv[1]) for e in I)
X, Y, Z = (1., 0, 0), (0, 1., 0), (0, 0, 1.)
def rrect(w, h, r, n=3, sup=.0012):  # rounded rectangle as (a, b), support points beside the arcs keep the flat sides flat
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4); o = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        c = (cx * (w / 2 - r), cy * (h / 2 - r)); s = min(sup, r * .3); a = radians(a0); arc = [(c[0] + r * cos(a + pi / 2 * i / n), c[1] + r * sin(a + pi / 2 * i / n)) for i in range(n + 1)]
        o += arc if not sup else [(arc[0][0] + s * sin(a) * 1, arc[0][1] - s * cos(a))] + arc + [(arc[-1][0] - s * cos(a), arc[-1][1] - s * sin(a))]
    return o
def flat4(w, h): return [(w / 2, 0), (w / 2 - h * .7, h), (-w / 2 + h * .7, h), (-w / 2, 0)]  # low strip lying on a surface
def quat(R):  # rotation whose rows are the axes of a box; mirrored with the side, the box does not mind a flipped axis
    a, b, c = [(e[0] * SGN[0], e[1], e[2]) for e in R]; c = c if dot(cross(a, b), c) > 0 else mul(c, -1); M = [[v[i] for v in (a, b, c)] for i in range(3)]; w = 1 + M[0][0] + M[1][1] + M[2][2]
    if w > .4: k = 1 / (2 * sqrt(w)); q = [(M[2][1] - M[1][2]) * k, (M[0][2] - M[2][0]) * k, (M[1][0] - M[0][1]) * k, sqrt(w) / 2]
    else: i = max(range(3), key=lambda j: M[j][j]); j, k = (i + 1) % 3, (i + 2) % 3; h = sqrt(1 + M[i][i] - M[j][j] - M[k][k]); q = [0.] * 4; q[i] = h / 2; q[j] = (M[j][i] + M[i][j]) / (2 * h); q[k] = (M[k][i] + M[i][k]) / (2 * h); q[3] = (M[k][j] - M[j][k]) / (2 * h)
    return ' '.join('%.5g' % v for v in q)
def cbox(c, s, m, r=.006, R=None, n=0): r = min(r, min(s) * .48); n = n or (1 if r < .0022 or max(s) < .03 else 2 if r < .005 else 3 if r < .013 else 4); emit('fbox %s %s %d %s %d %s' % (P(c), ' '.join(f5(v) for v in s), m, f5(r), n, '1 ' + quat(R) if R else '0'))  # box with rounded edges of radius r
def sweep(path, sec, m, up=Y, cap=3, crease=.3, scale=None):  # closed section (a sideways, b up) along a path
    rs = []; n = len(path)
    for i, p in enumerate(path):
        d = norm(sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)])); u = up[i] if isinstance(up, list) else up; s = norm(cross(d, u)); u = norm(cross(s, d)); k = scale[i] if scale else 1; rs.append([add(add(p, s, a * k), u, b * k) for a, b in sec])
    loft(rs, m, cap, crease=crease)
def screw(p, n, r=.004, m=19): n = norm(n); tube([p, add(p, n, .0008), add(p, n, .0014)], [r, r * .95, r * .6], m, 10)
# ---------------------------------------------------------------- window frames
W = [[(.030, .965, -15.24), (1.02, .925, -14.98), (.78, 1.700, -14.42), (.030, 1.765, -14.56)], [(1.075, .922, -14.93), (1.56, .930, -14.02), (1.27, 1.665, -13.84), (.832, 1.700, -14.375)], [(1.60, .935, -13.90), (1.68, 1.02, -13.30), (1.38, 1.600, -13.30), (1.31, 1.660, -13.70)]]  # the openings, unchanged: outer edge of the seal
FR = [0, .011, .022, .034, .046, .06, .085, .13, .19, .26, .36, .5]; FR = FR + [1 - f for f in reversed(FR[:-1])]
class Win:
    def __init__(s, c, R=.055):
        n = norm(add(cross(sub(c[1], c[0]), sub(c[3], c[0])), cross(sub(c[3], c[2]), sub(c[1], c[2])))); n = n if dot(n, sub((0, 1.3, -13.8), c[0])) > 0 else mul(n, -1); s.n = n; s.o = mul(add(add(c[0], c[1]), add(c[2], c[3])), .25); s.u = norm(sub(add(c[1], c[2]), add(c[0], c[3]))); s.u = norm(sub(s.u, mul(n, dot(s.u, n)))); s.v = cross(n, s.u); s.v = s.v if s.v[1] > 0 else mul(s.v, -1)
        q = [(dot(sub(p, s.o), s.u), dot(sub(p, s.o), s.v)) for p in c]; h = [dot(sub(p, s.o), n) for p in c]; s.q = q; import itertools; A = [[1, a, b, a * b, z] for (a, b), z in zip(q, h)]
        for i in range(4):
            k = max(range(i, 4), key=lambda r: abs(A[r][i])); A[i], A[k] = A[k], A[i]; A[i] = [v / A[i][i] for v in A[i]]
            for r in range(4):
                if r != i: A[r] = [x - y * A[r][i] for x, y in zip(A[r], A[i])]
        s.h = [A[i][4] for i in range(4)]; s.side = []
        arcs = []
        for i in range(4):  # arc of every corner: centre, two normals
            a, b, d = q[i], q[(i + 1) % 4], q[i - 1]; e0 = (a[0] - d[0], a[1] - d[1]); e1 = (b[0] - a[0], b[1] - a[1]); l0, l1 = hypot(*e0), hypot(*e1); n0, n1 = (e0[1] / l0, -e0[0] / l0), (e1[1] / l1, -e1[0] / l1); det = n0[0] * n1[1] - n0[1] * n1[0]; c0, c1 = n0[0] * a[0] + n0[1] * a[1] - R, n1[0] * a[0] + n1[1] * a[1] - R; ctr = ((c0 * n1[1] - c1 * n0[1]) / det, (n0[0] * c1 - n1[0] * c0) / det); arcs.append((ctr, atan2(n0[1], n0[0]), (atan2(n1[1], n1[0]) - atan2(n0[1], n0[0]) + pi) % (2 * pi) - pi))
        for i in range(4):
            (c0, a0, d0), (c1, a1, d1) = arcs[i], arcs[(i + 1) % 4]; p0 = (c0[0] + R * cos(a0 + d0), c0[1] + R * sin(a0 + d0)); p1 = (c1[0] + R * cos(a1), c1[1] + R * sin(a1)); s.side.append((c0, a0 + d0 / 2, d0 / 2, p0, p1, c1, a1, d1 / 2, R * abs(d0) / 2, hypot(p1[0] - p0[0], p1[1] - p0[1]), R * abs(d1) / 2))
        s.R = R
    def at(s, i, f, d, h):  # side i, fraction of its length, distance outward from the opening, height towards the cabin
        c0, a0, d0, p0, p1, c1, a1, d1, l0, l, l1 = s.side[i]; x = f * (l0 + l + l1)
        if x < l0: a = a0 + d0 * x / l0; c = c0
        elif x > l0 + l: a = a1 + d1 * (x - l0 - l) / l1; c = c1
        else: a = a1; t = (x - l0) / l; b = (lerp(p0[0], p1[0], t) + d * cos(a), lerp(p0[1], p1[1], t) + d * sin(a)); return s.p3(b, h)
        return s.p3((c[0] + (s.R + d) * cos(a), c[1] + (s.R + d) * sin(a)), h)
    def p3(s, b, h): return add(add(add(s.o, s.u, b[0]), s.v, b[1]), s.n, h + s.h[0] + s.h[1] * b[0] + s.h[2] * b[1] + s.h[3] * b[0] * b[1])
    def even(s, i, f):  # share f of side i moved so that the first and last six of the points FR divide the round corner evenly
        l0, l, l1 = s.side[i][8:11]; t = l0 + l + l1; g = min(f, 1 - f); k = next((k for k in range(6) if FR[k + 1] >= g - 1e-9), None); a = (l0 if f < .5 else l1) / t
        if k is not None: g = a * (k + (g - FR[k]) / (FR[k + 1] - FR[k])) / 6; return g if f < .5 else 1 - g
        return lerp(l0 / t, 1 - l1 / t, (f - FR[6]) / (1 - 2 * FR[6]))
    def dir(s, i, f): return norm(sub(s.at(i, f, .01, 0), s.at(i, f, 0, 0)))
WN = [Win(w) for w in W]
MIR = lambda p: (-p[0], p[1], p[2])
CR, TOP, BOT = .017, .062, .034  # crown of the posts, lining above and below the openings
def post(b0, b1, t0, t1, n0, n1):
    n = norm(add(n0, n1)); lo, hi = add(mix(b0, b1, .5), n, CR), add(mix(t0, t1, .5), n, CR); d = norm(sub(hi, lo)); c = norm(add(norm(sub(b1, b0)), norm(sub(t1, t0)))); c = norm(sub(c, mul(d, dot(c, d)))); return dict(lo=add(lo, d, -BOT), hi=add(hi, d, TOP), d=d, c=c, n=n)
wa = lambda k: norm(sub(W[2][k[0]], W[2][k[1]])); EDGE = .055
P3 = [add(W[2][1], (.012, .0, 1.), EDGE * 2), add(W[2][2], (.010, .0, 1.), EDGE * 2)]
POST = [post(MIR(W[0][0]), W[0][0], MIR(W[0][3]), W[0][3], MIR(WN[0].n), WN[0].n), post(W[0][1], W[1][0], W[0][2], W[1][3], WN[0].n, WN[1].n), post(W[1][1], W[2][0], W[1][2], W[2][3], WN[1].n, WN[2].n), post(W[2][1], P3[0], W[2][2], P3[1], WN[2].n, WN[2].n)]
BACK = -11.96  # rear wall
def rail(i, top):  # dense line along the upper or lower edge of the frame of window i, bent softly at the posts
    a, b = POST[i], POST[i + 1]; A, B = (a['hi'], b['hi']) if top else (a['lo'], b['lo']); w = WN[i]; s = 2 if top else 0; d = TOP if top else BOT; L = lambda f: w.at(s, 1 - f if top else f, d, .012); ka, kb = (.24, .24) if i == 0 else (.26, .26) if i == 1 else (.32, .28); qa, qb = L(ka), L(1 - kb); la, lb = ln(sub(qa, A)), ln(sub(qb, B)); o = []
    dl = norm(sub(qb, qa)); ta, tb = a['c'], b['c']; n = 24
    for k in range(n): o.append(herm(A, mul(ta, la), qa, mul(dl, la), k / n))
    for k in range(6): o.append(mix(qa, qb, k / 6))
    for k in range(n + 1): o.append(herm(qb, mul(dl, lb), B, mul(tb, lb), k / n))
    return o
def resample(pts, fs):
    L = [0.]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + ln(sub(b, a)))
    o = []; k = 0
    for f in fs:
        x = f * L[-1]
        while k < len(L) - 2 and L[k + 1] < x: k += 1
        o.append(mix(pts[k], pts[k + 1], clamp((x - L[k]) / max(L[k + 1] - L[k], 1e-9))))
    return o
HT = [resample(rail(i, True), FR) for i in range(3)]; HB = [resample(rail(i, False), FR) for i in range(3)]
def upv(i, f):  # direction in which the lining goes on above window i
    w = WN[i]; s = norm(sub(w.at(2, .5, .05, 0), w.at(2, .5, 0, 0))); e = norm(sub(HT[i][-1], HT[i][0])); k = smooth(.22, 0, f), smooth(.78, 1, f); return norm(add(mul(s, 1 - k[0] - k[1] + 1e-6), add(mul(POST[i]['d'], k[0]), POST[i + 1]['d'], k[1])))
LIP = [(.0005, -.033), (.001, -.022), (.0015, -.010), (.003, -.002), (.0055, .0035)]; RUB = [(-.017, -.050), (-.017, -.042), (-.0155, -.0385), (-.012, -.036), (-.006, -.035), (-.001, -.0355), (.002, -.040)]
def windows(skin):  # skin: only the lining, which is smoothed together with ceiling and side wall; otherwise rubber, pane and back of the frame
    for i, w in enumerate(WN):
        at = lambda s, f, d, h: w.at(s, w.even(s, f), d, h)
        pos = [(s, f) for s in range(4) for f in FR[:-1]]; bd = []
        for s, f in pos:
            if s == 0: p = HB[i][FR.index(f)]; t = mul(upv(i, f), -1)
            elif s == 2: p = HT[i][len(FR) - 1 - FR.index(f)]; t = upv(i, 1 - f)
            else: q = POST[i + 1] if s == 1 else POST[i]; g = f if s == 1 else 1 - f; p = mix(q['lo'], q['hi'], g); e = smooth(.10, 0, g), smooth(.90, 1, g); t = mul(q['c'], 1 if s == 1 else -1); t = norm(add(t, q['d'], (e[1] - e[0]) * .9)) if e[0] + e[1] > 0 else t
            if s in (0, 2):
                e = smooth(.10, 0, f), smooth(.90, 1, f); a, b = (POST[i], POST[i + 1]) if s == 0 else (POST[i + 1], POST[i]); sa, sb = (-1, 1) if s == 0 else (1, -1); t = norm(add(add(t, a['c'], e[0] * sa * .9), b['c'], e[1] * sb * .9))
            bd.append((p, t))
        rs = [[at(s, f, d, h) for s, f in pos] for d, h in LIP]; F = rs[-1]; M = 10
        for k in range(1, M + 1):
            r = []
            for (s, f), p0, (p1, t1) in zip(pos, F, bd): l = ln(sub(p1, p0)); t0 = norm(add(w.dir(s, w.even(s, f)), w.n, .75)); r.append(herm(p0, mul(t0, l * .8), p1, mul(t1, l), (k / M) ** 1.25))
            rs.append(r)
        if skin: loft(rs, POSTM); continue
        loft([[at(s, f, d, h) for s, f in pos] for d, h in RUB], SEAL, crease=.3)
        g = [at(s, f, -.007, -.046) for s, f in pos[::2]]; m = mul(tuple(map(sum, zip(*g))), 1 / len(g)); loft([[mix(m, p, k) for p in g] for k in (1, .55, 0)], GLASS)  # pane, its edge lies inside the rubber
        out = [[at(s, f, .001, -.049) for s, f in pos[::2]], [at(s, f, .022, -.054) for s, f in pos[::2]]]; loft(out + [[add(p, w.n, -.045 if s in (0, 2) else -.05) for (p, t), (s, f) in list(zip(bd, pos))[::2]]], DARK)  # back of the frame: no light through the lining
# ---------------------------------------------------------------- ceiling, side wall below the windows
ZF, YF, SL = -14.375, 1.862, .34; XP = .452  # front edge of the overhead panel: z, y, slope; half width of its frame
ZA = -13.675
def py(z): return YF + (z - ZF) * SL if z < ZA else interp([(ZA, YF + (ZA - ZF) * SL), (ZA + .09, 2.100), (ZA + .25, 2.106), (-13.0, 2.106)], z)
def cols():
    H, U, tag = [], [], []
    for i in range(3):
        for k, f in enumerate(FR[:-1] if i < 2 else FR): H.append(HT[i][k]); U.append(upv(i, f)); tag.append((i, f))
    e = H[-1]; E = (1.47, 1.63, BACK); n = 7; te = POST[3]['c']; l = ln(sub(E, e))
    for k in range(1, n + 1): H.append(herm(e, mul(te, l), E, (.05, .0, l), k / n)); U.append(norm(mix(U[-1] if k == 1 else U0, norm((-.40, .91, 0)), k / n))) if k > 1 else (U.append(U[-1])); U0 = POST[3]['d']; tag.append((3, k / n))
    return H, U, tag
CH, CU, CT = cols()
KA = 1.021  # how far the ceiling keeps its direction from both edges
def inner(j):  # where column j of the ceiling meets the frame of the overhead panel or the middle strip, and in which direction. The numbers come from a search for the least bend between neighbouring faces (9 degrees)
    i, f = CT[j]; r = .05; fl = XP - r; j0 = len(FR) - 1; A, T, SW = 1.027, 1.416, 7.407
    if i == 0: u = CH[j][0] / CH[j0][0]; s = interp([(0, 0), (.25, .254), (.5, .355), (.75, .413), (1, fl + r * A)], u); t = T * smooth(.317, 1, u); k = 2.01; y = lerp(.163, .647, smooth(0, 1, j / j0))
    else:
        z = CH[j][2]; z = z + (ZF + r - r * cos(A) - CH[j0][2]) * (1 - smooth(0, .8, (j - j0) / j0)) if i == 1 else z; z = min(z, BACK); s = fl + r * acos(clamp((ZF + r - z) / r, -1, 1)) if z < ZF + r else None; w = smooth(0, SW, j - j0); t = lerp(T, pi / 2, w); k = lerp(2.01, 1, w); y = lerp(.647, .10, w)
    n = norm((-sin(t) * k, y, cos(t)))
    if s is None: return (XP, py(z), z), n
    if s <= fl: return (s, YF, ZF), n
    a = (s - fl) / r; z = ZF + r - r * cos(a); return (fl + r * sin(a), py(z), z), n
CI = [inner(j) for j in range(len(CH))]
def ceil(j, t):
    j = clamp(j, 0, len(CH) - 1); a = int(min(j, len(CH) - 2)); q = []
    for k in (a, a + 1): p0, (p1, t1) = CH[k], CI[k]; l = ln(sub(p1, p0)); q.append(herm(p0, mul(CU[k], l * KA), p1, mul(t1, l * KA), t))
    return mix(q[0], q[1], j - a)
def cn(fn, j, t, e=.02):  # normal towards the cabin
    n = norm(cross(sub(fn(j + e * 5, t), fn(j - e * 5, t)), sub(fn(j, min(t + e, 1)), fn(j, max(t - e, 0))))); return n if dot(n, sub((0, 1.2, -13.6), fn(j, t))) > 0 else mul(n, -1)
def wallx(z): return interp([(-15.1, 1.33), (-14.9, 1.41), (-14.5, 1.545), (-13.93, 1.690), (-13.22, 1.765), (BACK, 1.81)], z)
YW = .70
def low():
    B, D0 = [], []
    for i in range(3):
        for k, f in enumerate(FR[:-1] if i < 2 else FR): B.append(HB[i][k]); D0.append(mul(upv(i, f), -1))
    e = B[-1]; E = (1.765, .97, BACK); n = 7; te = POST[3]['c']; l = ln(sub(E, e))
    for k in range(1, n + 1): B.append(herm(e, mul(te, l), E, (.04, .0, l), k / n)); D0.append(norm(mix(mul(POST[3]['d'], -1), (.32, -.95, 0), k / n)))
    return B, D0
LB, LD = low()
def foot(j):
    n1 = len(FR) - 1
    if j <= n1: t = j / n1; x = LB[j][0]; return (interp([(0, 0.), (.75, .75), (1.09, wallx(-14.99))], x), YW, interp([(0, -15.31), (.75, -15.27), (1.09, -14.99)], x))
    z = lerp(-14.99, LB[j][2], smooth(0, .5, (j - n1) / n1)) if j < 2 * n1 else LB[j][2]; return (wallx(z), YW, z)
LF = [foot(j) for j in range(len(LB))]
def lowp(j, t):
    j = clamp(j, 0, len(LB) - 1); a = int(min(j, len(LB) - 2)); q = []; n1 = len(FR) - 1
    for k in (a, a + 1): p0, p1 = LB[k], LF[k]; l = ln(sub(p1, p0)); w = smooth(n1 - 7, n1, k) * smooth(n1 + 13, n1 + 3, k); d = norm(add(mul(LD[k], 1 - w * .85), (.75, -.1, -.1), w)); q.append(herm(p0, mul(d, l * .8), p1, (0, -l * .8, 0), t))
    return mix(q[0], q[1], j - a)
def lining():  # everything that has to look like one piece, welded without edges
    def side(q):
        windows(True); n, M = len(CH), 20; loft([[ceil(j, k / M) for j in range(n)] for k in range(M + 1)], LIN, open_=True); n, M = len(LB), 14; loft([[lowp(j, k / M) for j in range(n)] for k in range(M + 1)], LIN, open_=True)
        n0 = 3 * (len(FR) - 1); js = range(n0, len(CH)); M = 10; loft([[add(aft(n0, i / M), (.0035, .001, -.012))] + [aft(k, i / M) for k in js] for i in range(M + 1)], LIN, open_=True)
    emit('smooth 60'); both(side); emit('smooth 0')
def aft(k, t): return herm(CH[k], mul(CU[k], -ln(sub(LB[k], CH[k]))), LB[k], mul(LD[k], ln(sub(LB[k], CH[k]))), t)  # side wall behind the windows
def shell(q):  # behind the lining: rubber, panes, second skin; kick panel under it
    windows(False); n = len(CH); loft([[add(ceil(j, k / 5), cn(ceil, j, k / 5), -.05 - .07 * smooth(0, .5, k / 5) * (1 if k < 5 else .3)) for j in list(range(0, n, 3)) + [n - 1]] for k in range(6)], DARK, open_=True)
    n = len(LB); loft([LF, [add(p, (0, -.25, 0)) for p in LF], [(p[0], -.02, p[2]) for p in LF]], SIDE, open_=True); loft([[add(add(lowp(j, k / 4), cn(lowp, j, k / 4), -.05 - .09 * k / 4), (0, .0, 0)) for j in list(range(0, n, 3)) + [n - 1]] for k in range(5)] + [[add((p[0], -.05, p[2]), norm((p[0], 0, p[2] + 13.5)), .14) for p in LF[::3] + [LF[-1]]]], DARK, open_=True)
    loft([[add(aft(k, i / 4), (.05, .01, 0)) for k in range(3 * (len(FR) - 1), len(CH))] for i in range(5)], DARK, open_=True)
    n1 = 3 * (len(FR) - 1) - 6; pts = [(p[0] - .001, YW - .001, p[2]) for p in LF[n1:]]; sweep(pts, flat4(.010, .0035), TRIM, up=(-1, 0, 0), crease=.8)  # rail between side wall and kick panel
def middle():  # ceiling between the sides behind the overhead panel, floor, rear wall
    zs = [z for z in [ZA - .012 + k * .02 for k in range(9)]] + [lerp(ZA + .19, BACK, k / 6) for k in range(1, 7)]; xs = [-XP - .012] + [XP * k / 8 for k in range(-8, 9)] + [XP + .012]; cy = lambda x, z: py(z) + (.003 if abs(x) > XP + .001 else .012 * (1 - (x / XP) ** 2) * smooth(ZA, ZA + .2, z))
    loft([[(x, cy(x, z), z) for x in xs] for z in zs], LIN, open_=True); quad((-.55, 2.15, ZA), (.55, 2.15, ZA), (.55, 2.17, BACK + .02), (-.55, 2.17, BACK + .02), DARK)
    for e in (-1, 1): cbox((e * .46, py(-13.70) + .026, -13.70), (.20, .02, .18), DARK, .002)  # closes the corner between ceiling, middle strip and panel frame
    for e in (-1, 1): sweep([(e * (XP + .0015), py(z) + .0010, z) for z in zs], flat4(.007, .0038), SEAL, up=(0, -1, 0), crease=.8)  # joint to the sides
    quad((-1.9, 0, -15.32), (1.9, 0, -15.32), (1.9, 0, BACK), (-1.9, 0, BACK), CARP)
# ---------------------------------------------------------------- rear wall with door, crew rest door and breaker panel
def rear():
    b = BACK; quad((-2.0, -.02, b), (2.0, -.02, b), (2.0, 2.25, b), (-2.0, 2.25, b), LIN); quad((-2.0, -.02, b + .05), (2.0, -.02, b + .05), (2.0, 2.25, b + .05), (-2.0, 2.25, b + .05), DARK)
    def door(x, w, h, m, side):
        c = x; cbox((c, h / 2 + .006, b - .012), (w, h - .012, .024), m, .006); p = [(c - w / 2 - .018, 0, b - .01), (c - w / 2 - .018, h + .018, b - .01), (c + w / 2 + .018, h + .018, b - .01), (c + w / 2 + .018, 0, b - .01)]; pts = bend(p, .05, 8); sweep(pts, rrect(.045, .034, .009), TRIM, up=Z, cap=0)
        cbox((c, .13, b - .026), (w - .06, .20, .004), 41, .0015); hx = c + side * (w / 2 - .065); disc((hx, 1.0, b - .024), (0, 0, -1), .027, .008, 41, 28); tube(bend([(hx, 1.0, b - .03), (hx, 1.0, b - .066), (hx - side * .115, 1.0, b - .066)], .018), .0085, 41, 16); disc((hx, 1.10, b - .024), (0, 0, -1), .017, .010, 41, 24); cbox((hx, 1.10, b - .037), (.006, .022, .008), 41, .002)
        for y in (.25, h * .5, h - .25): tube([(c - side * (w / 2 + .004), y - .045, b - .027), (c - side * (w / 2 + .004), y + .045, b - .027)], .007, 41, 14)
    door(0, .70, 1.96, LIN, -1); disc((0, 1.52, b - .024), (0, 0, -1), .013, .006, 3, 24); disc((0, 1.52, b - .029), (0, 0, -1), .006, .0025, 41, 16); door(-.98, .60, 1.74, LIN, 1)
    tube(bend([(.22, 1.70, b - .024), (.22, 1.70, b - .055), (.22, 1.735, b - .062)], .012), .005, 41, 12)  # coat hook
    # breaker panel right, stowage below it
    x0, y0, w, h = 1.335, 1.745, 830, 800; cbox((x0 - w / 2000, y0 - h / 2000, b - .055), (w / 1000 + .03, h / 1000 + .03, .11), SIDE, .012)
    emit('plate 40 %s -1 0 0 0 -1 0 %d %d 1230 3110 1.19 0' % (P((x0, y0, b - .1105)), w, h)); emit('paint %d #7d766b 0' % h); emit('face 0 0 %d %d 0 42' % (w, h)); WH = '#d8d6cc'
    for r in range(8):
        y = 62 + r * 92; emit('frame 14 %d %d 80 #f0eee473 .7' % (y - 38, w - 28)); T = ['AC BUS 1', 'AC BUS 2', 'AC BUS 3', 'AC BUS 4', 'DC BUS', 'BATTERY', 'FUEL', 'LIGHTING'][r]; emit('fill %d %d %d 9 #7d766b' % (w / 2 - len(T) * 3.6, y - 43, len(T) * 7.2)); emit('text "%s" %d %d 6.5 %s 0 .12' % (T, w / 2, y - 38, WH))
        for i in range(20):
            if (i * 7 + r * 3) % 11 == 0: continue
            x = 36 + i * 40; v = [3, 5, 7, 10, 15, 5, 3][(i * 3 + r) % 7]; emit('circle %d %d 10.5 #0d0d0c #0d0d0c .1' % (x, y)); emit('cylinder %d %d 8.6 8.6 0 3 3 14 0 %d %d' % (x, y, x, y)); emit('cylinder %d %d 5.6 5.2 3 11 3 12 1 %d %d' % (x, y, x, y)); emit('text "%d" %d %d 6 %s 0 .13' % (v, x, y + 19, WH))
    for a, c in ((8, 8), (w - 8, 8), (8, h - 8), (w - 8, h - 8), (w / 2, 8), (w / 2, h - 8)): emit('screw %d %d 4' % (a, c))
    for i, (cx, ww) in enumerate(((.71, .40), (1.125, .40))): cbox((cx, .47, b - .10), (ww, .80, .20), SIDE, .010); cbox((cx, .47, b - .203), (ww - .03, .76, .010), LIN, .005); cbox((cx, .74, b - .212), (.075, .030, .010), TRIM, .004); tube([(cx - .028, .74, b - .220), (cx + .028, .74, b - .220)], .004, 41, 12)
    cbox((.918, .895, b - .10), (.84, .035, .22), TRIM, .010)
    # placards
    emit('plate 41 %s -1 0 0 0 -1 0 150 34 3700 3120 2.5 0' % P((-.905, 1.58, b - .0245))); emit('paint 34 #7d766b 0'); emit('face 0 0 150 34 0 42'); emit('frame 2 2 146 30 #f0eee4bf .8'); emit('text "CREW REST" 75 17 13 #e6e4da 0 .13')
    emit('plate 42 %s -1 0 0 0 -1 0 200 46 3700 3220 1.9 0' % P((.10, 1.66, b - .0245))); emit('paint 46 #7d766b 0'); emit('face 0 0 200 46 0 42'); emit('text "FLIGHT DECK DOOR" 100 14 10 #e6e4da 0 .13'); emit('text "KEEP LOCKED IN FLIGHT" 100 32 8 #e6e4da 0 .13')
    # portable fire bottle left of the door
    c = (-.52, .62, b - .075); tube([add(c, (0, y, 0)) for y in (-.19, -.185, -.17, .13, .155, .172, .185, .215)], [.030, .045, .052, .052, .044, .026, .014, .014], 18, 28); cbox(add(c, (0, .235, -.012)), (.022, .030, .085), 3, .006); tube(bend([add(c, (0, .225, -.03)), add(c, (.05, .20, -.04)), add(c, (.055, -.05, -.035))], .03), .006, 3, 12)
    for y in (-.10, .08): tube([add(c, (.054 * cos(a), y + d, .054 * sin(a))) for a, d in [(2 * pi * i / 32, 0) for i in range(33)]], .0035, 41, 8, 0); cbox(add(c, (0, y, .062)), (.05, .03, .03), 19, .004)
# ---------------------------------------------------------------- ceiling: joints, visors, rails, lights, escape hatch, frame of the overhead panel
def strip(fn, path, w, h, m):  # flat raised strip on a surface: path = (j, t) pairs
    pts = [fn(*p) for p in path]; up = [cn(fn, *p) for p in path]; sweep([add(p, n, -h * .4) for p, n in zip(pts, up)], flat4(w, h * 1.3), m, up=up, crease=.8)
def on(fn, j, t, h=0.): return add(fn(j, t), cn(fn, j, t), h)
def basis(fn, j, t): n = cn(fn, j, t); a = norm(sub(fn(j + .3, t), fn(j - .3, t))); a = norm(sub(a, mul(n, dot(a, n)))); return a, n, cross(a, n)
def roof(q):
    n1 = len(FR) - 1; N = len(CH) - 1
    for j in (n1, 2 * n1, 3 * n1, N - 2.5): strip(ceil, [(j, t) for t in [.16 + .84 * i / 24 for i in range(25)]], .006, .0026, SEAL)
    for lo, hi in ((0.0, N),): strip(ceil, [(lo + (hi - lo) * i / 150, .16) for i in range(151)], .006, .0026, SEAL)
    for j in (n1, 2 * n1, 3 * n1):
        for t in (.22, .36, .52, .68, .84): [screw(on(ceil, j + e, t), cn(ceil, j + e, t)) for e in (-1.0 if j < 3 * n1 else -1.0, 1.0 if j < 3 * n1 else .5)]
    # visor rail with two stowed visors
    a, b = n1 * .55, 3 * n1 - 3; path = [on(ceil, a + (b - a) * i / 70, .085, .020) for i in range(71)]; tube(path, .0055, 4, 14)
    for i in (0, 14, 28, 42, 56, 70): p = path[i]; j = a + (b - a) * i / 70; tube([on(ceil, j, .085, 0), on(ceil, j, .085, .004), on(ceil, j, .085, .020)], [.011, .007, .006], TRIM, 14)
    for j0, j1, t0, t1 in ((n1 + 5, 2 * n1 - 5, .13, .47), (2 * n1 + 5, 3 * n1 - 5, .13, .42)):
        G = lambda u, v, h: on(ceil, lerp(j0, j1, u), lerp(t0, t1, v), h); O = [(u / 2 + .5, v / 2 + .5) for u, v in [(max(-1, min(1, 1.02 * (abs(cos(a)) ** .28) * (1 if cos(a) > 0 else -1))), max(-1, min(1, 1.02 * (abs(sin(a)) ** .28) * (1 if sin(a) > 0 else -1)))) for a in [2 * pi * (k + .5) / 48 for k in range(48)]]]
        ins = lambda k: [(.5 + (u - .5) * k, .5 + (v - .5) * k) for u, v in O]; loft([[G(u, v, h) for u, v in ins(k)] for k, h in ((.80, .0165), (.985, .0165), (1, .0178), (1, .0192), (.985, .0205), (.80, .0205), (.4, .0205))], DARK, 3)
        for u in (.2, .8): cbox(G(u, -.03, .019), (.020, .012, .030), TRIM, .003, basis(ceil, lerp(j0, j1, u), t0))
    # grab handle over the side window, map light, gasper, speaker
    def handle(j0, j1, t, m=TRIM): A, B = on(ceil, j0, t, .002), on(ceil, j1, t, .002); ia, ib = on(ceil, j0, t, .042), on(ceil, j1, t, .042); tube(bend([A, ia, ib, B], .024, 8), .0085, m, 18); [disc(p, cn(ceil, j, t), .017, .005, m, 24) for p, j in ((on(ceil, j0, t), j0), (on(ceil, j1, t), j1))]
    handle(3 * n1 + 1.0, 3 * n1 + 3.6, .24)
    j, t = n1 + 9, .72; n = cn(ceil, j, t); p = on(ceil, j, t); disc(p, n, .030, .006, TRIM, 32); e = norm(add(n, (-.35, -.2, -.55))); tube([add(p, n, .002), add(p, n, .012), add(p, n, .020)], [.016, .015, .012], 19, 24); q0 = add(p, n, .024); tube([add(q0, e, z) for z in (-.022, -.020, -.012, .010, .030, .034, .034, .028)], [.006, .012, .017, .018, .017, .0155, .0135, .013], TRIM, 28, 1); disc(add(q0, e, .0265), e, .0125, .002, 41, 24)
    j, t = n1 + 4, .74; n = cn(ceil, j, t); p = on(ceil, j, t); disc(p, n, .026, .005, 41, 32); tube([add(p, n, z) for z in (.003, .009, .014, .0165)], [.0165, .0155, .011, .008], TRIM, 24); disc(add(p, n, .0166), n, .0045, .0006, 3, 16)
    j, t = 3 * n1 + 2.4, .62; n = cn(ceil, j, t); p = on(ceil, j, t); disc(p, n, .070, .006, TRIM, 40); [tube([add(p, add(mul(basis(ceil, j, t)[0], r * cos(a)), basis(ceil, j, t)[2], r * sin(a)), 1) for a in ()] or [add(add(p, n, .0062), add(mul(basis(ceil, j, t)[0], r * cos(a)), basis(ceil, j, t)[2], r * sin(a))) for a in [2 * pi * i / 40 for i in range(41)]], .0016, 3, 8, 0) for r in (.012, .024, .036, .048)]
def overhead():
    # frame round the panel
    oD = norm((0, -.34, -1)); oA = add((-.430, 1.850, -14.360), oD, -.70); n = norm(cross(oD, X)); n = n if n[1] < 0 else mul(n, -1); g = lambda a, b, h: add(add(add(oA, X, a), oD, b), n, h); w, l, e, r = .860, .700, .0125, .026; path = []
    for cx, cy, a0 in ((w + e - r, l + e - r, 0), (r - e, l + e - r, 90), (r - e, r - e, 180), (w + e - r, r - e, 270)): path += [(cx + r * cos(radians(a0 + 90 * i / 10)), cy + r * sin(radians(a0 + 90 * i / 10)), cos(radians(a0 + 90 * i / 10)), sin(radians(a0 + 90 * i / 10))) for i in range(11)]
    sec = rrect(.026, .030, .0055, 4); loft([[g(a + ca * u, b + sa * u, v - .009) for u, v in sec] for a, b, ca, sa in path + path[:1]], PAN, crease=.3)
    # escape hatch behind it
    zc = (ZA + BACK) / 2 + .16; yc = lambda x, z: py(z) + .012 * (1 - (x / XP) ** 2); cx = .0; K = 56; O = [(max(-1, min(1, 1.01 * abs(cos(a)) ** .30 * (1 if cos(a) > 0 else -1))), max(-1, min(1, 1.01 * abs(sin(a)) ** .30 * (1 if sin(a) > 0 else -1)))) for a in [2 * pi * (k + .5) / K for k in range(K)]]; H = lambda s, h: [(cx + u * .31 * s, yc(u * .31 * s, zc) - h, zc + v * .33 * s) for u, v in O]
    loft([H(1.16, 0), H(1.155, .006), H(1.14, .010), H(1.05, .010), H(1.035, .007), H(1.025, -.004), H(1.015, -.004)], TRIM, crease=.3); loft([H(1.02, -.006), H(1.012, .004), H(1.0, .007), H(.985, .0082), H(.8, .0085), H(.4, .0085)], LIN, 2, crease=.3)
    tube(bend([(-.10, py(zc) - .000, zc + .20), (-.10, py(zc) - .045, zc + .20), (.10, py(zc) - .045, zc + .20), (.10, py(zc) - .000, zc + .20)], .022, 8), .010, 18, 20); disc((0, py(zc) - .004, zc - .12), (0, -1, 0), .045, .010, TRIM, 40); cbox((0, py(zc) - .022, zc - .12), (.018, .022, .11), 18, .006)
    emit('plate 43 %s -1 0 0 0 0 1 220 40 3700 3330 1.7 0' % P((.11, py(zc) - .0098, zc - .30))); emit('paint 40 #7d766b 0'); emit('face 0 0 220 40 0 42'); emit('text "ESCAPE HATCH" 110 13 11 #e6e4da 0 .13'); emit('text "PULL HANDLE DOWN AND TURN" 110 30 7 #e6e4da 0 .13')
    for x in (-.30, .30): z = BACK - .0 + -.17; cbox((x, py(z) - .002, z), (.20, .022, .11), TRIM, .008); cbox((x, py(z) - .012, z), (.176, .010, .086), 41, .004)
# ---------------------------------------------------------------- glareshield, housing of the mode control panel, instrument board
GE = .935  # end of the glareshield
gtop = lambda x: 1.047 - .012 * smooth(.455, .495, abs(x)) - .60 * (sqrt((abs(x) - .690) ** 2 + .0016) + abs(x) - .690) / 2
glip = lambda x: -14.722 + .030 * smooth(.50, .90, abs(x))
bedge = lambda x: .918 if abs(x) < .44 else lerp(.905, .762, clamp((abs(x) - .44) / (.862 - .44)))  # upper edge of the instrument board, as in panels_b748.py
def glare():
    def sec(x):  # from the windscreen over the crest, round the lip and down to the board
        yt, z = gtop(x), glip(x); h = lerp(.0165, .044, smooth(.425, .448, abs(x))); zr = -15.205 + .2626 * abs(x); yr = min(.972 - .036 * abs(x), yt - .004); zc = z - .085; o = [(zr - .02, yr - .03)]
        o += [herm((yr, zr), (.045 if yt > .99 else .01, .10), (yt - .0005, zc), (.004, .22), k / 7)[::-1] for k in range(8)] + [(z - .030, yt)]
        for cy, cz, a0 in ((yt - .008, z - .008, 0), (yt - h + .008, z - .008, 90)): k = .008; o += [(cz + k * sin(radians(a0 + d)), cy + k * cos(radians(a0 + d))) for d in range(0, 91, 15)]
        yb = bedge(x); zb = -14.90 + (1 - yb) * .213; o += [(z - .030, yt - h), (lerp(z, zb, .55), lerp(yt - h, yb, .45)), (zb + .002, yb), (zb - .03, yb - .02)]; return o
    xs = [i * .0725 for i in range(6)] + [.435 + i * .006 for i in range(12)] + [.52 + i * .015 for i in range(10)] + [.675 + .26 * i / 20 for i in range(21)]; xs[-1] = GE; xs = [-x for x in xs[:0:-1]] + xs; R = [sec(x) for x in xs]; loft([[(x, y, z) for x, (z, y) in zip(xs, [q[r] for q in R])] for r in range(len(R[0]))], SHIELD, open_=True, crease=.35)
    # its front part lies on the frames of the windscreen up to the glass
    for e in (1, -1):
        SGN[0] = e; w = WN[0]; fs = [f for f in [i / 40 for i in range(41)] if w.at(0, f, .001, .006)[0] < .955]; A = [w.at(0, f, .0015, .0065) for f in fs]; A[0] = (.0, A[0][1], A[0][2]); B_ = [(min(p[0], GE - .003), gtop(min(p[0], GE - .003)) - .0015, glip(min(p[0], GE - .003)) - .105) for p in A]; up_ = lambda p, h: (p[0], p[1] + h, p[2]); loft([[up_(mix(a, b, k), h) for a, b in zip(A, B_)] for k, h in ((0, 0), (.12, .010), (.3, .016), (.6, .014), (.85, .006), (1, 0))], SHIELD, open_=True, crease=.3)
    SGN[0] = 1
    for e in (-1, 1):
        S = sec(GE); c = (e * GE, .86, -14.80); [emit('tri %s %s %s %d' % (P((e * GE, a[1], a[0])), P((e * GE, b[1], b[0])), P(c), SHIELD)) for a, b in zip(S, S[1:] + S[:1])]
        for x in (.50, .63, .66): screw((e * x, gtop(x) - .036, glip(x) + .0002), (0, 0, 1), .003, 3)
        cbox((e * .585, gtop(.585) + .0006, -14.765), (.150, .004, .042), DARK, .0018)  # rest pad
        for x in (.705, .738, .771):  # buttons of the data link
            t = norm((e, gtop(x + .01) / .02 - gtop(x - .01) / .02, 0)); n = norm(cross(t, Z)); y = gtop(x) - .022; cbox((e * x, y, glip(x) + .001), (.026, .021, .007), 3, .0015, (t, n, Z)); cbox((e * x, y, glip(x) + .0045), (.019, .014, .003), DARK, .001, (t, n, Z))
    # housing under the lip
    S = [(-14.7430, 1.036), (-14.7430, .9455), (-14.7345, .9450), (-14.7290, .9425), (-14.7272, .9385), (-14.7290, .9345), (-14.7345, .9318), (-14.7440, .9310), (-14.8800, .9170), (-14.900, .9300), (-14.900, 1.000), (-14.80, 1.036)]; ct = (-14.80, .975); w = .414
    sc = lambda k: [(lerp(ct[0], z, k), lerp(ct[1], y, k)) for z, y in S]; loft([[(x, y, z) for z, y in sc(k)] for x, k in ((-w - .006, .90), (-w - .0055, .96), (-w - .0035, .985), (-w, 1), (-w + .01, 1), (w - .01, 1), (w, 1), (w + .0035, .985), (w + .0055, .96), (w + .006, .90))], PAN, 3, crease=.6)
    for e in (-1, 1): [screw((e * (w + .0062), y, -14.79), (e, 0, 0)) for y in (.945, 1.01)]
    for x in (-.40, -.29, -.20, -.10, .10, .20, .29, .40): screw((x, .9385, -14.7271), (0, 0, 1), .0028)
    tube([(-.38, .9275, -14.752), (.38, .9275, -14.752)], .0032, DARK, 10)  # strip light above the board
    emit('floodstrip %s %s' % (P((-.74, .905, -14.745)), P((.74, .905, -14.745)))); emit('floodstrip %s %s' % (P((-.40, 1.027, -14.726)), P((.40, 1.027, -14.726))))  # flood light: on the board, and from under the lip on the mode control panel
    quad((-1.00, .545, -14.90), (1.00, .545, -14.90), (1.00, .62, -15.12), (-1.00, .62, -15.12), DARK); quad((-1.30, -.02, -15.12), (1.30, -.02, -15.12), (1.30, .90, -15.12), (-1.30, .90, -15.12), DARK)
# ---------------------------------------------------------------- side of the cockpit between instrument board and window: cheek, ledge under the windows
def cheek(t, y):  # t 0 at the board, 1 at the console (below) or at the side wall (above)
    k = smooth(.60, .74, y); p0 = (.866, y, -14.90 + (1 - max(y, .53)) * .213 - .012); e = (lerp(1.158, 1.505, k), y, lerp(-14.44, -14.36, k)); d = norm(sub(e, p0)); l = ln(sub(e, p0)); q = herm(p0, mul(norm((.62, 0, .78)), l), e, mul(norm((lerp(.20, .75, k), 0, 1)), l), t); return (q[0], y, q[2])
cheekn = lambda t, y: (lambda n: n if n[2] - n[0] > 0 else mul(n, -1))(norm(cross(sub(cheek(min(t + .02, 1), y), cheek(max(t - .02, 0), y)), sub(cheek(t, y + .01), cheek(t, y - .01)))))
def cheeks(q):
    ys = [-.01, .2, .4, .50, .54] + [.56 + .01 * i for i in range(24)] + [.82, .855]; ts = [i / 40 for i in range(41)]; loft([[cheek(t, y) for t in ts] for y in ys], LIN, open_=True, crease=.4); o = lambda t, y, h=0.: add(cheek(t, y), cheekn(t, y), h)
    # ledge from the cheek to the frames of the windows
    n1 = len(FR) - 1; L = [LB[j] for j in range(n1 - 12, 2 * n1 - 12)]; b = resample(L, ts); loft([[add(p, (0, .004, 0)) for p in b], [add(mix(p, c, .5), (0, .004, 0)) for p, c in zip(b, [cheek(t, .855) for t in ts])], [add(cheek(t, .855), (0, .0045, 0)) for t in ts], [o(t, .855, .004) for t in ts], [o(t, .845, .0045) for t in ts], [o(t, .843, 0) for t in ts]], POSTM, open_=True, crease=.4)
    sk = lambda t, y: (lambda n: (norm(cross(n, Y)), Y, n))(cheekn(t, y))
    # indicator lamp in its red box, loudspeaker, screws
    p = o(.20, .685, .003); cbox(p, (.056, .056, .008), 52, .006, sk(.20, .685)); n = cheekn(.20, .685); tube([add(p, n, z) for z in (.003, .008, .014, .018)], [.020, .019, .013, .005], 3, 28); tube([add(p, n, .0042), add(p, n, .0052)], [.0245, .0235], 18, 32)
    t, y = .26, .595; n = cheekn(t, y); a, b_, _ = sk(t, y); [disc(add(o(t, y, .0030), add(mul(a, r_ * cos(v)), b_, r_ * sin(v))), n, .0028, .0004, 3, 8) for r_, m in ((.006, 5), (.0135, 11), (.021, 17), (.0285, 23), (.036, 29)) for v in [2 * pi * i / m for i in range(m)]]
    [screw(o(t, y, 0), cheekn(t, y), .004) for t, y in ((.05, .50), (.05, .70), (.42, .55), (.42, .66), (.06, .30), (.5, .30), (.62, .72), (.42, .74), (.8, .80))]
    # cup holder: tray with two wells leaning on the cheek
    R = frame((X, .62)); c = (1.055, .530, -14.455); G = lambda a, b, h: add(add(add(c, X, a), R[1], h), R[2], b); O = rrect(.200, .245, .020, 5, .003); loft([[G(a * k, b * k, h) for a, b in O] for k, h in ((.94, -.09), (1, -.012), (1, -.003), (.985, 0), (.93, 0), (.90, -.003), (.89, -.020))], POSTM, 1, crease=.4); loft([[G(a * k, b * k, h) for a, b in O] for k, h in ((.89, -.018), (.0, -.018))], POSTM)
    for b, r_ in ((-.055, .034), (.045, .040)): tube([G(0, b, h) for h in (-.0180, -.0145, -.0148)], [r_ + .004, r_, .001], DARK, 36)
    # nose wheel tiller: arm with a round grip on the side wall, pointer plate under it
    t, y = .70, .765; n = cheekn(t, y); a, b_, _ = sk(t, y); c = o(t, y, 0); K = lambda u, v, h: add(add(add(c, a, u), b_, v), n, h); loft([[K(.034 * k * sin(v) * (1 + .35 * cos(v)) , -.060 - .052 * k * cos(v), h) for v in [2 * pi * i / 32 for i in range(32)]] for k, h in ((1, .0), (1, .0012), (.96, .0016), (.3, .0016))], 10, 3)
    tube([K(0, 0, h) for h in (0, .006, .010, .012)], [.030, .030, .026, .018], DARK, 36); ax = (n[0] * SGN[0], n[1], n[2]); emit('pivot til%s %s %s' % ('R' if q > 0 else 'L', P(c), ' '.join(f5(v) for v in ax))); mesh('til' + ('R' if q > 0 else 'L')); tube([K(0, 0, h) for h in (.010, .030, .040, .046)], [.013, .013, .012, .008], 3, 24)
    d = lambda k, h: K(.080 * k, .075 * k, h); loft([[add(add(d(k, h), n, w * .5 * cos(v)), norm(add(mul(a, -.68), b_, .73)), w * sin(v)) for v in [2 * pi * i / 20 for i in range(20)]] for k, h, w in ((-.05, .036, .011), (.3, .040, .0105), (.7, .046, .010), (1, .050, .010))], 3, 3); tube([d(1, h) for h in (.034, .037, .042, .056, .064, .068)], [.016, .025, .029, .029, .025, .014], COL, 36); mesh('cabin')
    # ledge under the side windows with air outlets
    js = list(range(2 * n1 - 14, len(LB))); inn = lambda j: norm(cross((0, 1, 0), norm(sub(LB[min(j + 1, len(LB) - 1)], LB[max(j - 1, 0)])))); iv = {j: (lambda v: v if v[0] < 0 else mul(v, -1))(inn(j)) for j in js}; wd = lambda j: .135 * smooth(2 * n1 - 14, 2 * n1 - 9, j) + .015
    pr = [(0, .006), (.05, .003), (.80, -.016), (.93, -.020), (.985, -.026), (1, -.036), (.99, -.052), (.95, -.060), (.0, -.075)]; led = lambda j, k, h: add(add(LB[j], iv[j], wd(j) * k), (0, h, 0)); loft([[led(j, k, h) for j in js] for k, h in pr], POSTM, open_=True, crease=.45)
    pp = [led(j, .30, .0006) for j in js if j > 2 * n1 - 8]; pp = resample(pp, [i / 120 for i in range(121)])
    for i in range(121):
        if i % 20 in range(3, 18): d = norm(sub(pp[min(i + 1, 120)], pp[max(i - 1, 0)])); cbox(add(pp[i], (0, -.0052 + .0004, 0)), (.0040, .0012, .015), 3, .0004, (d, Y, norm(cross(d, Y))), n=1)
# ---------------------------------------------------------------- foot wells, pedals, columns, aisle stand
PX = .540  # middle of a pilot's place
def feet(q):
    TILT = (X, -.50); R = frame(TILT); z0 = -14.845
    # boards beside and between the two openings for the feet
    def bd(a, b, y=.540): quad((a, 0, z0), (b, 0, z0), (b, y, z0), (a, y, z0), PAN); [quad((x, 0, z0), (x, 0, -15.10), (x, y, -15.10), (x, y, z0), PAN) for x in (a, b)]
    bd(PX - .078, PX + .078); bd(.262, .284); bd(.800, .872); quad((.262, .46, z0), (.872, .46, z0), (.872, .548, z0), (.262, .548, z0), PAN); quad((.262, .46, z0), (.872, .46, z0), (.872, .50, -15.10), (.262, .50, -15.10), DARK)
    c = (PX - .045, .415, z0); disc(c, Z, .029, .004, PAN, 36); [screw(add(c, (.022 * cos(v), .022 * sin(v), .004)), Z, .0022) for v in (.8, 2.4, 3.9, 5.5)]; tube([add(c, (0, 0, h)) for h in (.004, .012, .013, .020, .036, .038)], [.0075, .0075, .0135, .0120, .0140, .0115], 45, 28)  # crank of the pedals
    for y in (.08, .34, .50): [screw((x, y, z0), Z, .0038) for x in (PX - .066, PX + .066)]
    prof = [(-14.70, .002), (-14.80, .010), (-14.90, .040), (-14.98, .085), (-15.05, .150), (-15.09, .24), (-15.10, .34)]; loft([[(x, y, z) for x in (.27, .56, .87)] for z, y in prof], DARK, open_=True)
    mesh('ped' + ('R' if q > 0 else 'L'))
    for e in (-1, 1):  # frames with six windows, bar for the heel below
        x = PX + e * .170; c = (x, .270, -14.945); L = lambda a, b, h: add(add(add(c, R[0], a), R[1], b), R[2], h); w, h = .150, .215
        for a in (-w / 2, 0, w / 2): tube([L(a, -h / 2 + .012, 0), L(a, h / 2 - .012, 0)], .0085, COL, 16)
        for b in (-h / 2, -h / 6, h / 6, h / 2): tube(bend([L(-w / 2, b * .9, 0), L(-w / 2 + .001, b, 0), L(w / 2 - .001, b, 0), L(w / 2, b * .9, 0)], .01, 4), .0088, COL, 16)
        tube([L(-w / 2 - .012, -h / 2 - .022, .018), L(w / 2 + .012, -h / 2 - .022, .018)], .0155, DARK, 24); [tube([L(-w / 2 + i * w / 8, -h / 2 - .022, .0345), L(-w / 2 + (i + .5) * w / 8, -h / 2 - .022, .0345)], .0018, 19, 6) for i in range(8)]
        for a in (-.05, .05): tube([L(a, .03, -.01), (x + a, .44, -15.06)], .010, DARK, 14)
    mesh('cabin')
def column(q):
    n = 'R' if q > 0 else 'L'; cx = PX; zc = -14.640; base = (cx, .12, zc); hub = (cx, .655, -14.612); ax = norm((0, .26, 1)); v = norm(cross(ax, X)); v = v if v[1] > 0 else mul(v, -1); S = lambda a, b, c: add(add(add(hub, X, a), v, b), ax, c); emit('pivot col%s %s 1 0 0' % (n, P(base))); emit('pivot whl%s %s %s' % (n, P(hub), D((0, ax[1], ax[2]))))
    pr = [(.135, .0), (.135, .010), (.130, .015), (.112, .018), (.106, .026), (.098, .050), (.086, .072), (.070, .085), (.066, .088), (.056, .088)]; loft([[(cx + r * cos(a), y, zc + r * sin(a)) for a in [2 * pi * k / 48 for k in range(48)]] for r, y in pr], COL, crease=.35); [screw((cx + .122 * cos(a), .0165, zc + .122 * sin(a)), Y, .0045, 4) for a in [2 * pi * (k + .5) / 10 for k in range(10)]]
    mesh('col' + n); pt = [(cx, y, lerp(zc, -14.632, y / .7)) for y in (.05, .20, .22, .222, .238, .24, .40, .54, .57)]; tube(pt, [.043, .043, .043, .0455, .0455, .043, .043, .043, .042], COL, 40)
    # head of the column: grows out of the tube, flat towards the pilot
    H = [(.530, .043, .043), (.570, .046, .044), (.610, .050, .042), (.650, .052, .040), (.695, .050, .038), (.728, .044, .034), (.748, .030, .026), (.753, .014, .012)]; loft([[(cx + w * sg_(cos(a), .7), y, -14.640 + d * sg_(sin(a), .7)) for a in [2 * pi * (k + .5) / 40 for k in range(40)]] for y, w, d in H], COL, 3, crease=.3)
    mesh('whl' + n); tube([S(0, 0, z) for z in (-.030, .012, .014)], [.036, .036, .030], COL, 36)
    # checklist board with its clip
    B = lambda w0, w1, h, c: [S(a * (lerp(w1, w0, (b + h / 2) / h)), b - .030, c) for a, b in rrect(1, h, .008, 4, .002)]; g = lambda k, c: [S(a * lerp(.058, .074, (b + .088) / .176) * k, b * k - .028, c) for a, b in [(u * 1.0, w) for u, w in ((.5, .088), (.47, .0885), (-.47, .0885), (-.5, .088), (-.5, .08), (-.5, -.082), (-.44, -.088), (.44, -.088), (.5, -.082), (.5, .08))]]; loft([g(.96, .014), g(1, .016), g(1, .030), g(.985, .032), g(.93, .0322)], DARK, 3, crease=.6); cbox(S(0, .058, .036), (.080, .014, .010), POSTM, .003, (X, v, ax)); cbox(S(0, .047, .034), (.052, .010, .004), POSTM, .0015, (X, v, ax))
    for i in range(6): cbox(S(-.030 + i * .012, .072 - abs(i - 2.5) * .0016, .012), (.0085, .010, .012), 3, .002, (X, v, ax))  # wheels with the flight number
    for e in (-1, 1):
        o_ = e  # +1 outer horn, carries the switches
        path = spline([S(e * .020, -.092, .012), S(e * .070, -.096, .014), S(e * .125, -.094, .017), S(e * .162, -.078, .020), S(e * .180, -.045, .023), S(e * .186, .000, .026), S(e * .183, .045, .029), S(e * .177, .085, .032), S(e * .173, .108, .034)], 6); K = len(path); wd = lambda t: interp([(0, .0170), (.3, .0160), (.5, .0190), (.75, .0195), (1., .0180)], t); dp = lambda t: interp([(0, .0150), (.3, .0145), (.5, .0170), (.75, .0185), (1., .0180)], t); rs = []
        for i, p in enumerate(path): t = i / (K - 1); d = norm(sub(path[min(i + 1, K - 1)], path[max(i - 1, 0)])); sd = norm(cross(d, ax)); rs.append([add(add(p, sd, wd(t) * cos(a)), ax, dp(t) * sin(a)) for a in [2 * pi * k / 24 for k in range(24)]])
        loft(rs, COL, 3)
        if o_ > 0:  # head with trim switches and the autopilot button
            loft([[S(e * (.176 + a), .112 + b_, .036 + c_) for a, c_ in rrect(w, l, min(w, l) * .42, 5, .001)] for b_, w, l in ((-.022, .034, .036), (-.012, .046, .050), (.015, .050, .056), (.032, .046, .052), (.040, .034, .040), (.043, .016, .020))], 3, 3, crease=.3); [cbox(S(e * (.170 + k * .012), .124, .066), (.0085, .024, .010), DARK, .002, (X, v, ax)) for k in (0, 1)]; [cbox(S(e * .176, .098 - i * .007, .0635), (.020, .0022, .001), 45, .0004, (X, v, ax), n=1) for i in range(4)]
            tube([S(e * .172, .062, .028), S(e * .140, .058, .032), S(e * .134, .058, .033)], [.0085, .0085, .006], 3, 18)
        else:
            loft([[S(e * (.172 + a), .104 + b_, .034 + c_) for a, c_ in rrect(w, l, min(w, l) * .45, 5, .001)] for b_, w, l in ((-.018, .032, .032), (-.006, .042, .040), (.018, .044, .042), (.030, .038, .036), (.036, .022, .022))], COL, 3, crease=.3); tube([S(e * .176, .040, .029), S(e * .142, .038, .034), S(e * .137, .038, .035)], [.0105, .0100, .007], COL, 20)
    mesh('cabin')
sg_ = lambda v, e: abs(v) ** e * (1 if v > 0 else -1)
def stand():  # aisle stand: slope with the flight computers, shoulders beside the thrust levers, lower rear part with a raised rim
    pr = [(-14.900, .6150, .2655), (-14.838, .6045, .2655), (-14.640, .4985, .2655), (-14.600, .4900, .2655), (-14.330, .4640, .2560), (-14.300, .4560, .2540), (-14.250, .4160, .2500), (-14.236, .4100, .2480)]; sec = lambda z, y, w: [(-w, 0, z), (-w, y - .012, z), (-w + .0035, y - .0035, z), (-w + .012, y, z), (0, y, z), (w - .012, y, z), (w - .0035, y - .0035, z), (w, y - .012, z), (w, 0, z)]
    loft([sec(*p) for p in pr], PAN, open_=True, crease=.8); z, y, w = pr[-1]; quad((-w, 0, z), (w, 0, z), (w, y - .001, z), (-w, y - .001, z), PAN)
    for e in (-1, 1):
        [screw((e * .2657, y, z), (e, 0, 0), .0045) for z, y in ((-14.80, .54), (-14.80, .20), (-14.66, .46), (-14.66, .20))]; [screw((e * .262, y, z), (e, .0, 0), .0045) for z, y in ((-14.45, .43),)]
    # rear part
    z0, z1 = -14.262, -13.764; yt = lambda z: .420 + (.3675 - .420) * (z + 14.236) / (.458); w = .2325; zc = (z0 + z1) / 2; O = rrect(2 * w + .024, z1 - z0, .022, 6, .004); R = lambda k, h, ins=0: [(a * (1 - ins / w), h if not callable(h) else h(zc + b), zc + b * (1 - ins / .24)) for a, b in O]
    loft([R(1, lambda z: yt(z) - .030, .012), R(1, lambda z: yt(z) - .045, .010), R(1, lambda z: yt(z) - .046, .002), R(1, lambda z: yt(z) - .042, 0), R(1, lambda z: yt(z) + .004, 0), R(1, lambda z: yt(z) + .0065, .0018), R(1, lambda z: yt(z) + .0068, .005), R(1, lambda z: yt(z) + .005, .0085), R(1, lambda z: yt(z) - .006, .0095)], PAN, crease=.5)
    loft([R(1, 0, .022), R(1, .07, .022), R(1, lambda z: yt(z) - .040, .014)], PAN, crease=.5)
    # handset on its box behind the stand
    b = (0, .215, -13.690); cbox(b, (.300, .110, .150), PAN, .010); cbox(add(b, (0, .062, .010)), (.250, .014, .075), DARK, .006); hs = [add(b, (x, .098 - .30 * x * x, .012)) for x in [-.115 + .23 * i / 16 for i in range(17)]]; loft([[add(p, (0, .013 * sg_(cos(a), .7) * k, .024 * sg_(sin(a), .7) * k)) for a in [2 * pi * j / 24 for j in range(24)]] for p, k in zip(hs, [.6, 1] + [1] * 13 + [1, .6])], 3, 3); [cbox(add(b, (e * .098, .080, .012)), (.046, .026, .046), 3, .009) for e in (-1, 1)]
    tube(helix([add(b, (-.12, .075, .03)), add(b, (-.165, .03, .06)), add(b, (-.175, -.08, .05)), add(b, (-.150, -.03, .0))], .008, 34, 8), .0025, 3, 8)
# ---------------------------------------------------------------- side consoles
YC, XI, ZC0, ZC1 = .655, 1.150, -14.45, -12.96
def helix(p, r, turns, n=14):  # coiled cord along a path
    pts = spline(p, 12); N = turns * n; pp = resample(pts, [i / N for i in range(N + 1)]); o = []
    for i, c in enumerate(pp): d = norm(sub(pp[min(i + 1, N)], pp[max(i - 1, 0)])); a = norm(cross(d, (.3, .9, .1))); b = cross(d, a); w = 2 * pi * i / n; o.append(add(add(c, a, r * cos(w)), b, r * sin(w)))
    return o
def console(q):
    zs = [lerp(ZC0, ZC1, i / 30) for i in range(31)]; sec = lambda z: [(XI + .022, .0), (XI + .022, .070), (XI + .020, .078), (XI, .078), (XI, .082), (XI, .60), (XI, YC - .030), (XI + .0017, YC - .020), (XI + .0076, YC - .0095), (XI + .018, YC - .0022), (XI + .030, YC)]
    loft([[(x, y, z) for x, y in sec(z)] for z in zs], SIDE, open_=True, crease=.5)
    tp = lambda z: [(XI + .029, YC), (XI + .033, YC), (lerp(XI, wallx(z), .5), YC), (wallx(z) - .036, YC), (wallx(z) - .032, YC), (wallx(z) - .016, YC + .003), (wallx(z) - .004, YC + .012), (wallx(z) + .012, YC + .030)]; loft([[(x, y, z) for x, y in tp(z)] for z in zs], POSTM, open_=True, crease=.5)
    e = ZC1; w = wallx(e) + .02; quad((XI + .02, 0, e), (w, 0, e), (w, YC - .02, e), (XI + .02, YC - .02, e), SIDE); quad((XI, .078, e), (XI + .02, .078, e), (XI + .02, YC - .02, e), (XI, YC - .02, e), SIDE); quad((XI + .02, YC - .021, e), (w, YC - .021, e), (w, YC, e), (XI + .03, YC, e), SIDE)
    f = ZC0; quad((XI, .078, f), (w - .3, .078, f), (w - .3, YC, f), (XI, YC, f), SIDE)
    # doors and fasteners on the side towards the seat
    for z, l in ((-14.22, .36), (-13.18, .34)):
        cbox((XI - .0015, .36, z), (.005, .44, l), SIDE, .002); cbox((XI - .006, .52, z), (.008, .022, .070), POSTM, .003); [screw((XI - .004, .36 + a * .205, z + b * (l / 2 - .018)), (-1, 0, 0), .0045) for a in (-1, 1) for b in (-1, 1)]
    # chart pocket with manuals
    z0, z1 = -13.98, -13.44; O = [(XI, .24), (XI - .030, .245), (XI - .042, .260), (XI - .046, .30), (XI - .050, .52), (XI - .0485, .524), (XI - .0465, .522), (XI - .042, .30), (XI - .034, .262), (XI, .255)]; loft([[(XI - (XI - x) * k, y, z) for x, y in O] for z, k in ((z0, .0), (z0, .96), (z0 + .004, 1), (z1 - .004, 1), (z1, .96), (z1, .0))], POSTM, crease=.5)
    for x, h, a, b, m in ((.010, .30, .02, .23, 41), (.021, .285, .03, .25, 46), (.032, .27, .03, .22, 18 if q < 0 else 52), (.012, .29, .29, .50, 41), (.026, .30, .27, .49, 52)): cbox((XI - x, .27 + h / 2, z0 + (a + b) / 2), (.008, h, b - a), m, .0015)
    # oxygen mask stowage: box with two doors, mask hose, test and regulator knob
    c = (1.405, .728, -13.90); cbox(c, (.25, .100, .33), 46, .012); cbox(add(c, (-.005, .0510, .01)), (.205, .006, .255), 40, .0028)
    cbox(add(c, (-.005, .0545, .01)), (.0022, .0012, .250), 3, .0003, n=1)
    for e in (-1, 1): cbox(add(c, (-.005 + e * .052, .0560, .085)), (.060, .010, .024), 18, .003); cbox(add(c, (-.005 + e * .052, .0545, -.02)), (.070, .0014, .045), 41, .0005, n=1); cbox(add(c, (-.005 + e * .052, .0552, -.02)), (.056, .0010, .010), 18, .0004, n=1)
    disc(add(c, (-.127, .012, -.09)), (-1, 0, 0), .019, .010, 3, 28); disc(add(c, (-.127, .012, .02)), (-1, 0, 0), .011, .006, 13 if 0 else 19, 20); tube(helix([add(c, (-.06, .02, .165)), add(c, (-.06, -.005, .21)), add(c, (.02, -.028, .245)), add(c, (.075, -.030, .20)), add(c, (.075, -.01, .16))], .0085, 34, 8), .0026, 3, 8)
    # cup holder
    c = (1.240, YC, -13.96); loft([[add(c, (r * cos(a), y, r * sin(a))) for a in [2 * pi * k / 40 for k in range(40)]] for y, r in ((-.004, .0475), (.014, .0475), (.020, .0460), (.022, .0425), (.020, .0395), (.004, .0380))], 3, crease=.3); tube([add(c, (0, y, 0)) for y in (.0025, .0035)], [.0372, .0372], 19, 32)
    # hand microphone on its hook, coiled cord
    zc = -14.16; xw = lambda y: lerp(1.60, wallx(zc), smooth(.93, .70, y)); m = (wallx(zc) - .062, .800, zc); RR = frame((Z, .28)); cbox(m, (.030, .072, .046), 3, .011, RR); cbox(add(m, (-.002, -.052, 0)), (.022, .045, .030), 3, .009, RR); [cbox(add(m, (-.0155, .018 - i * .007, 0)), (.003, .0025, .030), 19, .001, RR) for i in range(4)]; cbox(add(m, (.004, .0, -.0245)), (.014, .034, .006), TRIM, .002, RR); cbox(add(m, (.030, .0, 0)), (.034, .060, .034), 4, .004, RR)
    tube(helix([add(m, (.0, -.075, 0)), add(m, (-.035, -.106, .035)), add(m, (-.05, -.108, .12)), add(m, (.0, -.104, .16)), add(m, (.05, -.075, .13))], .0060, 40, 8), .0019, 3, 8)
    # map case on the console, torch, gasper under the window
    c = (1.43, YC + .078, -13.34); cbox(c, (.31, .150, .42), TRIM, .016); cbox(add(c, (0, .078, 0)), (.300, .012, .41), DARK, .005); tube(bend([add(c, (-.155, .02, -.07)), add(c, (-.180, .02, -.07)), add(c, (-.180, .02, .07)), add(c, (-.155, .02, .07))], .014), .006, 3, 14); [cbox(add(c, (-.157, .050, z)), (.006, .034, .026), 41, .002) for z in (-.14, .14)]
    c = (XI + .06, YC + .019, -13.42); tube([add(c, (0, 0, z)) for z in (-.105, -.103, -.070, -.060, .075, .080)], [.019, .0205, .0205, .0150, .0150, .012], 11 if 0 else 3, 24); tube([add(c, (0, 0, z)) for z in (.02, .035)], .0156, 18, 24, 0)
    n1 = len(FR) - 1; j, t = 2 * n1 - 6, .48; n = cn(lowp, j, t); p = on(lowp, j, t); disc(p, n, .025, .006, TRIM, 32); tube([add(p, n, z) for z in (.004, .010, .015, .0175)], [.0160, .0150, .0110, .008], 19, 24); disc(add(p, n, .0176), n, .0045, .0006, 3, 14)
    for j in (2 * n1, 3 * n1): strip(lowp, [(j, i / 20) for i in range(21)], .005, .0024, SEAL)
    # headset on a hook behind the windows
    b = (1.555, 1.17, -12.86); disc(add(b, (.085, .018, 0)), (-1, .1, 0), .010, .092, 4, 16); arc = [add(b, (0, -.055 + .088 * sin(a), .078 * cos(a))) for a in [pi * i / 24 for i in range(25)]]; sweep(arc, rrect(.024, .007, .003, 3), 3, up=[norm(sub(p, add(b, (0, -.055, 0)))) for p in arc])
    for e in (-1, 1): pc = add(b, (0, -.082, e * .078)); tube([add(pc, (0, 0, e * z)) for z in (-.022, -.020, -.008, -.006, .008, .012, .013)], [.026, .033, .033, .027, .029, .022, .010], 3, 32); cbox(add(pc, (0, .028, e * .010)), (.012, .050, .008), 19, .003)
    tube(spline([add(b, (0, -.095, -.095)), add(b, (-.030, -.135, -.115)), add(b, (-.045, -.155, -.06))], 10), .0022, 3, 10); tube([add(b, (-.045, -.155, z)) for z in (-.065, -.060, -.045, -.040)], [.005, .0075, .0075, .005], 3, 16); tube(spline([add(b, (0, -.110, .078)), add(b, (.01, -.25, .06)), add(b, (.10, -.38, .02)), add(b, (.17, -.40, -.05))], 12), .0024, 3, 10)
# ---------------------------------------------------------------- seats
def seat(cx, zs, pilot, side):  # side: +1 folding armrest lies to the right (levers)
    q = 1 if pilot else .62; o = (cx, 0, zs + 13.80); at = lambda x, y, z: add(o, (x, y - (.065 * smooth(.10, .40, y) if pilot else 0), z)); sg = lambda v, e: abs(v) ** e * (1 if v > 0 else -1); K = 36 if pilot else 24
    def pad(place, L, wid, front, back, m, e=.55, rows=20, ew=.5, hid=False):  # cushion: place(a, v, h); half length L, half width, thickness to the front and back; hid: its back lies inside another one and needs no shape
        rs = []; rows = max(8, int(rows * .8 * q)); an = [2 * pi * (j + .5) / K for j in range(K // 2 if hid else K)] + ([pi * 1.2, pi * 1.5, pi * 1.8] if hid else [])
        for i in range(rows + 1):
            f = pi * (i / rows - .5) * .995; v = L * sg(sin(f), .55); k = max(cos(f), 0) ** ew; w = wid(v / L); r = []
            for a in an: x = w * sg(cos(a), e); d = sg(sin(a), e); r.append(place(x * lerp(.90, 1, k), v, (front(x / w, v / L) if d > 0 else back) * d * k))
            rs.append(r)
        loft(rs, m, 3)
    # rails, pedestal, pan
    for e in (-1, 1): cbox(at(e * .155, .012, -13.72), (.040, .024, 1.05 if pilot else .70), 7, .004); cbox(at(e * .155, .0245, -13.72), (.016, .002, 1.02 if pilot else .68), 3, .0008, n=1)
    cbox(at(0, .055, -13.78), (.400, .060, .46), 19, .012); loft([[at(a, y, -13.78 + b) for a, b in rrect(w, l, .05, 5, .003)] for y, w, l in ((.08, .30, .36), (.09, .285, .345), (.20, .25, .31), (.34, .26, .33), (.385, .34, .40), (.395, .36, .42))], DARK, 3); cbox(at(0, .405, -13.79), (.500, .035, .50), TRIM, .012); cbox(at(0, .300, -13.605), (.18, .16, .05), 19, .01)
    # seat cushion with thigh bolsters, sheepskin over it
    pc = lambda x, v, h: at(x, .478 + h + .012 * v, -13.80 + v); wf = lambda u: .258 - .010 * u * u; dip = lambda x, u: .080 + .016 * abs(x) ** 3 - .012 * smooth(.2, -1, u) * (1 - x * x) - .010 * smooth(-.6, -1, u)
    pad(pc, .262, wf, dip, .052, FAB); pad(lambda x, v, h: pc(x, v, h), .254, lambda u: .222, lambda x, u: dip(x * .86, u) + .012, .02, SKIN if pilot else FAB, .45, hid=True)
    # backrest
    A = .20; V, N = (0, cos(A), sin(A)), (0, sin(A), -cos(A)); c0 = (0, .872, -13.475); pb = lambda x, v, h: at(*add(add(add(c0, X, x), V, v), N, h)); wb = lambda u: interp([(-1, .232), (-.6, .248), (0, .252), (.45, .242), (.75, .215), (1, .165)], u); fb = lambda x, u: .062 + .024 * abs(x) ** 3 + .018 * exp(-((u + .45) / .30) ** 2) * (1 - x * x) - .010 * smooth(.3, 1, u)
    pad(pb, .370, wb, fb, .045, FAB, rows=26); fs = lambda x, u: fb(x * .86, u) + .012; pad(pb, .352, lambda u: wb(u) * .86, fs, .02, SKIN if pilot else FAB, .45, rows=26, hid=True)
    pad(lambda x, v, h: pb(x, v, -.040 - h), .335, lambda u: wb(u) * .94, lambda x, u: .022, .01, SHELL if pilot else TRIM, .35, rows=16, hid=True)
    # headrest on two posts
    ph = lambda x, v, h: at(*add(add(add((0, 1.330, -13.400), X, x), V, v), N, h)); pad(ph, .098, lambda u: .142 - .012 * u * u, lambda x, u: .050 + .010 * abs(x) ** 2.5, .044, SHIELD if pilot else FAB, rows=18)
    for e in (-1, 1): tube([pb(e * .062, .30, -.010), ph(e * .062, 0, -.010)], .0075, 4, 16); disc(pb(e * .062, .362, -.010), V, .013, .008, 3, 20)
    # armrests on their hinge at the backrest
    for e in (-1, 1):
        x = e * .300; ap = [(-13.830, .012, .016), (-13.826, .022, .021), (-13.810, .029, .0245), (-13.77, .0325, .0255), (-13.66, .0325, .0255), (-13.55, .0310, .0250), (-13.50, .028, .024), (-13.485, .021, .019), (-13.480, .012, .012)]
        loft([[at(x + w * sg(cos(a), .6), .744 + h * sg(sin(a), .6), z) for a in [2 * pi * k / 28 for k in range(28)]] for z, w, h in ap], DARK, 3); cbox(at(x, .716, -13.63), (.034, .014, .26), 19, .005); loft([[at(e * (.262 + d), .725 + r * sin(a), -13.500 + r * cos(a)) for a in [2 * pi * k / 28 for k in range(28)]] for d, r in ((0, .030), (.002, .034), (.028, .034), (.031, .030))], 19, 3); cbox(at(e * .262, .60, -13.525), (.020, .30, .045), 19, .008, frame((X, .20)))
        cbox(at(e * .262, .470, -13.67), (.018, .070, .36), TRIM, .007)
        disc(at(x + e * .031, .742, -13.72), (e, 0, 0), .012, .008, 3, 20)
    if pilot:
        for i, z in enumerate((-13.93, -13.86, -13.79)): x = side * .252; tube([at(x, .425, z), at(x + side * .016, .430, z), at(x + side * .022, .445, z - .004)], [.005, .005, .0055], 4, 12); tube([at(x + side * .021, .443, z - .004), at(x + side * .023, .456, z - .006), at(x + side * .024, .462, z - .007)], [.0085, .0095, .006], 3 if i else 18, 16)
    # five-point harness: shoulder straps down the backrest, lap belts, crotch strap, rotary buckle
    bw = .044; NB = 40 if pilot else 24; belt = [(bw / 2, 0), (bw / 2 - .001, .0016), (-bw / 2 + .001, .0016), (-bw / 2, 0), (-bw / 2 + .001, -.0016), (bw / 2 - .001, -.0016)]; W3f = lambda x, v: pb(x, v, fs(clamp(x / (wb(v / .37) * .86), -1, 1), v / .352) + .004 if v < .30 else fs(clamp(x / (wb(v / .37) * .86), -1, 1), .85) * sqrt(max(1 - ((v - .30) / .062) ** 2, 0)) + .004)
    seatY = lambda x, z: .478 + dip(clamp(x / .258, -1, 1) * .86, (z + 13.80) / .262) + .012 + .012 * (z + 13.80) + .004; bk = at(.0, seatY(0, -13.70) + .012, -13.70)
    for e in (-1, 1):
        p = [W3f(e * .068, v) for v in (.361, .355, .340, .32, .30, .25, .15, .05, -.05, -.15, -.21)]; v0 = -.21; p += [mix(p[-1], at(e * .030, seatY(.03, -13.655) + .010, -13.655), .55), at(e * .026, seatY(.02, -13.675) + .012, -13.675)]; pp = resample(spline(p, 6), [i / NB for i in range(NB + 1)]); up = []
        for i, a in enumerate(pp): d = norm(sub(pp[min(i + 1, NB)], pp[max(i - 1, 0)])); up.append(cross(X, d) if dot(cross(X, d), (0, .4, -1)) > 0 else mul(cross(X, d), -1))
        sweep(pp, belt, DARK, up=up); i = int(NB * .43); a = pp[i]; d = norm(sub(pp[i + 1], pp[i - 1])); cbox(add(a, up[i], .003), (.056, .040, .008), 41, .003, (X, norm(mul(d, -1)), up[i])); cbox(add(a, up[i], .0065), (.040, .012, .004), 3, .0015, (X, norm(mul(d, -1)), up[i]))
        lp = [at(e * .262, .47, -13.62), at(e * .258, .535, -13.625), at(e * .235, seatY(.235, -13.63) + .008, -13.635), at(e * .17, seatY(.17, -13.65) + .004, -13.65), at(e * .10, seatY(.10, -13.68) + .003, -13.685), at(e * .034, seatY(.03, -13.70) + .010, -13.70)]; pp = resample(spline(lp, 8), [i / 20 for i in range(21)]); up = [norm(cross(cross(norm(sub(pp[min(i + 1, 20)], pp[max(i - 1, 0)])), norm((e * (1 - smooth(1, 6, i)), smooth(0, 5, i) + .01, 0))), norm(sub(pp[min(i + 1, 20)], pp[max(i - 1, 0)])))) for i in range(21)]; sweep(pp, belt, DARK, up=up)
    cp = [at(0, seatY(0, z) + (.001 if z > -14.03 else 0), z) for z in (-13.725, -13.78, -13.86, -13.94)]; sweep(resample(spline(cp, 6), [i / 10 for i in range(11)]), belt, DARK)
    tube([add(bk, (0, y, 0)) for y in (-.012, -.010, .004, .008, .010)], [.028, .031, .031, .028, .022], 41, 36); tube([add(bk, (0, y, 0)) for y in (.009, .015, .017)], [.021, .020, .016], 3, 32); cbox(add(bk, (0, .018, 0)), (.034, .005, .007), 18, .002)
    if not pilot: cbox(at(0, .845, -13.42), (.30, .40, .02), TRIM, .008, frame((X, .20)))
def seats():
    seat(-PX, -13.80, True, 1); seat(PX, -13.80, True, -1); seat(.0, -12.72, False, 1); seat(-1.16, -12.46, False, 1)
# ---------------------------------------------------------------- standby compass on the middle post, handles at the posts
def compass():  # brown pod between the panel overhead and the middle post, card of deviations under it
    f = lambda w0, w1, h, y, z, n=.45: [(lerp(w1, w0, (b + 1) / 2) * a, y + h * b, z) for a, b in [(sg_(cos(v), n), sg_(sin(v), n)) for v in [2 * pi * (k + .5) / 48 for k in range(48)]]]; y = 1.752
    loft([f(.118, .080, .056, y + .012, -14.560), f(.110, .074, .053, y + .006, -14.500), f(.098, .066, .048, y, -14.462), f(.092, .062, .045, y, -14.4545), f(.086, .057, .041, y, -14.4525), f(.050, .044, .029, y, -14.4525), f(.047, .041, .027, y, -14.4560)], PAN, crease=.35)
    q = [(-.040, y - .024, -14.4562), (.040, y - .024, -14.4562), (.040, y + .024, -14.4562), (-.040, y + .024, -14.4562)]; emit('quaduv %s 22 .625 .875 .75 .875 .75 .8125 .625 .8125' % ' '.join(P(p) for p in q)); [screw((x, y + d, -14.4522), Z, .0032) for x, d in ((-.068, .020), (.068, .020), (-.052, -.032), (.052, -.032))]
    p = POST[0]; g = lambda a, d: add(add(mix(p['lo'], p['hi'], .80), p['c'], a), p['d'], d); R = (p['c'], p['d'], p['n']); cbox(add(g(0, 0), p['n'], .0035), (.030, .042, .002), 41, .0008, R, n=1)
# ----------------------------------------------------------------
def write(path):
    emit('mesh cabin'); parts(); mesh('cabin'); L = open(path, encoding='utf8').read().split('\n'); a, b = (next(i for i, l in enumerate(L) if l.startswith(m)) for m in ('# deck begin', '# deck end')); L[a + 1:b] = OUT; open(path, 'w', encoding='utf8').write('\n'.join(L)); print(len(OUT), 'lines', sum(map(len, OUT)), 'characters')
def parts():
    lining(); both(shell); middle(); rear(); both(roof); overhead(); glare(); both(cheeks); both(feet); both(column); stand(); both(console); seats(); compass()
if __name__ == '__main__': write(sys.argv[1])
