#!/usr/bin/env python3
# Cabin of the Cessna 172 (lining, windows, doors, glareshield, floor, pedals, seats, baggage area): writes the lines between "# cabin" and "# cabin end" in [cockpit] of the plane file. Everything else in that file is edited by hand and stays.
# Usage: python3 tools/cabin_c172.py flugzeuge/c172.flugzeug
# Shapes and colours follow photos of the cabins of 172 S: beige moulded plastic, brown leather, black carpet, a wide post behind the wrapped-round windscreen, plain door panels, the map pockets in front of the doors.
# x right, y up, z to the back. The lining above the belt line is one surface: a cross-section for every z (section()), which turns from the boxy cabin into the round tail. Windows are holes in it. Patches share their border points, "smooth" joins their normals.
import sys, numpy as np
A = lambda *p: np.array(p, float)
OUT = []
WALL, WARM, SEAL, DARK, PLASTIC, FABRIC, CARPET, METAL, GREY, RED, WHITE, FELT, FLOOR, GLASS, ALU, LEATHER = 46, 46, 3, 52, 44, 64, 49, 4, 19, 18, 45, 9, 49, 61, 7, 64  # 46: plasticcolour in [paint]

def num(v, d=3):
    s = ('%.*f' % (d, v)).rstrip('0').rstrip('.') if d else '%.0f' % v
    return '0' if s in ('-0', '') else s.replace('0.', '.', 1) if s.startswith('0.') else s.replace('-0.', '-.', 1) if s.startswith('-0.') else s
def pts(P, d=3): return ' '.join(num(c, d) for p in P for c in p)
def put(*w): OUT.append(' '.join(str(x) for x in w))
def norm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def loft(R, mat, flags=4, crease=.3, d=4): R = np.asarray(R); put('loft', R.shape[0], R.shape[1], pts(R.reshape(-1, 3), d), mat, flags, crease)  # flags: 1 cap first row, 2 cap last row, 4 rows are open lines
def tube(P, r, mat, seg=12, caps=1, d=4): P = np.asarray(P, float); r = np.broadcast_to(r, (len(P),)); put('tube', len(P), pts(P, d), ' '.join(num(x, 4) for x in r), mat, seg, 1, caps)
def bow(P, r, mat, seg=12, steps=4, caps=1): P = np.asarray(P, float); r = np.broadcast_to(r, (len(P),)); put('bow', len(P), pts(P), ' '.join(num(x, 4) for x in r), mat, seg, 1, caps, steps)
def quat(ax, w): ax = norm(ax); return '1 '+' '.join(num(c, 5) for c in (*(ax*np.sin(w/2)), np.cos(w/2)))
def fbox(c, s, mat, r=.004, n=3, q='0'): put('fbox', pts([c], 4), pts([s], 4), mat, r, n, q)
def rbox(c, s, mat, r, q='0'): put('rbox', pts([c], 4), pts([s], 4), mat, r, q)
def both(f):  # f(m, q): m mirrors points, q = 1 right, -1 left
    for q in (1, -1): f((lambda P: np.asarray(P, float)*A(q, 1, 1)), q)
def smooth(w): put('smooth', w)
def outline(w, h, r, n=5):  # rounded rectangle round 0,0
    r = min(r, w*.499, h*.499); return np.array([(sx*(w/2-r)+r*np.cos(a+k*np.pi/2), sy*(h/2-r)+r*np.sin(a+k*np.pi/2)) for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in np.linspace(0, np.pi/2, n+1)])
def pad(c, u, v, w, h, t, mat, r=.01, e=.004, n=4, k=3, back=.0, crease=.3):  # plate with rounded corners (r) and rounded edge (e), t thick, on the plane c u v; stands up towards u x v
    c, u = A(*c), norm(u); nn = norm(np.cross(u, v)); v = norm(np.cross(nn, u)); R = []
    def ring(i, z): q = outline(w-2*i, h-2*i, max(r-i, .0004), n); R.append(c+q[:, :1]*u+q[:, 1:]*v+z*nn)
    ring(0, -back); ring(0, t-e)
    for a in np.linspace(0, np.pi/2, k+1)[1:]: ring(e*(1-np.cos(a)), t-e+e*np.sin(a))
    ring(e*1.35, t); loft(R, mat, 2, crease)
def lathe(c, ax, prof, mat, seg=24, crease=.4):  # prof: (distance along ax, radius)
    ax = norm(ax)
    if all(b[0] > a[0] for a, b in zip(prof, prof[1:])): return tube([A(*c)+ax*s for s, _ in prof], [r for _, r in prof], mat, seg)  # a tube is much shorter
    u = norm(np.cross(ax, A(0, 0, 1) if abs(ax[2]) < .8 else A(1, 0, 0))); v = np.cross(ax, u); t = np.arange(seg)/seg*2*np.pi; loft([A(*c)+ax*s+r*(np.outer(np.cos(t), u)+np.outer(np.sin(t), v)) for s, r in prof], mat, 3, crease)
def strap(P, N, w, mat, t=.002):  # belt along points P with surface normals N
    P, N = np.asarray(P, float), norm(np.broadcast_to(N, np.shape(P))); D = norm(np.gradient(P, axis=0)); S = norm(np.cross(D, N)); loft(np.array([P+S*w/2*x+N*t*z for x, z in ((-1, 0), (-1, .7), (-.93, 1), (.93, 1), (1, .7), (1, 0))]).transpose(1, 0, 2), mat, 3, .5)
def cushion(c, u, v, w, h, t, mat, r=.05, e=.03, crown=.012, n=6, k=5, back=0, side=1.):  # upholstery: round edges, domed in the middle; side < 1: narrower at the foot
    c, u = A(*c), norm(u); nn = norm(np.cross(u, v)); v = norm(np.cross(nn, u)); R = []
    def ring(i, z, f=1.): q = outline(w-2*i, h-2*i, max(r-i, .004), n)*f; R.append(c+q[:, :1]*u+q[:, 1:]*v+z*nn)
    ring(e*.6 if back else 0, -back)
    if back: ring(0, -back+e*.6)
    for a in np.linspace(0, np.pi/2, k+1): ring(e*(1-np.cos(a)), t-e+e*np.sin(a))
    for f in (.93, .78, .52, .2): ring(e, t+crown*(1-f**2.4), f)
    loft(R, mat, 2, .2, 3)
def spline(P, n):  # Catmull-Rom
    P = np.asarray(P, float); Q = np.r_[[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]; o = [P[0]]
    for i in range(1, len(Q)-2):
        for t in np.linspace(0, 1, n+1)[1:]: a, b, c, d = Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)

# ---------------------------------------------------------------- the surface of the lining
YB = .30                         # belt line: below it the door panels
YL = .355                        # lowest visible point of the windscreen
ZEND = 2.13                      # rear bulkhead
def soft(z, y, w=.06):           # table, corners rounded
    zz = np.linspace(-1.6, 2.6, 1681); v = np.interp(zz, z, y); k = np.arange(-60, 61)*.0025; g = np.exp(-(k/w)**2); g /= g.sum(); return zz, np.convolve(np.pad(v, 60, 'edge'), g, 'valid')
