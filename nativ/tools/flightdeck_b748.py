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
def both(f):  # the right half; the game mirrors it (mark, again), also into the parts named ...L
    emit('mark'); f(1); mesh('cabin'); emit('again 0 0 0 1')
def pivot(n, p, ax):  # hinge of a moving part of both sides
    for q, e in ((1, 'R'), (-1, 'L')): SGN[0] = q; emit('pivot %s%s %s %s' % (n, e, P(p), '1 0 0' if ax == X else D(ax)))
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
W = [[(.086, .998, -14.936), (.912, .944, -14.580), (.758, 1.360, -14.189), (.108, 1.335, -14.530)], [(1.037, .895, -14.455), (1.360, .785, -13.986), (.959, 1.390, -13.932), (.879, 1.380, -14.062)], [(1.480, .770, -13.716), (1.650, .750, -13.179), (1.288, 1.370, -13.356), (1.047, 1.395, -13.792)]]
# the openings: outer edge of the seal. Edges of the panes traced on photographs and laid on the hull, 55 mm inside it; the last window's rear edge and the lower edge of the windscreen, hidden by the glareshield, are estimates
FR = [0, .011, .022, .034, .046, .06, .085, .13, .19, .26, .36, .5]; FR = FR + [1 - f for f in reversed(FR[:-1])]
class Win:
    def __init__(s, c, R=.040):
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
CR, TOP, BOT = .012, .070, .022  # crown of the posts, lining above and below the openings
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
        ring_ = pos[::2]; uv = ' '.join('%s %s' % (f5(x / 4096), f5(y / 4096)) for x, y in ((2256, 3990), (2300, 3990), (2300, 4010), (2256, 4010)))
        for (s, f), (s2, f2) in zip(ring_, ring_[1:] + ring_[:1]): emit('quaduv %s %s %s %s 42 %s' % (P(at(s, f, -.0150, -.0440)), P(at(s2, f2, -.0150, -.0440)), P(at(s2, f2, -.0212, -.0450)), P(at(s, f, -.0212, -.0450)), uv))  # green edge of the glass, begins under the rubber
        g = [at(s, f, -.007, -.046) for s, f in pos[::2]]; m = mul(tuple(map(sum, zip(*g))), 1 / len(g)); loft([[mix(m, p, k) for p in g] for k in (1, .55, 0)], GLASS)  # pane, its edge lies inside the rubber
        out = [[at(s, f, .0008, -.040) for s, f in pos[::2]], [at(s, f, .012, -.043) for s, f in pos[::2]]]; loft(out + [[add(p, w.n, -.010 if s == 2 else -.045) for (p, t), (s, f) in list(zip(bd, pos))[::2]]], DARK)  # back of the frame: no light through the lining
# ---------------------------------------------------------------- ceiling, side wall below the windows
ZF, YF, SL = -14.310, 1.402, .36; XP = .452  # front edge of the overhead panel: z, y, slope; half width of its frame. Seen just above and behind the windscreen on photographs
ZA = -12.80  # end of the breaker panels behind it
def py(z): return YF + (z - ZF) * SL if z < ZA else interp([(ZA, YF + (ZA - ZF) * SL), (ZA + .09, 2.040), (ZA + .25, 2.066), (BACK, 2.090)], z)
def cols():
    H, U, tag = [], [], []
    for i in range(3):
        for k, f in enumerate(FR[:-1] if i < 2 else FR): H.append(HT[i][k]); U.append(upv(i, f)); tag.append((i, f))
    e = H[-1]; E = (1.40, 1.60, BACK); n = 7; te = POST[3]['c']; l = ln(sub(E, e))
    for k in range(1, n + 1): H.append(herm(e, mul(te, l), E, (.05, .0, l), k / n)); U.append(norm(mix(U[-1] if k == 1 else U0, norm((-.40, .91, 0)), k / n))) if k > 1 else (U.append(U[-1])); U0 = POST[3]['d']; tag.append((3, k / n))
    return H, U, tag
CH, CU, CT = cols()
KA = 1.
def inner(j):  # where column j of the ceiling meets the frame of the overhead panel or the middle strip, and in which direction
    i, f = CT[j]; r = .02; fl = XP - r; j0 = min(range(len(FR)), key=lambda k: abs(CH[k][2] - ZF)); sm = fl + r * pi / 4; zc = ZF + r - r * cos(pi / 4)
    if j <= j0: s = sm * CH[j][0] / CH[j0][0]  # column j0 begins level with the front edge of the panel and leads to its corner; the columns behind it lead to its side, so none runs across the corner
    else: z = zc + (BACK - zc) * (CH[j][2] - CH[j0][2]) / (BACK - CH[j0][2]); s = fl + r * acos(clamp((ZF + r - z) / r, -1, 1)) if z < ZF + r else None
    q = (XP, py(z), z) if s is None else (s, YF, ZF) if s <= fl else (fl + r * sin((s - fl) / r), py(ZF + r - r * cos((s - fl) / r)), ZF + r - r * cos((s - fl) / r))
    return q, norm(sub(q, CH[j]))
CI = [inner(j) for j in range(len(CH))]
def ceil(j, t):
    j = clamp(j, 0, len(CH) - 1); a = int(min(j, len(CH) - 2)); q = []
    for k in (a, a + 1): p0, (p1, t1) = CH[k], CI[k]; l = ln(sub(p1, p0)); q.append(herm(p0, mul(norm(mix(t1, CU[k], .10)), l * KA), p1, mul(t1, l * KA), t))
    return mix(q[0], q[1], j - a)
def cn(fn, j, t, e=.02):  # normal towards the cabin
    n = norm(cross(sub(fn(j + e * 5, t), fn(j - e * 5, t)), sub(fn(j, min(t + e, 1)), fn(j, max(t - e, 0))))); return n if dot(n, sub((0, 1.2, -13.6), fn(j, t))) > 0 else mul(n, -1)
def wallx(z): return interp([(-15.1, .95), (-14.8, 1.03), (-14.6, 1.13), (-14.4, 1.25), (-14.2, 1.35), (-14.0, 1.43), (-13.8, 1.51), (-13.5, 1.62), (-13.2, 1.70), (-12.9, 1.76), (BACK, 1.86)], z)  # hidden second wall just inside the hull
YW = .56
def low():
    B, D0 = [], []
    for i in range(3):
        for k, f in enumerate(FR[:-1] if i < 2 else FR): B.append(HB[i][k]); D0.append(mul(upv(i, f), -1))
    e = B[-1]; E = (1.800, .74, BACK); n = 7; te = POST[3]['c']; l = ln(sub(E, e))
    for k in range(1, n + 1): B.append(herm(e, mul(te, l), E, (.04, .0, l), k / n)); D0.append(norm(mix(mul(POST[3]['d'], -1), (.10, -.99, 0), k / n)))
    return B, D0
LB, LD = low()
def foot(j):
    n1 = len(FR) - 1
    if j <= n1: t = j / n1; x = LB[j][0]; return (x * 1.02, .80, lerp(-15.20, -14.93, (x / LB[n1][0]) ** 2))
    z = lerp(-14.84, LB[j][2], smooth(0, .5, (j - n1) / n1)) if j < 2 * n1 else LB[j][2]; return (wallx(z), lerp(.80, YW, smooth(0, .4, (j - n1) / n1)), z)
LF = [foot(j) for j in range(len(LB))]
def lowp(j, t):
    j = clamp(j, 0, len(LB) - 1); a = int(min(j, len(LB) - 2)); q = []; n1 = len(FR) - 1
    for k in (a, a + 1): p0, p1 = LB[k], LF[k]; l = ln(sub(p1, p0)); w = smooth(n1 - 7, n1, k) * smooth(n1 + 13, n1 + 3, k); d = norm(add(mul(LD[k], 1 - w * .85), (.75, -.1, -.1), w)) if k > n1 else norm(mix((0, -.30, -1), (.4, -.3, -.6), smooth(n1 - 6, n1, k))); q.append(herm(p0, mul(d, l * .8), p1, (0, -l * .8, 0), t))
    return mix(q[0], q[1], j - a)
def lining():  # everything that has to look like one piece, welded without edges
    def side(q):
        windows(True); n, M = len(CH), 20; loft([[ceil(j, k / M) for j in range(n)] for k in range(M + 1)], LIN, open_=True); n, M = len(LB), 14; loft([[lowp(j, k / M) for j in range(n)] for k in range(M + 1)], LIN, open_=True)
        n0 = 3 * (len(FR) - 1); js = range(n0, len(CH)); M = 10; loft([[add(aft(n0, i / M), (.0035, .001, -.012))] + [aft(k, i / M) for k in js] for i in range(M + 1)], LIN, open_=True)
    emit('smooth 60'); both(side); emit('smooth 0')
def aft(k, t): return herm(CH[k], mul(CU[k], -ln(sub(LB[k], CH[k]))), LB[k], mul(LD[k], ln(sub(LB[k], CH[k]))), t)  # side wall behind the windows
def shell(q):  # behind the lining: rubber, panes, second skin; kick panel under it
    windows(False); n = len(CH); loft([[add(ceil(j, k / 12), (0, .034 + .03 * smooth(0, .5, k / 12) * (1 if k < 12 else .3), 0)) for j in range(n)] for k in range(13)], DARK, open_=True)
    n = len(LB); loft([LF, [add(p, (0, -.25, 0)) for p in LF], [(p[0], -.02, p[2]) for p in LF]], SIDE, open_=True); loft([[add(lowp(j, k / 4), (0, -1, 0), .03 + .05 * k / 4) if j <= len(FR) else add(lowp(j, k / 4), cn(lowp, j, k / 4), -.05 - .09 * k / 4) for j in list(range(0, n, 3)) + [n - 1]] for k in range(5)] + [[add((p[0], -.05, p[2]), norm((p[0], 0, p[2] + 13.5)), .14) for p in LF[::3] + [LF[-1]]]], DARK, open_=True)
    loft([[add(aft(k, i / 4), (.05, .01, 0)) for k in range(3 * (len(FR) - 1), len(CH))] for i in range(5)], DARK, open_=True)
    n1 = 3 * (len(FR) - 1) - 6; pts = [(p[0] - .001, YW - .001, p[2]) for p in LF[n1:]]; sweep(pts, flat4(.010, .0035), TRIM, up=(-1, 0, 0), crease=.8)  # rail between side wall and kick panel
