#!/usr/bin/env python3
# Main panel, lining, consoles, seats and trim of the A320: writes the lines between "# main panel" and "# main panel end", "# FCU" and "# FCU end", "# levers" and "# levers end" and between "# lining" and "# lining end" in [cockpit] of the plane file. Everything else in that file is edited by hand and stays.
# Usage: python3 tools/cockpit_a320.py flugzeuge/a320.flugzeug
# x right, y up, z to the back. Every surface that is smooth in reality is one loft, or several that share their border points and their tangent there (skin()).
import sys, numpy as np
A = lambda *p: np.array(p, float)
OUT = []
LINING, SEAL, DARK, PLASTIC, BLUE, METAL, GREY, RED, WHITE, DOOR, GLASS = 53, 3, 52, 44, 40, 4, 19, 18, 45, 53, 61
LEATHER, CLOTH, STRIPES, INSIDE, CARPET = 54, 55, 56, 57, 58  # inside2..inside6 in [paint]; LINING is inside1

def num(v, d=4):
    s = ('%.*f' % (d, v)).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s.replace('0.', '.', 1) if s.startswith('0.') else s.replace('-0.', '-.', 1) if s.startswith('-0.') else s
def pts(P, d=4): return ' '.join(num(c, d) for p in P for c in p)
def put(*w): OUT.append(' '.join(str(x) for x in w))
def note(s): OUT.append('# ' + s)
def norm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def mir(P): return np.asarray(P, float) * A(-1, 1, 1)
def loft(R, mat, flags=4, crease=.3, d=4):  # flags: 1 cap first row, 2 cap last row, 4 rows are open lines
    R = np.asarray(R); put('loft', R.shape[0], R.shape[1], pts(R.reshape(-1, 3), d), mat, flags, crease)
def both(f):  # f(m, q): m mirrors points, q = 1 right, -1 left. Only the right half is written, the game mirrors it (mark, again); lettering, hinges and click zones cannot be mirrored
    i = len(OUT); f((lambda P: np.asarray(P, float)), 1)
    if any(l.split()[0] in ('plate', 'pivot', 'hot', 'pane', 'text', 'face', 'quaduv', 'toggle', 'knob') for l in OUT[i:]): f((lambda P: np.asarray(P, float) * A(-1, 1, 1)), -1)
    else: OUT.insert(i, 'mark'); put('mesh cabin'); put('again 0 0 0 1')
def bez(p0, t0, p1, t1, ts):  # Hermite curves between two rows of points; axis 0 = t
    t = np.asarray(ts, float)[:, None, None]; a, b = np.asarray(p0), np.asarray(p1)
    return (2*t**3-3*t**2+1)*a + (t**3-2*t**2+t)*np.asarray(t0) + (3*t**2-2*t**3)*b + (t**3-t**2)*np.asarray(t1)
def steps(n, e=.012): return np.r_[0, e, np.linspace(0, 1, n+1)[1:-1], 1-e, 1]  # narrow first and last row: the border then has the true normal and the neighbour continues without a visible seam
def tube(P, r, mat, seg=12, caps=1, d=4):
    P = np.asarray(P, float); r = np.broadcast_to(r, (len(P),)); put('tube', len(P), pts(P, d), ' '.join(num(x, 5) for x in r), mat, seg, 1, caps)
def bend(P, r, n=6):  # polyline with rounded corners
    P = [A(*p) for p in P]; o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a-b, c-b; k = min(r, np.linalg.norm(u)*.49, np.linalg.norm(v)*.49); s, e = b+norm(u)*k, b+norm(v)*k
        o += [(1-t)**2*s+2*t*(1-t)*b+t*t*e for t in np.linspace(0, 1, n+1)]
    return np.array(o+[P[-1]])
def quat(ax, w): ax = norm(ax); return '1 '+' '.join(num(c, 6) for c in (*(ax*np.sin(w/2)), np.cos(w/2)))
def rbox(c, s, mat, r, q='0'): put('rbox', pts([c]), pts([s]), mat, r, q)
def box(c, s, mat, q='0'): put('box', pts([c]), pts([s]), mat, q)
def slab(c, w, l, t, mat, a=0): put('fbox', pts([A(*c)]), pts([(w, 2*t, l)]), mat, num(t*.6, 5), 2, quat(A(1, 0, 0), a) if a else 0)  # rib or tread: w to the side, l lengthwise, its upper half stands out of the surface by t; a: tilt round x
def quad(a, b, c, d, mat): put('quad', pts([a, b, c, d]), mat)
def outline(w, h, r, n=5):  # rounded rectangle round 0,0
    r = min(r, w*.499, h*.499); o = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for a in np.linspace(0, np.pi/2, n+1): o.append((sx*(w/2-r)+r*np.cos(a+k*np.pi/2), sy*(h/2-r)+r*np.sin(a+k*np.pi/2)))
    return np.array(o)
def pad(c, u, v, w, h, t, mat, r=.01, e=.004, n=None, k=None, back=.0, crease=.35, d=4):  # plate with rounded corners (r) and rounded edge (e), t thick, standing on the plane c u v
    n = n or (5 if r > .012 else 3); k = k or (4 if e > .005 else 3 if e > .003 else 2 if e > .001 else 1)  # steps of the corners and of the edge: no more than can be seen
    c, u = A(*c), norm(u); nn = norm(np.cross(u, v)); v = norm(np.cross(nn, u)); R = []
    def ring(i, z): q = outline(w-2*i, h-2*i, max(r-i, .0004), n); R.append(c+q[:, :1]*u+q[:, 1:]*v+z*nn)
    ring(0, -back); ring(0, t-e)
    for a in np.linspace(0, np.pi/2, k+1)[1:]: ring(e*(1-np.cos(a)), t-e+e*np.sin(a))
    ring(e*1.35, t); loft(R, mat, 2, crease, d)
def sq(a, e): return np.sign(a)*np.abs(a)**e
def superring(c, u, v, a, b, e=.55, n=24):  # superellipse, e = 1 circle, small = square
    t = np.arange(n)/n*2*np.pi+1e-3; return A(*c)+np.outer(sq(np.cos(t), e)*a, u)+np.outer(sq(np.sin(t), e)*b, v)
def strap(P, N, w, mat, t=.002, n0=None):  # belt along points P with surface normals N
    P, N = np.asarray(P, float), norm(N); D = norm(np.gradient(P, axis=0)); S = norm(np.cross(D, N)); R = []
    for x, z in ((-1, 0), (-1, .7), (-.93, 1), (.93, 1), (1, .7), (1, 0)): R.append(P+S*w/2*x+N*t*z)
    loft(np.array(R).transpose(1, 0, 2), mat, 3, .5)

# ---------------------------------------------------------------- shell: window frames, posts, sill, side walls, ceiling
EYE, MID = A(-.53, 1.15, -14.02), A(0, 1.05, -13.9)
NS, NC, M = 8, 8, 16  # samples of a window side and corner
CEIL = 40  # ceiling: the paint of the panels
RL, GL = .014, .046  # radius of the lip, glass plane behind the lining: where the seal reaches in furthest
PANES = [([(.052, .845, -15.250), (.900, .860, -14.830), (.760, 1.300, -14.470), (.052, 1.270, -14.860)], (.030, .032, .030, .016), (.040, .040, .040, .040)),  # outer face of the glass, measured on photos: lower front, lower rear, upper rear, upper front
         ([(.970, .880, -14.710), (1.320, .785, -14.080), (.990, 1.290, -14.080), (.860, 1.280, -14.390)], (.030, .032, .030, .032), (.050, .045, .045, .050)),
         ([(1.430, .770, -13.950), (1.520, .775, -13.490), (1.215, 1.290, -13.500), (1.110, 1.290, -13.940)], (.030, .040, .030, .032), (.045, .060, .130, .045))]
def inner(q):  # corners of the opening in the lining: the pane moved into the room
    q = np.array(q, float); n = norm(np.cross(q[1]-q[0], q[3]-q[0])); n = n if n@(q.mean(0)-A(0, 1.0, -13.9)) > 0 else -n; return q-n*(GL+.006)