T_A = soft([.4, 1.15, 1.35, 2.15], [.548, .518, .488, .358])             # half width
T_T = soft([.95, 1.12, 1.35, 2.15], [.896, .893, .862, .560])            # height in the middle, stays below the wing (.916) and inside the hull
T_M = soft([1.0, 2.15], [0, .06])                                        # height of the widest point
T_N = soft([.8, 1.1, 1.35, 1.7, 2.1], [12, 9, 5, 3.3, 2.6])              # roundness
PH = np.linspace(0, np.pi/2, 1201)
_sec = {}
def section(z):  # half a cross-section from the belt line up to the middle: x, y, length
    k = round(float(z), 6)
    if k not in _sec:
        a, t, m, n = (np.interp(k, *T) for T in (T_A, T_T, T_M, T_N)); b = t-m; r = ((np.cos(PH)/a)**n+(np.sin(PH)/b)**n)**(-1/n); x, y = r*np.cos(PH), m+r*np.sin(PH); x[-1] = 0
        i = np.searchsorted(y, YB); f = (YB-y[i-1])/(y[i]-y[i-1]); x = np.r_[x[i-1]+f*(x[i]-x[i-1]), x[i:]]; y = np.r_[YB, y[i:]]; _sec[k] = x, y, np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    return _sec[k]
SL, BU = .643/.521, .022         # windscreen: z per height, how far it bulges in the middle
NW = norm(A(0, 1, -SL))          # points out of it
def zw(x, y): return -1.045+(y-.372)*SL-BU*(1-(x/.49)**2)/abs(NW[2])
def warp(x, y, z, m=0):          # towards the windscreen the lining comes in a little
    k = np.clip(1-(z-zw(x, y))*abs(NW[2])/.12, 0, 1)**2; return A(x*(1-.05*k), y-(y-m)*.012*k, z)
def H(z): return section(z)[2][-1]
def at(z, h):  # point of the lining: h = length from the belt line; past the middle it comes down on the other side
    L = H(z); q = 1
    if h > L: h, q = 2*L-h, -1
    x, y, s = section(z); x, y = np.interp(h, s, x), np.interp(h, s, y) if h >= 0 else YB+h; return warp(x, y, z)*A(q, 1, 1)
def nin(z, h, e=.004):  # normal into the cabin
    n = norm(np.cross(at(z+e, h)-at(z-e, h), at(z, h+e)-at(z, h-e))); c = A(0, .3, z)-at(z, h); return n if n@c > 0 else -n
def on(z, h, o=0.): return at(z, h)+(nin(z, h)*o if o else 0)
def h_of_y(z, y): return np.interp(y, *section(z)[1:]) if y >= YB else y-YB
def h_of_x(z, x): X, _, s = section(z); return np.interp(-x, -X, s)

# windscreen border in z, h: where the lining meets the glass
def edge_at(fr):  # fr 0 low ... 1 middle, share of the length
    lo, hi = -1.3, -.2
    for _ in range(60):
        z = (lo+hi)/2; x, y, s = section(z); h0 = np.interp(YL, y, s); h = h0+fr*(s[-1]-h0); lo, hi = (z, hi) if z < zw(np.interp(h, s, x), np.interp(h, s, y)) else (lo, z)
    return z, h
EF = np.linspace(0, 1, 401); EDGE = np.array([edge_at(f) for f in EF])
def front(h): return np.interp(h, EDGE[:, 1], EDGE[:, 0])
HL = EDGE[0, 1]

HR = h_of_y(0, .8835)            # border between side and roof
def rail(z): return H(z)-(H(0)-HR)+.022*np.clip((z-.5)/.55, 0, 1)  # nearly the same distance from the middle everywhere: room for the mouldings of the side windows and of the rear window
def rear(h):                     # border between cabin roof and rear window, z over h
    k = np.clip((h-HR)/(H(1.2)-HR), 0, 1); return 1.215+.075*np.sin(k*np.pi/2)
ZM = .540                        # rear door post
YS = .385                        # lower edge of the part of the windscreen that lies on the side
def zp(h): return -.385+.050*np.clip((h-.11)/.48, 0, 1)  # rear edge of the windscreen on the side: the post begins here

class Win:  # hole with rounded corners in the plane z, h; p: corners, r: radius, ns: points on the straight parts
    def __init__(s, p, r, ns, nc=8):
        s.p = np.array(p, float); s.r, s.ns, s.nc = r, ns, nc; s.d = [norm(s.p[(j+1) % 4]-s.p[j]) for j in range(4)]; c = s.p.mean(0); s.o = []
        for j in range(4): o = A(s.d[j][1], -s.d[j][0]); s.o.append(o if o@(s.p[j]-c) > 0 else -o)
        s.m = [nc+n for n in ns]; s.b = np.r_[0, np.cumsum(s.m)]
    def corner(s, j, a): return s.p[j]+np.linalg.solve(np.array([s.o[j-1], s.o[j]]), A(a, a))
    def ring(s, a):  # outline moved out by a; side j starts in the middle of corner j
        N = s.b[-1]; o = [None]*N; r, hc = s.r+a, s.nc//2; C = [s.corner(j, -s.r) for j in range(4)]
        for j in range(4):
            w0, w1 = np.arctan2(*s.o[j-1][::-1]), np.arctan2(*s.o[j][::-1]); w1 += 2*np.pi*round((w0-w1)/2/np.pi)
            for k in range(s.nc+1): t = w0+(w1-w0)*k/s.nc; o[(s.b[j]-hc+k) % N] = C[j]+r*A(np.cos(t), np.sin(t))
        for j in range(4):
            a0, a1 = o[s.b[j]+hc], o[(s.b[j]+hc+s.ns[j]) % N]
            for k in range(1, s.ns[j]): o[s.b[j]+hc+k] = a0+(a1-a0)*k/s.ns[j]
        return np.array(o)
    def share(s, j, a=.04):  # where the points of side j lie on a border next to it, 0 ... 1
        q = s.ring(a); q = np.array([q[(s.b[j]+k) % s.b[-1]] for k in range(s.m[j]+1)]); t = (q-q[0])@s.d[j]; return t/t[-1]
TRIM = [(.036, 0), (.0352, .0022), (.033, .0036), (.030, .004), (.015, .004), (.010, .003), (.005, .0002), (.0015, -.004), (0, -.009), (0, -.020)]  # moulding round a window: distance from the hole, height over the lining
BEAD = [(.0005, -.017), (-.003, -.0155), (-.0065, -.017), (-.008, -.021), (-.0085, -.026)]                                                       # rubber
def window(w, border, P, m, f=None, T=(.12, .5, .9)):  # border: points in z, h all round, P the same in space; the patch from there to the glass
    f = f or on; q = w.ring(TRIM[0][0]+.001); rows = [P]
    for t in T: rows.append(np.array([f(*(b+(a-b)*t)) for a, b in zip(q, border)]))
    for a, o in TRIM: rows.append(np.array([f(*c, o) for c in w.ring(a)]))
    loft([m(r) for r in rows], WALL, 0); loft([m(np.array([f(*c, o) for c in w.ring(a)])) for a, o in BEAD], SEAL, 0, .2)
    c = lambda a, b: w.p[0]*(1-a)*(1-b)+w.p[1]*a*(1-b)+w.p[2]*a*b+w.p[3]*(1-a)*b; t = np.linspace(-.02, 1.02, 7); loft([m(np.array([f(*c(a, b), -.0225) for a in t])) for b in t], GLASS, 4, .2)