def middle():  # ceiling between the sides behind the overhead panel, floor, rear wall
    zs = [z for z in [ZA - .012 + k * .02 for k in range(9)]] + [lerp(ZA + .19, BACK, k / 6) for k in range(1, 7)]; xs = [-XP - .012] + [XP * k / 8 for k in range(-8, 9)] + [XP + .012]; cy = lambda x, z: py(z) + (.003 if abs(x) > XP + .001 else .012 * (1 - (x / XP) ** 2) * smooth(ZA, ZA + .2, z))
    loft([[(x, cy(x, z), z) for x in xs] for z in zs], LIN, open_=True); quad((-.55, 2.15, ZA), (.55, 2.15, ZA), (.55, 2.17, BACK + .02), (-.55, 2.17, BACK + .02), DARK)
    for e in (-1, 1): cbox((e * .46, py(ZA) + .026, ZA), (.20, .02, .18), DARK, .002)  # closes the corner between ceiling, middle strip and panel frame
    for e in (-1, 1): sweep([(e * (XP + .0015), py(z) + .0010, z) for z in zs], flat4(.007, .0038), SEAL, up=(0, -1, 0), crease=.8)  # joint to the sides
    quad((-1.9, 0, -15.32), (1.9, 0, -15.32), (1.9, 0, BACK), (-1.9, 0, BACK), CARP)
# ---------------------------------------------------------------- rear wall with door, crew rest door and breaker panel
TX = [2248]; ART = lambda w: (TX.append(TX[-1] + w), TX[-2])[1]  # row of the art picture for small placards, reserved in panels_b748.py
def text(i, o, w, h, k, ground, ink, lines, u=(-1, 0, 0), d=(0, -1, 0)):  # placard w x h mm: (text, y, height)
    emit('plate %d %s %s %s %d %d %d 3704 %s 0' % (i, P(o), D(u), D(d), w, h, ART(int(w * k) + 8), f4(k))); emit('paint %d %s 0' % (h, ground)); emit('face 0 0 %d %d 0 42' % (w, h)); [emit('text "%s" %s %s %s %s 0 .14' % (t, f4(w / 2), f4(y), f4(z), ink)) for t, y, z in lines]
def swatch(): emit('plate 46 0 3 -28 1 0 0 0 -1 0 60 40 2248 3980 1 0'); emit('paint 40 #4a6a50 0')  # green of the panes' edges
def rear():
    b = BACK; quad((-2.0, -.02, b), (2.0, -.02, b), (2.0, 2.25, b), (-2.0, 2.25, b), LIN); quad((-2.0, -.02, b + .05), (2.0, -.02, b + .05), (2.0, 2.25, b + .05), (-2.0, 2.25, b + .05), DARK)
    def more():  # panels that open when the pressure falls, joints and screws of the lining, axe, smoke hood, torch
        for c, y, w, h, k in ((0, .52, .46, .44, 9), (-.94, .46, .36, .30, 6)):
            cbox((c, y, b - .026), (w, h, .006), POSTM, .002); [screw((c + e * (w / 2 - .016), y + g * (h / 2 - .016), b - .029), (0, 0, -1), .0045) for e in (-1, 1) for g in (-1, 0, 1)]
            for i in range(k): v = y - h / 2 + .045 + i * (h - .09) / (k - 1); cbox((c, v, b - .031), (w - .07, .019, .007), LIN, .002, frame((X, .55)))
        for x in (-1.30, -.565, .44): sweep([(x, y, b - .0005) for y in (.02, 2.02 if x > -1 else 1.42)], flat4(.004, .0016), SEAL, up=(0, 0, -1), crease=.8); [screw((x + e * .013, y, b), (0, 0, -1), .0042) for e in (-1, 1) for y in (.2, .7, 1.2, 1.7) if y < 1.3 or x > -1]
        c = (-.505, 1.46, b - .012); cbox(c, (.012, .40, .016), 12 if 0 else 18, .005); loft([[(c[0] + a, c[1] + .155 + v, b - .012 + g * .5 * t) for a, v, t in ((-.060, .012, 1), (-.052, .034, .8), (-.012, .024, 1), (.045, .030, .4), (.082, .044, .1), (.082, -.040, .1), (.045, -.022, .4), (-.012, -.016, 1), (-.052, -.010, .8))] for g in (-.016, .016)], 41, 3, crease=.8); [cbox((c[0], c[1] + y, b - .020), (.040, .018, .010), 3, .003) for y in (-.13, .09)]
        cbox((-1.42, 1.02, b - .06), (.22, .30, .12), PAN, .010); cbox((-1.42, 1.02, b - .121), (.19, .27, .004), PAN, .0015); cbox((-1.42, .935, b - .126), (.05, .016, .010), 41, .003)
        text(47, (-1.42 + .075, 1.10, b - .1245), 150, 70, 2, '#efece2', '#a01c16', (('SMOKE HOOD', 22, 15), ('PULL TO OPEN', 48, 11)))
    def door(x, w, h, m, side):
        c = x; cbox((c, h / 2 + .006, b - .012), (w, h - .012, .024), m, .006); p = [(c - w / 2 - .018, 0, b - .01), (c - w / 2 - .018, h + .018, b - .01), (c + w / 2 + .018, h + .018, b - .01), (c + w / 2 + .018, 0, b - .01)]; pts = bend(p, .05, 8); sweep(pts, rrect(.034, .030, .008), POSTM, up=Z, cap=0); sweep([add(a_, (0, 0, -.0012)) for a_ in bend([(c - w / 2 - .0005, .012, b - .012), (c - w / 2 - .0005, h - .001, b - .012), (c + w / 2 + .0005, h - .001, b - .012), (c + w / 2 + .0005, .012, b - .012)], .02, 5)], rrect(.007, .026, .002, 2), SEAL, up=Z, cap=0)
        cbox((c, .13, b - .026), (w - .06, .20, .004), 41, .0015); hx = c + side * (w / 2 - .065); disc((hx, 1.0, b - .024), (0, 0, -1), .027, .008, 41, 28); tube(bend([(hx, 1.0, b - .03), (hx, 1.0, b - .066), (hx - side * .115, 1.0, b - .066)], .018), .0085, 41, 16); disc((hx, 1.10, b - .024), (0, 0, -1), .017, .010, 41, 24); cbox((hx, 1.10, b - .037), (.006, .022, .008), 41, .002)
        for y in (.25, h * .5, h - .25): tube([(c - side * (w / 2 + .004), y - .045, b - .027), (c - side * (w / 2 + .004), y + .045, b - .027)], .007, 41, 14)
    door(0, .70, 1.96, LIN, -1); disc((0, 1.52, b - .024), (0, 0, -1), .013, .006, 3, 24); disc((0, 1.52, b - .029), (0, 0, -1), .006, .0025, 41, 16); door(-.94, .56, 1.66, LIN, 1); more()
    tube(bend([(.22, 1.70, b - .024), (.22, 1.70, b - .055), (.22, 1.735, b - .062)], .012), .005, 41, 12)  # coat hook
    # breaker panel right, stowage below it
    x0, y0, w, h = 1.165, 1.700, 830, 800; cbox((x0 - w / 2000, y0 - h / 2000, b - .055), (w / 1000 + .03, h / 1000 + .03, .11), SIDE, .012)
    emit('plate 40 %s -1 0 0 0 -1 0 %d %d 1230 3110 1.19 0' % (P((x0, y0, b - .1105)), w, h)); emit('paint %d #655c50 0' % h); emit('face 0 0 %d %d 0 42' % (w, h)); WH = '#8c877c'
    for r in range(8):
        y = 62 + r * 92; emit('frame 14 %d %d 80 #f0eee473 .7' % (y - 38, w - 28)); T = ['AC BUS 1', 'AC BUS 2', 'AC BUS 3', 'AC BUS 4', 'DC BUS', 'BATTERY', 'FUEL', 'LIGHTING'][r]; emit('fill %d %d %d 9 #655c50' % (w / 2 - len(T) * 3.6, y - 43, len(T) * 7.2)); emit('text "%s" %d %d 6.5 %s 0 .12' % (T, w / 2, y - 38, WH))
        for i in range(20):
            if (i * 7 + r * 3) % 11 == 0: continue
            x = 36 + i * 40; v = [3, 5, 7, 10, 15, 5, 3][(i * 3 + r) % 7]; emit('circle %d %d 10.5 #0d0d0c #0d0d0c .1' % (x, y)); emit('cylinder %d %d 8.6 8.6 0 3 3 14 0 %d %d' % (x, y, x, y)); emit('cylinder %d %d 5.6 5.2 3 11 3 12 1 %d %d' % (x, y, x, y)); emit('text "%d" %d %d 6 %s 0 .13' % (v, x, y + 19, WH))
    for a, c in ((8, 8), (w - 8, 8), (8, h - 8), (w - 8, h - 8), (w / 2, 8), (w / 2, h - 8)): emit('screw %d %d 4' % (a, c))
    for i, (cx, ww) in enumerate(((.71, .40), (1.125, .40))): cbox((cx, .47, b - .10), (ww, .80, .20), SIDE, .010); cbox((cx, .47, b - .203), (ww - .03, .76, .010), LIN, .005); cbox((cx, .74, b - .212), (.075, .030, .010), TRIM, .004); tube([(cx - .028, .74, b - .220), (cx + .028, .74, b - .220)], .004, 41, 12)
    cbox((.918, .895, b - .10), (.84, .035, .22), TRIM, .010)
    # placards
    emit('plate 41 %s -1 0 0 0 -1 0 150 34 3000 3860 2.5 0' % P((-.865, 1.50, b - .0245))); emit('paint 34 #655c50 0'); emit('face 0 0 150 34 0 42'); emit('frame 2 2 146 30 #f0eee4bf .8'); emit('text "CREW REST" 75 17 13 #e6e4da 0 .13')
    emit('plate 42 %s -1 0 0 0 -1 0 200 46 3420 3860 1.9 0' % P((.10, 1.66, b - .0245))); emit('paint 46 #655c50 0'); emit('face 0 0 200 46 0 42'); emit('text "FLIGHT DECK DOOR" 100 14 10 #e6e4da 0 .13'); emit('text "KEEP LOCKED IN FLIGHT" 100 32 8 #e6e4da 0 .13')
    # portable fire bottle left of the door
    c = (-.52, .62, b - .075); tube([add(c, (0, y, 0)) for y in (-.19, -.185, -.17, .13, .155, .172, .185, .215)], [.030, .045, .052, .052, .044, .026, .014, .014], 18, 28); cbox(add(c, (0, .235, -.012)), (.022, .030, .085), 3, .006); tube(bend([add(c, (0, .225, -.03)), add(c, (.05, .20, -.04)), add(c, (.055, -.05, -.035))], .03), .006, 3, 12)
    for y in (-.10, .08): tube([add(c, (.054 * cos(a), y + d, .054 * sin(a))) for a, d in [(2 * pi * i / 32, 0) for i in range(33)]], .0035, 41, 8, 0); cbox(add(c, (0, y, .062)), (.05, .03, .03), 19, .004)
