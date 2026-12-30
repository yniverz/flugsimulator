# Shared by outside_a320.py, outside_b748.py and outside_c172.py: engines, landing gear and small parts of the outside as lines for [shape].
# The scripts write only between the lines "# outside NAME" and "# outside NAME end" of the plane file; everything else in it is edited by hand and stays.
# x right, y up, z to the back, metres. In a block between both and end the points count for the right side, those of a shape with at= are not mirrored around that point.
import math, sys
import numpy as np
TAU = 6.283185307
OUT = {}; CUR = []

def block(name): global CUR; CUR = OUT.setdefault(name, [])
def note(s): CUR.append('# ' + s)
def num(v, d=4):
    s = ('%.*f' % (d, v)).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s.replace('0.', '.', 1) if s.startswith('0.') else s.replace('-0.', '-.', 1) if s.startswith('-0.') else s
def opts(o): return ''.join(' %s=%s' % (k, ','.join(num(x) for x in v) if isinstance(v, (tuple, list, np.ndarray)) else v if isinstance(v, str) else num(v)) for k, v in o.items() if v is not None)
def put(head, rows=(), d=4, **o): CUR.append(head + opts(o)); CUR.extend('  ' + ' '.join(num(x, d) for x in np.ravel(r)) for r in rows)
def part(n): CUR.append('part ' + n)
def raw(*l): CUR.extend(l)
def write(path):
    s = open(path, encoding='utf8').read()
    for n, l in OUT.items():
        a, b = '# outside %s\n' % n, '# outside %s end\n' % n
        if s.count(a) != 1 or s.count(b) != 1: sys.exit('%s: the lines "%s" and "%s" are missing' % (path, a.strip(), b.strip()))
        s = s[:s.index(a) + len(a)] + '\n'.join(l) + '\n' + s[s.index(b):]
    open(path, 'w', encoding='utf8').write(s)

def table(path, head, w=None):  # the rows below a line of the plane file, for instance those of `wing W`
    L = open(path, encoding='utf8').read().split('\n'); i = next(i for i, l in enumerate(L) if l.startswith(head)); o = []
    for l in L[i+1:]:
        if not l.startswith(' '): break
        o.append([float(x) for x in l.split()])
    return o
class Wing:  # a surface of `wing NAME`: the same sums as in the game
    def __init__(self, path, name): self.K = table(path, 'wing ' + name)
    def at(self, x):  # height, front edge, chord, thickness, camber, twist
        for a, b in zip(self.K, self.K[1:]):
            if x <= b[0]: break
        t = (x - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * t for i in range(1, 7)]
    def y(self, x, s, side):
        y, _, c, th, m, tw = self.at(x); s = min(max(s, 0), 1); cam = m / .16 * (.8 * s - s * s) if s < .4 else m / .36 * (.2 + .8 * s - s * s)
        return y + (cam + side * 5 * th * (.2969 * s ** .5 - .126 * s - .3516 * s * s + .2843 * s ** 3 - .1036 * s ** 4) - (s - .25) * tw * TAU / 360) * c
    def under(self, x, z): _, z0, c, *_ = self.at(x); return self.y(x, (z - z0) / c, -1)
    def z(self, x, s): _, z0, c, *_ = self.at(x); return z0 + c * s
class Hull:  # lower half of a `hull`, linear between the rows
    def __init__(self, path, name): self.K = np.array([r[:5] for r in table(path, 'hull ' + name)])
    def row(self, z): return [float(np.interp(z, self.K[:, 0], self.K[:, i])) for i in range(1, 5)]
    def top(self, z): return self.row(z)[1]
    def under(self, x, z): w, _, b, m = self.row(z); return m - (m - b) * math.sqrt(max(0, 1 - (x / w) ** 2))
    def side(self, y, z): w, _, b, m = self.row(z); return w * math.sqrt(max(0, 1 - ((m - y) / (m - b)) ** 2))