# door window: corners low front, low rear, top rear, top front
ZH = lambda z, y: (z, h_of_y(z, y))
DW = Win([ZH(-.262, .405), ZH(.484, .405), ZH(.484, .844), ZH(-.222, .844)], .058, (8, 4, 8, 6))
SW = Win([ZH(.598, .410), ZH(1.290, .428), ZH(1.115, .826), ZH(.598, .844)], .070, (6, 4, 5, 4))
def xw(z, x): return (z, h_of_x(z, x))
_c = lambda z, x: H(z)-h_of_x(z, x)
RW = Win([(1.365, -_c(1.365, .355)), (1.365, _c(1.365, .355)), (2.055, _c(2.055, .300)), (2.055, -_c(2.055, .300))], .070, (12, 5, 12, 5))  # rear window: z and length from the middle, right side negative
def on_c(z, c, o=0.): return on(z, H(z)+c, o)

def seq(a, b, t): a, b = A(*a), A(*b); return [a+(b-a)*x for x in t]
def shell():
    zc = rear(HR); sill = (-.90, 0); lowf = (EDGE[0, 0], HL)
    # borders of the door cell: bottom, post, top, windscreen; in front of it a strip below the side of the windscreen
    zt = front(HR); zf = zt
    for _ in range(20): zf = front(rail(zf))
    zt = -.3
    for _ in range(20): zt = zp(rail(zt))
    fr = DW.share(3); hv = rail(zt)*(1-fr); j = int(np.argmin(abs(hv-h_of_y(-.385, YS)))); hs = h_of_y(-.385, YS); hv = np.where(hv > hv[j], hs+(hv-hv[j])*(rail(zt)-hs)/(rail(zt)-hv[j]), hv*hs/hv[j]); scr = [A(zp(h), h) for h in hv]
    n = 12; za, zc0 = front(hs), zp(0); k = (sill[0]-lowf[0])/(zc0-lowf[0]); f = np.linspace(0, 1, n+1); lo = [A(lowf[0]+(zc0-lowf[0])*x, HL*max(0, 1-x/k)) for x in f]
    t = DW.share(0); bot = [A(zc0+(ZM-zc0)*x, 0) for x in t]
    hs_ = DW.share(1); hsv = hs_; post = [A(ZM, rail(ZM)*x) for x in hs_]
    tz = DW.share(2); top = [A(ZM+(zt-ZM)*x, rail(ZM+(zt-ZM)*x)) for x in tz]
    P = lambda Q: np.array([on(*q) for q in Q]); bD = bot[:-1]+post[:-1]+top[:-1]+scr[:-1]; v = hv[::-1][:len(hv)-j]/hs
    strip = [[lo[i]*(1-w)+A(za+(zp(hs)-za)*f[i], hs)*w for i in range(n)]+[A(zp(hs*w), hs*w)] for w in v]; hs = hsv; global SIDE; SIDE = za, zt, zf, v[-1]
    # borders of the rear cell
    ze = 1.215; zl = 1.415; t = SW.share(0); bot2 = [A(ZM+(zl-ZM)*x, 0) for x in t]; hb = SW.share(1); back = [A(zl+(ze-zl)*x, rail(zl+(ze-zl)*x)*x) for x in hb]; tz2 = SW.share(2); top2 = [A(ze+(ZM-ze)*x, rail(ze+(ZM-ze)*x)) for x in tz2]; bS = bot2[:-1]+back[:-1]+top2[:-1]+post[::-1][:-1]
    assert SW.m[3] == DW.m[1]  # both cells share the points on the post
    smooth(40)
    # roof: columns along z, rows across, the borders are those of the cells
    zs = list(np.linspace(zf, zt, 5)[:-1])+[q[0] for q in top[::-1]]+[q[0] for q in top2[::-1]][1:]; g = [(z-zf)/(ze-zf) for z in zs]; nr = RW.m[0]; fc = RW.share(0, .05)*2-1; J = [abs(x) for x in fc[:nr//2+1]]
    half = []
    for f in J:  # f 1 at the rail, 0 in the middle
        def h_at(z): return rail(z)*f+H(z)*(1-f)
        a = zf
        for _ in range(30): a = front(h_at(a))
        e = 1.215+.075*np.cos(f*np.pi/2); half.append([on(a+(e-a)*x, h_at(a+(e-a)*x)) for x in g])
    half = np.array(half); half[-1, :, 0] = 0; loft(np.r_[half, half[-2::-1]*A(-1, 1, 1)], WALL)
    # rear window with the roof round it
    rs = RW.share(1, .05); e = lambda f: 1.215+.075*np.cos(f*np.pi/2); fb = RW.share(2, .05)*2-1
    c0 = [A(e(abs(f)), f*(H(e(abs(f)))-rail(e(abs(f))))) for f in fc]; zr = [ze+(ZEND-ze)*x for x in rs]; s1 = [A(z, H(z)-rail(z)) for z in zr]; c1 = [A(ZEND, -f*(H(ZEND)-rail(ZEND))) for f in fb]; s2 = [A(z, -(H(z)-rail(z))) for z in zr[::-1]]; bR = c0[:-1]+s1[:-1]+c1[:-1]+s2[:-1]
    PR = np.array([on_c(*q) for q in bR]); PR[:nr+1] = np.r_[half[:, -1], half[-2::-1, -1]*A(-1, 1, 1)]; window(RW, bR, PR, lambda p: p, on_c)
    def side(m, q):
        window(DW, bD, P(bD), m, None, (.08, .28, .5, .75, .92)); loft([m(P(q)) for q in strip], WALL); quarter(m); window(SW, bS, P(bS), m)
        C = [[on(zb+(ZEND-zb)*x, rail(zb+(ZEND-zb)*x)*v) for x in rs] for v, zb in zip(hb, [b[0] for b in back])]; loft([m(r) for r in C], WALL)  # panel behind the rear side window
        # wall below the belt line down to the floor, runs behind the door panels
        top_ = lo+bot[1:]+bot2[1:]+[A(z, 0) for z in np.linspace(zl, ZEND, 6)[1:]]; R = [[at(*p) for p in top_]]
        for y in (.28, .10, -.10, -.35, -.54): R.append([A(XW(y, p[0]), y, p[0]) for p in top_])
        loft([m(r) for r in R], WALL)
    both(side)
    # bulkhead behind the baggage area
    E = [on(ZEND, rail(ZEND)*v) for v in hb]; K = np.array(E+[on_c(ZEND, -(H(ZEND)-rail(ZEND))*abs(f)) for f in fb[:nr//2+1]][1:]); K = np.r_[K, K[-2::-1]*A(-1, 1, 1)]; loft([K, K*A(1, 0, 1)+A(0, .29, 0)], WALL)
    smooth(0)
    return bot, zf

def quarter(m):  # side of the windscreen: glass on the surface of the lining, moulding on three sides; in front it runs into the big pane without a post
    za, zt, zf, _ = SIDE; h0 = h_of_y(-.385, YS); h1 = rail(zt); C = [(za, h0), (zp(h0), h0), (zp(h1), h1), (zf, h1)]; w, s = Win(C, .055, (12, 9, 5, 6)), Win(C, .0005, (12, 9, 5, 6)); i0, i1 = w.b[0]+w.nc//2, w.b[3]-w.nc//2+1
    cl = lambda q: (max(q[0], front(q[1])), q[1]); row = lambda W, a, o: np.array([on(*cl(q), o) for q in W.ring(a)[i0:i1]])
    loft([m(row(s, .014, .0004)), m(row(s, .008, .004))]+[m(row(w, a, o)) for a, o in ((-.004, .005), (-.013, .004), (-.018, 0), (-.0195, -.005), (-.0195, -.018))], WALL, 4, .3); loft([m(row(w, a, o)) for a, o in ((-.019, -.013), (-.0225, -.0125), (-.025, -.015), (-.026, -.024))], SEAL, 4, .2)
    G = []
    for v in np.linspace(-.02, 1.02, 10): h = h0+(h1-h0)*v; a, b = front(h), zp(h)+.012; G.append([on(a+(b-a)*t, h, -.019*min(1, t*3)) for t in (0, .08, .2, .4, .7, 1)])
    loft([m(g) for g in G], GLASS, 4, .2)
def screen():  # moulding along the windscreen, seal, glass, foot
    F = np.r_[np.linspace(0, .36, 9), np.linspace(.39, .70, 22), np.linspace(.75, 1, 6)]; e = [edge_at(f) for f in F]; top = next(i for i, q in enumerate(e) if q[1] > rail(SIDE[1])-.012); G = np.array([at(*q) for q in e]); G[-1, 0] = 0; G = np.r_[G, G[-2::-1]*A(-1, 1, 1)]
    T = np.gradient(G, axis=0); E = norm(np.cross(T, NW)); c = A(0, .62, -.74); E *= np.sign(((c-G)*E).sum(1))[:, None]
    N = len(G)
    def bead(p, mat, cr):  # along the roof only; on the sides the glass goes round the corner
        for i, j in ((top, N-top),): loft(np.array([(G+E*a-NW*b)[i:j] for a, b in p]).transpose(1, 0, 2), mat, 4, cr)
    bead([(-.030, .040), (-.012, .034), (.003, .0285), (.012, .023), (.0165, .016), (.0175, .008), (.0175, -.004)], WALL, .3); bead([(.017, .008), (.0205, .0085), (.023, .006), (.0245, .002), (.025, -.004)], SEAL, .2)
    a, b = G[0], G[-1]; x = np.linspace(a[0], b[0], 13); base = np.array([(u, YL-.02, zw(u, YL-.02)) for u in x[1:-1]]); R = np.r_[G, base[::-1]]; c = A(0, .62); L = []
    for k in (1.002, .8, .5, .2):
        r = []
        for p in R: q = c+(p[:2]-c)*k; r.append((q[0], q[1], zw(*q)+(p[2]-zw(*p[:2]))*k*k))
        L.append(r)
    loft(L, GLASS, 2, .2, 5)

# ---------------------------------------------------------------- glareshield
def lipline(x): t = np.abs(x)/.553; return .333-.052*t**3, -.764+.0191*t**1.81
def glareshield():
    X = np.sin(np.linspace(-1, 1, 35)*np.pi/2*.92)/np.sin(np.pi/2*.92); xe = .5485; pr = [(.0, .0), (.003, .007), (.010, .0135), (.019, .0185), (.027, .0200), (.0345, .0185), (.041, .0140), (.0455, .007), (.048, -.003), (.0505, -.025), (.0525, -.075), (.053, -.13), (.052, -.19)]  # height and distance to the back of the lower front edge
    x = X*xe; y, z = lipline(x); R = [np.c_[x, y+a, z+b] for a, b in pr]
    for i, r in enumerate(R):  # in front the wall comes in
        w = np.array([.549*(1-.05*np.clip(1-(q[2]-zw(q[0], q[1]))*.63/.12, 0, 1)**2)+.002 for q in r]); r[:, 0] = X*w
    e = R[-1].copy(); e[:, 1] = y+.049; e[:, 2] = zw(e[:, 0], e[:, 1])+.004; e[:, 0] = X*.523; f = e.copy(); f[:, 1] -= .05; f[:, 2] -= .055; loft([np.c_[x, y-.004, np.full(35, -.806)], np.c_[x, y-.0015, z-.003]]+R+[e, f], FELT, 4, .3)
    # seam along the lip
    tube(np.c_[x, y+.0487, z-.0035][1:-1], .0009, GREY, 6, 0)
    # moulding at the foot of the windscreen, two slots for warm air
    u = np.linspace(-.515, .515, 25); yy = lipline(u)[0]+.052; P = np.c_[u, yy, zw(u, yy)+.012]; loft(np.array([P+A(0, a, b) for a, b in ((-.012, .016), (-.001, .013), (.004, .009), (.006, .003), (.005, -.006), (.0, -.016))]).transpose(1, 0, 2), PLASTIC, 4, .3)
    for s in (-1, 1):
        v = np.linspace(.09, .40, 13)*s; yy = lipline(v)[0]+.0528
        for dz, w, mt, up in ((0, .016, PLASTIC, .0022), (0, .0085, SEAL, .0030)): P = np.c_[v, yy, zw(v, yy)+.050]; strap(P, A(0, 1, .03), w, mt, up)

def panel_edges(bot):
    zp = lambda y: -.8+(.34-y)*.04395
    def f(m, q):  # the gap between instrument panel and wall
        R = []
        for y in (.300, .2, .1, 0, -.114): R.append([A(.5175, y, zp(y)-.004), A(.5175, y, zp(y)+.0018), A(.5195, y, zp(y)+.0042), A(.523, y, zp(y)+.005), A(.536, y, zp(y)+.006), A(.550, y, zp(y)+.010)])
        loft([m(r) for r in R], PLASTIC, 4, .5)
    both(f)
    # padded lower edge and the underside
    X = np.linspace(-.549, .549, 3); pr = [(-.1125, -.7805), (-.1132, -.7745), (-.1165, -.7705), (-.1215, -.7690), (-.1265, -.7705), (-.1300, -.7750), (-.1330, -.7850), (-.1385, -.8100), (-.150, -.860), (-.165, -.920)]; loft([[A(x, a, b) for x in X] for a, b in pr], DARK, 4, .3)
    # wires and ducts above the feet
    for x, y, r in ((-.40, -.19, .010), (-.12, -.20, .013), (.10, -.20, .013), (.36, -.19, .010)): bow([(x, y+.04, -.86), (x+.02, y, -.92), (x-.01, y-.01, -.98), (x, y+.03, -1.018)], r, SEAL, 10, 3)

# ---------------------------------------------------------------- doors and side walls
def XW(y, z): return np.interp(z, *T_A)*(1-.05*np.clip(1-(z-zw(.5, y))*.63/.12, 0, 1)**2)
def doors():
    def f(m, q):
        s = lambda y, z, o=0.: A(XW(y, z)-o, y, z)  # place on the wall
        u, v = A(0, 0, q), A(0, 1, 0)  # u x v points into the cabin on both sides
        def panel(y0, y1, z0, z1, t, mat, r, e, o=0., k=3, back=.002): c = s((y0+y1)/2, (z0+z1)/2, o); pad(m(c), u, v, z1-z0, y1-y0, t, mat, r, e, 4, k, back)
        # gap of the door and its frame
        r = DW.ring(.039); hc = DW.nc//2; r = r[DW.b[1]+hc:DW.b[3]+hc+DW.ns[3]+1]; d = norm(r[-1]-r[-2]); r = np.r_[[A(r[0][0], h) for h in np.linspace(-.46, r[0][1], 14)[:-1]], r, [r[-1]+d*k for k in ((-.02-r[-1][1])/d[1]*x for x in (.5, 1))]]
        strap(m([on(*p, .0018) for p in r]), m([nin(*p) for p in r]), .0045, SEAL, .0008)
        # door panel: one moulded plate with a raised field, below it a plain sheet with screws
        panel(-.385, .300, -.322, .494, .008, WARM, .045, .005); panel(.030, .285, -.300, .472, .016, WARM, .040, .010, 0, 4); panel(-.365, .010, -.300, .472, .0105, WALL, .030, .003)
        # map pocket of cloth on the wall in front of the door, open above
        R = []
        for i, (y, d) in enumerate(((-.372, .001), (-.365, .012), (-.33, .024), (-.26, .032), (-.17, .036), (-.125, .037), (-.120, .035), (-.122, .030), (-.17, .022))):
            R.append([s(y-(.030*abs(2*a-1)**5 if i > 2 else 0), -.80+.40*a, .007+d*np.clip(1-abs(2*a-1)**9, 0, 1)) for a in (0, .008, .03, .07, .15, .5, .85, .93, .97, .992, 1)])
        loft([m(r) for r in R], DARK, 4, .2); tube(m(R[5]), .0030, SEAL, 8, 0)
        # armrest
        zc, L = .150, .245; Z = zc+L*np.sin(np.linspace(-1, 1, 17)*np.pi/2); t = np.linspace(0, 1, 15); R = []
        for z in Z:
            a = max(1-((z-zc)/L)**6, 0)**(1/3) if abs(z-zc) < L*.9999 else .02; w, hh, y0 = .070*(.35+.65*a), .030*(.25+.75*a), .127+.012*((z-zc)/L)
            an = -np.pi/2+np.pi*t; sg = lambda c, e: np.sign(c)*np.abs(c)**e; R.append([s(y0+hh*sg(np.sin(b), .62), z, .008+(w-.0)*sg(np.cos(b), .55)*(1 if a > .03 else .3)) for b in an])
        loft([m(r) for r in R], WARM, 4, .2)
        fbox(m(s(.150, zc-.03, .054)), (.026, .010, .150), DARK, .0048, 3)  # recess to pull the door shut
        tube(m([s(.127+.012*((z-zc)/L), z, .0785) for z in Z[3:-3]]), .0009, GREY, 6, 0)
        # inner handle: dish, hub, lever
        o = s(.215, -.205, .016); n = m(A(-1, 0, 0)); lathe(m(o), n, [(-.002, .036), (.004, .0355), (.007, .033), (.0075, .029), (.004, .026), (.003, .010)], PLASTIC, 32, .45); lathe(m(o), n, [(0, .014), (.013, .0135), (.017, .011), (.018, .004)], METAL, 24)
        R = []
        for a in np.linspace(0, 1, 11):
            p = s(.215-.010*a**2, -.205+.118*a, .028+.012*np.sin(a*np.pi*.75)); w = .0095-.0015*a if a < .97 else .005; b = np.linspace(0, 2*np.pi, 14, endpoint=False); R.append([p+A(-.0042*np.sin(c), w*np.cos(c), 0) for c in b])
        loft([m(r) for r in R], PLASTIC, 3, .2)
        # lock button, screws of the panel
        lathe(m(s(.262, .440, .015)), n, [(0, .010), (.003, .0095), (.004, .006), (.012, .0055), (.013, .003)], METAL, 16)
        for y, z in ((-.345, -.280), (-.345, .452), (-.345, .09), (-.17, -.283), (-.17, .455)): lathe(m(s(y, z, .0098)), n, [(0, .0048), (.0012, .0042), (.0016, .002)], METAL, 12)
        # latch of the window that can be opened, on its lower frame
        hz = DW.p[0][1]-.017; b = at(.13, hz); nn = nin(.13, hz); w = norm(np.cross(nn, A(0, 0, 1))); w = w if w[1] > 0 else -w; Q = lambda z, up, out: b+A(0, 0, z)+w*up+nn*(out+.004); sgn = 1 if np.cross(m(A(0, 0, 1)), m(w))@m(nn) > 0 else -1
        pad(m(Q(0, 0, -.001)), A(0, 0, sgn), m(w), .058, .020, .005, PLASTIC, .008, .002); lathe(m(Q(.014, 0, .003)), m(nn), [(0, .008), (.008, .0075), (.011, .005)], METAL, 18); bow(m([Q(.014, 0, .011), Q(-.01, .002, .014), Q(-.045, .008, .013), Q(-.062, .012, .010)]), [.0045, .0045, .0042, .003], ALU, 10, 4)
        # side wall in front of the door: kick panel with an air outlet
        panel(-.385, .285, -.975, -.352, .007, WARM, .04, .004, .0)
        for y, z in ((.25, -.94), (.26, -.38), (-.35, -.94), (-.35, -.38), (.0, -.38)): lathe(m(s(y, z, .0068)), n, [(0, .0048), (.0012, .0042), (.0016, .002)], METAL, 12)
        # rear side wall, lower part: panel, armrest
        panel(-.385, .275, .585, 1.30, .009, WARM, .04, .005, .003); panel(.04, .245, .62, 1.26, .0155, WARM, .035, .008, .003, 4)
        # scuff plate and carpet edge along the floor
        zz = np.r_[-.98, -.93, -.85, -.7, .5, 1., 1.6]; loft(np.array([[m(s(-.518+a, z, b)) for a, b in ((.075, -.001), (.075, .006), (.070, .009), (.012, .012), (0, .020))] for z in zz]), FLOOR, 4, .5)
        # belt along the door post: roller above, loop, strap, lower fitting
        h1 = h_of_y(ZM, .795); hh = np.linspace(h_of_y(ZM, .795), h_of_y(ZM, .31), 12); zb = ZM+.004; P = [on(zb, h, .010) for h in hh]; N = [nin(zb, h) for h in hh]
        for y in (.24, .05, -.15, -.30): P.append(s(y, zb, .020)); N.append(A(-1, 0, 0))
        strap(m(P), m(N), .040, SEAL, .0016)
        hc = h_of_y(ZM, .815); b, nn = at(zb, hc), nin(zb, hc); w = norm(at(zb, hc+.01)-at(zb, hc-.01)); lathe(m(b), m(nn), [(0, .017), (.006, .0165), (.010, .013), (.012, .006)], PLASTIC, 24); Q = lambda a, c, o: b+A(0, 0, a)+w*c+nn*o
        tube(m([Q(-.006, .004, .010), Q(-.026, -.016, .012), Q(-.026, -.024, .012), Q(-.021, -.028, .012), Q(.021, -.028, .012), Q(.026, -.024, .012), Q(.026, -.016, .012), Q(.006, .004, .010)]), .0028, METAL, 10)
        c = on(zb, h_of_y(ZM, .36), .0125); fbox(m(c), (.004, .062, .046), ALU, .0015, 2); fbox(m(c+A(-.001, -.038, 0)), (.010, .024, .050), PLASTIC, .003, 2)
        fbox(m(s(-.32, zb, .018)), (.028, .06, .055), PLASTIC, .008, 3)
        # coat hook
        h = h_of_y(1.33, .70); bow(m([on(1.33, h, 0), on(1.33, h, .02), on(1.33, h+.006, .030), on(1.33, h+.02, .032)]), .0035, PLASTIC, 10, 4)
    both(f)

# ---------------------------------------------------------------- roof
def roof():
    def f(m, q):
        # fairing over the wing root: a long flat hood between door and headliner
        zz = np.r_[-.350, -.344, -.33, -.30, np.linspace(-.1, .9, 6), 1.06, 1.09, 1.104, 1.11]; h0, h1 = HR-.012, h_of_x(0, .345); R = []
        for i, z in enumerate(zz):
            k = [0, .6, .92, 1][min(i, len(zz)-1-i, 3)]; w = [0, .003, .010, .0][min(i, len(zz)-1-i, 3)] ; e = .010; a, b = h0+(.018 if k == 0 else .010 if k == .6 else .003 if k == .92 else 0), h1-(.018 if k == 0 else .010 if k == .6 else .003 if k == .92 else 0)
            R.append([on(z, a+x*e if x < 9 else b-(x-10)*e, o*.013*k-.0006) for x, o in ((0, 0), (.08, .45), (.35, .85), (1, 1), (6, 1), (8, 1), (11, 1), (10.35, .85), (10.08, .45), (10, 0))])
        loft([m(r) for r in R], WALL, 4, .2)
        # fresh air vents: at the windscreen and over the rear seats
        def vent(z, h, s=1.):
            o = on(z, h, .010); n = norm(nin(z, h)+A(0, 0, .55)+A(-.15, 0, 0)); L = lambda p, mat, sg=28: lathe(m(o), m(n), [(a*s, b*s) for a, b in p], mat, sg, .45)
            L([(-.012, .040), (.004, .039), (.008, .036), (.009, .031)], WALL); L([(-.01, .030), (.022, .0295), (.030, .028), (.033, .0245), (.032, .021), (.020, .018)], PLASTIC, 32); L([(.018, .0195), (.0185, .012), (.026, .011), (.029, .008), (.030, .002)], SEAL, 20)
        vent(.66, h_of_x(0, .427), .86)
        # air outlet in front: a black ball in a bulge of the post, in front of the head
        z, h = -.335, h_of_y(-.335, .715); o = on(z, h, -.012); n = norm(nin(z, h)*.75+A(0, .02, .62)); Q = lambda p, mat, sg=36, cr=.2: lathe(m(o), m(n), [(a*.82, b*.82) for a, b in p], mat, sg, cr)
        Q([(-.030, .083), (-.012, .078), (.004, .070), (.018, .060), (.030, .053), (.039, .049), (.044, .045), (.044, .040), (.020, .037)], WALL); Q([(.036, .0385), (.046, .0375), (.050, .0345), (.051, .029), (.046, .025), (.034, .021)], PLASTIC, 36, .45); Q([(.034, .022), (.0345, .012), (.040, .011), (.043, .007), (.044, .001)], SEAL, 20, .45)
        # sun visor on its rod, folded up
        yv = lambda x, z: at(z, h_of_x(z, abs(x)))[1]; rod = [A(x, .866, -.372) for x in (.085, .25, .40)]; tube(m(rod), .0050, METAL, 12); T = quat(A(1, 0, 0), -.075)
        cushion(m(A(.240, .8705, -.300)), A(-1, 0, 0), norm(A(0, .075, -1)), .275, .134, .012, DARK, .020, .0055, .0015, 5, 4, .001); fbox(m(A(.240, .8665, -.369)), (.275, .017, .020), DARK, .007, 4)
        for x in (.093, .388): fbox(m(A(x, .877, -.372)), (.020, .030, .022), PLASTIC, .005, 3)
        fbox(m(A(.15, .8685, -.2385)), (.030, .012, .016), PLASTIC, .004, 3)
    both(f)
    for z in (.50, .86):  # seams of the headliner
        X = np.linspace(-.335, .335, 15); P = [at(z, h_of_x(z, abs(x)))*A(np.sign(x) if x else 1, 1, 1) for x in X]; tube(np.array(P)-A(0, .0004, 0), .0016, WARM, 6, 0)
    # overhead console: light, loudspeaker
    y = lambda z: at(z, H(z))[1]; c = A(0, y(0)+.001, .105); u, v = A(1, 0, 0), A(0, 0, 1); D = lambda x, z, d: A(x, y(0)-d, z)
    cushion(c, u, v, .186, .66, .021, WALL, .045, .013, .001, 6, 5)
    pad(D(0, .075, .0205), u, v, .078, .118, .004, PLASTIC, .016, .002); cushion(D(0, .075, .0235), u, v, .064, .104, .007, WHITE, .012, .005, .002, 5, 4)
    for q in (-1, 1):  # two reading lights in round wells
        o = D(q*.045, -.115, .0200); lathe(o, A(0, -1, 0), [(0, .034), (.003, .0335), (.0042, .031), (.0035, .028), (.001, .026)], PLASTIC, 32, .45); lathe(o, A(0, -1, 0), [(.0005, .027), (.001, .001)], SEAL, 24); a = norm(A(q*.10, -.55, -.80)); lathe(o+A(0, -.004, .012), a, [(-.012, .006), (-.008, .012), (.004, .0155), (.022, .0165), (.030, .0165), (.031, .0145), (.027, .013)], PLASTIC, 24, .45); lathe(o+A(0, -.004, .012), a, [(.0275, .0135), (.0285, .001)], WHITE, 20)
    fbox(D(0, .182, .025), (.026, .009, .014), SEAL, .003, 3); fbox(D(-.045, .182, .0235), (.018, .008, .012), PLASTIC, .003, 2); fbox(D(.045, .182, .0235), (.018, .008, .012), PLASTIC, .003, 2)
    s = D(0, .305, .0205); lathe(s, A(0, -1, 0), [(0, .068), (.004, .067), (.0055, .064), (.0045, .060), (.003, .058)], PLASTIC, 40, .45); lathe(s, A(0, -1, 0), [(.002, .0585), (.0032, .057), (.0045, .03), (.005, .004)], SEAL, 32, .1)
    for i in range(-5, 6): w = np.sqrt(.0585**2-(i*.0102)**2); tube([s+A(-w, -.0048, i*.0102), s+A(w, -.0048, i*.0102)], .0018, PLASTIC, 6)
    for x, z in ((-.07, -.195), (.07, -.195), (-.07, .405), (.07, .405)): lathe(D(x, z, .0208), A(0, -1, 0), [(0, .005), (.0014, .0045), (.0018, .002)], METAL, 12)
    # foot of the compass on the windscreen side
    bow([(0, .372, -.850), (0, .39, -.850), (0, .41, -.847)], [.030, .017, .015], SEAL, 16, 4); lathe((0, .379, -.850), (0, 1, 0), [(0, .034), (.004, .033), (.006, .028)], SEAL, 24)

# ---------------------------------------------------------------- floor, pedestal, pedals
def floor():
    quad = lambda *p, mat: put('quad', pts(p, 3), mat)
    X = np.linspace(-.552, .552, 13); Z = [-1.1, -1.00, -.985, -.97, -.4, .2, .9, 1.7]; loft([[A(x, -.52+(.10 if z < -1.05 else .035 if z < -.99 else .012 if z < -.98 else 0)+.004*np.cos(x*17), z) for x in X] for z in Z], FLOOR)
    # firewall with its quilted cover
    loft([[A(x, y, -1.022) for x in np.linspace(-.545, .545, 3)] for y in (-.54, .30)], DARK)
    for x in np.linspace(-.42, .42, 7): tube([(x, -.45, -1.0205), (x, .2, -1.0205)], .0022, SEAL, 6, 0)
    for y in (-.33, -.21, -.09): tube([(-.53, y, -1.0205), (.53, y, -1.0205)], .0022, SEAL, 6, 0)
    def f(m, q):
        for x in (.115, .425):  # seat rails with their holes
            loft([[m(A(x+a, -.516+b, z)) for a, b in ((-.018, 0), (-.018, .004), (-.007, .005), (-.006, .016), (.006, .016), (.007, .005), (.018, .004), (.018, 0))] for z in (-.42, .52)], ALU, 3, .8)
            for z in np.linspace(-.38, .48, 18): lathe(m(A(x, -.5002, z)), (0, 1, 0), [(0, .0036), (.0004, .0034)], SEAL, 10)
        pad(m(A(.27, -.515, -.79)), (1, 0, 0), (0, 0, -1), .36, .24, .006, SEAL, .02, .003)  # heel plate
        for i in range(-4, 5): tube(m([A(.27-.165, -.5085, -.79+i*.024), A(.27+.165, -.5085, -.79+i*.024)]), .0022, PLASTIC, 6)
    both(f)

def pedestal():
    # same outer size as before: the trim wheel and its scale stay in front
    out = outline(.2, .2, .022, 5)
    loft([[A(p[0]*(1+k), y, -.8-p[1]*(1+k)+dz) for p in out] for y, k, dz in ((-.525, .10, .008), (-.50, .06, .005), (-.47, .015, .001), (-.44, 0, 0), (-.115, 0, 0))], DARK, 0, .3)
    fbox((-.052, -.24, -.6985), (.044, .156, .008), SEAL, .003, 3)
    # housing of the fuel selector
    cushion((0, -.528, -.590), (1, 0, 0), (0, 0, -1), .186, .238, .056, DARK, .035, .018, .0, 6, 5); lathe((0, -.474, -.6), (0, 1, 0), [(0, .056), (.004, .055), (.006, .051), (.0065, .049)], PLASTIC, 36, .45); lathe((0, -.4695, -.6), (0, 1, 0), [(0, .046), (.005, .045), (.007, .041), (.0072, .010)], METAL, 36, .45)
    R = []
    for a in np.linspace(-1, 1, 13):  # handle, points to BOTH
        w = .0105*max(1-abs(a)**5, .0)**.5+.0015; hh = .013*max(1-abs(a)**6, 0)**.5+.002; R.append([A(w*np.sign(np.cos(b))*abs(np.cos(b))**.7*(1-.35*max(a, 0)), -.4625+hh+hh*np.sign(np.sin(b))*abs(np.sin(b))**.7, -.608-.045*a) for b in np.linspace(0, 2*np.pi, 16, endpoint=False)])
    loft(R, WHITE, 3, .2); fbox((0, -.4357, -.640), (.0025, .0012, .018), RED, .0005, 1)
    for x in (-.075, .075):
        for z in (-.50, -.69): lathe((x, -.4735, z), (0, 1, 0), [(0, .0055), (.0015, .005), (.002, .002)], METAL, 12)
    # fuel shut-off, a red knob low on the pedestal
    lathe((.030, -.418, -.700), (0, 0, 1), [(0, .013), (.004, .012), (.005, .0065), (.014, .0065), (.016, .0125), (.030, .0135), (.034, .012), (.0345, .001)], RED, 24)
    # microphone with its cord
    fbox((.045, -.300, -.688), (.040, .062, .024), SEAL, .008, 4); fbox((.045, -.300, -.6755), (.026, .034, .003), GREY, .001, 2)
    for i in range(-3, 4): tube([(.034, -.300+i*.0045, -.6737), (.056, -.300+i*.0045, -.6737)], .0009, SEAL, 6)
    t = np.linspace(0, 1, 120); c = spline([(.045, -.331, -.688), (.050, -.40, -.665), (.066, -.43, -.672), (.078, -.36, -.697), (.080, -.29, -.705)], 40); k = np.linspace(0, len(c)-1, 100); P = np.array([[np.interp(i, range(len(c)), c[:, j]) for j in range(3)] for i in k]); W = np.arange(100)*2*np.pi/6; tube(P+np.c_[np.cos(W)*.0042, np.zeros(100), np.sin(W)*.0042], .0016, SEAL, 5, 1, 3)

def trim_beads():  # the rim of the trim wheel has knobs all round; the mark of the wheel stays free
    put('mesh trimW')
    for k in range(1, 18):
        a = 2*np.pi*k/18; c = A(-.052, -.24+.0585*np.cos(a), -.722+.0585*np.sin(a)); u = A(0, np.cos(a), np.sin(a)); lathe(c, u, [(-.004, .0062), (0, .0066), (.0035, .0056), (.0058, .0034), (.0066, .0006)], SEAL, 10, .2)
    put('mesh cabin')

def flap_plate():  # surround of the flap lever: raised rim with notches for the four positions
    R = []
    zp = lambda y: -.8+(.34-y)*.04395
    for a, b in ((.0, 0), (.0, .003), (-.0012, .0045), (-.0035, .0045), (-.0048, .003), (-.0048, 0)): q = outline(.036+2*a, .086+2*a, .007+a, 5); R.append([A(.135+p[0], -.062+p[1], zp(-.062+p[1])+b) for p in q])
    loft(R, GREY, 0, .4); q = outline(.027, .077, .003, 3); loft([[A(.135+p[0], -.062+p[1], zp(-.062+p[1])+.0010) for p in q], [A(.135+p[0]*.05, -.062+p[1]*.05, zp(-.062)+.0010) for p in q]], SEAL, 2, .4)

def pedals():
    put('mesh ped')
    t = 2*np.arcsin(.1494381); up, nz = A(0, np.cos(t), np.sin(t)), A(0, -np.sin(t), np.cos(t))
    for x in (-.335, -.185, .185, .335):
        c = A(x, -.355, -.965); pad(c-nz*.009, (1, 0, 0), up, .085, .112, .018, SEAL, .016, .005, 6, 4)
        for i in range(4):
            for k in (-1, 0, 1): pad(c+up*(i-1.5)*.0245+A(k*.0245, 0, 0)+nz*.0080, (1, 0, 0), up, .0195, .0195, .0030, PLASTIC, .003, .001, 2, 1)
        o = c-up*.052; tube([o-A(.046, 0, 0)-nz*.004, o+A(.046, 0, 0)-nz*.004], .0065, METAL, 12); bow([c-nz*.012+up*.02, c-nz*.03-up*.03, A(x, -.45, -1.0), A(x, -.515, -1.005)], [.008, .009, .009, .010], ALU, 12, 4)
    for q in (-1, 1): tube([(q*.14, -.49, -1.0), (q*.38, -.49, -1.0)], .011, ALU, 16)
    put('mesh cabin')

# ---------------------------------------------------------------- seats
def seat(q):
    X = .27*q; u = A(1, 0, 0); tb, tk = .07, .19; f, n = A(0, -np.sin(-tb), -np.cos(tb)), None
    f = A(0, np.sin(tb), -np.cos(tb)); n = A(0, np.cos(tb), np.sin(tb)); C = lambda x, y, z: A(X+x, -.205, .14)+n*y-f*z  # seat pan: x, height, back
    cushion(C(0, -.055, 0), u, f, .455, .475, .100, LEATHER, .055, .032, .004, 6, 6, .02)          # base with the side rolls
    cushion(C(0, .030, -.012), u, f, .335, .440, .030, FABRIC, .040, .022, .010, 6, 5)           # middle
    for z in (-.09, .03): P = [C(x, .0697-.0022*(x/.16)**2, z) for x in np.linspace(-.155, .155, 7)]; tube(P, .0016, DARK, 6, 0)
    b = A(0, np.cos(tk), np.sin(tk)); nb = A(0, np.sin(tk), -np.cos(tk)); D = lambda x, y, z: A(X+x, .12, .405)+b*y+nb*z        # back: x, up, forward
    cushion(D(0, .012, -.045), -u, b, .455, .600, .078, LEATHER, .095, .034, .004, 8, 6, .012)       # shell and side rolls, faces forward (b x u)
    cushion(D(0, -.02, .022), -u, b, .315, .490, .030, FABRIC, .055, .022, .012, 7, 5)
    for y in (-.12, .06): tube([D(x, y, .0628-.003*(x/.15)**2) for x in np.linspace(-.146, .146, 7)], .0016, DARK, 6, 0)
    pad(D(0, 0, -.053), u, b, .39, .50, .012, WARM, .07, .006, 6, 3)
    cushion(D(0, -.10, -.066), u, b, .30, .20, .016, LEATHER, .03, .010, .004, 5, 4)               # pocket on the back
    # head rest: stays where it was
    cushion(D(0, .372, -.020), -u, b, .245, .150, .046, LEATHER, .050, .030, .004, 6, 5, .030); cushion(D(0, .372, .012), -u, b, .165, .092, .020, FABRIC, .035, .015, .006, 6, 4)
    for x in (-.06, .06): tube([D(x, .26, -.012), D(x, .33, -.012)], .006, METAL, 12); lathe(D(x, .309, -.012), b, [(0, .013), (.004, .012), (.006, .007)], PLASTIC, 16)
    # legs, frame, handle for sliding, hinge covers
    for x in (-.155, .155):
        bow([(X+x, -.500, -.07), (X+x, -.40, -.05), (X+x, -.285, -.035)], .011, ALU, 14, 4); bow([(X+x, -.500, .33), (X+x, -.40, .32), (X+x, -.27, .315)], .011, ALU, 14, 4); tube([(X+x, -.492, -.09), (X+x, -.492, .35)], .010, ALU, 14)
    tube([(X-.155, -.44, -.06), (X+.155, -.44, -.06)], .008, ALU, 12); bow([(X-.10, -.40, -.05), (X-.10, -.385, -.13), (X-.06, -.38, -.155), (X+.06, -.38, -.155), (X+.10, -.385, -.13), (X+.10, -.40, -.05)], .006, ALU, 10, 5)
    fbox(A(X, -.275, .13), (.40, .020, .42), SEAL, .008, 3, quat(u, tb))
    for s in (-1, 1): c = A(X+s*.226, -.135, .375); lathe(c, (s, 0, 0), [(-.012, .040), (.004, .039), (.009, .034), (.011, .012)], PLASTIC, 28)
    # lap belt across the cushion: two halves and the buckle
    top = lambda x: np.interp(abs(x), [0, .06, .12, .150, .166, .19, .207, .222, .2285], [.0708, .0701, .068, .0625, .0530, .0475, .0445, .030, .010])+.0016
    for x0, x1 in ((-.2285, -.012), (.035, .2285)): xs = [x for x in (-.2285, -.226, -.222, -.214, -.205, -.19, -.170, -.160, -.150, -.12, -.06, -.012, .035, .06, .12, .150, .160, .170, .19, .205, .214, .222, .226, .2285) if x0 <= x <= x1]; P = np.array([C(x, top(x), .085+.02*x) for x in xs]); d = np.gradient(P, axis=0); N = np.cross(d, f); N *= np.sign((N@n+1e-9*1))[:, None]; N = np.where((np.abs(np.array(xs)) > .2284)[:, None], A(1, 0, 0)*np.sign(np.array(xs))[:, None], N); strap(P, N, .044, SEAL, .0016)
    o = C(.012, .0765, .085); Qb = quat(u, tb); fbox(o, (.050, .014, .052), PLASTIC, .004, 3, Qb); fbox(o+n*.0068, (.026, .003, .030), RED, .001, 2, Qb); fbox(C(-.022, .0745, .085), (.040, .004, .050), METAL, .0015, 2, Qb)

def bench():
    u = A(1, 0, 0); t = .06; f, n = A(0, np.sin(t), -np.cos(t)), A(0, np.cos(t), np.sin(t)); tk = .16; b, nb = A(0, np.cos(tk), np.sin(tk)), A(0, np.sin(tk), -np.cos(tk))
    cushion(A(0, -.215, 1.06), u, f, .985, .49, .105, LEATHER, .05, .032, .003, 5, 4)
    for q in (-1, 1):
        cushion(A(q*.245, -.118, 1.055), u, f, .400, .45, .026, FABRIC, .045, .020, .012, 5, 4)
        D = lambda x, y, z: A(q*.240+x, .155, 1.315)+b*y+nb*z; cushion(D(0, 0, -.045), -u, b, .470, .575, .085, LEATHER, .075, .034, .004, 5, 4, .02); cushion(D(0, -.02, .028), -u, b, .340, .455, .030, FABRIC, .05, .022, .012, 5, 4)
        for y in (-.10, .07): tube([D(x, y, .0692-.003*(x/.16)**2) for x in np.linspace(-.155, .155, 5)], .0016, DARK, 6, 0)
        # lap belts lying on the bench
        P = spline([A(q*.245-.20, -.105, 1.27), A(q*.245-.19, -.085, 1.15), A(q*.245-.10, -.0765, 1.04), A(q*.245+.02, -.0755, 1.02)], 5); strap(P, n, .044, SEAL, .0018); fbox(A(q*.245+.045, -.070, 1.018), (.06, .012, .048), PLASTIC, .004, 3)
    loft([[A(x, y, z) for x in (-.5, .5)] for y, z in ((-.13, .83), (-.20, .845), (-.53, .87))], DARK, 4, .5)

def baggage():  # bay behind the rear seats with a low floor, behind it a wall and the shelf in the tail
    w = lambda y, z: float(np.interp(y, section(z)[1], section(z)[0]) if y > YB else XW(y, z))+.008; ZB = 1.86; f = np.linspace(-1, 1, 9)
    loft([[A(w(.0, z)*s, y, z) for s in f] for z, y in ((1.40, -.53), (1.405, -.24), (1.42, -.225), (1.46, -.22), (1.65, -.22), (ZB+.01, -.22))], FLOOR, 4, .3)
    loft([[A(w(max(y, .0), z)*s, y, z) for s in f] for y, z in ((-.23, ZB), (.0, ZB+.004), (.30, ZB+.010), (.372, ZB+.014), (.386, ZB+.020), (.392, ZB+.034), (.392, 2.0), (.392, ZEND+.004))], WALL, 4, .5)
    both(lambda m, q: [lathe(m(A(.31, -.219, z)), (0, 1, 0), [(0, .016), (.004, .015), (.005, .010), (.003, .008)], METAL, 20) for z in (1.52, 1.78)])
    # bar in the middle of the rear window
    zz = np.linspace(1.32, 2.10, 12); loft([[on_c(z, x, o) for x, o in ((-.026, -.030), (-.026, .000), (-.022, .003), (.022, .003), (.026, .000), (.026, -.030))] for z in zz], WALL, 4, .5)

def main(f):
    s = open(f, encoding='utf8').read(); a, b = '# cabin\n', '# cabin end\n'
    if s.count(a) != 1 or s.count(b) != 1: sys.exit('no "# cabin" and "# cabin end" in '+f)
    put('mesh cabin'); bot, _ = shell(); screen(); glareshield(); panel_edges(bot); doors(); roof(); floor(); pedestal(); trim_beads(); flap_plate(); pedals(); seat(-1); seat(1); bench(); baggage()
    open(f, 'w', encoding='utf8').write(s[:s.index(a)+len(a)]+'\n'.join(OUT)+'\n'+s[s.index(b):]); print(f, len(OUT), 'lines,', sum(map(len, OUT)), 'characters')
if __name__ == '__main__': main(sys.argv[1])