# ---------------------------------------------------------------- ceiling: joints, visors, rails, lights, escape hatch, frame of the overhead panel
def strip(fn, path, w, h, m):  # flat raised strip on a surface: path = (j, t) pairs
    pts = [fn(*p) for p in path]; up = [cn(fn, *p) for p in path]; sweep([add(p, n, -h * .4) for p, n in zip(pts, up)], flat4(w, h * 1.3), m, up=up, crease=.8)
def on(fn, j, t, h=0.): return add(fn(j, t), cn(fn, j, t), h)
def basis(fn, j, t): n = cn(fn, j, t); a = norm(sub(fn(j + .3, t), fn(j - .3, t))); a = norm(sub(a, mul(n, dot(a, n)))); return a, n, cross(a, n)
def posts(q):  # posts beside the pilots: two ribs side by side, between them a groove; round-headed bolts beside them
    for k, d_ in ((1, .026), (2, .030)):
        p = POST[k]; c, n, d = p['c'], p['n'], p['d']; g = lambda a, t, h=0.: add(add(mix(p['lo'], p['hi'], t), c, a), n, h - .10 * abs(a)); sec = [(.0135 * cos(a), -.004 + .0125 * sin(a)) for a in [pi * i / 10 for i in range(11)]]
        for e in (-1, 1):
            path = [g(e * d_ * (1 + .25 * abs(2 * t - 1) ** 3), t, .001 - .012 * smooth(.90, 1, abs(2 * t - 1))) for t in [.06 + .88 * i / 24 for i in range(25)]]; sweep(path, sec, POSTM, up=n, crease=.8); [tube([add(g(e * (d_ + .024), t, -.004), n, h) for h in (0, .005, .007)], [.0065, .0060, .0035], POSTM, 12) for t in (.17, .39, .61, .83)]
def roof(q):
    posts(q); n1 = len(FR) - 1; N = len(CH) - 1
    # sun visors, stowed: they are not seen on the photographs; only their black track with its clips under the edge of the ceiling is
    a, b = 1.5, 3 * n1 - 1; K = 48; path = [on(ceil, a + (b - a) * i / K, .045, .003) for i in range(K + 1)]; tube(path, .0042, 3, 8);
    for i in range(2, K, 8): cbox(path[i], (.030, .010, .014), TRIM, .003, basis(ceil, a + (b - a) * i / K, .07))
    # knobs of the lamps and the grab handle under the edge over the windscreen
    w = WN[0]; dn = lambda f, d, h: w.at(2, f, d, h)
    for f0 in (.40, .60):
        for i in range(4): f = f0 + i * .034; p = dn(f, .012, .004); ax = norm(add(mul(w.n, 1), w.dir(2, f), -.9)); tube([add(p, ax, z) for z in (-.004, .006, .007, .022, .030, .032)], [.0075, .0075, .0095, .0095, .0080, .005], 3, 20); tube([add(p, ax, z) for z in (.0325, .0345)], [.0050, .0040], 19, 14)
    pa, pb = dn(.39, .016, .006), dn(.53, .016, .006); out_ = add(mul(w.n, .036), w.dir(2, .5), -.022); tube(bend([pa, add(pa, out_), add(pb, out_), pb], .014, 8), .0055, 3, 16)
    # broad panels of the ceiling: joints, screws
    for j in (n1, 2 * n1, 3 * n1 + 2): strip(ceil, [(j, t) for t in [.16 + .83 * i / 24 for i in range(25)]], .004, .0030, SEAL); [screw(on(ceil, j + e * .9, t), cn(ceil, j + e * .9, t), .0042) for e in (-1, 1) for t in (.18, .42, .66, .88)]
    # deep pocket with rounded corners beside the head, oval lamp and loudspeaker plate between it and the overhead panel
    jz = lambda z, t: min(range(0, 10 * N), key=lambda i: abs(ceil(i / 10, t)[2] - z)) / 10
    def patch(z, t, w_, h_, r, depth, m, rim, mr):  # plate or pocket lying on the ceiling at z, t
        j = jz(z, t); o = ceil(j, t); n = cn(ceil, j, t); pt = sub(ceil(j, min(t + .05, 1)), ceil(j, t - .05)); pj = sub(ceil(j + 1, t), ceil(j - 1, t)); b = norm(sub(pt, mul(n, dot(pt, n)))); a = cross(n, b)
        def at_(x, y):  # place on the ceiling x and y from the middle of the plate
            u, v = j, t; g = add(add(o, a, x), b, y)
            for _ in range(8): q = ceil(u, v); du, dv = sub(ceil(u + .2, v), ceil(u - .2, v)), sub(ceil(u, v + .01), ceil(u, v - .01)); e_ = sub(g, q); m = [dot(du, a) / .4, dot(dv, a) / .02, dot(du, b) / .4, dot(dv, b) / .02]; D_ = m[0] * m[3] - m[1] * m[2] or 1e-9; ex, ey = dot(e_, a), dot(e_, b); u = clamp(u + clamp((ex * m[3] - ey * m[1]) / D_, -3, 3), .3, N - .3); v = clamp(v + clamp((ey * m[0] - ex * m[2]) / D_, -.2, .2), .02, .98)
            return ceil(u, v)
        def f(k, h, e=0):  # its outline follows the ceiling
            r_ = []
            for x, y in rrect(w_, h_, r, 7, .002): x = x * k + e * (1 if x > 0 else -1); y = y * k + e * (1 if y > 0 else -1); r_.append(add(at_(x, y), n, h))
            return r_
        return f, o, a, b, n, at_
    f, o, a, b, n, at_ = patch(-13.55, .42, .30, .24, .035, 0, LIN, 0, 0); loft([f(1, -.004, .012), f(1, .004, .010), f(1, .0065, .005), f(1, .0055, .0), f(.985, .0025)], LIN, crease=.3); loft([f(.985, .0025), f(.90, .0022), f(.5, .0022), f(.05, .0022)], POSTM, 2)
    f, o, a, b, n, at_ = patch(-13.62, .80, .17, .075, .036, 0, LIN, 0, 0); loft([f(1, -.002, .008), f(1, .010, .006), f(1, .014, .0), f(.93, .012)], TRIM, crease=.3); loft([f(.93, .011), f(.6, .016), f(.1, .018)], 45, 2)
    f, o, a, b, n, at_ = patch(-14.02, .80, .17, .12, .012, 0, LIN, 0, 0); loft([f(1, -.002), f(1, .0035), f(.985, .0045), f(.5, .0045)], POSTM, 2, crease=.3); [disc(add(at_(r_ * cos(v), r_ * sin(v)), n, .0045), n, .0024, .0006, 3, 6) for r_, m in ((0, 1), (.007, 6), (.014, 12), (.021, 18), (.028, 24), (.035, 30), (.042, 36)) for v in [2 * pi * i / m for i in range(m)]]; [screw(add(at_(x, y), n, .0045), n, .004) for x in (-.075, .075) for y in (-.05, .05)]
    # black reading lamp beside the front corner of the overhead panel
    j = jz(-14.20, .86); n = cn(ceil, j, .86); p = on(ceil, j, .86); disc(p, n, .026, .006, 3, 32); e = norm(add(n, (-.15, -.1, -.75))); q0 = add(p, n, .024); tube([add(p, n, .004), add(p, n, .020)], [.013, .012], 3, 20); tube([add(q0, e, z) for z in (-.024, -.022, -.010, .012, .034, .038, .038, .030)], [.010, .018, .0225, .0235, .0225, .021, .0185, .017], 3, 32, 1); disc(add(q0, e, .029), e, .017, .002, 41, 28)