def bulge(z0, z1, cy, rx, ry, p, e):  # lower side of a `bulge`
    def f(x, z): r = math.sin(math.pi * min(max((z - z0) / (z1 - z0), .001), .999)) ** p; c = min(abs(x) / (rx * r), 1) ** (1 / e); return cy - .02 - math.sqrt(1 - c * c) ** e * ry * r
    return f
# ---------------------------------------------------------------- basic shapes
def lathe(mat, rows, seg=48, d=4, **o): put('lathe %s' % mat, rows, d, seg=seg, **o)
def loft(mat, rings, caps=0, crease=None, d=4, **o): put('loft %s' % mat, rings, d, caps=caps or None, crease=crease, **o)
def tube(mat, pts, seg=10, caps=None, step=.22, **o):  # long pieces get rings in between: the light of the sky is worked out at the corners, and the ends often stand inside something else
    q = [np.array(p, float) for p in pts]; pts = [q[0]]
    for a, b in zip(q, q[1:]): n = max(1, math.ceil(np.linalg.norm((b - a)[:3]) / step - .3)) if max(a[3], b[3]) > .015 else 1; pts += [a + (b - a) * k / n for k in range(1, n + 1)]
    put('tube %s' % mat, pts, seg=seg, caps=caps, **o)
def norm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def frame(d, up):
    d = norm(d); s = np.cross(d, up); s = norm(s) if np.linalg.norm(s) > 1e-6 else norm(np.cross(d, (1, 0, 0.1))); return d, s, np.cross(s, d)
def bar(mat, a, b, wa, ta, wb=None, tb=None, up=(0, 1, 0), ch=.25, **o):  # flat link with chamfered edges: w across, t along `up`
    wb, tb = wb or wa, tb or ta; a, b = np.array(a, float), np.array(b, float); _, s, u = frame(b - a, np.array(up, float)); R = []
    n = max(2, math.ceil(np.linalg.norm(b - a) / .16)) if np.linalg.norm(b - a) > .2 else 1
    for k in range(n + 1):
        p, w, t = a + (b - a) * k / n, wa + (wb - wa) * k / n, ta + (tb - ta) * k / n; c = min(w, t) * ch; R.append([p + s * x + u * y for x, y in ((w/2, t/2-c), (w/2-c, t/2), (c-w/2, t/2), (-w/2, t/2-c), (-w/2, c-t/2), (c-w/2, -t/2), (w/2-c, -t/2), (w/2, c-t/2))])
    loft(mat, R, caps=3, crease=.8, **o)
def curve(P, n=4):  # smooth curve through points (x y z r)
    P = np.array(P, float); o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for k in range(n): t = k / n; o.append(.5 * (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-3*c+d-a)*t**3))
    return o + [P[-1]]
def hose(P, r=.011, mat=83, seg=6, n=4): tube(mat, [(*p, r) for p in curve(P, n)], seg)
def rounded(w, h, r, n=3):  # outline of a plate, anticlockwise
    o = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1): a = (k + i / n) * TAU / 4; o.append((sx * (w/2 - r) + r * math.cos(a), sy * (h/2 - r) + r * math.sin(a)))
    return o
def plate(mat, inner, outline, at, u, v, t, bevel=.006, **o):  # sheet with thickness: `mat` outside and edge, `inner` on the side of -(u x v)
    u, v = norm(u), norm(v); n = np.cross(u, v); at = np.array(at, float); q = np.array(outline, float); c = q.mean(0)
    def ring(k, z, f=1): e = q - c; l = np.linalg.norm(e, axis=1)[:, None]; e = c + e * (1 - k / l) * f; return [at + u * x + v * y + n * z for x, y in e]
    loft(mat, [ring(0, -t), ring(0, -bevel), ring(bevel, 0), ring(bevel, 0, .75), ring(bevel, 0, .4)], caps=2, crease=.8, **o); loft(inner, [ring(0, -t), ring(bevel, -t - bevel * .5)], caps=2, crease=.8, **o)

