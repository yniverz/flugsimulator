"""Helpers of the scripts that write plane files (shape_bu131.py, shape_me262.py): hulls with real cockpit openings, bezels, panels.
Axes as in the plane files: x right, y up, z back, metres. Every function returns or collects lines of text."""
import math

def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a, b): return max(a, min(b, x))
def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.'); return '0' if s in ('-0', '') else s
def nums(*v): return ' '.join(f(x) for x in v)
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def mul(a, k): return tuple(x * k for x in a)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(sum(x * x for x in a)) or 1; return mul(a, 1 / l)
def mix(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))

def smooth_table(rows, z):
    """Monotone cubic interpolation through rows that begin with z (the same rule as curve=cubic in the game)."""
    n = len(rows); i = 0
    while i < n - 2 and z > rows[i + 1][0]: i += 1
    b, c = rows[i], rows[i + 1]; a = rows[max(i - 1, 0)]; d = rows[min(i + 2, n - 1)]
    h = c[0] - b[0]; t = clamp((z - b[0]) / h, 0, 1); out = []
    hm = lambda p, q: 0 if p * q <= 0 else 2 * p * q / (p + q)
    for k in range(1, len(b)):
        s = (c[k] - b[k]) / h
        m0 = hm((b[k] - a[k]) / (b[0] - a[0]), s) if i else s
        m1 = hm(s, (d[k] - c[k]) / (d[0] - c[0])) if i < n - 2 else s
        out.append((2 * t**3 - 3 * t**2 + 1) * b[k] + (t**3 - 2 * t**2 + t) * h * m0 + (3 * t**2 - 2 * t**3) * c[k] + (t**3 - t**2) * h * m1)
    return out

class Opening:
    """Cockpit cut out of the top of a hull: z from, to, half width, how square it is."""
    def __init__(self, z0, z1, w, e=3.5): self.z0, self.z1, self.w, self.e = z0, z1, w, e
    def half(self, z):
        u = abs((z - (self.z0 + self.z1) / 2) / ((self.z1 - self.z0) / 2))
        return self.w * (1 - u ** self.e) ** (1 / self.e) if u < 1 else 0
    def stations(self):
        c, h = (self.z0 + self.z1) / 2, (self.z1 - self.z0) / 2
        return [c + h * u for u in (-1, -.997, -.985, -.95, -.88, -.76, -.6, -.4, -.2, 0, .2, .4, .6, .76, .88, .95, .985, .997, 1)]

class Hull:
    """Rows: z, half width, top, bottom, height of the widest point, exponent above, exponent below."""
    def __init__(self, rows, openings=(), seg=44): self.rows, self.op, self.seg = rows, list(openings), seg
    def at(self, z): return smooth_table(self.rows, z)
    def point(self, z, phi, grow=0.0):
        w, t, b, m, et, eb = self.at(z); s, c = math.sin(phi), math.cos(phi); e = 2 / (et if c > 0 else eb)
        x = math.copysign(abs(s) ** e, s) * (w + grow); y = m + math.copysign(abs(c) ** e, c) * ((t - m if c > 0 else m - b) + grow); return (x, y, z)
    def edge(self, z):
        w = max([o.half(z) for o in self.op] or [0])
        if w <= 0: return 0.0
        lo, hi = 0.0, math.pi / 2
        for _ in range(40):
            m = (lo + hi) / 2
            if self.point(z, m)[0] < w: lo = m
            else: hi = m
        return lo
    def ring(self, z, grow=0.0, n=None):
        a = self.edge(z); n = n or self.seg; return [self.point(z, lerp(a, 2 * math.pi - a, i / n), grow) for i in range(n + 1)]
    def stations(self, step, z0=None, z1=None):
        z0 = self.rows[0][0] if z0 is None else z0; z1 = self.rows[-1][0] if z1 is None else z1
        zs = {z0, z1} | {r[0] for r in self.rows if z0 < r[0] < z1}
        for o in self.op: zs |= {z for z in o.stations() if z0 < z < z1}
        zs = sorted(zs); out = []
        for a, b in zip(zs, zs[1:]):
            k = max(1, round((b - a) / step)); out += [lerp(a, b, i / k) for i in range(k)]
        return out + [zs[-1]]
    def skin(self, mat, step=.1, z0=None, z1=None, grow=0.0, n=None, crease=.35):
        return loft([self.ring(z, grow, n) for z in self.stations(step, z0, z1)], mat, closed=False, crease=crease)
    def rim(self, o, grow=0.0, n=18):
        """Closed line around an opening, for the padded edge."""
        zs = o.stations(); r = []
        for z in zs: r.append(self.point(z, self.edge(z), grow))
        for z in reversed(zs[1:-1]): p = self.point(z, self.edge(z), grow); r.append((-p[0], p[1], p[2]))
        return r + r[:2]

def loft(rings, mat, closed=True, caps=0, crease=.45):
    o = ['loft %s%s%s crease=%s' % (mat, '' if closed else ' open=1', ' caps=%d' % caps if caps else '', f(crease))]
    return o + [' '.join(nums(*p) for p in r) for r in rings]