OHC, OHL = (-.430, YF - .012, ZF + .015), 1.60  # front left corner of the overhead panel, its length with the breaker panels behind it
def overhead():
    # frame round the panel
    oD = norm((0, -SL, -1)); oA = add(OHC, oD, -OHL); n = norm(cross(oD, X)); n = n if n[1] < 0 else mul(n, -1); g = lambda a, b, h: add(add(add(oA, X, a), oD, b), n, h); w, l, e, r = .860, OHL, .0125, .026; path = []
    for cx, cy, a0 in ((w + e - r, l + e - r, 0), (r - e, l + e - r, 90), (r - e, r - e, 180), (w + e - r, r - e, 270)): path += [(cx + r * cos(radians(a0 + 90 * i / 10)), cy + r * sin(radians(a0 + 90 * i / 10)), cos(radians(a0 + 90 * i / 10)), sin(radians(a0 + 90 * i / 10))) for i in range(11)]
    sec = rrect(.026, .030, .0055, 4); loft([[g(a + ca * (u + .010) * (1.6 if abs(ca) > .5 else 1), b + sa * u, v - .009) for u, v in sec] for a, b, ca, sa in path + path[:1]], POSTM, crease=.3)
    for e in (-1, 1): cbox((e * .440, YF + .020, ZF + .010), (.070, .014, .070), DARK, .002)  # behind the front corners: no light between frame and ceiling
    # escape hatch behind it
    zc = -12.37; yc = lambda x, z: py(z) + .012 * (1 - (x / XP) ** 2); cx = .0; K = 56; O = [(max(-1, min(1, 1.01 * abs(cos(a)) ** .30 * (1 if cos(a) > 0 else -1))), max(-1, min(1, 1.01 * abs(sin(a)) ** .30 * (1 if sin(a) > 0 else -1)))) for a in [2 * pi * (k + .5) / K for k in range(K)]]; H = lambda s, h: [(cx + u * .31 * s, yc(u * .31 * s, zc) - h, zc + v * .33 * s) for u, v in O]
    loft([H(1.11, 0), H(1.105, .006), H(1.09, .010), H(1.05, .010), H(1.035, .007), H(1.025, -.004), H(1.015, -.004)], TRIM, crease=.3); loft([H(1.02, -.006), H(1.012, .004), H(1.0, .007), H(.985, .0082), H(.8, .0085), H(.4, .0085)], LIN, 2, crease=.3)
    tube(bend([(-.10, py(zc) - .000, zc + .20), (-.10, py(zc) - .045, zc + .20), (.10, py(zc) - .045, zc + .20), (.10, py(zc) - .000, zc + .20)], .022, 8), .010, 18, 20); disc((0, py(zc) - .004, zc - .12), (0, -1, 0), .045, .010, TRIM, 40); cbox((0, py(zc) - .022, zc - .12), (.018, .022, .11), 18, .006)
    emit('plate 43 %s -1 0 0 0 0 1 220 40 3700 3330 1.7 0' % P((.11, py(zc) - .0098, zc - .30))); emit('paint 40 #655c50 0'); emit('face 0 0 220 40 0 42'); emit('text "ESCAPE HATCH" 110 13 11 #e6e4da 0 .13'); emit('text "PULL HANDLE DOWN AND TURN" 110 30 7 #e6e4da 0 .13')
    for x in (-.30, .30): z = BACK - .0 + -.17; cbox((x, py(z) - .002, z), (.20, .022, .11), TRIM, .008); cbox((x, py(z) - .012, z), (.176, .010, .086), 41, .004)
# ---------------------------------------------------------------- glareshield, housing of the mode control panel, instrument board
GE = .940  # end of the glareshield
gtop = lambda x: 1.047 - .012 * smooth(.455, .495, abs(x)) - 1.10 * (sqrt((abs(x) - .725) ** 2 + .0016) + abs(x) - .725) / 2
glip = lambda x: -14.722 + .22 * smooth(.50, .93, abs(x))  # its ends sweep back along the windscreen
ggl = lambda x: -14.930 + .431 * max(abs(x) - .086, 0)  # lower edge of the windscreen
gcr = lambda x: max(glip(x) - .085, lerp(ggl(x), glip(x), .45))  # crest
bedge = lambda x: .918 if abs(x) < .44 else lerp(.905, .762, clamp((abs(x) - .44) / (.862 - .44)))  # upper edge of the instrument board, as in panels_b748.py
def glare():
    def sec(x):  # from the windscreen over the crest, round the lip and down to the board
        yt, z = gtop(x), glip(x); h = lerp(.0165, .044, smooth(.425, .448, abs(x))); zr = ggl(x); yr = min(.992 - .062 * abs(x), yt - .004); zc = gcr(x); o = [(zr - .02, yr - .03)]
        o += [herm((yr, zr), (.045 if yt > .99 else .01, (zc - zr) * .5), (yt - .0005, zc), (.004, zc - zr), k / 7)[::-1] for k in range(8)] + [(max(z - .030, lerp(zc, z, .5)), yt)]
        for cy, cz, a0 in ((yt - .008, z - .008, 0), (yt - h + .008, z - .008, 90)): k = .008; o += [(cz + k * sin(radians(a0 + d)), cy + k * cos(radians(a0 + d))) for d in range(0, 91, 15)]
        yb = bedge(x); zb = -14.90 + (1 - yb) * .213; o += [(z - .012, yt - h), (z - .020, lerp(yt - h, yb, .32)), (lerp(z, zb, .32), lerp(yt - h, yb, .57)), (zb + .002, yb), (zb - .03, yb - .02)]; return o
    xs = [i * .0725 for i in range(6)] + [.435 + i * .006 for i in range(12)] + [.52 + i * .015 for i in range(10)] + [.675 + .26 * i / 20 for i in range(21)]; xs[-1] = GE; xs = [-x for x in xs[:0:-1]] + xs; R = [sec(x) for x in xs]; loft([[(x, y, z) for x, (z, y) in zip(xs, [q[r] for q in R])] for r in range(len(R[0]))], SHIELD, open_=True, crease=.35)
    # its front part lies on the frames of the windscreen up to the glass
    for e in (1, -1):
        SGN[0] = e; w = WN[0]; fs = [f for f in [i / 40 for i in range(41)] if w.at(0, f, .001, .006)[0] < .925]; A = [w.at(0, f, .0015, .0065) for f in fs]; A[0] = (.0, A[0][1], A[0][2]); B_ = [(min(p[0], GE - .003), gtop(min(p[0], GE - .003)) - .0015, gcr(min(p[0], GE - .003)) - .004) for p in A]; up_ = lambda p, h: (p[0], p[1] + h, p[2]); loft([[up_(mix(a, b, k), h) for a, b in zip(A, B_)] for k, h in ((0, 0), (.12, .010), (.3, .016), (.6, .014), (.85, .006), (1, 0))], SHIELD, open_=True, crease=.3)
    SGN[0] = 1
    for e in (-1, 1):
        S = sec(GE); c = (e * GE, .84, -14.62); [emit('tri %s %s %s %d' % (P((e * GE, a[1], a[0])), P((e * GE, b[1], b[0])), P(c), SHIELD)) for a, b in zip(S, S[1:] + S[:1])]
        for x in (.50, .63, .66): screw((e * x, gtop(x) - .036, glip(x) + .0002), (0, 0, 1), .003, 3)
        for x in (.705, .738, .771):  # buttons of the data link
            t = norm((e, gtop(x + .01) / .02 - gtop(x - .01) / .02, 0)); n = norm(cross(t, Z)); y = gtop(x) - .022; cbox((e * x, y, glip(x) + .001), (.026, .021, .007), 3, .0015, (t, n, Z)); cbox((e * x, y, glip(x) + .0045), (.019, .014, .003), DARK, .001, (t, n, Z))
    # housing under the lip
    S = [(-14.7430, 1.036), (-14.7430, .9455), (-14.7345, .9450), (-14.7290, .9425), (-14.7272, .9385), (-14.7290, .9345), (-14.7345, .9318), (-14.7440, .9310), (-14.8800, .9170), (-14.900, .9300), (-14.900, 1.000), (-14.80, 1.036)]; ct = (-14.80, .975); w = .414
    sc = lambda k: [(lerp(ct[0], z, k), lerp(ct[1], y, k)) for z, y in S]; loft([[(x, y, z) for z, y in sc(k)] for x, k in ((-w - .006, .90), (-w - .0055, .96), (-w - .0035, .985), (-w, 1), (-w + .01, 1), (w - .01, 1), (w, 1), (w + .0035, .985), (w + .0055, .96), (w + .006, .90))], PAN, 3, crease=.6)
    for e in (-1, 1): [screw((e * (w + .0062), y, -14.79), (e, 0, 0)) for y in (.945, 1.01)]
    for x in (-.40, -.29, -.20, -.10, .10, .20, .29, .40): screw((x, .9385, -14.7271), (0, 0, 1), .0028)
    tube([(-.38, .9275, -14.752), (.38, .9275, -14.752)], .0032, DARK, 10)  # strip light above the board
    emit('floodstrip %s %s' % (P((-.48, .905, -14.745)), P((.48, .905, -14.745)))); emit('floodstrip %s %s' % (P((-.40, 1.027, -14.726)), P((.40, 1.027, -14.726))))  # flood light: on the board, and from under the lip on the mode control panel
    emit('screenlight -.64 3.42 -30.95 .64 3.42 -30.95 0 .208 .978 .08')  # light of the displays on what is near
    emit('floodspot %s %s 27' % (P((0, 1.500, -13.940)), P((0, .400, -14.130))))  # lamp in the overhead panel over the aisle stand
    quad((-1.00, .545, -14.90), (1.00, .545, -14.90), (1.00, .62, -15.12), (-1.00, .62, -15.12), DARK); quad((-1.02, -.02, -15.12), (1.02, -.02, -15.12), (.90, .80, -15.12), (-.90, .80, -15.12), DARK)
# ---------------------------------------------------------------- side of the cockpit: ledge under the windows and below it one wall from the instrument board to the rear wall, with what is fixed to it
J0 = len(FR) - 7  # the ledge begins in front of the post beside the windscreen, behind the end of the glareshield
LP = resample(LB[J0:], [i / 200 for i in range(201)])
def flat_(v): return norm((v[0], 0, v[2]))
def inward(i, k=8): d = flat_(sub(LP[min(i + k, 200)], LP[max(i - k, 0)])); return (-d[2], 0, d[0]) if -d[2] * LP[i][0] < 0 else (d[2], 0, -d[0])
LN = [inward(i) for i in range(201)]
lwd = lambda i: lerp(.125, .150, smooth(0, 34, i)) + .022 * smooth(26, 34, i) * smooth(78, 70, i)  # width of the ledge, a little more where the plate for the charts is
def lat(t, f=None): x = clamp(t, 0, 1) * 200; a = min(int(x), 199); L = f or LP; return mix(L[a], L[a + 1], x - a)
def ledge(t, d, h):  # point on the ledge: share of its length, distance from the window towards the cabin, height
    p = add(add(lat(t), norm(lat(t, LN)), d), (0, h, 0)); return (max(p[0], .855), p[1], p[2]) if p[2] < -14.40 else p
def side(i, y): k = lwd(i); return add(add(LP[i], LN[i], k - min(.045, k * .35)), (0, y - LP[i][1], 0))
SC = 140
def srow(y):  # the wall at height y: from the instrument board along the ledge to the rear wall
    p = [(.866, y, -14.90 + (1 - max(y, .53)) * .213 - .012)] + [(lambda q: (max(q[0], .885 + .06 * (q[2] + 14.60)) if q[2] < -14.30 else q[0], y, q[2]))(side(i, y)) for i in range(9, 201, 6)] + [side(200, y)]; q = spline(p, 6); return resample(q, [i / SC for i in range(SC + 1)])