# ---------------------------------------------------------------- engines
def blade(sec, n=4, le=.0012):
    """rings of a fan blade around the z axis. sec: radius, chord, angle of the chord to the axis, camber angle, thickness, z of the middle, turned by (degrees); the back edge has the larger angle"""
    R = []
    for r, c, st, cam, t, z0, lean in sec:
        st *= TAU / 360; h = c * math.tan(cam * TAU / 360 / 4) / 2; S = [-.5] + [-.43 + .93 * k / n for k in range(n)] + [.5]; up, lo = [], []  # even steps: a triangle the game has to cut finer would spoil the bright front edge
        for s in S:
            th = max(t / 2 * (1 - abs(2 * s) ** 2.4), le) * (.5 if abs(s) == .5 else 1); m = h * (1 - 4 * s * s)
            for side, dst in ((1, up), (-1, lo)): a, b = s * c, m + side * th; dst.append((a * math.cos(st) - b * math.sin(st) + z0, a * math.sin(st) + b * math.cos(st)))
        ring = up + lo[::-1]; o = []
        for z, y in ring: w = y / r + lean * TAU / 360; o.append((r * math.cos(w), r * math.sin(w), z))
        R.append(o)
    return R
def vanes(mat, n, r0, r1, z0, z1, w0, w1, t, at, first=0, rows=2):  # fixed vanes: from z0 to z1, front edge at angle w0, back edge at w1 (degrees)
    R = []
    for k in range(rows):
        r = r0 + (r1 - r0) * k / (rows - 1); m = .62; zc, wc = z0 + (z1 - z0) * .4, (w0 + (w1 - w0) * m) * TAU / 360; a, b = w0 * TAU / 360, w1 * TAU / 360; e = t / 2 / r
        R.append([(r * math.cos(w), r * math.sin(w), z) for w, z in ((a, z0), (wc + e, zc), (b, z1), (wc - e, zc))])
    loft(mat, R, crease=.75, at=at, around=(n, first))
def ell(z0, r0, a, b, f, t, back=False):  # quarter of an ellipse: front point (z0, r0), half length a, height b; f(t) spreads the points
    return [(z0 + a * (1 - math.cos(q)), r0 + b * math.sin(q)) for q in (f(x) for x in t)]
def smooth(rows, step):  # rows z r: monotone curve through them, one ring every `step` metres
    q = np.array(rows, float); z, r = q[:, 0], q[:, 1]; h = np.diff(z); s = np.diff(r) / h; m = np.zeros(len(z)); m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(z) - 1): m[i] = 0 if s[i-1] * s[i] <= 0 else 2 * s[i-1] * s[i] / (s[i-1] + s[i])
    o = []
    for i in range(len(h)):
        n = max(1, round(h[i] / step))
        for k in range(n): t = k / n; o.append((z[i] + h[i] * t, (2*t**3-3*t*t+1)*r[i] + (t**3-2*t*t+t)*h[i]*m[i] + (3*t*t-2*t**3)*r[i+1] + (t**3-t*t)*h[i]*m[i+1]))
    return o + [(z[-1], r[-1])]
def strake(mat, at, clock, r, z0, z1, h, t=.02):  # chine on a cowl; r(z): radius of the cowl, clock: degrees from the x axis
    w = clock * TAU / 360; e = np.array((math.cos(w), math.sin(w), 0)); s = np.array((-math.sin(w), math.cos(w), 0)); R = []
    for k, (q, g) in enumerate(((0, .02), (.22, .55), (.5, 1), (.78, 1), (.96, .72), (1, .3))): z = z0 + (z1 - z0) * q; b = r(z) - .012; H = .012 + h * g; T = t * (1 if 0 < k < 5 else .3); R.append([np.array(at) + e * d + s * x + np.array((0, 0, z)) for d, x in ((b, T), (b + H * .6, T * .55), (b + H, 0), (b + H * .6, -T * .55), (b, -T))])
    loft(mat, R, caps=3, crease=.6)
def rail(z, w, top, bot, n=16, e=.55):  # section of a pylon: superellipse
    o = []; m, h = (top + bot) / 2, (top - bot) / 2
    for k in range(n): a = TAU * (k + .5) / n; c, s = math.cos(a), math.sin(a); o.append((math.copysign(abs(c) ** e, c) * w, m + math.copysign(abs(s) ** e, s) * h, z))
    return o