def tube(pts, r, mat, seg=8, asp=1, caps=1):
    r = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    return ['tube %s seg=%d%s%s' % (mat, seg, ' asp=' + f(asp) if asp != 1 else '', '' if caps else ' caps=0')] + [nums(*p, q) for p, q in zip(pts, r)]
def slab(a, b, c, d, th, mat):
    """Thin plate with corners a b c d and thickness th."""
    n = mul(norm(cross(sub(b, a), sub(d, a))), th); return loft([[a, b, c, d], [add(p, n) for p in (a, b, c, d)]], mat, caps=3, crease=.9)
def quad(a, b, c, d, mat): return ['quad %s' % mat] + [nums(*p) for p in (a, b, c, d)]
def rot(p, o, ax, ang):
    k = norm(ax); v = sub(p, o); c, s = math.cos(ang), math.sin(ang); d = sum(x * y for x, y in zip(k, v)); return add(o, add(add(mul(v, c), mul(cross(k, v), s)), mul(k, d * (1 - c))))

class Panel:
    """Instrument panel: millimetres on a plane in space; picture and relief share the coordinates."""
    def __init__(self, o, u, d, w, h, scale): self.o, self.u, self.d, self.w, self.h, self.s = o, norm(u), norm(d), w, h, scale; self.n = norm(cross(self.d, self.u)); self.g = ['panel %s %s %s' % (f(w), f(h), f(scale))]; self.m = []
    def at(self, x, y, z=0): return add(add(add(self.o, mul(self.u, x / 1000)), mul(self.d, y / 1000)), mul(self.n, z / 1000))
    def uv(self, x, y): return (x * self.s / 2048, y * self.s / 1024)
    def face(self, outline, mat=8, z=0):
        """Convex outline of the board, cut into strips that carry the picture."""
        cx = sum(p[0] for p in outline) / len(outline); cy = sum(p[1] for p in outline) / len(outline)
        for i in range(0, len(outline)):
            a, b = outline[i], outline[(i + 1) % len(outline)]; q = [(cx, cy), a, b, ((b[0] + cx) / 2, (b[1] + cy) / 2)]
            self.m.append('quaduv ' + ' '.join(nums(*self.at(*p, z)) for p in q) + ' %d ' % mat + ' '.join('%.5f %.5f' % self.uv(*p) for p in q))
    def edge(self, outline, depth, mat):
        for i in range(len(outline)):
            a, b = outline[i], outline[(i + 1) % len(outline)]; self.m.append('quad ' + ' '.join(nums(*p) for p in (self.at(*a), self.at(*b), self.at(*b, -depth), self.at(*a, -depth))) + ' %d' % mat)
    def ring(self, x, y, r, h=7, mat=3, w=4):
        n = 40; R = lambda rr, zz: [self.at(x + math.cos(i / n * 2 * math.pi) * rr, y + math.sin(i / n * 2 * math.pi) * rr, zz) for i in range(n)]
        rs = [R(r + w, 0), R(r + w, h * .7), R(r + w * .7, h), R(r + w * .15, h), R(r * .985, h * .5), R(r * .985, .6)]
        self.m.append('loft %d %d ' % (len(rs), n) + ' '.join(nums(*p) for q in rs for p in q) + ' %d 0 .35' % mat)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2; self.knob(x + math.cos(a) * (r + w + 2.4), y + math.sin(a) * (r + w + 2.4), 1.9, 1.4, 4)
    def knob(self, x, y, r, h, mat, seg=14):
        R = lambda rr, zz: [self.at(x + math.cos(i / seg * 2 * math.pi) * rr, y + math.sin(i / seg * 2 * math.pi) * rr, zz) for i in range(seg)]
        rs = [R(r, 0), R(r, h * .8), R(r * .8, h)]; self.m.append('loft 3 %d ' % seg + ' '.join(nums(*p) for q in rs for p in q) + ' %d 2 .4' % mat)

def c_loft(rings, mat, flags=0, crease=.45): return 'loft %d %d ' % (len(rings), len(rings[0])) + ' '.join(nums(*p) for r in rings for p in r) + ' %d %d %s' % (mat, flags, f(crease))
def c_tube(pts, r, mat, seg=10, asp=1, caps=1):
    r = r if isinstance(r, (list, tuple)) else [r] * len(pts); return 'tube %d ' % len(pts) + ' '.join(nums(*p) for p in pts) + ' ' + nums(*r) + ' %d %d %s %d' % (mat, seg, f(asp), caps)
def c_box(c, s, mat): return 'box ' + nums(*c, *s) + ' %d 0' % mat
def c_rbox(c, s, mat, r=.3): return 'rbox ' + nums(*c, *s) + ' %d %s 0' % (mat, f(r))
def c_quad(a, b, c, d, mat): return 'quad ' + ' '.join(nums(*p) for p in (a, b, c, d)) + ' %d' % mat