SY = [0, .15, .30, .40, .50, .60, .70, .78]; SR = [srow(y) for y in SY]
def wallp(c, y, h=0.):  # point on the wall: share of its length, height, distance from it
    x = clamp(c, 0, 1) * SC; a = min(int(x), SC - 1); k = max(0, min(len(SY) - 2, next((i for i in range(len(SY) - 1) if SY[i + 1] >= y), len(SY) - 2))); w = (y - SY[k]) / (SY[k + 1] - SY[k]); p = mix(mix(SR[k][a], SR[k][a + 1], x - a), mix(SR[k + 1][a], SR[k + 1][a + 1], x - a), w); p = (p[0], y, p[2]); return add(p, walln(c), h) if h else p
def walln(c): d = flat_(sub(lat2(c + .012), lat2(c - .012))); return (-d[2], 0, d[0]) if d[2] > 0 else (d[2], 0, -d[0])
def lat2(c): x = clamp(c, 0, 1) * SC; a = min(int(x), SC - 1); return mix(SR[4][a], SR[4][a + 1], x - a)
def cz(z): return next(i for i in range(SC + 1) if SR[4][i][2] >= z) / SC  # share of the length at which the wall has come to z
def wframe(c): n = walln(c); return (norm(cross(Y, n)), Y, n)
def wall(q):
    top = lambda c: lerp(.852, lat(cl(c))[1] - .060, smooth(.02, .14, c)); cl = lambda c: clamp((c - .10) / .90)
    ts = [i / 200 for i in range(201)]; pr = [(0., .004), (.10, .003), (.80, -.010), (.92, -.013), (.975, -.019), (1., -.030), (1., -.058), (.975, -.068), (.93, -.073), (.60, -.074)]
    loft([[ledge(t, lwd(i) * k, h) for i, t in enumerate(ts)] for k, h in pr], POSTM, open_=True, crease=.45)
    cs = [i / SC for i in range(SC + 1)]; loft([[wallp(c, lerp(0, .86 if c < .10 else lat(cl(c))[1] - .035, v)) for c in cs] for v in (0, .1, .25, .4, .55, .7, .85, 1)], LIN, open_=True, crease=.4)
    # air outlets: two rows of small holes, five groups; screws; plate with a clip for charts
    for g in range(6):
        t0 = .150 + g * .130
        for i in range(17):
            for e in (0, 1): t = t0 + (i + .5 * e) * .0052; k_ = lwd(int(t * 200)); d_ = .098 + .012 * e; p = ledge(t, d_, interp(pr[:4], d_ / k_)); disc(add(p, (0, -.0004, 0)), Y, .0032, .0010, 3, 6)
        screw(ledge(t0 - .018, .055, .0015), Y, .0055)
    t = .235; a = norm(sub(ledge(t + .02, .1, 0), ledge(t - .02, .1, 0))); R = (a, Y, norm(cross(a, Y))); cbox(ledge(t, .070, .0015), (.105, .006, .060), 4, .002, R); cbox(ledge(t, .070, .0050), (.084, .003, .044), 41, .001, R); cbox(ledge(t + .030, .070, .009), (.016, .010, .050), 4, .003, R)
    # wall: joints of the panels, screws
    for c in (cz(-14.50), cz(-13.98), cz(-13.20)): p = [wallp(c, y, .0005) for y in [.12 + .62 * i / 12 for i in range(13)]]; sweep(p, flat4(.0018, .0005), SEAL, up=walln(c), crease=.8); [screw(wallp(c + e * .012, y), walln(c), .0042) for e in (-1, 1) for y in (.17, .52, .70)]