def track(w, x, z0, z1, wd, h, mat=31, n=13):  # fairing of a flap track: grows out of the lower side of wing w and ends behind it
    te = w.z(x, .97); R = []; f = lambda t: (1 - (1 - min(t / .42, 1)) ** 2.2) ** .5 if t < .42 else 1 - ((t - .42) / .58) ** 1.9
    for k in range(n):
        t = (k / (n - 1)) ** 1.25; z = z0 + (z1 - z0) * t; g = max(f(t), .03); u = w.under(x, min(z, te)); over = max(z - te, 0)
        R.append([(x + a, y, z) for a, y, _ in rail(z, wd * g, u + h * .3 - over * .20, u - h * g - over * .03, 14, .75)])
    loft(mat, R, caps=3, crease=.5)
def shell(x0, x1, z0, z1, low, y1, ribs, xt=None, mat=81):  # wheel well: walls from the skin (low) to the roof y1, open below; xt: where the outer wall ends above
    T = lambda x: x if xt is None or x < x1 else xt; q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        if a == c == 0: continue
        n = 5; e = [(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n + 1)]; loft(mat, [[(x, low(x, z), z) for x, z in e], [(x0 + (x - x0) * ((T(x1) - x0) / (x1 - x0)), y1, z) for x, z in e]], open=1)
    xt = T(x1); put('quad %s' % mat, [(x0, y1, z0), (xt, y1, z0), (xt, y1, z1), (x0, y1, z1)])
    for k in range(1, ribs + 1): z = z0 + (z1 - z0) * k / (ribs + 1); bar(mat, (x0, y1 - .03, z), (xt, y1 - .03, z), .03, .06); bar(mat, (xt - .02, y1, z), (x1 - .02, low(x1, z) + .06, z), .03, .04, up=(1, 0, 0))

# ---------------------------------------------------------------- landing gear
def wheel(c, R, w, rim, side, seg=36, bolts=10, dish=.35):
    """tyre 79 with round shoulders and hub 78 with rim, dish and nuts. c: middle, R: radius, w: width, rim: radius of the rim, side: +1 the open face looks to +x (mirrored on the left)"""
    h = w / 2; H = R - rim; T = [(.80, .00), (.96, .14), (1.0, .36), (.97, .60), (.86, .83), (.64, .952), (.26, 1)]; T = [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]]
    lathe(79, [(x * h, rim + H * y) for x, y in T], seg, at=c, axis='x', crease=.3)
    b = h * .80; d = b - w * dish; f = rim * 1.05
    D = [(b - .30 * h, rim * .90), (b - .06 * h, rim * .94), (b, rim * .985), (b + .035 * h, f), (b - .02 * h, f + .004)][::-1] + [(b - .34 * h, rim * .87), (d + .03 * h, rim * .80), (d, rim * .72), (d + .05 * h, rim * .46), (d + .08 * h, rim * .40), (d + .55 * h, rim * .30), (d + .62 * h, rim * .25), (d + .62 * h, rim * .15), (d + .54 * h, rim * .13), (d + .54 * h, .001)]
    lathe(78, [(x * side, r) for x, r in D], 28, at=c, axis='x', crease=.55)
    lathe(78, [(x * side, r) for x, r in ((-b + .02 * h, f + .004), (-b - .035 * h, f), (-b, rim * .985), (-b + .06 * h, rim * .93), (d, rim * .90))], 28, at=c, axis='x', crease=.55)
    n = rim * .036; z = d + .05 * h; tube(85, [(0, rim * .545, z * side, n), (0, rim * .545, (z + n * 2.2) * side, n)], 6, at=c, axis='x', around=bolts)