WIN = [(inner(q), o, r) for q, o, r in PANES]
class Window:
    def __init__(s, w, off, rc):
        s.rc = rc; w = np.array(w, float); s.n = norm(np.cross(w[1]-w[0], w[3]-w[0])); s.n = s.n if s.n@(w.mean(0)-A(0, 1.0, -13.9)) > 0 else -s.n
        s.c = w.mean(0); s.u = norm(w[1]-w[0]-(w[1]-w[0])@s.n*s.n); s.v = norm(np.cross(s.n, s.u)); s.v = s.v if s.v@(w[3]-w[0]) > 0 else -s.v
        s.p = np.array([((q-s.c)@s.u, (q-s.c)@s.v) for q in w]); s.off = off; s.k = np.linalg.solve(np.c_[np.ones(4), s.p, s.p[:, 0]*s.p[:, 1]], [(q-s.c)@s.n for q in w])  # the panes are slightly twisted: height over the mean plane = k . (1, u, v, uv)
        s.d = [norm(s.p[(j+1) % 4]-s.p[j]) for j in range(4)]; s.o = [A(e[1], -e[0]) for e in s.d]  # side directions, normals pointing away from the pane
    def corner(s, j, a, b):  # point where side j-1, moved out by a, meets side j, moved out by b
        i = j-1; m = np.array([s.o[i], s.o[j]]); return s.p[j]+np.linalg.solve(m, A(a, b))
    def at(s, q, z=0): return s.c+np.outer(q[:, 0], s.u)+np.outer(q[:, 1], s.v)+np.outer(z+s.k[0]+q@s.k[1:3]+s.k[3]*q[:, 0]*q[:, 1], s.n)
    def ring(s, a):  # rounded outline moved out by a, 4*M points, side j = points j*M .. (j+1)*M
        o = [None]*(4*M)
        for j in range(4):
            r = s.rc[j]+a; c = s.corner(j, -s.rc[j], -s.rc[j]); w0, w1 = np.arctan2(*s.o[j-1][::-1]), np.arctan2(*s.o[j][::-1]); w1 += 2*np.pi*round((w0-w1)/2/np.pi)
            for k in range(NC+1): t = w0+(w1-w0)*k/NC; o[(j*M-NC//2+k) % (4*M)] = c+r*A(np.cos(t), np.sin(t))
        for j in range(4):
            a0, a1 = o[j*M+NC//2], o[j*M+NC//2+NS]
            for k in range(1, NS): o[j*M+NC//2+k] = a0+(a1-a0)*k/NS
        return np.array(o)
    def border(s):  # square outline at the distances off
        k = [s.corner(j, s.off[j-1], s.off[j]) for j in range(4)]; o = []; q = s.ring(RL)
        for j in range(4):
            a, b = k[j], k[(j+1) % 4]; L = np.linalg.norm(b-a); m0, m1 = (q[j*M+NC//2]-a)@s.d[j]/L, (q[j*M+NC//2+NS]-a)@s.d[j]/L
            t = np.r_[np.linspace(0, m0, NC//2+1), np.linspace(m0, m1, NS+1)[1:], np.linspace(m1, 1, NC//2+1)[1:]][:M]; o += [a+(b-a)*x for x in t]
        return np.array(o)
    def side(s, j, f=None): B = s.at(s.border()) if f is None else f; return np.array([B[(j*M+k) % (4*M)] for k in range(M+1)])
    def away(s, j): q = s.side(j, s.border()); o = s.o[j]; return o[0]*s.u+o[1]*s.v+np.outer(s.k[1]*o[0]+s.k[2]*o[1]+s.k[3]*(q[:, 1]*o[0]+q[:, 0]*o[1]), s.n)
    def frame(s, m):
        b, q = s.border(), s.ring(RL); rows = [s.at(b), s.at(b+(q-b)*.06), s.at(b+(q-b)*.97), s.at(q)]
        for t in np.linspace(0, np.pi/2, 6)[1:]: rows.append(s.at(s.ring(RL*(1-np.sin(t))), RL*(1-np.cos(t))))
        rows.append(s.at(s.ring(0), .020)); rows.append(s.at(s.ring(0), .0355)); loft([m(r) for r in rows], LINING, 0)
        bead = [(.001, .034), (-.002, .0325), (-.005, .034), (-.0072, .0375), (-.0082, .042), (-.0085, .046), (-.007, .050), (.0, .052)]
        loft([m(s.at(s.ring(a), z)) for a, z in bead], SEAL, 0, .2)
        loft([m(s.at(s.ring(-.004)[::2], .051)), m(s.at(b[::2], .051))], DARK, 0, d=3)  # outer edge of the wall
    def glass(s, m):  # one pane up to the wall behind the seal
        c = [s.corner(j, 0, 0) for j in range(4)]; t = np.linspace(0, 1, 5)
        loft([m(s.at(np.array([(c[0]*(1-x)+c[1]*x)*(1-y)+(c[3]*(1-x)+c[2]*x)*y for x in t]), GL)) for y in t], GLASS, 4, .2)
def grid_normals(G):
    a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); n = norm(np.cross(a, b)); s = np.sign((n*(G-MID)).sum(-1, keepdims=True)); return n*np.where(s == 0, 1, s)
def outer(G, h=.05):  # outer skin of a strip, coarse
    H = G+grid_normals(G)*h; i = sorted({*range(0, G.shape[0], 5), G.shape[0]-1}); j = sorted({*range(0, G.shape[1], 4), G.shape[1]-1}); loft(H[np.ix_(i, j)], DARK, d=3)
def strip(p0, d0, p1, d1, ts, k=1.):  # patch between two borders whose tangent directions are given
    c = np.linalg.norm(p1-p0, axis=1, keepdims=True); return bez(p0, norm(d0)*c*np.reshape(np.broadcast_to(k, (len(p0),)), (-1, 1)), p1, norm(d1)*c*np.reshape(np.broadcast_to(k, (len(p0),)), (-1, 1)), ts)
def soften(T, n=2):
    for _ in range(n): T = np.r_[T[:1], (T[:-2]+2*T[1:-1]+T[2:])/4, T[-1:]]
    return norm(T)
def blur(P, T, w):  # directions T along the line P, averaged over about the length w
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.gradient(l)[None]*np.exp(-((l[:, None]-l[None])/w)**2); return norm(g@T)
def head(r, o=None):  # points of the ceiling strip at the fractional row r of every column; o: that far over it
    r = np.clip(np.broadcast_to(r, (HEAD.shape[1],)), 0, HEAD.shape[0]-1.0001); i = r.astype(int); f = (r-i)[:, None]; c = np.arange(HEAD.shape[1]); g = lambda G: G[i, c]*(1-f)+G[i+1, c]*f; return g(HEAD) if o is None else g(HEAD)-norm(g(grid_normals(HEAD)))*o
W1, W2, W3 = [Window(*w) for w in WIN]
ZR = -12.65  # rear wall
KP = steps(8, .02)
def shell():
    global SILL, WALL, HEAD, ARCH, EDGE, POST1, POST2, AFT
    note('window frames: lining with a rounded lip, black seal, outer edge; glass')
    for w in (W1, W2, W3): both(lambda m, q: (w.frame(m), w.glass(m)))
    # posts, bottom to top
    rev = lambda a: a[::-1]
    one = lambda v, n: np.repeat(v[None], n, 0)
    P1 = strip(W1.side(1), W1.away(1), rev(W2.side(3)), -rev(W2.away(3)), KP); P2 = strip(W2.side(1), W2.away(1), rev(W3.side(3)), -rev(W3.away(3)), KP)
    c = rev(W1.side(3)); PC = strip(mir(c), rev(mir(W1.away(3))), c, -rev(W1.away(3)), steps(6, .03))
    e = W3.side(1); t = np.linspace(0, 1, M+1)[:, None]; K = steps(9)
    far = A(1.585, e[0, 1]+.0, ZR)*(1-t)+A(1.330, e[-1, 1]+.03, ZR)*t; far[:, 0] += .012*np.sin(np.pi*t[:, 0])
    PA = strip(e, W3.away(1), far, one(A(0, 0, 1), M+1), K); POST1, POST2, AFT = P1, P2, PA
    note('posts between the windows, side wall behind them')
    loft(PC, LINING); outer(PC)
    for G in (P1, P2, PA): both(lambda m, q: loft(m(G), LINING)); both(lambda m, q: outer(m(G)))
    def chain(lo):  # border under (lo) or above the windows from the middle to the rear wall, with the direction in which the wall goes on
        p, d = [], []
        def add(P, D): p.extend(P); d.extend(D)
        for w, post in ((W1, P1), (W2, P2), (W3, PA)):
            s = w.side(0) if lo else rev(w.side(2)); D = w.away(0) if lo else rev(w.away(2)); add(s[1 if p else 0:], D[1 if p else 0:])
            a, b = (post[:, 0], post[:, 1]) if lo else (post[:, -1], post[:, -2]); add(a[1:], norm(a-b)[1:])
        cen = PC[:, 0] if lo else PC[:, -1]; cd = norm(cen-(PC[:, 1] if lo else PC[:, -2])); p, d = np.array(p), np.array(d); full = np.r_[mir(p)[::-1], cen[1:-1], p]; fd = np.r_[mir(d)[::-1], cd[1:-1], d]; return full, blur(full, soften(fd), .03)
    note('sill and side wall down to the console')
    p, d = chain(True); n = len(p); fl = np.cross(np.gradient(p, axis=0), A(0, 1, 0)); fl = norm(fl*A(1, 0, 1)); fl *= np.sign((fl*(p-MID)).sum(1, keepdims=True)); lo = p+fl*.016; lo[:, 1] = .655; lo[:, 0] = np.where(abs(p[:, 0]) > 1.38, np.sign(p[:, 0])*np.maximum(abs(lo[:, 0]), abs(p[:, 0])), lo[:, 0])
    k = np.clip((-14.70-p[:, 2])/.06, 0, 1)*np.clip(1.6-abs(p[:, 0])*.0, 0, 1); lo[:, 0] += fl[:, 0]*.11*k; lo[:, 2] += fl[:, 2]*.11*k  # beside and in front of the main panel it goes out of the way
    SILL = strip(p, d, lo, one(A(0, -1, 0), n), steps(12, .015), .75); loft(SILL, LINING); outer(SILL); WALL = lo
    lw = lo+fl*.03; low = np.array([lw*A(1, 0, 1)+A(0, .67, 0), lw*A(1, 0, 1)+A(0, .33, 0), lw*A(1, 0, 1)+A(0, -.01, 0)]); loft(low[:, ::2], DARK, d=3); outer(low)
    note('window heads, cove and ceiling up to the overhead panel')
    p, d = chain(False); h = (n+1)//2-1; r = p[h:]; k = len(r)-1; Kc = len(PC)//2
    ye = lambda z: np.where(z < -14.0148, 1.365+(z+14.496)*.4663, np.minimum(1.5894+(z+14.0148)*.36, 2.05))-.007  # the two overhead panels lie in these planes
    ix = np.cumsum([Kc, M, len(KP)-1, M, len(KP)-1, M]); E = np.zeros_like(r); T = np.zeros_like(r)
    i0, i1 = ix[0]+12, ix[1]+1  # these points of the window head lead to the ends of the rounded corner of the panel: every line of the strip then runs the short way and none crosses its neighbour
    for i in range(k+1):
        f = lambda a, b: (i-a)/(b-a)
        if i <= i0: x, z, a = .300*r[i, 0]/r[i0, 0], -14.505, 0
        elif i <= i1: a = f(i0, i1)*np.pi/2; x, z = .300+.064*np.sin(a), -14.405-.10*np.cos(a)
        else: x, a = .364, np.pi/2; z = np.interp(i, [i1, ix[2], ix[3], ix[4], ix[5]], [-14.405, -14.34, -14.02, -13.93, -13.50]) if i <= ix[5] else r[i, 2]
        s = np.clip((-13.05-z)/.25, 0, 1); E[i] = x, ye(z), z; T[i] = norm(A(-np.sin(a), .34*np.cos(a)+.06*np.sin(a)*s, .94*np.cos(a)))
    T = blur(E, soften(T, 3), .08); E = np.r_[mir(E)[::-1], E[1:]]; T = np.r_[mir(T)[::-1], T[1:]]; T[len(T)//2, 0] = 0; T = norm(T); EDGE = E
    kf = np.interp(np.abs(np.arange(len(p))-h), [ix[2], ix[4]], [.5, .85]); HEAD = strip(p, d, E, T, steps(16, .012), kf); outer(HEAD)
    global BEAM; j = np.abs(np.arange(len(p))-h); BEAM = np.interp(j, [0, ix[0]+6, ix[0]+12, ix[1], ix[1]+5, ix[2]+4, ix[5], k], [13.4, 13.2, 11.5, 7.0, 5.2, 4.2, 4.2, 4.6]); g = np.exp(-(np.arange(-9, 10)/4)**2); BEAM = np.convolve(np.pad(BEAM, 9, 'edge'), g/g.sum(), 'valid')
    loft([head((BEAM+.45)*t) for t in np.linspace(0, 1, 11)], LINING); loft([head(BEAM-.45)]+[head(BEAM+(18-BEAM)*t) for t in np.linspace(0, 1, 11)], CEIL)  # they overlap under the beam
    # rounded lip round the overhead panel, then the flat ceiling behind it
    j = [i for i in range(len(E)) if E[i, 2] <= -13.215]; j = [j[0]-1]+j+[j[-1]+1]; q = E[j].copy(); q[[0, -1], 2] = -13.212; q[[0, -1], 1] = ye(q[[0, -1], 2]); back = np.array([(x, ye(-13.212), -13.212) for x in np.linspace(.35, -.35, 9)])
    C = A(0, 0, -13.80); loop = np.r_[q, back]; inw = np.zeros_like(loop)
    for i, v in enumerate(loop): inw[i] = norm(A(-np.sign(v[0]) if abs(v[0]) > .345 else 0, 0, 1 if v[2] < -14.40 else -1 if v[2] > -13.22 else 0))
    rr = [loop+inw*.007*(1-np.cos(a))+A(0, .007*np.sin(a), 0) for a in np.linspace(0, np.pi/2, 5)]; loft(rr+[rr[-1]+A(0, .05, 0)], LINING, 0)
    z = E[E[:, 2] > -13.212][:, 2]; z = np.unique(np.r_[-13.212, z]); g = np.array([[(x, float(ye(v)), v) for x in np.r_[-.364, -.360, np.linspace(-.35, .35, 9), .360, .364]] for v in z]); loft(g, CEIL)
    m = len(E)//2; roof = np.array([E[m-len(E[m:])+1:m+1][::-1], E[m:]]).transpose(1, 0, 2)*A(1.25, 1, 1)+A(0, .10, 0); roof = roof[roof[:, 0, 2] > -14.48]; y0, z0 = roof[0, 0, 1:]; front = [[(q*.5, y0+a, z0-b) for q in (-1, 1)] for a, b in ((-.12, .16), (-.04, .10), (0, .004))]; loft(np.r_[front, roof[:-1:3], roof[-1:]], DARK, d=3)  # laps over the outer skin in front and on both sides
    loft([[(x, float(ye(z))+.045, z) for x in (-.40, .40)] for z in (-14.16, -14.0148, -13.6, -13.1)], DARK)  # behind the joints of the overhead panels
    # section at the rear wall
    ARCH = np.r_[[(WALL[-1, 0], -.01, ZR), (WALL[-1, 0], .33, ZR)], SILL[::-1, -1], PA[-1, 1:], HEAD[1:, -1], [(0, float(ye(ZR)), ZR)]]

def find(G, p):  # nearest grid point of a strip and the normal there that points into the room
    N = -grid_normals(G); i = np.unravel_index(((G-A(*p))**2).sum(-1).argmin(), G.shape[:2]); return G[i], N[i], i, N
def frame_at(n, up=(0, 1, 0)):  # u, v so that u x v = n and v is mostly up
    n = norm(n); v = norm(A(*up)-(A(*up)@n)*n); return np.cross(v, n), v
def seam(P, N, w=.0022): strap(P, N, w, DARK, .0006)
def leaf(c, u, v, w, h, t, mat, r=.02, e=.005): q = norm(np.cross(u, v)); pad(c, u, v, w+.007, h+.007, .0025, SEAL, r+.0035, .001); pad(c, u, v, w, h, t, mat, r, e)  # door or cover with a dark gap round it
def egg(t, p): return (1-min(abs(2*t-1), .9995)**p)**(1/p)  # outline of a pillow, t 0..1, large p = square
def cosp(n): return .5-.5*np.cos(np.pi*np.linspace(0, 1, n))
def lathe(c, ax, prof, mat, seg=28, crease=.4):  # prof: (distance along ax, radius)
    ax = norm(ax); u = norm(np.cross(ax, A(0, 0, 1) if abs(ax[2]) < .9 else A(1, 0, 0))); v = np.cross(ax, u); t = np.arange(seg)/seg*2*np.pi
    loft([A(*c)+ax*z+r*(np.outer(np.cos(t), u)+np.outer(np.sin(t), v)) for z, r in prof], mat, 3, crease)

TAGS = {}; TAG = [100, 2980, 3340, 0]  # next plate, next place in the corner of the art picture that is not lit from behind
def tag(c, u, v, w, h, rows, bg='#f1efe6', fg='#1a1c1e', s=2.8):  # printed label of w x h mm on the plane c u v (v up); rows: text, size
    k = str((w, h, rows, bg, fg)); new = k not in TAGS
    if new:
        if TAG[1]+w*s > 4090: TAG[1] = 2980; TAG[2] += TAG[3]+6; TAG[3] = 0
        TAGS[k] = TAG[1], TAG[2]; TAG[1] += int(w*s)+6; TAG[3] = max(TAG[3], int(h*s)); assert TAG[2]+h*s <= 4094, 'corner full'
    ax, ay = TAGS[k]
    u, v = norm(u), norm(v); o = A(*c)-u*w/2000+v*h/2000; put('plate', TAG[0], pts([o], 5), num(u[0], 7), num(u[1], 7), num(u[2], 7), num(-v[0], 7), num(-v[1], 7), num(-v[2], 7), w, h, ax, ay, num(s, 2), 0); TAG[0] += 1
    put('face 0 0', w, h, .35, 42)
    if not new: return
    put('fill 0 0', w, h, bg); y = (h-sum(q for _, q in rows)*1.45)/2
    for t, q in rows: text(t, w/2, y+q*.72, q, fg, w=.15); y += q*1.45
CB = ['ADIRU 1', 'VHF 1', 'FAC 1', 'ELAC 1', 'DMC 1', 'FCU 1', 'MCDU 1', 'FMGC 1', 'ILS 1', 'VOR 1', 'DME 1', 'ATC 1', 'RA 1', 'FWC 1', 'SDAC 1', 'BSCU 1', 'LGCIU 1', 'PHC 1', 'WHC 1', 'CIDS 1', 'IGN 1', 'EIU 1', 'ECB', 'FIRE 1', 'CPC 1', 'PACK 1', 'STBY', 'CLOCK', 'DFDR', 'ANN LT', 'DOME', 'FLOOD', 'STROBE', 'NAV LT', 'ADR 2', 'SEC 1', 'HF 1', 'CVR', 'TCAS', 'WXR', 'BMC 1', 'SFCC 1', 'VALVE', 'PUMP', 'TANK']
CBR = [(r, c) for r in range(6) for c in range(26) if not ((c*7+r*11) % 13 == 0 or (r, c) in ((1, 8), (1, 9), (3, 17), (4, 4), (4, 5), (5, 21), (5, 22)) or c in ((8, 17), (17,), (8,), (12, 17), (8, 21), (8, 13))[r])]  # breakers there are, in groups with gaps
def breakers():  # breaker panels: overhead behind the overhead panel, and their picture, which the ones on the rear wall use too
    put('plate 36 -.3537 1.78432 -13.48467 .9 0 0 0 -.3048475 -.8467987 786 260 2960 2960 1.4 0'); put('paint 260 #54656f 0')
    for i, (r, c) in enumerate(CBR):
        x, y = 30+c*28, 22+r*42; put('circle', x, y, 8.6, '#0a0c0e - .4'); k = (c*5+r*3) % 11; put('circle', x, y, 6.6, '#14171a', '#2f9e4f' if k == 4 else '#c8a13a' if k == 9 else '#3b444a', 1.2)
        text(CB[(i*7+r) % len(CB)], x, y+13.6, 3.2, '#d6dad6', w=.17); text(('3', '5', '7', '1', '3', '10', '2')[(r*3+c*5) % 7], x+11.2, y-7, 3.4, '#d6dad6', w=.17)
    for r in range(6):
        for x in (8, 778): text('ABCDEF'[r], x, 22+r*42, 5.5, '#d6dad6')
        a = None
        for c in range(27):
            h = (r, c) in CBR
            if h and a is None: a = c
            if not h and a is not None:
                if c-a > 1: line('#aeb6b6', .8, 18+a*28, 39.5+r*42, 18+a*28, 42+r*42, 42+(c-1)*28, 42+r*42, 42+(c-1)*28, 39.5+r*42)
                a = None
    for q in ((-13.48467, 1.78432, -13.73872, 1.69286), (-13.73872, 1.69286, -13.99276, 1.6014)):
        put('quaduv', '-.3537 %s %s .3537 %s %s .3537 %s %s -.3537 %s %s' % tuple(num(v, 5) for v in (q[1], q[0], q[1], q[0], q[3], q[2], q[3], q[2])), '42 .722656 .72334 .991309 .72334 .991309 .810156 .722656 .810156')
    for r, c in CBR:
        for o in (0, 300): x, y = 30+c*28, 22+r*42/260*300*.8667+o if 0 else 22+r*42+o; put('cylinder', x, num(y*(270/260) if o == 0 else 300+(y-300)*(270/260), 2), 6, 5, 0, 7, 3, 8, 1, x, num(y*(270/260) if o == 0 else 300+(y-300)*(270/260), 2))
def room():
    note('floor, rear wall with door, circuit breakers, lockers, folded seat')
    for y, mt in ((0, CARPET), (-.05, DARK)): loft([[(x, y, z) for x in (-w, 0, w)] for z, w in ((-15.35, .98), (-15.0, 1.16), (-14.6, 1.32), (-14.1, 1.47), (-13.5, 1.57), (-12.54, 1.64))], mt)
    P = np.r_[ARCH, mir(ARCH[:-1])[::-1]]; keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-4]; P = P[keep]; g = np.gradient(P, axis=0); n = norm(np.cross(g, A(0, 0, 1))); n *= np.where(((A(0, 1, ZR)-P)*n).sum(1, keepdims=True) > 0, 1, -1)
    loft([P+n*.028*(1-np.cos(a))-A(0, 0, .028*(1-np.sin(a))) for a in np.linspace(0, np.pi/2, 7)], LINING)
    for o, z, mt in ((.0, 0, LINING), (.03, .06, DARK)): c = A(0, 1, ZR+z); q = P*A(1, 1, 0)+A(0, 0, ZR+z); q = q+norm(q-c)*o; loft([q, c+(q-c)*.5, c+(q-c)*.001], mt, 0)
    U, V = A(-1, 0, 0), A(0, 1, 0); W = lambda x, y, z=0: A(x, y, ZR-z)
    pad(W(0, .985), U, V, .76, 2.02, .018, GREY, .05, .006); leaf(W(0, .975, .012), U, V, .66, 1.94, .018, DOOR, .035, .006)
    for y, h in ((.42, .56), (1.46, .72)): leaf(W(0, y, .029), U, V, .52, h, .005, DOOR, .03, .003)
    pad(W(-.27, 1.0, .03), U, V, .05, .16, .006, METAL, .012, .003); tube(bend([W(-.27, 1.03, .03), W(-.27, 1.03, .075), W(-.17, 1.03, .075)], .02), .009, METAL, 14); lathe(W(0, 1.56, .034), (0, 0, -1), [(0, .013), (.006, .013), (.008, .009), (.003, .007)], SEAL)
    for y in (.3, 1.0, 1.7): tube([W(.345, y-.04, .024), W(.345, y+.04, .024)], .008, METAL, 12)
    for i, y in enumerate((1.50, 1.215)):
        pad(W(.855, y-.13), U, V, .815, .275, .012, BLUE, .012, .004); put('plate', 90+i, pts([W(1.248, y, .013)]), '-1 0 0 0 -1 0 786 260 2960 2960 1.4 0'); put('face 0 0 786 256 0', 42)
        for r, c in CBR: put('cylinder', 30+c*28, 22+r*42, 6, 5, 0, 7, 3, 10, 1, 30+c*28, 22+r*42)
    leaf(W(.80, 1.66), U, V, .60, .22, .014, DOOR); 
    for x in (.60, 1.0): pad(W(x, 1.585, .013), U, V, .045, .022, .008, SEAL, .006, .003)
    tag(W(.80, 1.70, .0145), U, V, 110, 16, [('CREW STOWAGE', 5.5), ('MAX 5 KG', 3.6)]); tag(W(1.2, 1.372, .0125), U, V, 26, 9, [('122 VU', 4.4)], '#54656f', '#e6e8e2')
    # door: bolt, flap over the spy hole, pins of the emergency panel, labels
    leaf(W(-.262, 1.20, .03), U, V, .062, .085, .016, GREY, .008, .003); lathe(W(-.262, 1.20, .046), (0, 0, -1), [(0, .017), (.003, .017), (.005, .014)], METAL, 28); rbox(W(-.262, 1.20, .056), (.010, .034, .012), METAL, .3)
    tag(W(-.262, 1.262, .0345), U, V, 44, 14, [('MANUAL BOLT', 3.4), ('LOCK  OPEN', 3)]); pad(W(.018, 1.575, .036), U, V, .030, .052, .003, METAL, .012, .001)
    for y, h in ((.42, .56), (1.46, .72)):
        for e in (-1, 1):
            for g in (-1, 1): lathe(W(e*.236, y+g*(h/2-.05), .034), (0, 0, -1), [(0, .0075), (.0015, .0075), (.0025, .005)], METAL, 14)
    tag(W(0, .63, .0345), U, V, 170, 36, [('EMERGENCY EXIT PANEL', 8), ('PULL PINS - PUSH OUT', 6)], '#a51214', '#f4e9e4'); tag(W(0, 1.75, .0345), U, V, 130, 16, [('KEEP DOOR LOCKED IN FLIGHT', 5)])
    # crash axe between door and folded seat
    for y in (.34, .64): pad(W(.482, y), U, V, .070, .036, .010, SEAL, .006, .003)
    tube([W(.482, .24, .026), W(.482, .70, .026)], .0125, SEAL, 16); tube([W(.482, .70, .026), W(.482, .735, .026)], .013, RED, 16)
    loft([[W(.482+x, .718+y, .026+z) for x, y, z in p] for p in ([(-.018, -.016, -.010), (-.018, .016, -.010), (-.018, .016, .010), (-.018, -.016, .010)], [(.018, -.016, -.010), (.018, .016, -.010), (.018, .016, .010), (.018, -.016, .010)], [(.060, -.040, -.002), (.060, .040, -.002), (.060, .040, .002), (.060, -.040, .002)])], RED, 3, .5); loft([[W(.482+x, .718+y, .026+z) for x, y, z in p] for p in ([(-.018, -.010, -.008), (-.018, .010, -.008), (-.018, .010, .008), (-.018, -.010, .008)], [(-.062, -.003, -.002), (-.062, .003, -.002), (-.062, .003, .002), (-.062, -.003, .002)])], RED, 3, .5)
    tag(W(.482, .82, .001), U, V, 56, 16, [('CRASH AXE', 6)], '#a51214', '#f4e9e4')
    # folded seat of the third occupant
    pad(W(.80, .53), U, V, .46, .80, .03, GREY, .04, .008); pad(W(.80, .66, .03), U, V, .40, .46, .075, STRIPES, .06, .03, 6, 6); pad(W(.80, .30, .03), U, V, .40, .20, .10, STRIPES, .05, .03, 6, 6)
    pad(W(.80, .905, .005), U, V, .27, .085, .085, CLOTH, .045, .03, 6, 6); tag(W(.80, .30, .1335), U, V, 90, 20, [('LIFE VEST', 9)], '#a51214', '#f4e9e4')
    for e in (-1, 1): tube(bend([W(.80+e*.215, .86, .03), W(.80+e*.215, .86, .085), W(.80+e*.215, .22, .085), W(.80+e*.215, .16, .03)], .03), .011, METAL, 16); lathe(W(.80+e*.215, .47, .085), (-e, 0, 0), [(-.016, .022), (.016, .022), (.019, .016)], SEAL, 24)
    strap([W(.80+x, .62, .118+.004*np.cos(x*9)) for x in np.linspace(-.205, .205, 9)], [(0, 0, -1)]*9, .040, DARK); pad(W(.80, .62, .121), U, V, .062, .046, .008, METAL, .008, .003)
    for e in (-1, 1): strap([W(.80+e*.10, y, .107) for y in np.linspace(.86, .46, 7)], [(0, 0, -1)]*7, .045, DARK)
    lathe(W(.80, .50, .108), (0, 0, -1), [(0, .034), (.012, .034), (.016, .028), (.017, .01)], METAL)
    # lockers behind the left seat, fire extinguisher
    for x, y, w, h in ((-.62, 1.42, .34, .56), (-.985, 1.36, .34, .44), (-.80, .85, .71, .46), (-.95, .33, .40, .50)):
        leaf(W(x, y), U, V, w, h, .016, DOOR); pad(W(x+w/2-.05, y, .015), U, V, .024, .05, .008, SEAL, .006, .003)
    lathe(W(-.56, .14, .075), V, [(0, .03), (0, .05), (.01, .058), (.34, .058), (.375, .045), (.39, .02), (.40, .016)], RED); lathe(W(-.56, .53, .075), V, [(0, .018), (.05, .018), (.055, .012)], SEAL); tube(bend([W(-.56, .575, .075), W(-.56, .59, .12), W(-.56, .54, .15)], .02), .008, SEAL); tube(bend([W(-.56, .55, .07), W(-.48, .56, .08), W(-.485, .35, .08)], .05), .009, SEAL)
    for x, y, w, h, l in ((-.62, 1.60, 100, 16, ('CREW COATS',)), (-.985, 1.50, 100, 16, ('SMOKE HOOD',)), (-.80, 1.02, 130, 24, ('EMERGENCY EQUIPMENT', 'MAX 10 KG')), (-.95, .50, 110, 16, ('AIRCRAFT LIBRARY',))): tag(W(x, y, .0165), U, V, w, h, [(t, 6.4 if i == 0 else 4.6) for i, t in enumerate(l)], *(('#a51214', '#f4e9e4') if l[0][:5] == 'SMOKE' else ()))
    tag(W(-.56, .33, .1345), U, V, 44, 60, [('FIRE', 7), ('EXTINGUISHER', 4), ('HALON 1211', 4), ('PULL PIN', 3.4), ('SQUEEZE', 3.4)]); lathe(W(-.60, .545, .085), (0, 0, -1), [(0, .013), (.012, .013), (.013, .011)], METAL, 24)
    for y in (.24, .42): lathe(W(-.56, y, .075), V, [(0, .0585), (0, .0605), (.02, .0605), (.02, .0585)], METAL)

XI, YT = .800, .490  # inner face and top of the side console
def console():
    note('side consoles: low beside the pilot, the wall rises from them to the windows')
    i = (WALL[:, 0] > .80) & (WALL[:, 2] > -15.0); w = WALL[i]; w = w[np.argsort(w[:, 2])]; xw = lambda z: np.maximum(np.interp(z, w[:, 2], w[:, 0]), XI+.03); zs = np.r_[-14.98, np.linspace(-14.86, -14.10, 12), np.linspace(-14.0, ZR-.001, 11)]
    top, side, wall = [], [], []
    for z in zs:
        xo = xw(z); r = .018; k = min(.03, (xo-XI)*.3); wall.append([(xo+.004, .668, z), (xo-.004, .640, z), (xo-k*.75, YT+.055, z), (xo-k*1.05, YT+.018, z), (xo-k*1.6, YT+.004, z), (xo-k*2.2, YT, z)]); u = xo-k*2.1
        top.append([(u, YT, z), ((u+XI)/2, YT, z), (XI+r+.004, YT, z)]+[(XI+r-r*np.sin(a), YT-r+r*np.cos(a), z) for a in np.linspace(0, np.pi/2, 6)]+[(XI, YT-.034, z), (XI+.006, YT-.038, z)]); side.append([(XI+.006, YT-.032, z), (XI+.006, .12, z), (XI+.014, .104, z), (XI+.055, .098, z)])
    both(lambda m, q: (loft(m(wall), INSIDE, 4, .3), loft(m(top), LEATHER), loft(m(side), INSIDE, 4, .8), loft(m([[(XI+.054, y, z) for y in (.102, 0)] for z in zs[[0, -1]]]), DARK)))
    def parts(m, q):
        U, V = A(0, 0, q), A(0, 1, 0); f = lambda z, y, o=0: m(A(XI+.006-o, y, z)); u = -U if np.cross(-U, V)[0]*q < 0 else U
        for z, wd in ((-14.40, .44), (-13.92, .44), (-13.44, .44), (-12.96, .44)):
            pad(f(z, .285), u, V, wd, .31, .006, INSIDE, .02, .003); pad(f(z, .405, .005), u, V, .07, .022, .006, SEAL, .008, .003)
            for e in (-1, 1):
                for g in (-1, 1): lathe(f(z+e*(wd/2-.018), .285+g*.137, .005), A(-q, 0, 0), [(0, .0055), (.0016, .0055), (.0024, .004)], METAL, 10)
        up = lambda x, z, o=0: m(A(x, YT+o, z)); X, Z = A(1, 0, 0), A(0, 0, -1)
        # torch in the wall of the foot well, with its red label
        c = f(-14.75, .30, 0); lathe(c, A(-q, 0, 0), [(0, .036), (.004, .036), (.006, .032), (.002, .029)], INSIDE, 32); lathe(c, A(-q, 0, 0), [(.001, .029), (.006, .024), (.004, .006)], METAL, 32); pad(f(-14.75, .365, 0), u, V, .085, .018, .0012, RED, .003, .0005)
        # rubber boot of the side stick: four steps, light blue
        R = []
        for k in range(4):
            a, b, h = .0675-.0095*k, .0850-.0115*k, .011*k
            for d, z in ((0, h), (0, h+.0065), (.0015, h+.0085), (.0045, h+.0095), (.0088, h+.0095)): R.append(np.c_[outline(2*(a-d), 2*(b-d), .020, 5), np.full(24, z)])
        g = R[-1].copy(); g[:, :2] *= .5; loft([m(A(STK[0], YT, STK[2])+np.c_[r[:, 0], r[:, 2], r[:, 1]]) for r in R+[g]], LINING, 0, .5)
        # box of the oxygen mask with its two doors, ash tray, cup holder, clip board and manuals behind
        c = up(1.10, -13.74); pad(c, X, Z, .25, .33, .012, INSIDE, .02, .004)
        for e in (-1, 1): pad(up(1.10+e*.055, -13.75, .012), X, Z, .104, .27, .006, BLUE, .010, .003)
        pad(up(1.10, -13.63, .018), X, Z, .10, .018, .003, RED, .004, .001); pad(up(1.10, -13.875, .018), X, Z, .06, .020, .003, SEAL, .005, .001)
        tag(up(1.10-.0+.0, -13.63, .0214), A(0, 0, -1)*0+A(1, 0, 0), Z, 96, 15, [('PRESS 100 %', 8.5)], '#a51214', '#f4e9e4'); tag(up(1.10, -13.80, .0184), A(1, 0, 0), Z, 60, 26, [('OXYGEN MASK', 6), ('PRESS TO TEST', 4)], '#c9cdc9'); lathe(up(1.165, -13.875, .018), V, [(0, .0105), (.003, .0105), (.0036, .009), (.0020, .008)], METAL, 24); lathe(up(1.165, -13.875, .018), V, [(0, .0075), (.0026, .0075)], SEAL, 20)
        for z, r in ((-14.03, .038), (-13.965+.11, .0)):
            if r: lathe(up(1.20, z), V, [(0, r+.012), (.004, r+.012), (.0065, r+.009), (.0065, r+.002), (.004, r), (.0012, r-.002)], GREY, 36, .3); lathe(up(1.20, z), V, [(0, r-.001), (.0018, r-.001)], SEAL, 36)
        for e, l in ((-1, .24), (1, .24)): rbox(up(1.21+e*.125, -13.10, .055), (.010, .11, .34), INSIDE, .06)
        for e in (-1, 1): rbox(up(1.21, -13.10+e*.17, .055), (.26, .11, .010), INSIDE, .06)
        for k, (t, h, mt) in enumerate(((.035, .17, STRIPES), (.022, .175, INSIDE), (.045, .16, BLUE), (.030, .17, SEAL), (.05, .155, INSIDE))): rbox(up(1.108+sum((.035, .022, .045, .030, .05)[:k])+t/2+k*.004, -13.10, h/2+.002), (t, h, .29), mt, .05)
    both(parts)
STK, TIL = A(.885, YT, -14.52), A(1.085, YT, -14.33)  # side stick, hand wheel of the nose wheel (its place is a guess, no photo shows it)
def stick(m, q):  # side stick after a photo: glossy grip leaning forward, hollow for the thumb in a plate with two screws, red button on a shoulder towards the pilot
    side = 'R' if q > 0 else 'L'; put('mesh', 'stk'+side); X, Y, Z = np.eye(3); O = STK+Y*.047; g = lambda x, y, z: m(O+A(x, y, z))
    pad(g(0, -.002, 0), X*1., -Z, .082, .094, .007, SEAL, .012, .003); lathe(g(0, .004, 0), Y, [(0, .024), (.004, .022), (.009, .0185), (.013, .017)], SEAL, 32, .2)
    rows = [(.010, 0, 0, .0165, .0175), (.040, 0, -.002, .0165, .0185), (.075, 0, -.005, .0175, .0200), (.100, -.001, -.008, .0200, .0215), (.120, -.004, -.010, .0265, .0230), (.138, -.006, -.011, .0310, .0235), (.153, -.003, -.011, .0290, .0230), (.167, .003, -.010, .0225, .0210), (.178, .006, -.009, .0140, .0150), (.183, .007, -.009, .0040, .0050)]
    q_ = np.array(rows); t = np.linspace(0, len(rows)-1, 40); P = np.array([[np.interp(v, range(len(rows)), q_[:, i]) for i in range(5)] for v in t]); k = np.exp(-(np.arange(-4, 5)/2.)**2); k /= k.sum(); P[4:-4] = np.array([np.convolve(P[:, i], k, 'valid') for i in range(5)]).T
    loft([superring(g(x, y, z), X, Z, a, b, .85, 32) for y, x, z, a, b in P], SEAL, 3, .1)
    n = norm(A(.10, .52, .85)); u, v = norm(np.cross(Y, n)), None; v = np.cross(n, u); c = A(.008, .150, .0085); dia = [(-.0125, 0), (0, .0215), (.0125, 0), (0, -.0215)]
    def ring(k, h, r=.0045): return np.array([m(O+c+n*h+(u*a+v*b)) for a, b in roundpoly(np.array(dia)*k, r)])
    loft([ring(1.12, -.010), ring(1.12, .0015), ring(1.04, .0028), ring(.80, .0028), ring(.72, .0010), ring(.35, -.0035), ring(.02, -.0045)], GREY, 0, .3); loft([ring(.79, .0030), ring(.70, .0012), ring(.35, -.0030), ring(.02, -.0040)], SEAL, 0, .2)
    for b in (-.0180, .0180): lathe(m(O+c+n*.0026+v*b), m(n), [(0, .0026), (.0008, .0024), (.0009, .001)], METAL, 12)
    w = norm(A(-.35, .55, .76)); b = A(-.0245, .1445, .0085); lathe(m(O+b), m(w), [(-.006, .0095), (.002, .0090), (.0035, .0078), (.0015, .0062)], SEAL, 24); lathe(m(O+b), m(w), [(0, .0060), (.0060, .0058), (.0078, .0042)], RED, 20)
    lathe(m(O+A(0, .128, -.031)), m(A(0, 0, -1)), [(-.004, .010), (.003, .010), (.006, .007)], SEAL, 20)  # push to talk at the front
    put('mesh', 'til'+side); c = m(TIL); lathe(c+Y*.010, Y, [(0, .030), (.012, .030), (.016, .027), (.017, .010)], PLASTIC, 36); 
    pad(c+Y*.026+A(0, 0, .010), X, -Z, .034, .092, .013, SEAL, .015, .005); lathe(c+A(0, .036, .046), Y, [(0, .012), (.008, .0125), (.016, .015), (.026, .016), (.032, .013), (.035, .006)], SEAL, 28, .2)
    lathe(c+Y*.039-A(0, 0, .014), Y, [(0, .0115), (.004, .0115), (.0052, .010)], METAL, 24); lathe(c+Y*.0415-A(0, 0, .014), Y, [(0, .0088), (.005, .0085), (.0062, .006)], SEAL, 20)  # button that parts the pedals from the nose wheel
    put('mesh cabin'); tag(m(TIL)+A(-.079*q, .0012, 0), A(1, 0, 0), A(0, 0, -1), 26, 34, [('PEDALS', 4), ('DISC', 4)], '#1a2028', '#d6dad6'); lathe(c, Y, [(0, .058), (.006, .058), (.009, .054), (.009, .033)], PLASTIC, 40, .4)
    for k in range(-5, 6): a = k*np.radians(14); d = A(np.sin(a), 0, -np.cos(a)); tube([c+Y*.0092+d*.040, c+Y*.0092+d*.050], .0009, WHITE, 5)
def roundpoly(P, r, n=4):  # polygon with round corners
    o = []
    for a, b, c in zip(np.roll(P, 1, 0), P, np.roll(P, -1, 0)):
        u, v = a-b, c-b; k = min(r*1.6, np.linalg.norm(u)*.45); s, e = b+norm(u)*k, b+norm(v)*k; o += [(1-t)**2*s+2*t*(1-t)*b+t*t*e for t in np.linspace(0, 1, n+1)]
    return np.array(o)

SPU = norm(A(.766, 0, .643)); SPK = [(0, 34), (0, 306), (178, 290), (172, 165), (22, 38)]  # panel with loudspeaker and air outlet beside the main panel, turned 40 degrees towards the pilot: mm outwards from its edge, mm down along it
def spk(a, t, h=0): n = norm(np.cross(SPU, SID.d)); n = n if n[2] > 0 else -n; return SID.at(786, t)+SPU*a/1000+n*h
def speaker(m, q):
    c = spk(80, 160); n = norm(np.cross(m(SPU), SID.d)); n = n if n[2] > 0 else -n; f = lambda k, h: np.array([m(spk(*(np.array(v)+(np.array((80, 185))-v)*k), h)) for v in SPK])
    loft([f(0, -.012), f(0, -.0015), f(.012, 0), f(.02, 0), f(.998, 0)], BLUE, 0, .8)
    e = m(spk(48, 128)); lathe(e, n, [(0, .030), (.005, .0295), (.007, .026), (.003, .023)], PLASTIC, 36, .4); lathe(e, n, [(-.002, .0225), (.010, .0215), (.018, .016), (.022, .009), (.017, .006), (.006, .005)], SEAL, 28, .3)
    o = np.array(octo(-46, -56, 92, 112, 27)[:-2]).reshape(-1, 2)+(98, 226); g = lambda k, h: np.array([m(spk(*((v-(98, 226))*k+(98, 226)), h)) for v in o]); loft([g(1.05, .0004), g(1.04, .0024), g(1, .0026), g(.97, .0004), g(.01, .0004)], SEAL, 0, .8)
    for i in range(-5, 6):
        w = 42-max(0, abs(i)*9.4-25)*.9; tube([m(spk(98-w, 226+i*9.4, .0010)), m(spk(98+w, 226+i*9.4, .0010))], .0012, PLASTIC, 6)
    for v in ((9, 52), (9, 292), (166, 278), (160, 176)): lathe(m(spk(*v, -.0005)), n, [(0, .0055), (.0016, .0055), (.0024, .004)], METAL, 12)
def corner(m, q):  # dark piece under the outer end of the glareshield, in front of the lower frame of the windscreen
    f = W1.at(W1.border())[:M+1]; f = f[np.argsort(f[:, 0])]; R = []
    for x in np.r_[.649, np.linspace(.6491, .950, 17)]:
        zl = np.interp(x, f[:, 0], f[:, 2]); k = 1; zh = -14.74481-(.9265-1.01056)/.9455184*.3255687-.012; zs = -14.895*(1-k)+(zl+.028)*k; y1 = .792-.022*np.clip((x-.66)/.2, 0, 1); z1 = -14.934+(.775-y1)*.4557
        R.append([(x, .9268, zh), (x, .900, min(zh-.030, max(zs+.02, zh-.07))), (x, .862, zs), (x, .830, zs+.002), (x, .812, zs-.004), (x, y1, max(z1-.004, zs-.05))])
    R[0] = [(.652, .915, R[0][1][2]-.02)]*6; R[0][0] = R[1][0]
    loft(np.array([[m(p) for p in r] for r in R]).transpose(1, 0, 2), INSIDE, 4, .4)
def cheek(m, q):  # dark wall between that panel, the end of the glareshield and the side wall
    a = [A(.800, .900, -14.79), SID.at(786, -10, -4), spk(0, 34, -.003), spk(22, 38, -.003), spk(172, 165, -.003), spk(178, 290, -.003), spk(180, 330, -.003)]; b = [A(.985, y, z) for y, z in ((.895, -14.70), (.88, -14.70), (.82, -14.695), (.80, -14.69), (.70, -14.68), (.58, -14.67), (.44, -14.67))]
    loft([[m(p*(1-t)+w*t) for t in np.linspace(0, 1, 6)] for p, w in zip(a, b)], INSIDE, 4, .75); loft([[m(p*(1-t)+w*t+A(.01, 0, -.03)) for t in (0, 1)] for p, w in zip(a, b)], DARK, 4, .75)
    loft([[m(spk(a_, 306-16*a_/178, -.003-.10*t)) for a_ in (0, 60, 120, 178)] for t in (0, 1)], DARK)

def panel_sides():
    note('panel beside each pilot: rim, ledge to the wall; under the main panel; pedestal; floor plates, tables and foot rests')
    both(speaker); both(cheek); both(corner)
    # pedestal down to the floor
    for w, z0, z1, h in ((.500, -14.78, -14.25, .34), (.375, -14.28, -14.005, .30)):
        R = []
        for y, i in ((0, .03), (.07, .03), (.085, .012), (.10, .006), (h, .006)): q = outline(w-2*i, z1-z0-2*i, .02, 5); R.append(np.c_[q[:, 0], np.full(len(q), y), (z0+z1)/2+q[:, 1]])
        loft(R, INSIDE, 0, .7)
    for q in (1, -1):
        for x, z, w, h in ((.2503, -14.515, .47, .17), (.1878, -14.125, .20, .17)):
            pad((q*x, .20, z), A(0, 0, -q), A(0, 1, 0), w, h, .004, INSIDE, .015, .002)
            for e in (-1, 1):
                for g in (-1, 1): lathe((q*(x+.004), .20+g*(h/2-.016), z+e*(w/2-.016)), A(q, 0, 0), [(0, .005), (.0016, .005), (.0022, .0036)], METAL, 10)
    pad((0, 0, -13.24), A(1, 0, 0), A(0, 0, -1), .46, 1.10, .004, GREY, .02, .002)  # gangway mat with ribs
    for k in range(25): slab((0, .0036, -13.74+k*.0415), .42, .014, .0022, DARK)
    # padded rim along the pedestal
    c = lambda t, x, h=0: A(x, .458-.0001147467*t, -14.78+.0009933948*t)+A(0, .9933948, .1147467)*h
    for q in (1, -1):
        P = [c(2, q*.2705), c(270, q*.2705), c(522, q*.2705), c(536, q*.262), c(537, q*.235), c(537, q*.214), c(546, q*.2065), c(570, q*.2065), c(794, q*.2065)]; tube(bend([P[0], P[2]+A(0, 0, .014), c(536, q*.2065), P[-1]], .02, 5), .0105, LEATHER, 20)

def glareshield():
    note('glareshield: leather hood in three pieces with a gap on both sides of the FCU, dark soffit down to the main panel')
    face = lambda y: -14.74481-(y-1.01056)/.9455184*.3255687  # z of the plane the FCU lies in, at height y
    sill = lambda x: (lambda t: (.845+.022*t, -15.21+.375*t+max(abs(x)-.88, 0)*1.7))(np.clip((abs(x)-.06)/.84, 0, 1))
    def body(xs, top, lip, over, mat=LEATHER, sink=0):
        R = []
        for x in xs:
            yt, yl = top(x), lip(x); zf = face(yl); yw, zw = sill(x); ze = zf+over(x); h = yt-yl
            p = [(yl, zf-.006), (yl, ze-.010), (yl+.002, ze-.004), (yl+h*.25, ze), (yl+h*.55, ze-.001), (yl+h*.80, ze-.006), (yl+h*.95, ze-.015), (yt, ze-.028)]
            p += [(yt+(yw-yt)*t**1.25, ze-.028+(zw-ze+.028)*t) for t in (.1, .22, .36, .5, .65, .8, .92, 1)]+[(yw-.05, zw), (.80, zw+.05), (.828, -14.905), (.870, -14.835), (.922, face(.9274)-.010), (.9268, face(.9274)-.003), (.930, face(.930)-.004)]; p = [(y+sink*(.95-y), z+sink*(-14.90-z)) for y, z in p]
            R.append([(x, y, z) for y, z in p])
        loft(R, mat, 3, .55)
    c = lambda x: 1.0385-.013*(x/.29)**2; o = lambda x: np.interp(abs(x), [.29, .627, .82, .96], [1.0245, .9785, .958, .945]); lip = lambda x: np.interp(abs(x), [.29, .627, .82, .96], [1.0110, .9665, .9465, .935])
    body(np.linspace(-.2895, .2895, 25), c, lambda x: 1.0112, lambda x: .026)
    for q in (1, -1): body(np.r_[.2925, np.linspace(.30, .940, 22)]*q, o, lip, lambda x: np.interp(abs(x), [.29, .627, .84], [.024, .022, .018]))
    for q in (1, -1):  # what lies behind the joints beside the FCU: a dark web, 3 mm lower than the hood and 4 mm behind the face
        body(np.array([.286, .2965])*q, lambda x: 1.0245, lambda x: 1.0110, lambda x: .022, SEAL, .05); loft([[(q*x, y, face(y)-.004) for x in (.286, .2965)] for y in (1.0105, .925)], SEAL, 4)
    both(lambda m, q: loft([[m((x, y, face(y)+z)) for x in np.linspace(.6285, .940, 8)] for y, z in ((.9665, -.006), (.955, .0005), (.930, .0005), (.9265, -.002))], INSIDE, 4, .5))  # dark end pieces up to the side wall
    for x in (-.115, .115, -.70, .70):  # air outlets under the hood
        n = norm(A(0, -.75, .66)); p = A(x, .885, -14.798); lathe(p-n*.004, n, [(0, .021), (.012, .020), (.016, .017), (.017, .010)], PLASTIC, 28, .4)
        lathe(p+n*.0125, n, [(0, .0135), (.0062, .0125), (.0085, .0085), (.0060, .0070)], SEAL, 24, .4)
    both(lambda m, q: pad(m((.47, .903, -14.754)), (q, 0, 0), norm(A(0, .55, .84)), .235, .020, .012, METAL if False else GREY, .004, .002))  # chart light

def footwell():
    note('foot rests under the panel, pedals with their column, front wall')
    loft([[(x, y, z) for x in np.linspace(-1.2, 1.2, 5)] for y, z in ((.560, -14.872), (.60, -15.0), (.60, -15.32), (-.02, -15.32))], DARK, 4, .8)
    def side(m, q):
        X = A(1, 0, 0)
        for x, w in ((.337, .138), (.678, .138)):
            c = m(SID.at(x*1000, 250, 14)); rbox(c, (w, .050, .070), INSIDE, .10, quat(X, -np.radians(24.5)))
            for k in range(5): slab(c+SID.n*(.010-k*.011)-SID.d*.0245, w*.92, .0045, .0016, SEAL, np.radians(-24.5))
        c = m(SID.at(507, 254, 18)); rbox(c, (.176, .058, .082), INSIDE, .12, quat(X, -np.radians(24.5))); rbox(c+SID.n*.036+SID.d*.006, (.112, .034, .012), PLASTIC, .2, quat(X, -np.radians(24.5)))
        cx = .53
        # column between the pedals: narrow above, with the crank that adjusts the pedals, wide at the floor
        P = [(.475, -15.02, .040), (.44, -14.975, .046), (.38, -14.915, .058), (.30, -14.845, .072), (.20, -14.755, .082), (.115, -14.682, .086), (.080, -14.655, .087), (-.01, -14.645, .087)]; R = []
        for (y, z, w), d in zip(P, norm(np.gradient(np.array([(0, y, z) for y, z, _ in P]), axis=0))): up = norm(np.cross(d, X)); up = up if up[2] > 0 or up[1] > 0 else -up; v = outline(2*w, .20, .014, 4); R.append(np.array([m(A(cx, y, z)+X*a+up*(b-.10)) for a, b in v]))
        loft(R, INSIDE, 1, .5)
        n = norm(A(0, .66, .75)); u = norm(np.cross(n, X))
        for e in (-1, 1): pad(m(A(cx+e*.040, .245, -14.7955)+n*.001), X*q, u*q, .052, .235, .004, PLASTIC, .006, .002)
        h = A(cx, .437, -14.968); lathe(m(h), n, [(0, .036), (.010, .036), (.013, .032), (.014, .018)], PLASTIC, 32); rbox(m(h+n*.026+u*.004), (.020, .078, .016), SEAL, .25, quat(X, -np.arctan2(.66, .75))); rbox(m(h+n*.032+u*.040), (.080, .024, .014), SEAL, .25, quat(X, -np.arctan2(.66, .75)))
        put('mesh', 'pedR' if q > 0 else 'pedL')
        for e in (-1, 1):
            c = A(cx+e*.155, .325, -14.935); n2 = norm(A(0, .40, .92)); v = norm(np.cross(n2, X)); pad(m(c), X*q, v*q, .122, .345, .016, INSIDE, .030, .006, 7); pad(m(c+n2*.0155), X*q, v*q, .098, .300, .0035, PLASTIC, .016, .0015)
            for k in range(32): tube([m(c+n2*.0192+v*(k-15.5)*.0088-X*.044), m(c+n2*.0192+v*(k-15.5)*.0088+X*.044)], .0011, SEAL, 5)
            rbox(m(c-n2*.045-v*.02), (.045, .10, .09), DARK, .2)
        put('mesh cabin')
    both(side)

def soffit():
    note('leather beam between the windows and the overhead panel, rails beside the panel, lights of the eye position device, standby compass (folded away)')
    N = -grid_normals(HEAD); h = len(HEAD[0])//2
    top = lambda t: HEAD[-1][np.abs(HEAD[-1][:, 0]-t).argmin()]
    P, Q = head(BEAM), head(BEAM, .02); c = np.arange(0, len(P)); c = np.unique(np.r_[c[::2], len(P)-1]); P, Q = P[c], Q[c]; T = norm(np.gradient(P, axis=0)); N_ = norm(soften(norm(Q-P), 3)); S = norm(np.cross(T, N_))
    loft([[p+s*a+n*(b+.003) for a, b in zip(sq(np.cos(T_), .7)*.043, sq(np.sin(T_), .7)*.017)] for p, s, n in zip(P, S, N_)], LEATHER, 3, .2)
    n = A(0, -np.cos(np.radians(25)), np.sin(np.radians(25))); d = A(0, np.sin(np.radians(25)), np.cos(np.radians(25)))
    for e in (-1, 1):
        P = [A(e*.3725, 1.384, -14.440)+d*s for s in (0, .006, .02, .25, .50, .524, .53)]; R = []
        for p, k in zip(P, (.35, .75, 1, 1, 1, .75, .35)): R.append(np.array([p+A(1, 0, 0)*a*k+n*(.008+b*k) for a, b in zip(sq(np.cos(T_), .6)*.0165, sq(np.sin(T_), .6)*.019)]))
        loft(R, LEATHER, 3, .2)
    # pillar on the middle post: light flanks, dark face; its head widens where the windows end, bends back with the ceiling and sinks into it
    a, b = A(0, .868, -15.150), A(0, 1.236, -14.838); ax = norm(b-a); out = norm(np.cross(A(1, 0, 0), ax)); out = out if out[2] > 0 else -out
    def pillar(u, k, lift, mt, r0, r1):  # u: places across, k: half width against that of the pillar, lift: how far it stands in front
        R = [a+(b-a)*s_+A((.0325+.0055*max(0, (s_-.78)/.205)**2)*k*x, 0, 0)+out*(.024*(1-abs(k*x)**2.6)+lift) for s_ in np.linspace(r0, .985, 21) for x in u]; R = np.array(R).reshape(21, len(u), 3); T = []
        for r, w, h_ in ((1.0, .0410, .0225), (1.7, .0426, .0213), (2.4, .0441, .0190), (3.1, .0454, .0158), (3.8, .0465, .0118), (4.5, .0473, .0070), (5.2, .0478, .0020), (6.0, .048, -.003)):
            if r > r1: break
            q = head(r); e = np.abs(q[:, 0]) < .13; q = q[e]; n = head(r, .01)[e]-q; q = q[np.argsort(q[:, 0])]; n = n[np.argsort(head(r)[e][:, 0])]*100; x = w*k*np.array(u); T.append(np.c_[x, [np.interp(x, q[:, 0], q[:, c_]) for c_ in (1, 2)][0], np.interp(x, q[:, 0], q[:, 2])]+np.c_[x*0, np.interp(x, q[:, 0], n[:, 1]), np.interp(x, q[:, 0], n[:, 2])]*((h_+.005)*(1-np.abs(k*np.array(u))**2.6)-.005+lift)[:, None])
        loft(np.r_[R, np.array(T)], mt, 4, .5)
    pillar(np.linspace(-1, 1, 21), 1, 0, LINING, 0, 9); pillar(np.linspace(-.6, .6, 13), 1, .0008, INSIDE, 0, 4.5)
    c = a+(b-a)*.705+out*.024; rbox(c, (.062, .020, .014), SEAL, .3, quat((1, 0, 0), np.arctan2(ax[2], ax[1])))
    for x, mt in ((-.0165, WHITE), (0, RED), (.0165, WHITE)): lathe(c+A(x, 0, 0)+out*.003, out, [(0, .0052), (.003, .0050), (.0062, .0034), (.0072, .001)], mt, 18, .2)
    q, n, _, _ = find(HEAD, (0, 1.296, -14.70)); u, v = frame_at(n, (0, 1, 0)); pad(q, u, v, .116, .088, .006, LINING, .012, .003); pad(q+n*.006+v*.004, u, v, .030, .013, .0006, SEAL, .006, .0003)
    for x in (-.036, .036):
        for y in (-.034, .034): lathe(q+n*.0052+u*x+v*y, n, [(0, .0038), (.0012, .0038), (.0018, .0025)], METAL, 12)
    # panel with the air outlet and the light on the post beside the windscreen
    G = POST1; P = G[8, len(KP)//2]; n = -grid_normals(G)[8, len(KP)//2]
    def aux(m, q):
        ax = norm(G[-3, len(KP)//2]-G[3, len(KP)//2]); u = norm(np.cross(ax, n)); s = 1 if q > 0 else -1; U, V, N_ = m(u)*s, m(ax), m(n); pad(m(P), U, V, .062, .150, .007, LINING, .012, .003); c = m(P)+N_*.006+V*.030
        lathe(c, N_, [(0, .019), (.005, .019), (.007, .017), (.012, .015), (.013, .007)], SEAL, 28, .4); pad(m(P)+N_*.0068-V*.040, U, V, .018, .018, .004, SEAL, .002, .001)
    both(aux)
T_ = np.arange(20)/20*2*np.pi+1e-3

# ---------------------------------------------------------------- main panel, measured on photos: the display glass is 159 mm wide, everything else follows from it
PC, WH, DIM, RIM = '#667787', '#ffecca', '#33383c', '#f4dfc0'  # paint of the panels, lettering, lettering that is off, lit rim of a button
class Plane:  # flat piece of the panel: x to the right, s down along the panel, h out of it; millimetres
    def __init__(s, o, lean, plate=0, art=None):
        a = np.radians(lean); s.o, s.u, s.d, s.n = A(*o), A(1, 0, 0), A(0, -np.cos(a), np.sin(a)), A(0, np.sin(a), np.cos(a)); s.k = plate; s.lean = lean
    def at(s, x, t, h=0): return s.o+(s.u*x+s.d*t+s.n*h)/1000
CEN, SID = Plane((0, .802, -14.888), 24.5), Plane((0, .775, -14.934), 24.5)  # upper edge of the display glass in the middle
FC = Plane((-.292, 1.01056, -14.74481), 19)  # face of the glareshield: upper left corner of the FCU
PLATE = [0, 0, 3160, 0]  # next plate, place in the atlas: x, y, height of the row
def plate(p, x, t, w, h, h0=.4, s=4.4, share=None, bg=True):  # a painted plate on plane p; share: an earlier one whose picture it uses as well
    if share is None:
        if PLATE[1]+w*s > 2636: PLATE[1] = 0; PLATE[2] += PLATE[3]+6; PLATE[3] = 0
        ax, ay = PLATE[1], PLATE[2]; PLATE[1] += int(w*s)+6; PLATE[3] = max(PLATE[3], int(h*s)); assert ay+h*s <= 4096, 'atlas full'
    else: ax, ay = share
    put('plate', PLATE[0], pts([p.at(x, t, h0)], 5), '1 0 0', num(p.d[0], 7), num(p.d[1], 7), num(p.d[2], 7), w, h, ax, ay, s, 0); PLATE[0] += 1
    if bg: put('paint', h, PC, 0); put('face 0 0', w, h, 0, 42)
    return ax, ay
def text(t, x, y, h, c=WH, al=0, w=.165): put('text', '"%s"' % t, num(x, 2), num(y, 2), h, c, al, w)
def line(c, w, *p): put('line', c, w, len(p)//2, *[num(v, 2) for v in p])
def screws(*p):
    for x, y in p: put('circle', num(x, 1), num(y, 1), 3, '#0c1013 - .4'); put('screw', num(x, 1), num(y, 1), 2.2)
def octo(x, y, w, h, c): return [x+c, y, x+w-c, y, x+w, y+c, x+w, y+h-c, x+w-c, y+h, x+c, y+h, x, y+h-c, x, y+c, x+c, y]
def button(x, y, w, h, a='', b='', lamp='', ts=2.1, z=3.2, ac=DIM, face='#14171a', fr=0, bc=None): put('button', num(x, 2), num(y, 2), w, h, z, '"%s" "%s" "" "%s"' % (a, b, lamp), ts, 2, ac, bc or ac, RIM, face, fr); w >= 13 and put('frame', num(x-w/2-1, 2), num(y-h/2-1, 2), num(w+2, 2), num(h+2, 2), RIM, .9)
def hot(n, p, r): put('hot', n, pts([p], 5), r)
def rise(p, x, t, w, h, c, z, mat=None, step=1.2):  # body of a plate with cut corners that stands z out of the panel
    q = np.array(octo(x, t, w, h, c)[:-2]).reshape(-1, 2); m = q.mean(0); f = lambda k, z: np.array([p.at(*(v-np.sign(v-m)*k), z) for v in q]); loft([f(0, 0), f(0, z-step), f(step, z)], mat or BLUE, 0, .9)
def sheet(p, xs, ts, holes, mat):  # flat sheet with rectangular holes: xs, ts are the borders of the tiles
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ts, ts[1:]):
            if not any(h[0] <= a and b <= h[1] and h[2] <= c and d <= h[3] for h in holes): quad(p.at(a, c), p.at(b, c), p.at(b, d), p.at(a, d), mat)
def display(p, x, t, u):  # glass 159 x 159 mm, 6 mm deep in a frame; x middle, t upper edge
    g = 79.5; f = lambda k, r, z: np.array([p.at(x+a, t+g+b, z) for a, b in outline(2*(g+k), 2*(g+k), r, 4)])
    loft([f(11, 7, 0), f(11, 7, 1.6), f(10.2, 6.5, 2.4), f(2.2, 3, 2.4), f(1.2, 2.5, 1.6), f(0, 2, -5.6)], BLUE, 0, .8); q = lambda a, b, z: p.at(x+a, t+b, z)
    quad(q(-g, 0, -5.8), q(g, 0, -5.8), q(g, 2*g, -5.8), q(-g, 2*g, -5.8), SEAL); put('quaduv', pts([q(-g, 0, -5), q(g, 0, -5), q(g, 2*g, -5), q(-g, 2*g, -5)], 5), 22, u, 0, u+.25, 0, u+.25, .5, u, .5)
    for e in (-1, 1): c = p.at(x+e*(g+5.5), t+2*g+5.5, 2); lathe(c, p.n, [(0, .0052), (.004, .0050), (.0052, .0036)], SEAL, 16); lathe(c+p.n*.004, p.n, [(0, .0028), (.0022, .0024)], METAL, 12)
def brow(p, x0, x1, t, d=15, w=16):  # visor over the displays
    r = [(0, 0), (d-3, 0), (d-1, .8), (d, 2.6), (d-1.4, 5), (3, w-1), (0, w)]; loft([[p.at(x, t+b, a) for a, b in r] for x in (x0, x1)], BLUE, 3, .75)
def panel():
    note('main panel: middle panel, side panels 45 mm further forward')
    H, B = 268, 357  # B: lower edge. Further down it hides the top of the screens of the flight computers from the pilot
    sheet(CEN, (-H, -79.5, 79.5, H), (-34, 0, 159, 186, 345, B), [(-79.5, 79.5, 0, 159), (-79.5, 79.5, 186, 345)], BLUE)
    for e in (-1, 1): quad(CEN.at(e*H, -34), CEN.at(e*H, B), CEN.at(e*H, B, -75), CEN.at(e*H, -34, -75), BLUE)
    quad(CEN.at(-H, B), CEN.at(H, B), CEN.at(H, B, -60), CEN.at(-H, B, -60), DARK)
    display(CEN, 0, 0, .5); display(CEN, 0, 186, .75); brow(CEN, -96, 96, -28); brow(CEN, -96, 96, 164.5, 11, 13)
    XN, XP, E0, E1 = 353, 550, 262, 786
    for e in (-1, 1):
        g = 79.5; a = sorted((e*E0, e*(XN-g), e*(XN+g), e*(XP-g), e*(XP+g), e*E1)); hs = [(min(e*(X-g), e*(X+g)), max(e*(X-g), e*(X+g)), 0, 159) for X in (XN, XP)]
        sheet(SID, a[1:] if e < 0 else a[:-1], (-28, 0, 159, 184), hs, BLUE); o, i_ = e*E1, e*(XP+g); sheet(SID, sorted((i_, o)), (24, 159, 184), [], BLUE); quad(SID.at(i_, -28), SID.at(e*(XP+g+30), -28), SID.at(o, 24), SID.at(i_, 24), BLUE)
        # lower part with the slot of the stowed table
        s0, s1 = e*325, e*688; b = sorted((e*E0, s0, s1, e*E1)); sheet(SID, b, (184, 190, 212, 226), [(min(s0, s1), max(s0, s1), 190, 212)], BLUE); q = lambda x, t, h: SID.at(x, t, h)
        for t, h0, h1 in ((190, 0, -40), (212, 0, -40)): quad(q(s0, t, h0), q(s1, t, h0), q(s1, t, h1), q(s0, t, h1), SEAL)
        for x in (s0, s1): quad(q(x, 190, 0), q(x, 212, 0), q(x, 212, -40), q(x, 190, -40), SEAL)
        quad(q(s0, 190, -40), q(s1, 190, -40), q(s1, 212, -40), q(s0, 212, -40), SEAL)
        for t in (196, 205.5): tube([q(s0+e*4, t, -6), q(s1-e*4, t, -6)], .0036, INSIDE, 14)
        for x in (s0+e*9, s1-e*9): lathe(q(x, 201, -9), SID.n, [(0, .008), (.011, .008), (.013, .006)], PLASTIC, 16)
        display(SID, e*XN, 0, .25); display(SID, e*XP, 0, 0); brow(SID, *sorted((e*(XN-g-14), e*(XP+g+14))), -26)
        for x in (XN, XP): rbox(SID.at(e*x, 175, 3), (.112, .008, .009), BLUE, .15, quat((1, 0, 0), -np.radians(24.5)))  # ledge below each display
        lathe(SID.at(e*(XN+20), 188, -.5), SID.n, [(0, .0065), (.0022, .0065), (.003, .005)], METAL, 16)
        quad(q(e*E1, -28, 0), q(e*E1, 226, 0), q(e*E1, 226, -60), q(e*E1, -28, -60), BLUE); quad(q(e*E0, 226, 0), q(e*E1, 226, 0), q(e*E1, 226, -70), q(e*E0, 226, -70), INSIDE)
    # registration and speed limits
    plate(CEN, -236, -21, 124, 86, share=(2420, 3500)); put('fill 2 1 112 23', '#5a6b78'); put('frame 2 1 112 23', '#1c262d', .4); screws((6, 12.5), (110, 12.5))
    text('D-ANHV', 34, 14.5, 9); line(WH, .7, 62.5, 4, 62.5, 22); text('NH-AV', 85, 14.5, 8.4); text('SELCAL CODE', 88, 4.6, 2.2)
    text('LIMIT', 72, 29, 2.6, al=1); text('SPD(IAS)', 108, 29, 2.6, al=2)
    for i, (a, b, c) in enumerate((('VLE', '', '280KT/M67'), ('VLO', 'EXT', '250KT'), ('', 'RET', '220KT'), ('VFE', '1', '230KT'), ('', '1+F', '215KT'), ('', '2', '200KT'), ('', '3', '185KT'), ('', 'FULL', '177KT'))): y = 35+i*5+(1.6 if i > 2 else 0); text(a, 64, y, 3, al=1); text(b, 92 if i > 2 else 89, y, 3, al=2); text(c, 114, y, 3, al=2)
    line(WH, .35, 64, 48.6, 114, 48.6)
    # standby instrument, cover below it, terrain button
    rise(CEN, -188, 67, 86, 87, 9, 5); plate(CEN, -186.8, 68.2, 83.6, 84.6, 5.1); put('fill 0 0 83.6 84.6', '#39434b'); line('#10161a', 1.4, *octo(7, 7, 69.6, 70.6, 8)); put('fill 13 10 57 62', '#07090b')
    screws((4.5, 13), (79, 13), (4.5, 71), (79, 71)); put('screen 14.6 11.5 54 59 0 768 256 1024 .3')
    for x, l in ((28, 'BUGS'), (56, 'LS')): put('fill', x-7, 2.2, 14, 5.2, '#14191d'); text(l, x, 4.9, 2.4)
    for y, l in ((26, '+'), (48, '-')): put('fill', 7, y-4, 5.4, 8, '#14191d'); text(l, 9.7, y, 4)
    text('ATT', 22, 78.5, 2.2); put('fill 31 75.8 12 5.2 #14191d'); text('RST', 37, 78.5, 2.4); text('BARO', 57, 78.5, 2.4); put('knob 73.5 74.5 5.4 11 0', METAL, 1, 1.1, 5.5, 3)
    rise(CEN, -188, 157, 80, 96, 14, 1.6); q = np.array(octo(-186, 159, 76, 92, 13.4)[:-2]).reshape(-1, 2); loft([[CEN.at(x, y, 1.7) for x, y in q], [CEN.at(-148+(x+148)*.001, 205+(y-205)*.001, 1.7) for x, y in q]], BLUE, 0, .2)
    for x0, s in ((-245, 1), (190, 0)):  # the right one hangs on the plate of the landing gear
        t0 = 130 if s else 82
        if s: rise(CEN, x0, t0, 50, 66, 7, 1.8)
        r = plate(CEN, x0+1.2, t0+1.2, 47.6 if s else 33, 63.6 if s else 40, 1.9 if s else 2.5); X = 24 if s else 16; text('TERR ON ND', X, 6.5, 2.9 if s else 2.7); button(X, 19, 14.5, 15, 'ON', '', 'terr'); hot('terr', CEN.at(x0+1.2+X, t0+20.2, 6), .011)
        if s: screws((7, 14), (41, 56))
    # data link displays
    r = None
    for x0 in (-245, 111):
        rise(CEN, x0, 258, 134, 78, 5, 5); r = plate(CEN, x0+1.2, 259.2, 131.6, 75.6, 5.1, 4.4, r); 
        if x0 < 0: put('frame .6 .6 130.4 74.4 #1c262d .5'); put('fill 22 6 87.6 63 #06070a')
        for i, (a, b) in enumerate((('BRT', 'PRINT'), ('DIM', 'PGE-'), ('MSG-', 'PGE+'), ('MSG+', ''), ('', ''))):
            for x, l in ((11.5, a), (120, b)): button(x, 13+i*12.4, 13.5, 6.6, l, '', '', 2.6, 2.4, WH)
        screws((4, 4), (127.6, 4), (4, 71.6), (127.6, 71.6)); put('screen 24.6 7.5 82.5 60 256 768 512 960 .4')
    # landing gear, autobrake
    rise(CEN, 112, -9, 112, 75, 7, 2.4); quad(CEN.at(190, 66, 2.4), CEN.at(224, 66, 2.4), CEN.at(224, 124, 2.4), CEN.at(190, 124, 2.4), BLUE)
    for a, b in (((190, 66), (190, 124)), ((190, 124), (224, 124)), ((224, 124), (224, 66))): quad(CEN.at(*a, 2.4), CEN.at(*b, 2.4), CEN.at(*b, 0), CEN.at(*a, 0), BLUE)
    plate(CEN, 113.2, -7.8, 109.6, 72.6, 2.5); text('LDG GEAR', 38, 5.4, 3.8); text('AUTO BRK', 38, 35, 3.8); text('BRK FAN', 90, 5.4, 3); text('A/SKID&', 91, 35, 3.3); text('N/W STRG', 91, 40, 3); line(WH, .45, 2, 30, 107, 30); line(WH, .45, 76, 3, 76, 26); line(WH, .45, 72, 33, 72, 68); line(WH, .45, 14, 71, 107, 71)
    for i in range(3): button(20+i*17.4, 18, 16, 15, 'UNLK', '', 'gear%d' % i, 2.1, 3.4)
    for i, (x, l) in enumerate(((18, 'LO'), (34.5, 'MED'), (57, 'MAX'))): text(l, x, 43.4, 2.6); button(x, 57, 15.6, 19, 'ON', '', 'ab%d' % i, 2.2, 3.4); hot('ab%d' % i, CEN.at(113.2+x, 49.2, 8), .0095)
    button(90, 18, 15.5, 15, 'HOT', 'ON', 'bfan', 2.2); put('toggle cabin 88 58 -.8 15 5.2 0 0'); text('ON', 103, 49, 2.8); text('OFF', 104, 65, 2.8); screws((5.5, 12), (104, 27))
    # clock
    rise(CEN, 112, 72, 74, 80, 11, 4); plate(CEN, 113.2, 73.2, 71.6, 77.6, 4.1); put('fill 0 0 71.6 77.6', '#39434b'); line('#10161a', 1.2, *octo(5, 4, 61.6, 69.6, 10)); put('fill 16 8 40 62', '#07090b'); put('screen 17.5 9 37 60 524 768 628 940 .3')
    for x, y, l in ((9, 13, 'RST'), (62.6, 13, 'CHR'), (9, 45, 'DATE'), (62.6, 30, 'GPS'), (62.6, 52, 'RUN')): text(l, x, y, 2.4)
    for x, y in ((10, 21), (61.6, 21)): put('knob', x, y, 3.4, 4, 0, METAL, 0, .7, 3.4, 3)
    put('circle 9.5 36 4', '#c8ccca', '#20282e', .4); text('SET', 9.5, 36, 1.9, '#20282e')
    for y in (39, 62): put('circle', 61.6, y, 4.6, '#c8ccca', '#20282e', .4); put('fill', 60.6, y-4, 2, 8, '#8d9490')
    # landing gear lever, pressure of the brakes
    rise(CEN, 112, 158, 54, 98, 10, 3); plate(CEN, 113.2, 159.2, 51.6, 95.6, 3.1); put('fill 10 12 10 62 #050607'); put('frame 10 12 10 62 #2c363e .6'); text('UP', 35, 12, 4.2); text('DOWN', 35, 88, 4)
    line(WH, .7, 33, 40, 33, 25, 30, 25, 35, 18, 40, 25, 37, 25, 37, 40, 33, 40); line(WH, .7, 33, 47, 33, 74, 30, 74, 35, 81, 40, 74, 37, 74, 37, 47, 33, 47); put('lamp garrow 23.5 56 23 11 .3'); screws((6, 6), (45, 6), (6, 89), (45, 89))
    g0 = CEN.at(128.2, 202.2, 3); put('pivot gear', pts([CEN.d], 6)); hot('gear', g0+CEN.n*.026, .032)
    put('mesh grLev'); put('block 12.4 38 5.2 10 -6 26 3 3'); c = g0+CEN.n*.030; tube([c-CEN.u*.0085, c+CEN.u*.0085], .0125, SEAL, 28); tube([c-CEN.u*.0095, c+CEN.u*.0095], .0062, PLASTIC, 16); put('mesh cabin')
    rise(CEN, 168, 196, 60, 60, 12, 3); plate(CEN, 169.2, 197.2, 57.6, 57.6, 3.1); put('circle 28.8 28.8 25 #0d0f11 #4d5a64 1'); screws((5.5, 14), (52, 14), (5.5, 44), (52, 44)); put('screen 5.6 5.6 46.4 46.4 640 768 768 896 .3')
    screws_ = [(-258, 8), (-258, 245), (258, 245), (-258, 349), (258, 349)]
    for x, t in screws_: lathe(CEN.at(x, t, -.5), CEN.n, [(0, .006), (.002, .006), (.0028, .0046)], METAL, 14)
    # brightness panels outside the displays: the left one and its mirror image
    for e in (-1, 1):
        x0 = e*706-60; plate(SID, x0, -6, 120, 120, .4, 4); X = lambda x: x if e < 0 else 120-x; b = 100 if e < 0 else 20
        button(b, 12, 16, 16, 'GPWS', 'G/S', 'gpws', 2.4); put('frame 3 26 114 86', WH, .5); line(WH, .5, 3, 70, 117, 70); line(WH, .5, X(48), 70, X(48), 112)
        text('PFD', X(20), 31, 3.6); text('ND', X(98), 31, 3.6); text('PFD/ND', 60, 31, 2.9); text('XFR', 60, 35.6, 2.9); text('LOUD SPEAKER', X(25), 75, 2.8); text('CONSOLE/FLOOR', X(83), 75, 2.8)
        for x, y in ((20, 49), (98, 49), (22, 93)): put('arc', num(X(x), 1), y, 11.5, -2.2, 2.2, WH, .6); text('OFF', X(x)-9, y+14.5, 2.6); text('BRT' if y < 60 else 'MAX', X(x)+9, y+14.5, 2.6); put('knob', num(X(x), 1), y, 7.6, 14, 60, WHITE, 3, 1.5, 7.6, 3)
        put('circle', 60, 49, 8.2, '#0a0c0e', '#e8b58c', .5); put('knob 60 49 5.6 5 0 3 0 1.1 5.6 3'); text('BRT', X(100), 83, 2.7); text('DIM', X(102), 92, 2.7); text('OFF', X(100), 101, 2.7); put('toggle cabin', num(X(82), 1), 93, '-.8 13 5.6 0 0'); screws((8, 20), (112, 20), (8, 116), (112, 116))
def levers():
    note('thrust levers, levers of speed brake and flaps, engine switches, ribbed roll at the rear edge of the pedestal')
    X, up, aft = A(1, 0, 0), A(0, .993395, .114747), A(0, -.114747, .993395)
    def bar(c, e, n, secs, mat, side=1):  # sections along e: (distance, half width across, half depth along n, shift along n, shift across)
        loft([c+e*h+np.array([X*(a*1.+dx)+n*(b+dn) for a, b in outline(2*w, 2*d, min(w, d)*.45, 3)]) for h, w, d, dn, dx in secs], mat, 3, .5)
    for name, x, q in (('levL', -.02092, -1), ('levR', .02485, 1)):
        put('mesh', name); P = A(x, .34663, -14.42585); a = .125; e, n = A(0, np.cos(a), np.sin(a)), A(0, -np.sin(a), np.cos(a))
        bar(P, e, n, [(.098, .0125, .0175, 0, 0), (.112, .0125, .0175, 0, 0), (.1125, .0112, .0150, 0, 0), (.150, .0112, .0150, -.002, 0), (.152, .0104, .0140, -.002, 0), (.168, .0092, .0120, -.003, 0), (.176, .0068, .0080, -.004, q*.001), (.192, .0064, .0075, -.004, q*.002), (.207, .0080, .0095, -.003, q*.003)], SEAL)
        c = P+e*.2140-n*.003+X*q*.0052; lathe(c-X*q*.0275, X*q, [(0, .010), (.0012, .0150), (.004, .0168), (.0500, .0168), (.0535, .0152), (.0545, .0105)], SEAL, 40, .3)
        for h in (.0095, .0455): lathe(c-X*q*.0275, X*q, [(h, .0170), (h+.0012, .0170)], PLASTIC, 40)
        lathe(c+X*q*.0268, X*q, [(0, .0068), (.0030, .0066), (.0042, .0050)], RED, 24)
    put('mesh sbLev'); c = A(-.08213, .3855, -14.2358); tube([c-up*.02, c+up*.046], .0052, SEAL, 20); lathe(c+up*.040, up, [(0, .007), (.003, .0088), (.010, .0092), (.012, .008)], SEAL, 24)
    bar(c, up, aft, [(.050, .0110, .0085, 0, 0), (.053, .0135, .0105, 0, 0), (.080, .0205, .0130, 0, 0), (.0835, .0208, .0132, 0, 0), (.0885, .0195, .0118, 0, 0), (.0905, .0150, .0085, 0, 0)], SEAL)
    put('mesh flLev'); c = A(.08188, .3855, -14.2394); tube([c-up*.02, c+up*.078], .0055, SEAL, 20); lathe(c+up*.016, up, [(0, .0085), (.028, .0085), (.030, .0075)], SEAL, 24)
    disc = lambda h, a, b, t: loft([superring(c+up*(h+z), X, aft, a*k, b*k, .9, 36) for z, k in ((-t, .10), (-t*.98, .80), (-t*.5, .97), (0, 1), (t*.5, .97), (t*.98, .80), (t, .10))], SEAL, 3, .3)
    disc(.047, .0285, .0165, .0032); disc(.082, .0300, .0185, .0065)
    for i, x in ((0, -.02465), (1, .02645)):  # metal stem, square black cap with its number
        c = A(x, .40364, -14.30943); put('mesh cabin'); lathe(c-up*.001, up, [(0, .0092), (.0016, .0092), (.0030, .0078), (.0030, .0060)], SEAL, 28); put('mesh', 'mst%d' % i)
        lathe(c, up, [(-.006, .0040), (.006, .0040), (.007, .0068), (.022, .0072), (.024, .0062), (.028, .0058), (.036, .0085)], METAL, 32, .5); k = Plane(c+up*.0445, 0); k.d, k.n = norm(aft*.94-up*.34), norm(up*.94+aft*.34)
        pad(c+up*.0415, X, -k.d, .025, .017, .005, SEAL, .002, .0012); plate(k, -10.5, -7, 21, 14, 2.35, 4.4, None, False); put('fill 0 0 21 14 #101316'); put('frame .7 .7 19.6 12.6 #f6f7f2 .4'); text('ENG', 10.5, 4.6, 3.6); text(str(i+1), 10.5, 9.8, 3.8); put('face 0 0 21 14 0', 42)
    put('mesh cabin'); c = A(.0004, .35741, -13.97888); g = np.linspace(-.55*np.pi, .75*np.pi, 53); r = [.0165+.0012*np.sign(np.sin(k*np.pi/2+.5)) for k in range(53)]
    for x0, x1 in ((-.2035, -.0420), (.0420, .2035)): loft([[c+A(x, 0, 0)+up*np.cos(a)*b+aft*np.sin(a)*b for a, b in zip(g, r)] for x in (x0, x1)], LEATHER, 7, .8)
    pad(c+A(0, .004, .0145), X, up, .080, .030, .003, METAL, .004, .001); pad(c+A(0, -.035, .0155), X, A(0, 1, 0), .080, .052, .003, METAL, .004, .001); lathe(c+A(0, -.030, .0185), aft, [(0, .009), (.003, .009), (.004, .006)], SEAL, 24)
def fcu_sides():
    note('glareshield beside the FCU: chronometer, side stick priority, warnings')
    for e in (-1, 1):
        w = 336; x0 = 586 if e > 0 else -2-w; ax, ay = 0, 800 if e > 0 else 444; plate(FC, x0, 0, w, 88, 0, 4, (ax, ay), False); X = lambda x: x if e > 0 else w-x; put('paint', 88, PC, 0)
        q = [(0, 0), (w, 47), (w, 88), (0, 88)]; put('quaduv', pts([FC.at(x0+X(x), y) for x, y in q], 5), 42, ' '.join(num((ax+X(x)*4)/4096, 6)+' '+num((ay+y*4)/4096, 6) for x, y in q))  # its upper edge falls to the outside
        text('CHRONO', X(26), 23.5, 3.6); put('circle', num(X(26), 1), 35, 7.6, '#07090b', '#2c343a', .6); put('knob', num(X(26), 1), 35, 6.4, 3, 0, 3, 0, 1.2, 6.4, 3); text('SIDE STICK PRIORITY', X(31.5), 48.6, 3.1); button(X(27), 63, 18, 19, 'CAPT' if e < 0 else 'F/O', '', 'spL' if e < 0 else 'spR', 2.6)
        button(X(113), 37, 18, 18.5, 'MASTER', 'WARN', 'mwarn', 2.4, 3.2, '#4a1512'); button(X(114), 63, 18, 18.5, 'MASTER', 'CAUT', 'mcaut', 2.4, 3.2, '#4a3512'); button(X(276), 65, 18, 17, 'AUTO', 'LAND', 'aland', 2.6, 3.2, '#4a1512'); screws((X(12), 20), (X(12), 81), (X(85), 63), (X(215), 58), (X(326), 60), (X(326), 82))
        hot('chrono', FC.at(x0+X(26), 35, 6), .0085); hot('mwarn', FC.at(x0+X(113), 37, 8), .0125); hot('mcaut', FC.at(x0+X(114), 63, 8), .0125)

def fcu():
    note('FCU with both EFIS panels, 584 x 88 mm, places measured on a photo taken from the middle of the cockpit')
    X0 = -292; n = lambda v: num(v, 2); pos = lambda x, y, h=0: FC.at(x, y, h); LT = WH
    PLATE[0] = 15; put('plate 15', pts([FC.o], 5), '1 0 0', num(FC.d[0], 7), num(FC.d[1], 7), num(FC.d[2], 7), '584 88 0 0 5 0'); put('paint 88', PC, 0); put('face 0 0 584 88 0 42'); put('block 0 0 584 88 -8 -.05 3 3')
    def key(x, y, w, h, l, lamp='', ts=2.9, z=3.2): put('button', n(x), n(y), w, h, z, '"" "%s" "" ""' % l, ts, 2, LT, LT, '#20272c', '#14171a', 0); lamp and put('lamp', lamp, n(x-w/2+.6), n(y-h/2+.6), n(w-1.2), n(h*.46), n(z+.12)); put('frame', n(x-w/2-.9), n(y-h/2-.9), n(w+1.8), n(h+1.8), '#0c1013', .7)  # no lit rim: at night only the lettering of these keys glows
    def small(x, y): put('circle', n(x), n(y), 8.4, '#0a0c0e', LT, .55); put('knob', n(x), n(y), 5.2, 4, 0, 3, 0, 1, 5, 3)  # round push button in a ring
    def base(x, y, r): put('circle', n(x), n(y), r, '#0c0f11', LT, .7)  # lit gap around a knob
    def piv(k, x, y): put('pivot', k, pts([FC.at(x, y)], 5), pts([FC.n], 6))
    def zone(k, x, y, h, r): put('hot', k, pts([FC.at(x, y, h)], 5), r)
    # frames and screws of the three panels
    for x0, w in ((1, 157), (159, 266), (426, 157)): put('frame', x0, 1, w, 86, '#080c0fe6', .8)
    for x in (6, 153, 164, 420, 431, 578): put('screw', x, 5, 2.1); put('screw', x, 83, 2.1)
    for e, side in ((-1, 'L'), (1, 'R')):
        M = lambda x: x if e < 0 else 584-x  # place on the right panel, mirrored; the scales are not
        x = M(33.4); put('fill', n(x-16.5), 16.5, 33, 16, '#0a0a09'); put('screen', n(x-15.5), 17.4, 31, 14.2, *((1024, 512, 1152, 560) if e < 0 else (1152, 512, 1280, 560)), .3)
        x = M(30.1); text('IN HG', x-10, 41.5, 2.6); text('HPA', x+13, 41.5, 2.6); put('arc', n(x), 55, 13.6, -.75, .75, LT, .5); base(x, 55, 11.4); put('mesh cabin'); put('knob', n(x), 55, 8.8, 9, 0, 45, 0, 1.7, 8.8, 3); put('knob', n(x), 55, 7.0, 17, 0, 45, 1, 1.2, 6, 3)
        for x, l, c in ((21.3, 'FD', 'fd'), (41.3, 'LS', 'ls')):
            x = M(21.3 if (l == 'FD') else 41.3); key(x, 76.5, 14.5, 10.5, l, c, 3.2); zone(c, x, 76.5, 4, .0085)
        line(LT, .5, M(54.4), 43, M(54.4), 80)
        for i, l in enumerate(('CSTR', 'WPT', 'VOR.D', 'NDB', 'ARPT')): x = M(67.4+19.45*i); key(x, 17.4, 15.5, 11, l, 'nd'+l, 2.8); zone('nd'+l, x, 17.4, 4, .0088)
        x = M(81.5) if e < 0 else 584-81.5; put('arc', n(x), 48.5, 16.5, -1.5, -.15, LT, .4)  # ROSE: LS, VOR, NAV
        for a, l, dx, dy in ((-90, 'LS', -20, .6), (-49, 'VOR', -15.8, -10), (0, 'NAV', 0, -16.6), (49, 'ARC', 15.6, -10), (90, 'PLAN', 21, .6)):
            if l != 'LS' and l != 'VOR': line(LT, .5, x+13*np.sin(np.radians(a)), 48.5-13*np.cos(np.radians(a)), x+15*np.sin(np.radians(a)), 48.5-15*np.cos(np.radians(a)))
            text(l, x+dx, 48.5+dy, 2.8)
        text('ROSE', x-16.8, 30.8, 2.6); base(x, 48.5, 12.8); put('mesh', 'kMode'+side); put('knob', n(x), 48.5, 10.6, 9, 0, 45, 6, 2.7, 10.6, 3); piv('kMode'+side, x, 48.5); zone('ndmode', x, 48.5, 12, .0125); put('mesh cabin')
        x2 = M(132.5)
        for a, l in ((-93, '10'), (-51, '20'), (0, '40'), (47, '80'), (90, '160'), (131, '320')): b = np.radians(a); line(LT, .5, x2+13*np.sin(b), 48.5-13*np.cos(b), x2+15*np.sin(b), 48.5-15*np.cos(b)); text(l, x2+18.4*np.sin(b)-(1.2 if a > 80 else 0), 48.5-17.6*np.cos(b)+(.6 if a == 0 else 0), 2.8)
        base(x2, 48.5, 12.8); put('mesh', 'kRng'+side); put('knob', n(x2), 48.5, 10.6, 9, 0, 45, 6, 2.7, 10.6, 3); piv('kRng'+side, x2, 48.5); zone('ndrange', x2, 48.5, 12, .0125); put('mesh cabin')
        for x, l in ((x, '1' if e < 0 else '2'), (x2, '2' if e < 0 else '1')):
            text(l, x, 64.4, 2.8); text('ADF', x-13.6, 73.5, 2.8); text('VOR', x+13.6, 73.5, 2.8); text('OFF', x, 83.3, 2.8); base(x, 73.5, 6.2); put('toggle cabin', n(x), 73.5, 0, 12, 4.2, 0, 1); put('cylinder', n(x), 73.5, 4.2, 3.2, 0, 2.2, METAL, 24, 1, n(x), 73.5); put('cylinder', n(x), 73.5, 1.9, 2.5, 7, 13, METAL, 18, 1, n(x), 73.5)
    # FCU
    put('fill 180.5 5.5 223 18 #0b0c0b'); put('screen 181.5 7 221 15 0 512 1024 576 .3')
    small(171.4, 34.5); text('SPD', 171.4, 46, 2.7); text('MACH', 171.4, 50.6, 2.7)
    for k, x, y, r in (('kSpd', 197.5, 48.5, 11.2), ('kHdg', 241.2, 48.5, 11.2)): base(x, y, 14.4); put('mesh', k); put('knob', n(x), n(y), r, 15.5, 0, 45, 1, 2.2, r, 3); piv(k, x, y); zone(k, x, y, 16, .0145)
    x, y = 241.2, 48.5; a = lambda k, h: [FC.at(x+k*u, y+k*v, h) for u, v in ((0, -7.0), (6.2, 4.2), (-6.2, 4.2))]; o, i_ = a(1, 15.75), a(.66, 15.75)  # blue triangle on the heading knob
    for j in range(3): k = (j+1) % 3; quad(o[j], o[k], i_[k], i_[j], 2)
    put('mesh cabin'); key(241.2, 77, 16.5, 11.5, 'LOC', 'loc', 3.1); zone('loc', 241.2, 77, 4, .0105)
    for x in (267.3, 317.5): line(LT, .5, x, 32, x, 81)
    text('HDG', 277.4, 33.4, 2.7); text('TRK', 277.4, 38.2, 2.7); text('V/S', 307, 33.4, 2.7); text('FPA', 307, 38.2, 2.7); small(292.2, 35)
    key(281.2, 53.5, 16.5, 14.5, 'AP1', 'ap1', 3.3); key(303.6, 53.5, 16.5, 14.5, 'AP2', 'ap2', 3.3); key(292.2, 75, 17, 14.5, 'A/THR', 'athr', 2.9); zone('ap', 281.2, 53.5, 4, .0098); zone('ap', 303.6, 53.5, 4, .0098); zone('athr', 292.2, 75, 4, .0105)
    x, y = 339.6, 47.5; text('100', x-10, 30.5, 2.8); text('1000', x+9, 30.5, 2.8); put('arc', n(x), n(y), 14.8, -.62, .62, LT, .5); base(x, y, 13.2); put('mesh kAlt'); put('knob', n(x), n(y), 11, 6, 0, 45, 0, 2.2, 11, 3); put('knob', n(x), n(y), 9.2, 17, 0, 45, 1, 1.9, 9, 3); piv('kAlt', x, y); zone('kAlt', x, y, 16, .0145); put('mesh cabin')
    key(338.4, 77, 16.5, 11.5, 'EXPED', 'exped', 2.7); small(364.9, 34.5); text('METRIC', 364.9, 46, 2.7); text('ALT', 364.9, 50.6, 2.7)
    x, y = 392.5, 48.5; text('UP', x, 29.6, 2.8); text('DN', x, 67.8, 2.8); put('arc', n(x), n(y), 16.4, -2.75, -.4, LT, .55); base(x, y, 14.4); put('mesh kVs'); put('knob', n(x), n(y), 11.2, 15.5, 0, 45, 1, 2.2, 11.2, 3); piv('kVs', x, y); zone('kVs', x, y, 16, .0145); put('mesh cabin')
    for w, b in ((-.4, 1), (-2.75, -1)): u = A(np.sin(w), -np.cos(w)); t = A(-u[1], u[0])*b; c = A(x, y)+u*16.4; put('line', LT, .55, 3, *[num(v, 2) for q in (c-t*2.6+u*1.6, c, c-t*2.6-u*1.6) for v in q])
    for i, l in enumerate(('PUSH', 'TO', 'LEVEL', 'OFF')): text(l, 414.6, 42+i*4.7, 2.6)
    key(392.5, 77, 16.5, 11.5, 'APPR', 'appr', 3); zone('appr', 392.5, 77, 4, .0105)

VEST = [None]
def lifevest(p):
    r = plate(p, 0, 0, 110, 40, 0, 2.2, (2420, 3400), False); put('face 0 0 110 40 0', 42)  # in the corner of the picture that is not lit from behind
    if VEST[0] is None: put('fill 0 0 110 40 #a51214'); text('LIFE VEST', 55, 20, 12.4, '#f4e9e4', w=.17); VEST[0] = r
def seat(q):
    cx = q*.53; X, Y, Z = np.eye(3); note('seat '+('right' if q > 0 else 'left'))
    # cushion: blue base, fleece cover with a hollow and a rolled front edge
    def cushion(y, w, h, mat, z0, z1, dip, e, rows=25, n=44):
        R = []
        for t in cosp(rows):
            g = egg(t, 2.8); z = z0+(z1-z0)*t; r = superring((cx, y+.018*(1-t)-.03*max(0, .22-t)**2/.05, z), X, Y, w*egg(t, 5), h*g, e, n)
            u = (r[:, 0]-cx)/w; up = r[:, 1] > y; r[up, 1] -= dip*np.cos(u[up]*np.pi/2)**2*np.sin(np.pi*t); R.append(r)
        loft(R, mat, 3, .2)
    cushion(.455, .262, .045, CLOTH, -14.065, -13.535, 0, .45, 19, 32); cushion(.522, .250, .058, STRIPES, -14.075, -13.545, .022, .55)
    # back rest
    a = .20; D, F = A(0, np.cos(a), np.sin(a)), A(0, np.sin(a), -np.cos(a)); base = A(cx, .535, -13.555)
    wid = lambda h: np.interp(h, [0, .10, .25, .42, .54, .62, .66], [.205, .225, .236, .240, .225, .190, .165]); lum = lambda h: .020*np.exp(-((h-.18)/.13)**2)-.012*np.clip((h-.42)/.24, 0, 1)
    def back(off, w, d, mat, h0, h1, e, wing, rows=29, n=44):
        R = []
        for t in cosp(rows):
            g = egg(t, 3.6); h = h0+(h1-h0)*t; W = (wid(h)+w)*egg(t, 5.5); r = superring(base+D*h+F*(off+lum(h)), X, F, W, d*g, e, n); u = np.abs(r[:, 0]-cx)/W; fr = (r-base-D*h)@F > off+lum(h); r[fr] += np.outer(wing*sm01((u[fr]-.55)/.4)*np.sin(np.pi*t), F); R.append(r)
        loft(R, mat, 3, .2)
    sm01 = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1))
    back(0, 0, .055, STRIPES, -.01, .665, .5, .018); back(-.052, .016, .036, CLOTH, -.03, .685, .4, .03); back(-.094, .010, .020, INSIDE, -.02, .675, .35, 0, 25, 40)  # the shell at the back is out of the pilots' sight
    # back of the shell: plate with the red notice, pocket, lever of the recline
    n = -F; o = base+D*.33+F*(-.1215+lum(.33)); pad(o, -X, D, .30, .40, .004, INSIDE, .03, .003); pad(o+D*.115+n*.004, -X, D, .12, .044, .0015, RED, .008, .0008); PLT = Plane(o+D*.137+n*.0068-X*.055-Y*.13, 0); PLT.d, PLT.n = -D, n; VEST.append(PLT)
    pad(o-D*.02+n*.004, -X, D, .17, .075, .0012, SEAL, .02, .0006); pad(base+D*.27+F*(-.116+lum(.27))+X*q*.200, -X, D, .05, .24, .018, PLASTIC, .012, .006); rbox(base+D*.355+F*(-.133+lum(.3))+X*q*.200, (.018, .05, .012), SEAL, .3)
    # head rest on two rods
    c = A(cx, 1.318, -13.420); R = []
    for t in cosp(23): g = egg(t, 3.0); h = -.118+.240*t; r = superring(c+D*h, X, F, .186*egg(t, 5.0), .052*g, .62, 48); u = np.abs(r[:, 0]-cx)/.180; fr = (r-c-D*h)@F > 0; r[fr] += np.outer(.018*u[fr]**2*g, F); R.append(r)
    loft(R, CLOTH, 3, .2)
    for e in (-1, 1): tube([c+X*e*.06-D*.16-F*.012, c+X*e*.06-D*.05-F*.012], .0065, METAL, 14)
    pad(c-D*.155-F*.01, X, -F, .19, .05, .012, PLASTIC, .02, .004)
    # arm rests
    for e, w, l in ((q, .042, .43), (-q, .034, .38)):
        x = cx+e*.297; R = []
        for t in cosp(19): R.append(superring((x, .742+.012*(1-t), -13.485-l*(1-t)), X, Y, w*egg(t, 4), .027*egg(t, 5), .7, 28))
        loft(R, PLASTIC, 3, .2); rbox((x, .712, -13.57), (.045, .035, .20), GREY, .2)
        tube(bend([(x, .715, -13.52), (x, .60, -13.495), (x-e*.03, .47, -13.52)], .04), .015, GREY, 16); lathe((x-e*.022, .70, -13.50), A(e, 0, 0), [(0, .024), (.044, .024), (.048, .020)], SEAL, 24)
    # belts: shoulder, lap, crotch, buckle
    bk = A(cx, .592, -13.70); sf = lambda h: base+D*h+F*(.057+lum(h)); 
    for e in (-1, 1):
        P = [base+D*h+F*f+X*e*.074 for h, f in ((.585, -.1035), (.63, -.1045), (.665, -.099), (.690, -.080), (.7005, -.045), (.700, -.005), (.688, .032))]+[sf(h)+X*e*x for h, x in ((.655, .078), (.60, .085), (.50, .095), (.40, .10), (.30, .098), (.20, .088), (.12, .072), (.07, .056))]+[A(cx+e*.038, .598, -13.625), A(cx+e*.022, .593, -13.665)]
        P = spline(P, 4); N = np.array([F if p[1] > .66 else norm(F*.4+Y) if p[1] > .61 else Y for p in P]); N = norm(np.array([N[max(0, i-3):i+4].mean(0) for i in range(len(N))])); T = norm(np.gradient(P[:32], axis=0)); N[:32] = norm(np.cross(T, X)*np.sign((np.cross(T, X)@F)[-1])); strap(P+N*.003, N, .046, DARK, .0025)
        pad(base+D*.565-F*.098+X*e*.074, X, D, .066, .060, .016, PLASTIC, .010, .005)  # the belt comes out of its reel
        P = spline([(cx+e*.262, .47, -13.57), (cx+e*.258, .54, -13.585), (cx+e*.225, .583, -13.61), (cx+e*.15, .585, -13.65), (cx+e*.08, .578, -13.68), (cx+e*.03, .585, -13.70)], 4); N = norm(np.array([(e*np.clip((abs(p[0]-cx)-.20)*18, 0, 1), 1-.8*np.clip((abs(p[0]-cx)-.22)*20, 0, 1), 0) for p in P])); strap(P+N*.003, N, .046, DARK, .0025)
    P = spline([(cx, .588, -13.72), (cx, .578, -13.78), (cx, .572, -13.835), (cx, .567, -13.87), (cx, .550, -13.888), (cx, .525, -13.892)], 4); T = norm(np.gradient(P, axis=0)); strap(P+Y*.004, np.cross(T, X)*np.sign(np.cross(T[0], X)[1]), .04, DARK, .0025)
    lathe(bk-Y*.004, norm(A(0, 1, -.15)), [(0, .034), (.012, .034), (.016, .031), (.017, .020), (.021, .019), (.022, .012)], METAL, 32)
    # frame, column, rails
    pad((cx, .385, -13.79), X, -Z, .44, .44, .03, GREY, .04, .01); rbox((cx, .245, -13.77), (.27, .30, .34), GREY, .12); pad((cx, .045, -13.77), X, -Z, .42, .46, .05, PLASTIC, .05, .012)
    for e in (-1, 1): pad((cx+e*.165, 0, -13.60), X, -Z, .042, 1.30, .012, METAL, .01, .003); pad((cx+e*.165, .0115, -13.60), X, -Z, .012, 1.26, .0012, SEAL, .004, .0005); rbox((cx+e*.165, .035, -13.77), (.06, .05, .40), GREY, .1)
    for k, z in enumerate((-13.95, -13.89, -13.83)): x = cx+q*.262; tube(bend([(x-q*.02, .43, z), (x+q*.018, .43, z), (x+q*.022, .405-.0*k, z-.02)], .01), .006, SEAL, 10); rbox((x+q*.022, .395, z-.022), (.014, .032, .022), (RED, PLASTIC, PLASTIC)[k], .3)
def spline(P, n):  # Catmull-Rom
    P = np.array(P, float); Q = np.r_[[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.arange(n)/n: o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])

def trim():
    note('trim: joints of the lining, handles, blinds, visor, lamps, air outlets, loudspeakers, compass')
    NS_, NH = -grid_normals(SILL), -grid_normals(HEAD); h = len(SILL[0])//2; Kc = 4; c1 = h+Kc+M; c2 = c1+len(KP)-1; c3 = c2+M; c4 = c3+len(KP)-1; c5 = c4+M; k1, k2 = (c1+c2)//2, (c3+c4)//2
    def bow(r, c, o):  # point o over the head lining at row r, column c, both with fractions
        w = lambda t: np.array([-t+2*t*t-t**3, 2-5*t*t+3*t**3, t+4*t*t-3*t**3, t**3-t*t])/2; i, j = int(r), int(c); g = lambda G: np.einsum('i,j,ijk', w(r-i), w(c-j), G[i-1:i+3, j-1:j+3]); return g(HEAD)+norm(g(NH))*o
    def line(*l):  # one joint over several strips, each (points, normals); points that two strips share count once
        P, N = np.concatenate([a for a, _ in l]), np.concatenate([b for _, b in l]); k = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-4]; return P[k], N[k]
    both(lambda m, q: seam(m(SILL[1:, k1]), m(NS_[1:, k1])))
    wall = lambda c, G, i: ((SILL[::-1, c], NS_[::-1, c]), (G[i], -grid_normals(G)[i]), (HEAD[:, c], NH[:, c]))  # from the console over the post to the ceiling
    P, N = line(*wall(k2, POST2, k2-c3)); both(lambda m, q: seam(m(P), m(N)))
    P, N = line(*wall(c5+5, AFT, 5)); seam(np.r_[P, mir(P)[::-1]], np.r_[N, mir(N)[::-1]])  # and across to the other side
    U_ = [head(BEAM+(18-BEAM)*t) for t in np.linspace(.1, 1, 10)]; V_ = [head(BEAM+(18-BEAM)*t, 1.) for t in np.linspace(.1, 1, 10)]
    for c in (c2+3, c4+1, c5-6): P = np.array([u[c] for u in U_]); NN = np.array([v[c] for v in V_])-P; both(lambda m, q: seam(m(P+norm(NN)*.0007), m(NN)))
    r = 9; both(lambda m, q: seam(m(SILL[r, k1:]), m(NS_[r, k1:])))
    # roller blinds under the side windows
    def blind(m, a, b):
        P = SILL[3, a:b]+NS_[3, a:b]*.013; d = norm(P[-1]-P[0]); L = np.linalg.norm(P[-1]-P[0]); P = np.array([P[0]+d*L*t for t in (0, .01, .02, .5, .98, .99, 1)]); tube(m(P), [.007, .013, .0145, .0145, .0145, .013, .007], LINING, 40)
        o = P[3]+A(0, .016, 0); i = NS_[3, (a+b)//2]; rbox(m(o+i*.004), (.03, .012, .012), SEAL, .3)
    both(lambda m, q: (blind(m, c2+2, c3-1), blind(m, c4+2, c5-1)))
    # sun visor: smoked plate with a ribbed bar, folded up against the ceiling over the side window, on an arm with a ball joint
    r0, r1, ca, cb = 5.7, 9.3, c2+1.6, c3-3.2; mr, mc = (r0+r1)/2, (ca+cb)/2; L, H = np.linalg.norm(bow(mr, cb, 0)-bow(mr, ca, 0)), np.linalg.norm(bow(r1, mc, 0)-bow(r0, mc, 0)); q = outline(L, H, .034, 7); q = np.concatenate([a+(b-a)*np.linspace(0, 1, n, endpoint=False)[:, None] for a, b, n in zip(q, np.roll(q, -1, 0), [1]*7+[10]+[1]*7+[4]+[1]*7+[10]+[1]*7+[4])])
    rim = lambda k: np.array([bow(mr+y*k/H*(r1-r0), mc+x*k/L*(cb-ca), .020) for x, y in q]); g = [rim(k) for k in (1, .8, .5, .02)]
    both(lambda m, q: (loft([m(x) for x in g], SEAL, 2), tube(m(np.r_[g[0], g[0][:1]]), .0030, SEAL, 12, 0)))
    bar = np.array([bow(r0+.35, ca+(cb-ca)*t, .023) for t in np.linspace(.03, .97, 13)]); ball = bow(6.2, c1-3.0, .0)
    def arm(m, q):
        tube(m(bar), [.004]+[.0115]*11+[.004], PLASTIC, 20)
        for t in np.linspace(.10, .55, 16): p = bow(r0+.35, ca+(cb-ca)*t, .034); d = norm(bar[7]-bar[5]); tube([m(p-d*.004), m(p+d*.004)], .0022, SEAL, 6)
        o, n, _, _ = find(HEAD, ball); lathe(m(o-n*.003), m(n), [(0, .046), (.006, .046), (.010, .042), (.010, .034), (.002, .030)], PLASTIC, 36, .4); lathe(m(o), m(n), [(-.002, .029), (.012, .027), (.024, .019), (.030, .009), (.031, .002)], SEAL, 28, .1); tube(m(spline([o+n*.022, o+n*.045+(bar[0]-o)*.35, bar[0]+n*.004, bar[1]], 6)), .0055, SEAL, 12)
    both(arm)
    # lever of the sliding window
    def handle(m, q):
        p, n, _, _ = find(SILL, (1.25, .74, -14.25)); lathe(m(p-n*.003), m(n), [(0, .030), (.010, .029), (.014, .024), (.030, .016), (.032, .010)], GREY, 28); e = p+n*.030; f = A(.02, -.085, -.035); tube(m(spline([e, e+n*.008+f*.15, e+n*.014+f*.55, e+n*.016+f]  , 6)), .0085, SEAL, 16); rbox(m(e+n*.016+f), (.026, .060, .026), SEAL, .35)
    both(handle)
    # ceiling: map light, air outlet, loudspeaker, grab rail above the side windows
    def ceil(m, q):
        def on(p): o, n, _, _ = find(HEAD, p); u, v = frame_at(n, (0, 0, -1)); return o, n, u, v
        for p in ((.50, 1.56, -13.99), (.52, 1.76, -13.42)): o, n, u, v = on(p); lathe(m(o-n*.004), m(n), [(0, .031), (.007, .030), (.010, .026), (.010, .021), (.004, .019)], PLASTIC, 32); w = norm(n+v*.35); lathe(m(o+n*.002), m(w), [(0, .0185), (.008, .0185), (.016, .014), (.017, .0115)], SEAL, 28); lathe(m(o+n*.002+w*.0145), m(w), [(0, .0110), (.0012, .0100)], LINING, 24)
        o, n, u, v = on((.50, 1.62, -13.75)); s = 1 if np.cross(m(u), m(v))@m(n) > 0 else -1; pad(m(o-n*.003), m(u)*s, m(v), .13, .13, .007, PLASTIC, .064, .003)
        for i in range(-5, 6):
            w = np.sqrt(max(.0030-(i*.0095)**2, 0))
            if w > .01: a = o+n*.0042+v*i*.0095; tube([m(a-u*w), m(a+u*w)], .0019, SEAL, 6)
        for p, w, h in (((.56, 1.50, -14.17), .12, .10), ((.68, 1.68, -13.42), .20, .16)):  # covers of the compartments in the ceiling, the front one with the escape rope
            o, n, u, v = on(p); pad(m(o-n*.004), m(u)*s, m(v), w+.006, h+.006, .0068, SEAL, .015, .001); pad(m(o-n*.004), m(u)*s, m(v), w, h, .0080, BLUE, .012, .002); a_ = o-v*(h/2-.018)+n*.0035; pad(m(a_), m(u)*s, m(v), .034, .016, .0012, SEAL, .004, .0004); pad(m(a_-v*.002), m(u)*s, m(v), .024, .007, .0022, METAL, .002, .0005)
            if w < .15: tag(m(o+v*.012+n*.0045), np.cross(-m(v), m(n)), -m(v), 84, 17, [('ESCAPE ROPE', 8)], '#a51214', '#f4e9e4')
        o, n, u, v = on((.76, 1.60, -13.62)); pad(m(o-n*.001), m(u)*s, m(v), .022, .075, .0024, RED, .003, .0006)
        a, _, _, _ = on((1.12, 1.42, -13.52)); b, _, _, _ = on((1.14, 1.48, -13.05)); n = norm(A(-.75, -.6, 0)); tube(m(bend([a, a+n*.055, b+n*.055, b], .03, 8)), .0105, LINING, 16)
        for p in (a, b): lathe(m(p-n*.006), m(n), [(0, .024), (.012, .022), (.015, .014)], LINING, 24)
    both(ceil)
    # side wall behind the last window: panel, coat hook, head set
    def aft(m, q):
        w = lambda y: np.interp(y, ARCH[:, 1][:60], ARCH[:, 0][:60]); p = lambda y, z, o=0: A(w(y)-o, y, z)
        lathe(m(p(1.48, -12.95, -.003)), m(A(-1, -.4, 0)), [(0, .02), (.006, .018), (.008, .008)], METAL, 24); tube(m(spline([p(1.48, -12.95), p(1.47, -12.95, .03), p(1.445, -12.95, .042), p(1.455, -12.95, .058)], 5)), .005, METAL, 12)
        c = p(1.372, -12.95, .055); r = .085; T = np.linspace(-.25, np.pi+.25, 25); tube(m([c+A(.0, r*np.sin(t)*1.05, r*np.cos(t)) for t in T]), .006, SEAL, 10); tube(m([c+A(.0, r*np.sin(t)*1.05+.007, r*np.cos(t)) for t in T[6:19]]), .011, PLASTIC, 12)
        for e in (-1, 1): lathe(m(c+A(0, -.045, e*(r+.006))), A(0, 0, -e), [(0, .022), (.008, .032), (.022, .034), (.030, .038), (.044, .036), (.050, .026)], PLASTIC, 28)
        tube(m(spline([c+A(0, -.05, .09), c+A(-.01, -.11, .05), c+A(-.012, -.12, 0)], 6)), .003, SEAL, 8); rbox(m(c+A(-.012, -.12, -.005)), (.014, .014, .022), SEAL, .4)
    both(aft)

def lower(i, dy):  # everything written since line i, except what stands on the floor, dy lower
    for k in range(i, len(OUT)):
        w = OUT[k].split(); n, o = {'loft': (lambda: (int(w[1])*int(w[2]), 3)), 'tube': (lambda: (int(w[1]), 2)), 'rbox': (lambda: (1, 1)), 'fbox': (lambda: (1, 1))}.get(w[0], lambda: (0, 0))(); y = [float(w[o+1+3*j]) for j in range(n)]
        if n and min(y) > .2:
            for j in range(n): w[o+1+3*j] = num(y[j]-dy, 4)
            OUT[k] = ' '.join(w)
def write(s, a, b, f):
    a, b = '# '+a+'\n', '# '+b+'\n'
    if s.count(a) != 1 or s.count(b) != 1: sys.exit('marks missing: '+a+b)
    OUT.clear(); put('mesh cabin'); f(); return s[:s.index(a)+len(a)]+'\n'.join(OUT)+'\n'+s[s.index(b):]
def lining():
    shell(); room(); console(); both(stick); panel_sides(); footwell(); glareshield(); soffit(); trim()
    i = len(OUT); both(lambda m, q: seat(q)); lower(i, .13); P_ = VEST.pop()
    for q in (1, -1): p = Plane(P_.o+A(0 if q > 0 else -1.06, 0, 0), 0); p.u, p.d, p.n = P_.u, P_.d, P_.n; lifevest(p)
def main(f):
    s = open(f, encoding='utf8').read(); s = write(s, 'main panel', 'main panel end', lambda: (panel(), fcu_sides())); s = write(s, 'FCU', 'FCU end', fcu); s = write(s, 'levers', 'levers end', levers); s = write(s, 'breakers', 'breakers end', breakers); s = write(s, 'lining', 'lining end', lining)
    open(f, 'w', encoding='utf8').write(s); print(f, len(s), 'characters')
if __name__ == '__main__': main(sys.argv[1])