def fittings(q):
    side_ = 'R' if q > 0 else 'L'
    def on_(c, y, a, b, h): R = wframe(c); return add(add(add(wallp(c, y), R[0], a), R[1], b), R[2], h)
    # air outlet in its square frame, loudspeaker under it, push button with its red box beside the board
    c, y = cz(-14.690), .665; cbox(wallp(c, y, .003), (.058, .058, .008), 41, .006, wframe(c)); n = walln(c); p = wallp(c, y); tube([add(p, n, z) for z in (.006, .012, .015, .015, .010)], [.0235, .0235, .0215, .018, .0165], 3, 32); tube([add(p, n, z) for z in (.008, .013, .016)], [.0155, .015, .010], 19, 24)
    c, y = cz(-14.600), .515; n = walln(c); [disc(on_(c, y, r_ * cos(v), r_ * sin(v), .0012), n, .0027, .0008, 3, 8) for r_, m in ((.0, 1), (.0075, 6), (.015, 12), (.0225, 18), (.030, 24), (.0375, 30)) for v in [2 * pi * i / m for i in range(m)]]; [screw(on_(c, y, a, b, 0), n, .0036) for a in (-.045, .045) for b in (-.045, .045)]
    # nose wheel tiller: crank with a round grip, blue-grey plate with its marks under it
    c, y = cz(-14.440), .700; n = walln(c); a, b_, _ = wframe(c); o = wallp(c, y); K = lambda u, v, h: add(add(add(o, a, u), b_, v), n, h); loft([[K(.036 * k * sin(v) * (1 + .35 * cos(v)), -.058 - .054 * k * cos(v), h) for v in [2 * pi * i / 40 for i in range(40)]] for k, h in ((1, .0), (1, .0014), (.96, .0018), (.3, .0018))], 10, 3)
    tube([K(0, 0, h) for h in (0, .006, .010, .012)], [.030, .030, .026, .018], DARK, 36); pivot('til', o, n); mesh('til' + side_); tube([K(0, 0, h) for h in (.010, .030, .040, .046)], [.013, .013, .012, .008], 3, 24)
    d = lambda k, h: K(-.075 * k, .040 * k, h); u_ = norm(add(mul(a, .47), b_, .88)); loft([[add(add(d(k, h), n, w * .5 * cos(v)), u_, w * sin(v)) for v in [2 * pi * i / 20 for i in range(20)]] for k, h, w in ((-.05, .036, .011), (.3, .040, .0105), (.7, .046, .010), (1, .050, .010))], 3, 3); tube([d(1, h) for h in (.034, .037, .042, .056, .064, .068)], [.016, .025, .029, .029, .025, .014], COL, 36); mesh('cabin')
    # hand microphone on its hook under the ledge, coiled cord
    c = cz(-14.24); R = wframe(c); m = wallp(c, .645, .026); cbox(m, (.044, .070, .028), 3, .010, R); cbox(add(m, (0, -.050, 0)), (.028, .045, .020), 3, .008, R); [cbox(on_(c, .645 + .018 - i * .007, 0, 0, .0405), (.030, .0025, .002), 19, .0008, R, n=1) for i in range(4)]; cbox(wallp(c, .660, .005), (.034, .050, .012), 4, .003, R)
    tube(helix([add(m, (0, -.072, 0)), wallp(c + .010, .525, .030), wallp(c + .026, .490, .028), wallp(c + .038, .515, .026), wallp(c + .042, .548, .026)], .0060, 46), .0019, 3, 6)
    k = c + .042; Q = wframe(k); cbox(wallp(k, .600, .003), (.034, .050, .006), TRIM, .002, Q); [screw(wallp(k, .600 + v, .006), walln(k), .0032) for v in (-.019, .019)]; tube(bend([wallp(k, .600, .004), wallp(k, .600, .026), wallp(k, .548, .026)], .012, 8), .0062, 3, 14)  # its plug in the wall
    # table folded against the wall: plate with a hinged triangle under it
    c0, c1 = cz(-14.10), cz(-13.72); cm = (c0 + c1) / 2; O = rrect(1, 1, .16, 6, .002); pl = lambda k, h: [wallp(lerp(c0, c1, .5 + a * k), .600 + b * .170 * k - .012 * a, h) for a, b in O]; loft([pl(1, .002), pl(1, .012), pl(.985, .015), pl(.9, .0152), pl(.4, .0152)], LIN, 2, crease=.4)
    T_ = lambda a, b, h=.0165: wallp(lerp(c0, c1, .5 + a), .600 + b, h); [tube([T_(*x), T_(*y)], .0045, SIDE, 10) for x, y in (((-.30, .045), (.30, .030)), ((-.26, .040), (.02, -.060)), ((.26, .028), (.02, -.060)))]; [screw(T_(a, b, .0155), walln(cm), .004) for a, b in ((-.30, .045), (.30, .030), (0, .037), (.02, -.060))]
    # pockets for charts and manuals: a short one in front, a long trough behind it
    for z0, z1, y0, y1, d in ((-14.18, -13.86, .28, .47, .070), (-13.84, -13.02, .20, .43, .125)):
        a, b = cz(z0), cz(z1); sec = lambda k: [(.002, y0 - .02), (d * .45, y0), (d * .92, y1 - .11), (d, y1 - .02), (d, y1 - .004), (d - .003, y1), (d - .011, y1), (d - .014, y1 - .004), (d - .016, y1 - .10), (d * .45, y0 + .035), (.002, y0 + .03)]; S = sec(1); N_ = 26
        rows = [[wallp(lerp(a, b, i / N_), yy, max(h * kk, .001)) for h, yy in S] for i in range(N_ + 1) for kk in [1]]; loft([[wallp(a, yy, .001) for h, yy in S]] + rows + [[wallp(b, yy, .001) for h, yy in S]], LIN, crease=.5)
        th = .009 * .01 / ln(sub(wallp(a + .01, .4), wallp(a, .4))); O_ = [(.0, y0 - .02), (d * .45, y0), (d * .92, y1 - .11), (d - .001, y1 - .02), (d - .002, y1 - .004), (d - .006, y1 - .001), (d * .5, y1 - .001), (.0, y1 - .001)]; [loft([[wallp(e_, yy, h) for h, yy in O_] for e_ in (e, e + th * g_)], LIN, 3, crease=.5) for e, g_ in ((a, 1), (b, -1))]  # ends, 9 mm thick
        cm = lerp(a, b, .5); [tube(bend([wallp(cm - .018, y1 - .035, d - .002), wallp(cm - .018, y1 - .040, d + .016), wallp(cm + .018, y1 - .040, d + .016), wallp(cm + .018, y1 - .035, d - .002)], .008, 5), .0032, LIN, 10)]
    a = cz(-14.18); [cbox(wallp(a + .026 + i * .013, .430 + .008 * (i % 2), .028), (.011, .185 - .02 * (i % 3), .036), m_, .0015, (wframe(a)[0], Y, wframe(a)[2])) for i, m_ in enumerate((41, 45, 41, 19, 45, 41))]
    # low box along the floor with the slots of the air outlet
    a, b = cz(-14.12), cz(-12.70); rows = [[wallp(lerp(a, b, i / 40), yy, h) for h, yy in ((.001, .118), (.100, .110), (.108, .106), (.112, .098), (.112, 0))] for i in range(41)]; loft(rows, LIN, open_=True, crease=.5); quad(wallp(a, 0, 0), wallp(a, .117, 0), wallp(a, .106, .110), wallp(a, 0, .111), LIN)
    for k in range(5): loft([[wallp(lerp(a, b, .06 + .86 * i / 40), .1185 - .08 * (h - .001) + .0006 * e, h) for i in range(41)] for h, e in ((.026 + k * .014, 0), (.026 + k * .014, 1), (.034 + k * .014, 1), (.034 + k * .014, 0))], 3, open_=True)
    # box beside the pilot's knee: light grey sides, brown top that slopes towards him, in it a round well for a cup and a square one for papers
    z0, z1, wd_ = -14.640, -14.245, .235; ca, cb = cz(z0), cz(z1); yt_ = lambda h: .470 - .085 * h / wd_; tz = lambda a: wallp(lerp(ca, cb, a), .45); nn = norm(add(walln(cz(-14.44)), (0, 0, .0))); fa = norm(sub(tz(1), tz(0))); fa = norm((fa[0], 0, fa[2])); L_ = ln(sub(tz(1), tz(0))); o = tz(0)
    G = lambda a, h, y: add(add((o[0], y, o[2]), fa, a * L_), nn, h); rim_ = lambda k, dy, e=0.: [G(.5 + a * k, .5 * wd_ + (b * k) * wd_, yt_(.5 * wd_ + b * k * wd_) + dy) for a, b in rrect(1, 1, .09, 5, .003)]
    wellr = [(.40 + .150 * cos(a), .52 + .245 * sin(a)) for a in [2 * pi * i / 32 for i in range(32)]]; wells = [(.78 + a, .5 + b) for a, b in rrect(.30, .72, .07, 7, .003)]
    loft([[G(.5 + a, wd_ * (.5 + b), y_ if y_ == 0 else yt_(wd_ * (.5 + b)) - .012) for a, b in rrect(.985, .97, .08, 5, .003)] for y_ in (0, 1)], LIN, crease=.5)
    loft([rim_(.97, -.016), rim_(1.0, -.012), rim_(1.0, -.003), rim_(.985, .001), rim_(.93, .0015)], POSTM, crease=.35)
    pt = lambda p, d=0.: G(p[0], p[1] * wd_, yt_(p[1] * wd_) + .0015 - d)
    def ringto(W_, c, box):  # flat ring from the edge of a well to the borders of its part of the top
        x0, x1, y0, y1 = box; o_ = []
        for p in W_: dx, dy = p[0] - c[0], p[1] - c[1]; t = min([((x1 if dx > 0 else x0) - c[0]) / dx if abs(dx) > 1e-9 else 9e9, ((y1 if dy > 0 else y0) - c[1]) / dy if abs(dy) > 1e-9 else 9e9]); o_.append((c[0] + dx * t, c[1] + dy * t))
        for q in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)): o_[min(range(len(o_)), key=lambda i: hypot(o_[i][0] - q[0], o_[i][1] - q[1]))] = q  # the corners
        return o_
    for W_, c, box, dp in ((wellr, (.40, .52), (.03, .605, .03, .97), .085), (wells, (.78, .5), (.605, .97, .03, .97), .11)):
        loft([[pt(p) for p in ringto(W_, c, box)], [pt(p) for p in W_]], POSTM, open_=False, crease=.2); sh = lambda k, d: [pt((c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k), d) for p in W_]; loft([sh(1, 0), sh(.985, .004), sh(.95, dp), sh(.85, dp + .006), sh(.02, dp + .006)], POSTM, crease=.5)
    # headset on its hook at the rear post
    c = cz(-13.62); t = .52; p0 = POST[2]; b = add(mix(p0['lo'], p0['hi'], .52), p0['n'], .012); n = p0['n']; nh = flat_(n); sd = norm(cross(Y, nh)); disc(add(b, n, -.004), n, .016, .012, 4, 24); tube([add(b, n, .004), add(b, n, .038), add(add(b, n, .044), (0, .014, 0))], .0055, 3, 14)
    hc = add(b, nh, .030); arc = [add(add(hc, (0, -.078 + .080 * sin(a), 0)), sd, .078 * cos(a)) for a in [pi * i / 28 for i in range(29)]]; sweep(arc, rrect(.022, .007, .003, 3), 3, up=[norm(sub(p, add(hc, (0, -.078, 0)))) for p in arc])
    for e in (-1, 1): pc = add(add(hc, (0, -.108, 0)), sd, e * .078); tube([add(pc, sd, e * z) for z in (-.022, -.020, -.008, -.006, .008, .012, .013)], [.026, .033, .033, .027, .029, .022, .010], 3, 32); cbox(add(pc, (0, .030, 0)), (.012, .050, .008), 19, .003)
    pc = add(add(hc, (0, -.140, 0)), sd, -.078); tube(spline([pc, add(pc, (0, -.10, 0)), ledge(.545, .120, -.002), ledge(.560, .158, -.030), wallp(cz(-13.50), .640, .012), wallp(cz(-13.47), .600, .030)], 12), .0024, 3, 10); c = cz(-13.47); cbox(wallp(c, .600, .003), (.046, .070, .008), 41, .004, wframe(c)); tube([wallp(c, .600, h) for h in (.006, .012, .014, .034, .036)], [.0095, .0095, .0060, .0060, .004], 3, 18); disc(wallp(c, .618, .007), walln(c), .006, .002, 3, 14)
    # counter behind the pilots with a breaker cabinet under it, torch in its holder
    x0, z0, z1, yc = 1.165, -12.94, -12.46, .640; w = wallx(z0) + .04; O = lambda k: [(x0 + .02 * k, yc - .02 * k), (x0, yc - .055), (x0, .06)]
    T = lambda k, y: [(clamp(x, x0 + k, w), y, z) for x, z in rrect_(x0 + k, w + .1, z0 + k, z1 - 0 * k, .035)]
    loft([T(.0, yc - .060), T(.0, yc - .012), T(.004, yc - .003), T(.014, yc), T(.050, yc), T(.060, yc - .006), T(.070, yc - .034), T(.2, yc - .036)], POSTM, 2, crease=.4); cbox((x0 + .014 + .30, (yc - .06) / 2 + .02, (z0 + z1) / 2), (.60, yc - .10, z1 - z0 - .03), PAN, .006)
    for i in range(7): [disc((x0 + .0135, .16 + i * .058, z0 + .05 + k * .032), (-1, 0, 0), .0065, .010, 3, 14) for k in range(12)]; cbox((x0 + .012, .16 + i * .058 + .024, (z0 + z1) / 2), (.004, .010, z1 - z0 - .06), 41, .001, n=1)
    b = (x0 + .07, yc + .042, z0 + .045); cbox(add(b, (0, -.028, .0)), (.05, .030, .06), 3, .006); ax = norm((-.55, .22, -.80)); tube([add(b, ax, z) for z in (-.085, -.083, .020, .032, .062, .066, .066, .058)], [.012, .0155, .0155, .026, .0285, .0275, .024, .022], 3, 28); tube([add(b, ax, z) for z in (.034, .056)], .0284, 18, 28, 0)
def rrect_(x0, x1, z0, z1, r): return [((x0 + x1) / 2 + a, (z0 + z1) / 2 + b) for a, b in rrect(x1 - x0, z1 - z0, r, 5, .003)]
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
    n = 'R' if q > 0 else 'L'; cx = PX; zc = -14.640; base = (cx, .12, zc); hub = (cx, .655, -14.612); ax = norm((0, .26, 1)); v = norm(cross(ax, X)); v = v if v[1] > 0 else mul(v, -1); S = lambda a, b, c: add(add(add(hub, X, a), v, b), ax, c); pivot('col', base, X); pivot('whl', hub, (0, ax[1], ax[2]))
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
    quad((-w, yt(z0) - .012, z0), (w, yt(z0) - .012, z0), (w, yt(z1) - .012, z1 - .004), (-w, yt(z1) - .012, z1 - .004), PAN)  # closes the gap between the last panels and the rim
    # handset on its box behind the stand
    b = (0, .215, -13.690); cbox(b, (.300, .110, .150), PAN, .010); cbox(add(b, (0, .062, .010)), (.250, .014, .075), DARK, .006); hs = [add(b, (x, .098 - .30 * x * x, .012)) for x in [-.115 + .23 * i / 16 for i in range(17)]]; loft([[add(p, (0, .013 * sg_(cos(a), .7) * k, .024 * sg_(sin(a), .7) * k)) for a in [2 * pi * j / 24 for j in range(24)]] for p, k in zip(hs, [.6, 1] + [1] * 13 + [1, .6])], 3, 3); [cbox(add(b, (e * .098, .080, .012)), (.046, .026, .046), 3, .009) for e in (-1, 1)]
    tube(helix([add(b, (-.12, .075, .03)), add(b, (-.165, .03, .06)), add(b, (-.175, -.08, .05)), add(b, (-.150, -.03, .0))], .008, 34), .0025, 3, 6)