def brake(x0, x1, y, z, r, side, pist=8, stack=.55):  # heat pack in the wheel and the housing with its pistons, from the strut (x0) into the wheel (x1)
    m = x0 + (x1 - x0) * (1 - stack); c = (0, y, z)
    def disc(mat, rows): put('lathe %s' % mat, [(a - x0, b) for a, b in rows], seg=22, at=(x0, y, z), axis='x', crease=.5)
    e = (x1 - x0) * .10; disc(85, [(x0 + e, r * .45), (x0 + e, r * .88), (x0 + e * 1.6, r * .94), (m - e, r * .94), (m - e, r * .5)])
    L = [(m - e, r * .4)]; k = 2
    for i in range(k): a, b = m - e + (x1 - m + e) * (i + .12) / k, m - e + (x1 - m + e) * (i + .88) / k; L += [(a, r * .9), (a + .002, r), (b - .002, r), (b, r * .9)]
    disc(86, L + [(x1, r * .4)]); q = r * .085; put('tube 85', [(0, r * .70, 0, q), (0, r * .70, e * 1.2 + .004, q)], seg=8, at=(x0 - e * .3, y, z), axis='x', around=pist)
def scissors(a, k, b, w, t, mat=82):  # torque links: two forks from the lugs a (above) and b (below) to the joint k
    a, k, b = (np.array(p, float) for p in (a, k, b)); X = np.array((1., 0, 0))
    for p in (a, b):
        up = np.cross(X, k - p)
        for s in (-1, 1): bar(mat, p + X * s * w, k + X * s * w * .22, t * 1.1, t * 1.7, t * .9, t * 1.1, up=up)
        bar(mat, p + (k - p) * .42 - X * w * .62, p + (k - p) * .42 + X * w * .62, t * .8, t * .9, up=up); tube(82, [(*(p - X * w * 1.25), t * .75), (*(p + X * w * 1.25), t * .75)], 8)
    tube(85, [(*(k - X * w * .5), t * .7), (*(k + X * w * .5), t * .7)], 8)
def lamp(c, r, tilt=0, l=.09):  # housing and lens, looking forward
    lathe(82, [(l, r * .25), (l * .8, r * .62), (l * .3, r * .95), (0, r * 1.06), (-.012, r * 1.06), (-.012, r * .95), (.002, r * .93)], 20, at=c, crease=.6); lathe(14, [(-.002, r * .94), (-.010, r * .7), (-.013, .001)], 20, at=c)
def pipe(mat, inside, P, r, t=.004, seg=20, deep=.16, n=5):  # bent pipe with an open end: outside, rim and the inside as far as one can look into it
    C = np.array(curve(P, n)); D = np.gradient(C, axis=0); u = np.array((0, 0, 1.)); F = []
    for d in D: d = norm(d); s = norm(np.cross(d, u)); F.append((s, np.cross(s, d)))
    ring = lambda i, q, back=0: [C[i] - norm(D[i]) * back + (F[i][0] * math.cos(a) + F[i][1] * math.sin(a)) * q for a in (TAU * k / seg for k in range(seg))]
    loft(mat, [ring(i, r) for i in range(len(C))] + [ring(-1, r - t)], crease=.6); L = [ring(-1, r - t)]; far = 0; i = len(C) - 1
    while i > 0 and far < deep: far += np.linalg.norm(C[i] - C[i-1]); i -= 1; L.append(ring(i, r - t))
    loft(inside, L, caps=2)

# ---------------------------------------------------------------- lettering: strokes of simple capitals, height 1
GLY = dict(A=([(0, 0), (.36, 1), (.72, 0)], [(.14, .32), (.58, .32)]), I=([(0, 0), (0, 1)],), R=([(0, 0), (0, 1), (.42, 1), (.58, .88), (.58, .64), (.42, .50), (0, .50)], [(.36, .50), (.60, 0)]), B=([(0, 0), (0, 1), (.40, 1), (.55, .89), (.55, .65), (.42, .53), (0, .53)], [(.42, .53), (.60, .40), (.60, .12), (.45, 0), (0, 0)]),
  U=([(0, 1), (0, .20), (.14, 0), (.46, 0), (.60, .20), (.60, 1)],), S=([(.58, .86), (.44, 1), (.14, 1), (0, .86), (0, .66), (.12, .54), (.46, .46), (.58, .34), (.58, .14), (.44, 0), (.14, 0), (0, .14)],))