# ---------------------------------------------------------------- coiled cord
def helix(p, r, turns, n=9):  # coiled cord along a path
    pts = spline(p, 12); N = turns * n; pp = resample(pts, [i / N for i in range(N + 1)]); o = []
    for i, c in enumerate(pp): d = norm(sub(pp[min(i + 1, N)], pp[max(i - 1, 0)])); a = norm(cross(d, (.3, .9, .1))); b = cross(d, a); w = 2 * pi * i / n; o.append(add(add(c, a, r * cos(w)), b, r * sin(w)))
    return o
# ---------------------------------------------------------------- seats
# ---------------------------------------------------------------- the pilots' seats: tan shell with straight edges, armrests folded up beside it, cushion with a cut-out for the column, headrest between two discs, pedestal on two rails
def placards(cx, i):  # on the back of a pilot's seat and on the pouch below it
    A = .20; V, N = (0, cos(A), sin(A)), (0, sin(A), -cos(A)); bk = lambda x, v, h: add(add((cx + x, .420, -13.560), V, v), N, h)
    text(44 + i, bk(-.105, .507, -.0690), 210, 73, 1.7, '#ecebe6', '#b3241c', (('SEAT MUST BE IN', 14, 12), ('FORWARD 10 INCHES OF TRAVEL', 37, 8.2), ('DURING TAKEOFF AND LANDING', 58, 8.2)), X, mul(V, -1)); text(48 + i, (cx - .076, .335 + .047, -13.405 + .0535 + .0047), 152, 24, 1.4, '#ecebe6', '#b3241c', (('LIFE VEST', 12, 13),), X, (0, -1, 0))
def pseat(cx, side, dz=0., obs=False):  # side: +1 the aisle is to the right; obs: seat of an observer, dz further back, its cushion without the cut-out
    o = (cx, 0, 0); at = lambda x, y, z: (cx + x, y, z + dz); A = .20; V, N = (0, cos(A), sin(A)), (0, sin(A), -cos(A)); b0 = (0, .420, -13.560)  # foot of the back: up along V, towards the pilot along N
    bk = lambda x, v, h: at(*add(add(add(b0, X, x), V, v), N, h)); sg = lambda v, e: abs(v) ** e * (1 if v > 0 else -1)
    # rails: a channel each, its front end bent outwards; stop holes
    for e in (-1, 1) if not obs else ():
        p = [at(e * .215, .012, z) for z in (-12.98, -13.4, -13.8, -14.12)] + [at(e * .222, .012, -14.19), at(e * .245, .012, -14.25), at(e * .285, .012, -14.285), at(e * .335, .012, -14.300)]; p = resample(spline(p, 8), [i / 60 for i in range(61)]); sweep(p, [(.024, -.012), (.024, .010), (.021, .013), (.010, .013), (.008, .003), (-.008, .003), (-.010, .013), (-.021, .013), (-.024, .010), (-.024, -.012)], 41, crease=.6); [disc(add(p[i], (e * .0, .0032, 0)), Y, .0045, .0006, 3, 8) for i in range(3, 48, 3)]
    for e in (-1, 1): cbox(at(e * .215, .045, -13.90), (.060, .050, .11), 19, .006); cbox(at(e * .215, .045, -13.56), (.060, .050, .11), 19, .006); obs and cbox(at(e * .215, .010, -13.73), (.050, .020, .62), 41, .003)
    # pedestal of riveted sheet, wider at the foot; frame under the cushion
    B = lambda k, y, z0, z1: [at(a, y, (z0 + z1) / 2 + b) for a, b in rrect(2 * k, z1 - z0, .012, 3)]
    loft([B(.215, .060, -13.95, -13.50), B(.215, .090, -13.95, -13.50), B(.190, .240, -13.93, -13.52), B(.190, .330, -13.93, -13.50), B(.235, .345, -13.98, -13.48), B(.235, .372, -13.98, -13.48)], SHELL, 3, crease=.6)
    for e in (-1, 1): [screw(at(e * (.2155 - .0255 * k), .095 + .145 * k, z), (e, .15, 0), .0035) for k in (.12, .92) for z in (-13.92, -13.84, -13.76, -13.68, -13.60, -13.53)]
    # cushion: height from the distance to its outline
    wd, zf, zb, cw, cd = .262, -14.085, -13.560, .066, .215; out = [(-wd, zb), (-wd, zf + .02), (-wd + .02, zf), *([(0, zf)] if obs else [(-cw - .03, zf), (-cw - .006, zf + .012), (-cw, zf + .035), (-cw, zf + cd - .06), (-cw + .025, zf + cd - .015), (0, zf + cd)])]; out = out + [(-a, b) for a, b in out[-2::-1]]
    def dist(x, z):
        r = 9
        for (a, b), (c, d) in zip(out, out[1:]): u, v = c - a, d - b; t = clamp(((x - a) * u + (z - b) * v) / (u * u + v * v)); r = min(r, hypot(x - a - u * t, z - b - v * t))
        return r
    def front(x): x = abs(x); return zf + (0 if obs or x > cw + .03 else .012 * (cw + .03 - x) / .024 if x > cw + .006 else lerp(.012, .035, (cw + .006 - x) / .006) if x > cw else cd - .060 + .045 * (cw - x) / .025 if x > cw - .025 else cd - .015 * x / (cw - .025) if 1 else 0) + (.02 * (x - wd + .02) / .02 if x > wd - .02 else 0)
    xs = [-wd + 1e-4, -wd + .004, -wd + .010, -wd + .02, -.215, -.185, -.155, -.130, -.112, -.100, -cw - .029, -cw - .018, -cw - .007, -cw - .003, -cw + .0005, -cw + .006, -cw + .014, -.036, -.020, -.008]; xs = xs + [0] + [-x for x in xs[::-1]]; ts = [0, .012, .03, .06, .10, .15, .22, .30, .39, .49, .60, .71, .82, .91, .97, 1]
    H = lambda x, z: .418 + .062 * sqrt(max(1 - (1 - min(dist(x, z) / .055, 1)) ** 2, 0)) + .020 * smooth(.10, .25, abs(x)) - .018 * smooth(-13.95, -13.62, z) + .010 * smooth(-13.98, -14.08, z) * 0
    G = [[(x, lerp(front(x), zb, t)) for x in xs] for t in ts]; loft([[at(x, .372, front(x) + .004) for x in xs], [at(x, .392, front(x)) for x in xs]] + [[at(x, H(x, z), z) for x, z in r] for r in G], FAB, open_=True, crease=-.2)
    for e in (-1, 1): loft([[at(e * wd * k, y if y else H(e * (wd - 1e-4), lerp(front(wd - 1e-4), zb, t)), lerp(front(wd - 1e-4), zb, t)) for t in ts] for k, y in ((.985, .366), (1.004, .378), (1.004, .405), (1, 0))], FAB, open_=True, crease=0)
    # upholstery of the back: tweed bolsters, sheepskin in the middle
    K = 36
    def pad(L0, L1, wid, front_, m, e=.5, rows=26, back=.02):
        rs = []; an = [2 * pi * (j + .5) / K for j in range(K)]
        for i in range(rows + 1):
            f = pi * (i / rows - .5) * .995; v = (L0 + L1) / 2 + (L1 - L0) / 2 * sg(sin(f), .55); k = max(cos(f), 0) ** .42; w = wid(v); r = []
            for a in an: x = w * sg(cos(a), e) * lerp(.92, 1, k); d = sg(sin(a), e); r.append(bk(x, v, .055 + (front_(x / w, v) * d if d > 0 else back * d) * k))
            rs.append(r)
        loft(rs, m, 3)
    wb = lambda v: interp([(0, .235), (.15, .240), (.40, .235), (.58, .215), (.70, .185)], v); fb = lambda x, v: .060 + .030 * abs(x) ** 3 + .022 * exp(-((v - .20) / .16) ** 2) * (1 - x * x) - .015 * smooth(.45, .7, v)
    pad(.02, .690, wb, fb, FAB); pad(.05, .680, lambda v: wb(v) * .80, lambda x, v: fb(x * .80, v) + .013, SKIN, .45)
    def hs(c, v): u = abs((v - .355) / .335) ** (1 / .55); k = max(1 - u * u, 0) ** .21; c = min(c / lerp(.92, 1, k), .999); return .055 + fb(c, v) * (1 - c ** 4) ** .25 * k  # height of the cover at the share c of its half width
    for e in (-1, 1):  # piping along the seams
        tube([bk(e * wb(v) * .86, v, hs(.86, v) + .0008) for v in [.05 + .60 * i / 30 for i in range(31)]], .0028, DARK, 8)
        for v0 in (.20, .46): tube([bk(e * c * wb(v0), v0, hs(c, v0) + .0002) for c in [.86 + .125 * i / 10 for i in range(11)]], .0018, DARK, 6)
    # shell: flat back, straight edges, slanted side plates with a row of rivets, dark bar along the top
    S = lambda v, w0, w1, d: [bk(x, v, h) for x, h in ((-w1, .050), (-w1 - .003, .046), (-w0 - .003, -d + .012), (-w0 + .010, -d), (w0 - .010, -d), (w0 + .003, -d + .012), (w1 + .003, .046), (w1, .050))]
    loft([S(-.050, .150, .226, .060), S(-.040, .170, .236, .066), S(.060, .222, .240, .072), S(.60, .222, .232, .060), S(.625, .220, .230, .058), S(.632, .214, .226, .054)], SHELL, 3, crease=.86)
    loft([[bk(a, v, -.008 + b) for a, b in rrect(w, .085, .010, 3)] for v, w in ((.630, .440), (.646, .440), (.651, .430))], DARK, 3, crease=.5); [screw(bk(x, .651, -.012), V, .0065) for x in (-.18, 0, .18)]
    for e in (-1, 1): [screw(bk(e * .2395, v, .036), (e, 0, .15), .0032) for v in [.02 + .575 * i / 17 for i in range(18)]]; tube([bk(e * .2385, .02, -.020), bk(e * (.2385 + .008), .02, -.020)], .024, SHELL, 28); tube([bk(e * .246, .02, -.020), bk(e * .2475, .02, -.020)], .015, 19, 20)
    # placard and pouch for the life vest behind
    emit('mesh cabin'); loft([[bk(a, .47 + b, h) for a, b in rrect(w, l, .012, 4)] for h, w, l in ((-.0665, .22, .080), (-.0682, .22, .080), (-.0686, .216, .076))], 45, 2)
    pc = lambda x, v, h: at(x, .335 + v, -13.405 + h + .10 * v); loft([[pc(x * w, v, d * (.4 + .6 * (1 if s > 0 else 0)) * s) for x, s in [(sg(cos(a), .5), sg(sin(a), .6)) for a in [2 * pi * (j + .5) / 32 for j in range(32)]]] for v, w, d in ((-.150, .11, .012), (-.140, .165, .030), (-.09, .190, .050), (.0, .190, .052), (.07, .185, .034), (.085, .180, .012))], FAB, 3); cbox(pc(0, .035, .050), (.16, .026, .004), 45, .0015); cbox(pc(0, .098, .02), (.060, .05, .006), 19, .002)
    # headrest: leather roll with a window at its back, on a tan disc at each side
    hc = (0, .800, .028); pr = [(.060, .000), (.052, .040), (.028, .068), (-.010, .078), (-.048, .066), (-.072, .036), (-.080, -.006), (-.076, -.060), (-.050, -.082), (-.010, -.072), (.030, -.058), (.054, -.034)]; q = spline([(a, b, 0) for a, b in pr], 4, True)
    hole = lambda a, b: a < -.025 and -.052 < b < .030  # the window in its back is a recess: the points of the section there lie 6 cm deeper
    loft([[bk(x, hc[1] + b * k, hc[2] + .012 + (max(a * k, -.012) if w and hole(a, b) else a * k)) for a, b, _ in q] for x, k, w in [(-.172, .55, 0), (-.170, .80, 0), (-.162, .93, 0), (-.146, 1.0, 0), (-.112, 1.02, 0), (-.104, 1.02, 0), (-.101, 1.02, 1), (0, 1.02, 1), (.101, 1.02, 1), (.104, 1.02, 0), (.112, 1.02, 0), (.146, 1.0, 0), (.162, .93, 0), (.170, .80, 0), (.172, .55, 0)]], SHIELD, 3, crease=.35)
    for x in (-.146, .146): tube([bk(x, hc[1] + b * 1.012, hc[2] + .012 + a * 1.012) for a, b, _ in q + q[:1]], .0022, 3, 8, 0)
    for e in (-1, 1):
        d_ = [(.050 * cos(a), .050 * sin(a)) for a in [pi * i / 20 for i in range(21)]]; O = [(a, .045 + b) for a, b in d_] + [(-.026, -.140), (.026, -.140)]; O = O[::1]; loft([[bk(e * x, hc[1] + b * k + (1 - k) * -.02, hc[2] - .018 + a * k) for a, b in O] for x, k in ((.174, .9), (.174, .98), (.178, 1), (.198, 1), (.204, .97), (.206, .9))], SHELL, 3, crease=.4)
    # armrests folded up beside the back
    for e in (-1, 1):
        rs = []
        for v, w, h in ((.090, .012, .016), (.095, .026, .030), (.110, .034, .040), (.20, .037, .046), (.36, .037, .046), (.50, .036, .044), (.565, .033, .038), (.580, .024, .028), (.584, .010, .012)): rs.append([bk(e * .286 + w * sg(cos(a), .55), v, .036 + h * sg(sin(a), .55)) for a in [2 * pi * (k + .5) / 32 for k in range(32)]])
        loft(rs, SHIELD, 3); cbox(bk(e * .262, .105, .0), (.022, .16, .070), SHELL, .010, (X, V, N)); disc(bk(e * .286, .583, .036), V, .013, .003, 41, 24)
    # box with switches and hand wheels at the front corner towards the aisle, wheel for the lumbar support
    x = side * .268; cbox(at(x, .330, -13.955), (.052, .095, .105), 3, .008); cbox(at(x + side * .027, .345, -13.955), (.004, .040, .030), 45, .002); cbox(at(x, .380, -13.93), (.040, .016, .06), 3, .004)
    for y, z, r_ in ((.275, -13.80, .036), (.285, -13.665, .030)) if not obs else ():
        c = at(side * .238, y, z); ax = (side, 0, 0); tube([add(c, ax, h) for h in (0, .012, .014, .032, .036)], [.010, .010, r_ * .95, r_, r_ * .9], 3, 28); [cbox(add(add(c, ax, .024), (0, r_ * cos(a), r_ * sin(a))), (.017, .010, .010), 3, .003, frame((X, a))) for a in [2 * pi * i / 7 for i in range(7)]]
    for i, z in enumerate((-13.60, -13.55)): tube([at(side * .238, .33, z), at(side * .262, .335, z), at(side * .278, .352, z - .004), at(side * .284, .378, z - .006)], [.005, .005, .006, .008], 18 if i else 3, 14)
    # belts: shoulder straps down the back, lap belts hanging at the sides, buckle on the cushion
    bw = .042; belt = [(bw / 2, 0), (bw / 2 - .001, .0015), (-bw / 2 + .001, .0015), (-bw / 2, 0), (-bw / 2 + .001, -.0015), (bw / 2 - .001, -.0015)]; fr = lambda x, v: .055 + fb(x / wb(v), v) + .017
    for e in (-1, 1):
        p = [bk(e * .070, v, h) for v, h in ((.655, -.010), (.690, .020), (.696, .060))] + [bk(e * lerp(.070, .050, (.66 - v) / .5), v, fr(e * .06, v) - .020 * smooth(.60, .68, v)) for v in (.660, .62, .56, .48, .40, .32, .25, .19)]; pp = resample(spline(p, 6), [i / 50 for i in range(51)]); up = []
        for i, a in enumerate(pp): d = norm(sub(pp[min(i + 1, 50)], pp[max(i - 1, 0)])); u = cross(X, d); up.append(u if dot(u, (0, .5, -1)) > 0 else mul(u, -1))
        sweep(pp, belt, DARK, up=up); i = 26; d = norm(sub(pp[i + 1], pp[i - 1])); cbox(add(pp[i], up[i], .003), (.054, .040, .008), 41, .003, (X, norm(mul(d, -1)), up[i])); cbox(add(pp[i], up[i], .0070), (.040, .012, .003), 3, .001, (X, norm(mul(d, -1)), up[i]))
        a = pp[-1]; cbox(add(a, up[-1], .003), (.036, .060, .006), 41, .002, (X, norm(mul(d, -1)), up[-1]))
        z0 = -13.70; lp = [at(e * .250, .385, z0), at(e * .272, .440, z0 - .01), at(e * .266, .496, z0 - .02), at(e * .20, H(.20, z0) + .006, z0 - .035), at(e * .12, H(.12, z0) + .004, z0 - .05), at(e * .045, H(.05, z0) + .006, z0 - .055)]; pp = resample(spline(lp, 8), [i / 30 for i in range(31)]); up = []
        for i in range(31): d = norm(sub(pp[min(i + 1, 30)], pp[max(i - 1, 0)])); u = norm(cross(cross(d, norm((e * (1 - smooth(4, 14, i)), smooth(2, 12, i) + .01, 0))), d)); up.append(u)
        sweep(pp, belt, DARK, up=up)
    c = at(0, H(.03, -13.755) + .016, -13.755); tube([add(c, (0, y, 0)) for y in (-.012, -.010, .004, .008, .010)], [.028, .031, .031, .028, .022], 41, 36); tube([add(c, (0, y, 0)) for y in (.009, .015, .017)], [.021, .020, .016], 3, 32); cbox(add(c, (0, .018, 0)), (.034, .005, .007), 18, .002)