GLY.update({'3': ([(0, .86), (.14, 1), (.42, 1), (.55, .86), (.55, .66), (.42, .53), (.20, .53)], [(.42, .53), (.57, .40), (.57, .14), (.43, 0), (.14, 0), (0, .14)]), '2': ([(0, .84), (.14, 1), (.42, 1), (.56, .86), (.56, .66), (0, 0), (.58, 0)],), '0': ([(.14, 0), (0, .16), (0, .84), (.14, 1), (.42, 1), (.56, .84), (.56, .16), (.42, 0), (.14, 0)],)})
GLY.update(C=([(.58, .84), (.44, 1), (.14, 1), (0, .84), (0, .16), (.14, 0), (.44, 0), (.58, .16)],), D=([(0, 0), (0, 1), (.38, 1), (.58, .80), (.58, .20), (.38, 0), (0, 0)],), E=([(.55, 1), (0, 1), (0, 0), (.55, 0)], [(0, .53), (.45, .53)]), F=([(.55, 1), (0, 1), (0, 0)], [(0, .53), (.45, .53)]), G=([(.58, .84), (.44, 1), (.14, 1), (0, .84), (0, .16), (.14, 0), (.44, 0), (.58, .16), (.58, .48), (.34, .48)],), H=([(0, 0), (0, 1)], [(.58, 0), (.58, 1)], [(0, .53), (.58, .53)]), K=([(0, 0), (0, 1)], [(.56, 1), (0, .40)], [(.20, .60), (.58, 0)]), L=([(0, 1), (0, 0), (.50, 0)],), M=([(0, 0), (0, 1), (.36, .30), (.72, 1), (.72, 0)],), N=([(0, 0), (0, 1), (.58, 0), (.58, 1)],), O=GLY['0'], T=([(0, 1), (.60, 1)], [(.30, 1), (.30, 0)]), V=([(0, 1), (.32, 0), (.64, 1)],), W=([(0, 1), (.20, 0), (.42, .8), (.64, 0), (.84, 1)],), Y=([(0, 1), (.30, .48), (.60, 1)], [(.30, .48), (.30, 0)]), P=([(0, 0), (0, 1), (.42, 1), (.58, .88), (.58, .60), (.42, .47), (0, .47)],), Z=([(0, 1), (.56, 1), (0, 0), (.56, 0)],))
WD = dict(A=.72, I=.0, R=.60, B=.60, U=.60, S=.58); WD.update({'3': .57, '2': .58, '0': .56, '-': .40}); GLY.update({'X': ([(0, 0), (.58, 1)], [(0, 1), (.58, 0)]), '-': ([(0, .5), (.40, .5)],)})
WD.update(C=.58, D=.58, E=.55, F=.55, G=.58, H=.58, K=.58, L=.50, M=.72, N=.58, O=.56, T=.60, V=.64, W=.84, Y=.60, P=.58, Z=.56)
GLY.update({'4': ([(.44, 0), (.44, 1), (0, .28), (.60, .28)],), '7': ([(0, 1), (.56, 1), (.18, 0)],), '8': ([(.14, .53), (0, .66), (0, .86), (.14, 1), (.42, 1), (.56, .86), (.56, .66), (.42, .53), (.14, .53), (0, .40), (0, .14), (.14, 0), (.42, 0), (.56, .14), (.56, .40), (.42, .53)],)}); WD.update({'4': .60, '7': .56, '8': .56})
def lettering(line, S, t, u, v, h, w, mat=3, d=1, mid=True):  # line of text drawn with line(surface, points, width, material, closed): middle (or front edge) u, middle v; d: +1 runs along u, -1 against it
    adv = lambda c: .34 if c == ' ' else WD.get(c, .60) + .26
    tot = sum(adv(c) for c in t) * h - .26 * h; p = -tot / 2 if mid else 0
    for c in t:
        for st in () if c == ' ' else GLY[c]: line(S, [(u + d * (p + a * h), v + (b - .5) * h) for a, b in st], w, mat, closed=False)
        p += adv(c) * h