def seats():
    emit('mark'); pseat(PX, -1); emit('again 0 0 0 1'); emit('mark'); pseat(0, 1, 1.08, True); emit('again -.86 0 .08 0')
    for i, cx in enumerate((-PX, PX)): placards(cx, i)
# ---------------------------------------------------------------- standby compass on the middle post, handles at the posts
def compass():  # brown pod between the panel overhead and the middle post, card of deviations under it
    f = lambda w0, w1, h, y, z, n=.45: [(lerp(w1, w0, (b + 1) / 2) * a, y + h * b, z) for a, b in [(sg_(cos(v), n), sg_(sin(v), n)) for v in [2 * pi * (k + .5) / 48 for k in range(48)]]]; y = 1.332
    loft([f(.118, .080, .056, y + .012, -14.560), f(.110, .074, .053, y + .006, -14.500), f(.098, .066, .048, y, -14.462), f(.092, .062, .045, y, -14.4545), f(.086, .057, .041, y, -14.4525), f(.050, .044, .029, y, -14.4525), f(.047, .041, .027, y, -14.4560)], PAN, crease=.35)
    q = [(-.040, y - .024, -14.4562), (.040, y - .024, -14.4562), (.040, y + .024, -14.4562), (-.040, y + .024, -14.4562)]; emit('quaduv %s 23 .625 .875 .75 .875 .75 .8125 .625 .8125' % ' '.join(P(p) for p in q)); [screw((x, y + d, -14.4522), Z, .0032) for x, d in ((-.068, .020), (.068, .020), (-.052, -.032), (.052, -.032))]
    p = POST[0]; g = lambda a, d: add(add(mix(p['lo'], p['hi'], .66), p['c'], a), p['d'], d); R = (p['c'], p['d'], p['n']); cbox(add(g(0, 0), p['n'], .0035), (.030, .042, .002), 41, .0008, R, n=1)
# ----------------------------------------------------------------
def write(path):
    TX[:] = [2248]; emit('mesh cabin'); parts(); mesh('cabin'); L = open(path, encoding='utf8').read().split('\n'); a, b = (next(i for i, l in enumerate(L) if l.startswith(m)) for m in ('# deck begin', '# deck end')); L[a + 1:b] = OUT; i = next(k for k, l in enumerate(L) if l.startswith('pane ')); L[i:i + 3] = ['pane ' + ' '.join(P(p) for p in w) for w in W]; open(path, 'w', encoding='utf8').write('\n'.join(L)); print(len(OUT), 'lines', sum(map(len, OUT)), 'characters')
def parts():
    swatch(); lining(); both(shell); middle(); rear(); both(roof); overhead(); glare(); both(wall); both(feet); both(column); stand(); both(fittings); seats(); compass()
if __name__ == '__main__': write(sys.argv[1])
