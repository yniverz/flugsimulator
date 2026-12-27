#!/usr/bin/env python3
# Cockpit lining, consoles, seats and trim of the A320: writes the lines between "# lining" and "# lining end" in [cockpit] of the plane file. Everything else in that file is edited by hand and stays.
# Usage: python3 tools/cockpit_a320.py flugzeuge/a320.flugzeug
# x right, y up, z to the back. Every surface that is smooth in reality is one loft, or several that share their border points and their tangent there (skin()).
import sys, numpy as np
A = lambda *p: np.array(p, float)
OUT = []
LINING, SEAL, DARK, PLASTIC, BLUE, TRIM, FABRIC, FLEECE, CARPET, METAL, GREY, RED, WHITE, DOOR, GLASS = 50, 3, 52, 44, 40, 46, 47, 48, 49, 4, 19, 18, 45, 41, 61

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
def both(f):  # f(m, q): m mirrors points, q = 1 right, -1 left
    for q in (1, -1): f((lambda P: np.asarray(P, float) * A(q, 1, 1)), q)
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
EYE, MID = A(-.53, 1.24, -14.02), A(0, 1.2, -13.9)
NS, NC, M = 8, 8, 16  # samples of a window side and corner
RL, RC, GL = .014, .040, .046  # radius of the lip, of the window corners, glass plane behind the lining: where the seal reaches in furthest
WIN = [([(.030, .985, -15.17), (.915, .945, -14.985), (.675, 1.725, -14.43), (.030, 1.765, -14.525)], (.030, .032, .030, .016)),
       ([(1.005, .940, -14.90), (1.345, .940, -14.20), (1.065, 1.700, -13.985), (.775, 1.725, -14.345)], (.030, .032, .030, .032)),
       ([(1.380, .945, -14.07), (1.425, 1.03, -13.56), (1.165, 1.625, -13.56), (1.105, 1.695, -13.865)], (.030, .040, .030, .032))]
class Window:
    def __init__(s, w, off):
        w = np.array(w, float); s.n = norm(np.cross(w[1]-w[0], w[3]-w[0])); s.n = s.n if s.n@(w.mean(0)-A(0, 1.2, -13.9)) > 0 else -s.n
        s.c = w.mean(0); s.u = norm(w[1]-w[0]-(w[1]-w[0])@s.n*s.n); s.v = norm(np.cross(s.n, s.u)); s.v = s.v if s.v@(w[3]-w[0]) > 0 else -s.v
        s.p = np.array([((q-s.c)@s.u, (q-s.c)@s.v) for q in w]); s.off = off; s.k = np.linalg.solve(np.c_[np.ones(4), s.p, s.p[:, 0]*s.p[:, 1]], [(q-s.c)@s.n for q in w])  # the panes are slightly twisted: height over the mean plane = k . (1, u, v, uv)
        s.d = [norm(s.p[(j+1) % 4]-s.p[j]) for j in range(4)]; s.o = [A(e[1], -e[0]) for e in s.d]  # side directions, normals pointing away from the pane
    def corner(s, j, a, b):  # point where side j-1, moved out by a, meets side j, moved out by b
        i = j-1; m = np.array([s.o[i], s.o[j]]); return s.p[j]+np.linalg.solve(m, A(a, b))
    def at(s, q, z=0): return s.c+np.outer(q[:, 0], s.u)+np.outer(q[:, 1], s.v)+np.outer(z+s.k[0]+q@s.k[1:3]+s.k[3]*q[:, 0]*q[:, 1], s.n)
    def ring(s, a):  # rounded outline moved out by a, 4*M points, side j = points j*M .. (j+1)*M
        r = RC+a; o = [None]*(4*M)
        for j in range(4):
            c = s.corner(j, -RC, -RC); w0, w1 = np.arctan2(*s.o[j-1][::-1]), np.arctan2(*s.o[j][::-1]); w1 += 2*np.pi*round((w0-w1)/2/np.pi)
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
        bead = [(.001, .034), (-.002, .0325), (-.005, .034), (-.0072, .0375), (-.0082, .042), (-.0085, .046), (-.007, .056), (.0, .070)]
        loft([m(s.at(s.ring(a), z)) for a, z in bead], SEAL, 0, .2)
        loft([m(s.at(s.ring(-.004)[::2], .070)), m(s.at(b[::2], .070))], DARK, 0, d=3)  # outer edge of the wall
    def glass(s, m):  # one pane up to the wall behind the seal
        c = [s.corner(j, 0, 0) for j in range(4)]; t = np.linspace(0, 1, 5)
        loft([m(s.at(np.array([(c[0]*(1-x)+c[1]*x)*(1-y)+(c[3]*(1-x)+c[2]*x)*y for x in t]), GL)) for y in t], GLASS, 4, .2)
def grid_normals(G):
    a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); n = norm(np.cross(a, b)); s = np.sign((n*(G-MID)).sum(-1, keepdims=True)); return n*np.where(s == 0, 1, s)
def outer(G, h=.07):  # outer skin of a strip, coarse
    H = G+grid_normals(G)*h; i = sorted({*range(0, G.shape[0], 5), G.shape[0]-1}); j = sorted({*range(0, G.shape[1], 4), G.shape[1]-1}); loft(H[np.ix_(i, j)], DARK, d=3)
def strip(p0, d0, p1, d1, ts, k=1.):  # patch between two borders whose tangent directions are given
    c = np.linalg.norm(p1-p0, axis=1, keepdims=True); return bez(p0, norm(d0)*c*np.reshape(np.broadcast_to(k, (len(p0),)), (-1, 1)), p1, norm(d1)*c*np.reshape(np.broadcast_to(k, (len(p0),)), (-1, 1)), ts)
def soften(T, n=2):
    for _ in range(n): T = np.r_[T[:1], (T[:-2]+2*T[1:-1]+T[2:])/4, T[-1:]]
    return norm(T)
def blur(P, T, w):  # directions T along the line P, averaged over about the length w
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.gradient(l)[None]*np.exp(-((l[:, None]-l[None])/w)**2); return norm(g@T)
W1, W2, W3 = [Window(*w) for w in WIN]
ZR = -12.65  # rear wall
KP = steps(8, .02)
def shell():
    global SILL, WALL, HEAD, ARCH, EDGE, POST2, AFT
    note('window frames: lining with a rounded lip, black seal, outer edge; glass')
    for w in (W1, W2, W3): both(lambda m, q: (w.frame(m), w.glass(m)))
    # posts, bottom to top
    rev = lambda a: a[::-1]
    one = lambda v, n: np.repeat(v[None], n, 0)
    P1 = strip(W1.side(1), W1.away(1), rev(W2.side(3)), -rev(W2.away(3)), KP); P2 = strip(W2.side(1), W2.away(1), rev(W3.side(3)), -rev(W3.away(3)), KP)
    c = rev(W1.side(3)); PC = strip(mir(c), rev(mir(W1.away(3))), c, -rev(W1.away(3)), steps(6, .03))
    e = W3.side(1); t = np.linspace(0, 1, M+1)[:, None]; K = steps(9)
    far = A(1.475, e[0, 1]+.0, ZR)*(1-t)+A(1.225, e[-1, 1]+.012, ZR)*t; far[:, 0] += .012*np.sin(np.pi*t[:, 0])
    PA = strip(e, W3.away(1), far, one(A(0, 0, 1), M+1), K); POST2, AFT = P2, PA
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
    p, d = chain(True); n = len(p); fl = np.cross(np.gradient(p, axis=0), A(0, 1, 0)); fl = norm(fl*A(1, 0, 1)); fl *= np.sign((fl*(p-MID)).sum(1, keepdims=True)); lo = p+fl*.016; lo[:, 1] = .655; lo[:, 0] = np.where(abs(p[:, 0]) > 1.3, np.sign(p[:, 0])*np.maximum(abs(lo[:, 0]), abs(p[:, 0])), lo[:, 0])
    SILL = strip(p, d, lo, one(A(0, -1, 0), n), steps(12, .015), .75); loft(SILL, LINING); outer(SILL); WALL = lo
    low = np.array([lo, lo*A(1, 0, 1)+A(0, .33, 0), lo*A(1, 0, 1)+A(0, -.01, 0)]); loft(low[:, ::2], DARK, d=3); outer(low)
    note('window heads, cove and ceiling up to the overhead panel')
    p, d = chain(False); h = (n+1)//2-1; r = p[h:]; k = len(r)-1; Kc = len(PC)//2
    ye = lambda z: np.where(z < -13.83, 1.835+(z+14.385)*.36, np.minimum(2.035+(z+13.83)*.1064, 2.0977))-.007
    ix = np.cumsum([Kc, M, len(KP)-1, M, len(KP)-1, M]); E = np.zeros_like(r); T = np.zeros_like(r)
    i0, i1 = ix[0]+12, ix[1]+1  # these points of the window head lead to the ends of the rounded corner of the panel: every line of the strip then runs the short way and none crosses its neighbour
    for i in range(k+1):
        f = lambda a, b: (i-a)/(b-a)
        if i <= i0: x, z, a = .385*r[i, 0]/r[i0, 0], -14.405, 0
        elif i <= i1: a = f(i0, i1)*np.pi/2; x, z = .385+.02*np.sin(a), -14.385-.02*np.cos(a)
        else: x, a = .405, np.pi/2; z = np.interp(i, [i1, ix[2], ix[3], ix[4], ix[5]], [-14.385, -14.33, -13.98, -13.89, -13.56]) if i <= ix[5] else r[i, 2]
        s = np.clip((-13.05-z)/.25, 0, 1); E[i] = x, ye(z), z; T[i] = norm(A(-np.sin(a), .34*np.cos(a)+.06*np.sin(a)*s, .94*np.cos(a)))
    T = blur(E, soften(T, 3), .08); E = np.r_[mir(E)[::-1], E[1:]]; T = np.r_[mir(T)[::-1], T[1:]]; T[len(T)//2, 0] = 0; T = norm(T); EDGE = E
    kf = np.interp(np.abs(np.arange(len(p))-h), [ix[2], ix[4]], [.5, .85]); HEAD = strip(p, d, E, T, steps(16, .012), kf); loft(HEAD, LINING); outer(HEAD)
    # rounded lip round the overhead panel, then the flat ceiling behind it
    j = [i for i in range(len(E)) if E[i, 2] <= -13.215]; j = [j[0]-1]+j+[j[-1]+1]; q = E[j].copy(); q[[0, -1], 2] = -13.212; q[[0, -1], 1] = ye(q[[0, -1], 2]); back = np.array([(x, ye(-13.212), -13.212) for x in np.linspace(.39, -.39, 9)])
    C = A(0, 0, -13.80); loop = np.r_[q, back]; inw = np.zeros_like(loop)
    for i, v in enumerate(loop): inw[i] = norm(A(-np.sign(v[0]) if abs(v[0]) > .386 else 0, 0, 1 if v[2] < -14.38 else -1 if v[2] > -13.22 else 0))
    rr = [loop+inw*.007*(1-np.cos(a))+A(0, .007*np.sin(a), 0) for a in np.linspace(0, np.pi/2, 5)]; loft(rr+[rr[-1]+A(0, .05, 0)], LINING, 0)
    z = E[E[:, 2] > -13.212][:, 2]; z = np.unique(np.r_[-13.212, z]); g = np.array([[(x, float(ye(v)), v) for x in np.r_[-.405, -.401, np.linspace(-.39, .39, 9), .401, .405]] for v in z]); loft(g, LINING)
    m = len(E)//2; roof = np.array([E[m-len(E[m:])+1:m+1][::-1], E[m:]]).transpose(1, 0, 2)*A(1.25, 1, 1)+A(0, .10, 0); roof = roof[roof[:, 0, 2] > -14.38]; y0, z0 = roof[0, 0, 1:]; front = [[(q*.5, y0+a, z0-b) for q in (-1, 1)] for a, b in ((-.12, .16), (-.04, .10), (0, .004))]; loft(np.r_[front, roof[:-1:3], roof[-1:]], DARK, d=3)  # laps over the outer skin in front and on both sides
    # section at the rear wall
    ARCH = np.r_[[(1.4785, -.01, ZR), (1.4785, .33, ZR)], SILL[::-1, -1], PA[-1, 1:], HEAD[1:, -1], [(0, float(ye(ZR)), ZR)]]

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

def room():
    note('floor, rear wall with door, circuit breakers, lockers, folded seat')
    quad((-1.6, 0, -15.35), (1.6, 0, -15.35), (1.6, 0, -12.5), (-1.6, 0, -12.5), CARPET); quad((-1.6, -.1, -15.35), (1.6, -.1, -15.35), (1.6, -.1, -12.5), (-1.6, -.1, -12.5), DARK)
    quad((-1.6, -.1, ZR), (1.6, -.1, ZR), (1.6, 2.3, ZR), (-1.6, 2.3, ZR), LINING); quad((-1.6, -.1, ZR+.09), (1.6, -.1, ZR+.09), (1.6, 2.3, ZR+.09), (-1.6, 2.3, ZR+.09), DARK)
    P = np.r_[ARCH, mir(ARCH[:-1])[::-1]]; keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-4]; P = P[keep]; g = np.gradient(P, axis=0); n = norm(np.cross(g, A(0, 0, 1))); n *= np.where(((A(0, 1, ZR)-P)*n).sum(1, keepdims=True) > 0, 1, -1)
    loft([P+n*.028*(1-np.cos(a))-A(0, 0, .028*(1-np.sin(a))) for a in np.linspace(0, np.pi/2, 7)], LINING)
    U, V = A(-1, 0, 0), A(0, 1, 0); W = lambda x, y, z=0: A(x, y, ZR-z)
    pad(W(0, .985), U, V, .76, 2.02, .018, GREY, .05, .006); leaf(W(0, .975, .012), U, V, .66, 1.94, .018, DOOR, .035, .006)
    for y, h in ((.42, .56), (1.46, .72)): leaf(W(0, y, .029), U, V, .52, h, .005, DOOR, .03, .003)
    pad(W(-.27, 1.0, .03), U, V, .05, .16, .006, METAL, .012, .003); tube(bend([W(-.27, 1.03, .03), W(-.27, 1.03, .075), W(-.17, 1.03, .075)], .02), .009, METAL, 14); lathe(W(0, 1.56, .034), (0, 0, -1), [(0, .013), (.006, .013), (.008, .009), (.003, .007)], SEAL)
    for y in (.3, 1.0, 1.7): tube([W(.345, y-.04, .024), W(.345, y+.04, .024)], .008, METAL, 12)
    for i, y in enumerate((1.50, 1.215)):
        pad(W(.855, y-.13), U, V, .815, .275, .012, BLUE, .012, .004); put('plate', 90+i, pts([W(.462, y, .013)]), '1 0 0 0 -1 0 786 260 2960 0 1.4 0'); put('face 0 0 786 256 0', 42)
        for r in range(6):
            for c in range(26):
                if (c+r) % 2 == 0: put('cylinder', 30+c*28, 24+r*42, 6, 5, 0, 7, 3, 10, 1, 30+c*28, 24+r*42)
    leaf(W(.80, 1.66), U, V, .60, .22, .014, DOOR); 
    for x in (.60, 1.0): pad(W(x, 1.585, .013), U, V, .045, .022, .008, SEAL, .006, .003)
    # folded seat of the third occupant
    pad(W(.80, .53), U, V, .46, .80, .03, GREY, .04, .008); pad(W(.80, .66, .03), U, V, .40, .46, .075, FABRIC, .06, .03, 6, 6); pad(W(.80, .30, .03), U, V, .40, .20, .10, FABRIC, .05, .03, 6, 6)
    for e in (-1, 1): strap([W(.80+e*.10, y, .107) for y in np.linspace(.86, .46, 7)], [(0, 0, -1)]*7, .045, DARK)
    lathe(W(.80, .50, .108), (0, 0, -1), [(0, .034), (.012, .034), (.016, .028), (.017, .01)], METAL)
    # lockers behind the left seat, fire extinguisher
    for x, y, w, h in ((-.62, 1.42, .34, .56), (-.985, 1.36, .34, .44), (-.80, .85, .71, .46), (-.95, .33, .40, .50)):
        leaf(W(x, y), U, V, w, h, .016, DOOR); pad(W(x+w/2-.05, y, .015), U, V, .024, .05, .008, SEAL, .006, .003)
    lathe(W(-.56, .14, .075), V, [(0, .03), (0, .05), (.01, .058), (.34, .058), (.375, .045), (.39, .02), (.40, .016)], RED); lathe(W(-.56, .53, .075), V, [(0, .018), (.05, .018), (.055, .012)], SEAL); tube(bend([W(-.56, .575, .075), W(-.56, .59, .12), W(-.56, .54, .15)], .02), .008, SEAL); tube(bend([W(-.56, .55, .07), W(-.48, .56, .08), W(-.485, .35, .08)], .05), .009, SEAL)
    for y in (.24, .42): lathe(W(-.56, y, .075), V, [(0, .0585), (0, .0605), (.02, .0605), (.02, .0585)], METAL)

def console():
    note('side consoles')
    i = (WALL[:, 0] > .98) & (WALL[:, 2] > -14.93); w = WALL[i]; w = w[np.argsort(w[:, 2])]; xw = lambda z: np.interp(z, w[:, 2], w[:, 0]); zs = np.r_[np.linspace(-14.80, -14.15, 8), np.linspace(-14.05, ZR-.001, 9)]; xi = .985
    top, side = [], []
    for z in zs:
        xo = xw(z)+.006; r = .016; top.append([(xo, .661, z), (xo-.008, .661, z), ((xo+xi)/2, .661, z), (xi+r+.004, .661, z)]+[(xi+r-r*np.sin(a), .661-r+r*np.cos(a), z) for a in np.linspace(0, np.pi/2, 6)]+[(xi, .628, z), (xi+.006, .624, z)])
        side.append([(xi+.006, .630, z), (xi+.006, .12, z), (xi+.014, .104, z), (xi+.055, .098, z)])
    both(lambda m, q: (loft(m(top), PLASTIC), loft(m(side), TRIM, 4, .8), loft(m([[(xi+.054, y, z) for y in (.102, 0)] for z in zs[[0, -1]]]), DARK)))  # the plinth is black rubber
    def parts(m, q):
        U, V = A(0, 0, q), A(0, 1, 0); f = lambda z, y, o=0: m(A(xi+.006-o, y, z)); 
        for z, y, wd, h in ((-14.30, .37, .40, .40), (-13.88, .37, .38, .40), (-13.46, .37, .38, .40), (-13.00, .37, .46, .40)):
            pad(f(z, y), -U*1., V, wd, h, .007, TRIM, .02, .003) if np.cross(-U, V)[0]*q < 0 else pad(f(z, y), U, V, wd, h, .007, TRIM, .02, .003)
            u = -U if np.cross(-U, V)[0]*q < 0 else U; pad(f(z, y+h/2-.045, .006), u, V, .07, .022, .006, SEAL, .008, .003)
            for e in (-1, 1):
                for g in (-1, 1): lathe(f(z+e*(wd/2-.018), y+g*(h/2-.018), .006), A(-q, 0, 0), [(0, .0055), (.0016, .0055), (.0024, .004)], METAL, 10)
        up = lambda x, z, o=0: m(A(x, .661+o, z)); X, Z = A(1, 0, 0), A(0, 0, -1)
        # side stick base and boot
        pad(up(1.075, -14.17), X, Z, .165, .150, .012, GREY, .018, .005); pad(up(1.075, -14.17, .012), X, Z, .125, .112, .004, PLASTIC, .02, .002)
        R = []; 
        for k in range(13): b = k/12; a = .046*(1-b)+.019*b+(.003 if k % 2 else -.001); R.append(superring(up(1.075, -14.17, .015+.055*b), X, Z, a, a*.95, .75-.0*b))
        loft(R, SEAL, 2, .2)
        for dx in (-.07, .07):
            for dz in (-.063, .063): lathe(up(1.075+dx, -14.17+dz, .0115), V, [(0, .0045), (.0012, .0045), (.0018, .003)], METAL, 12)
        # pad for the forearm, cup holder, ash tray, mask box with its two doors, document box
        R = [];
        for k, z in enumerate((-14.0, -13.995, -13.985, -13.965, -13.93, -13.88, -13.83, -13.795, -13.775, -13.765, -13.76)): g = (.25, .55, .8, .95, 1, 1, 1, .95, .8, .55, .25)[k]; R.append(superring(up(1.10, z, .032), X, V, .055*g, .021*g, .6))
        loft(R, PLASTIC, 3, .2); rbox(up(1.10, -13.88, .008), (.06, .022, .12), GREY, .2)
        for z, r in ((-13.99, .041), (-13.88, .034)): (lathe(up(1.285, z), V, [(0, r+.012), (.004, r+.012), (.0065, r+.009), (.0065, r+.002), (.004, r), (.0012, r-.002)], GREY, 36, .3), lathe(up(1.285, z), V, [(0, r-.001), (.0018, r-.001)], SEAL, 36))
        rbox(up(1.21, -13.55, .042), (.235, .095, .315), GREY, .08); 
        for e in (-1, 1): pad(up(1.21+e*.054, -13.55, .088), X, Z, .100, .27, .006, DOOR, .012, .003)
        pad(up(1.21, -13.43, .093), X, Z, .16, .035, .008, RED, .008, .003); pad(up(1.21, -13.66, .093), X, Z, .07, .03, .004, SEAL, .006, .002)
        for e, l in ((-1, .24), (1, .24)): rbox(up(1.21+e*.125, -13.06, .055), (.010, .11, .34), PLASTIC, .06)
        for e in (-1, 1): rbox(up(1.21, -13.06+e*.17, .055), (.26, .11, .010), PLASTIC, .06)
        for k, (t, h, mt) in enumerate(((.035, .19, FABRIC), (.022, .205, WHITE), (.045, .18, BLUE), (.030, .20, RED), (.05, .175, DARK))): rbox(up(1.108+sum((.035, .022, .045, .030, .05)[:k])+t/2+k*.004, -13.06, h/2+.002), (t, h, .29), mt, .05)
    both(parts)

def panel_sides():
    note('panel beside each pilot: rim, ledge to the wall; under the main panel; pedestal; floor plates, tables and foot rests')
    a, b, d = A(.925, .87, -14.80), A(1.216278, .800883, -14.424793), A(0, -.9874406, .1579905)*.42
    def f(m, q):
        n = norm(np.cross(b-a, d)); n = n if n[2] > 0 else -n; tube(m(bend([a+d*.98, a, b, b+d*.6], .012, 5)), .007, BLUE, 12); 
        w = SILL[-1]; w = w[(w[:, 0] > .98) & (w[:, 2] > -14.95) & (w[:, 2] < -14.30)]; w = w[np.argsort(w[:, 2])]; t = np.linspace(0, 1, 9)[:, None]; e = a*(1-t)+b*t-n*.001; g = e.copy(); g[:, 2] = np.interp(t[:, 0], [0, 1], [-14.90, -14.40]); g[:, 0] = np.interp(g[:, 2], w[:, 2], w[:, 0])+.05; g[:, 1] += .012; loft([m(e*(1-s)+g*s) for s in (0, .03, .5, 1)], LINING); loft([[m(p-n*.002+d*s), m(p*.5+o*.5+d*s*.98), m(o+d*s*.95)] for s in (0, .06, .125) for p, o in [(b, g[-1])]], BLUE)
        loft([m(e-n*.012+d*s) for s in (0, 1)], DARK)  # back of the sheet
        s = np.linalg.norm(b-a)
        for h, v in ((.03, .03), (s-.03, .03), (.03, .39), (.27, .02), (.27, .20), (.03, .20)): lathe(m(a+(b-a)/s*h+d/.42*v-n*.001), m(n), [(0, .0055), (.0016, .0055), (.0024, .004)], METAL, 12)
    both(f)
    x = np.linspace(-1.12, 1.12, 9); loft([[(v, y, z) for v in x] for y, z in ((.43, -14.762), (.424, -14.775), (.425, -14.80), (.50, -15.0), (.52, -15.28))], DARK, 4, .5)
    # pedestal down to the floor
    for w, z0, z1, h in ((.500, -14.62, -14.09, .50), (.375, -14.12, -13.845, .46)):
        R = []
        for y, i in ((0, .03), (.07, .03), (.085, .012), (.10, .006), (h, .006)): q = outline(w-2*i, z1-z0-2*i, .02, 5); R.append(np.c_[q[:, 0], np.full(len(q), y), (z0+z1)/2+q[:, 1]])
        loft(R, BLUE, 0, .7)
    for q in (1, -1):
        for x, z, w, h in ((.2503, -14.355, .47, .24), (.1878, -13.965, .20, .24)):
            pad((q*x, .235, z), A(0, 0, -q), A(0, 1, 0), w, h, .004, BLUE, .015, .002)
            for e in (-1, 1):
                for g in (-1, 1): lathe((q*(x+.004), .235+g*(h/2-.016), z+e*(w/2-.016)), A(q, 0, 0), [(0, .005), (.0016, .005), (.0022, .0036)], METAL, 10)
    pad((0, 0, -13.24), A(1, 0, 0), A(0, 0, -1), .46, 1.10, .004, GREY, .02, .002)  # gangway mat with ribs
    for k in range(25): slab((0, .0036, -13.74+k*.0415), .42, .014, .0022, DARK)
    def g(m, q):
        cx = .565; X = A(1, 0, 0)
        pad(m(A(.565, 0, -14.62)), X, A(0, 0, -1), .34, .44, .006, GREY, .02, .003)
        for k in range(9): slab(m(A(.565, .0055, -14.79+k*.042)), .30, .012, .003, DARK)
        # sliding table, stowed, with its grip; foot rests with rubber treads
        R = []
        for v, s in ((-.254, .3), (-.2525, .7), (-.249, .93), (-.243, 1), (0, 1), (.243, 1), (.249, .93), (.2525, .7), (.254, .3)): R.append(superring((q*cx+v, .562, -14.735), A(0, 0, 1), A(0, 1, 0), .052*(.9+.1*s), .0105*s, .5, 20))
        loft(R, GREY, 3, .3); R = []
        for v, s in ((-.271, .3), (-.268, .8), (-.262, 1), (0, 1), (.262, 1), (.268, .8), (.271, .3)): R.append(superring((q*cx+v, .537, -14.758), A(0, 0, 1), A(0, 1, 0), .046*(.9+.1*s), .0145*s, .4, 20))
        loft(R, PLASTIC, 3, .3); pad((q*cx, .562, -14.6835), X, A(0, 1, 0), .11, .010, .003, SEAL, .004, .0012)
        for e in (-1, 1):
            c, v = A(q*(cx+e*.19), .470, -14.70), norm(A(0, .34, -.94)); pad(c, X, v, .165, .105, .014, GREY, .014, .005)
            for k in range(5): slab(c+v*(k-2)*.019+np.cross(X, v)*.0135, .145, .009, .004, SEAL, np.arctan2(.34, .94))
            tube(bend([c-A(0, .004, 0), c+A(0, -.03, -.03), c+A(0, -.02, -.10)], .02), .009, METAL, 12)
        rbox((q*cx, .478, -14.735), (.17, .06, .08), PLASTIC, .12)
    both(g)

def glareshield():
    note('glareshield: one closed body, padded lip, rounded ends inside the side walls')
    w1, w2 = WIN[0][0], WIN[1][0]; sx = np.array([0, w1[0][0], w1[1][0], w2[0][0], w2[1][0]]); sz = np.array([w1[0][2]-.004, w1[0][2], w1[1][2], w2[0][2], w2[1][2]]); sy = np.array([w1[0][1], w1[0][1], w1[1][1], w2[0][1], w2[1][1]])
    sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); X0, X1 = .94, 1.15
    xs = np.r_[np.linspace(0, X0, 22), X0+(X1-X0)*np.sin(np.linspace(0, np.pi/2, 13)[1:-1]), X1-.0004]; xs = np.r_[-xs[:0:-1], xs]; R = []
    lip = [(.918, 0), (.919, .003), (.925, .007), (.935, .008), (.965, .006), (1.000, .004), (1.010, .002), (1.018, -.004), (1.0245, -.013), (1.028, -.028), (1.030, -.058)]
    for x in xs:
        s = abs(x); k = max(s-.33, 0)**2; dy = lambda y: -(.036*sm(0, .97, max(s-.33, 0)) if y > .93 else 0)-.008*k; z0 = -14.742+.23*k; f = [(y+dy(y), z0+z) for y, z in lip]; yb, zb = np.interp(s, sx, sy)-.004, np.interp(s, sx, sz)+.004; y1, z1 = f[-1]; zb = min(zb, z1-.02)
        f += [(y1+(yb-y1)*t**1.7, z1+(zb-z1)*t) for t in (.12, .25, .4, .55, .7, .85, .95, 1)]; f += [(yb-.02, zb+.002), (.925, zb+.012), (.919, zb+.03), (.918, (z0+zb)/2), (.918, z0-.02)]; f = np.array(f)
        if s > X0: c = A(.930, f[:, 1].mean()); f = c+(f-c)*max(1-((s-X0)/(X1-X0))**3.2, 0)**(1/3.2)
        R.append(np.c_[np.full(len(f), x), f])
    loft(R, 9, 3, .25)

def seat(q):
    cx = q*.53; X, Y, Z = np.eye(3); note('seat '+('right' if q > 0 else 'left'))
    # cushion: blue base, fleece cover with a hollow and a rolled front edge
    def cushion(y, w, h, mat, z0, z1, dip, e, rows=25, n=44):
        R = []
        for t in cosp(rows):
            g = egg(t, 2.8); z = z0+(z1-z0)*t; r = superring((cx, y+.018*(1-t)-.03*max(0, .22-t)**2/.05, z), X, Y, w*egg(t, 5), h*g, e, n)
            u = (r[:, 0]-cx)/w; up = r[:, 1] > y; r[up, 1] -= dip*np.cos(u[up]*np.pi/2)**2*np.sin(np.pi*t); R.append(r)
        loft(R, mat, 3, .2)
    cushion(.455, .262, .045, FABRIC, -14.065, -13.535, 0, .45, 19, 32); cushion(.522, .250, .058, FLEECE, -14.075, -13.545, .022, .55)
    # back rest
    a = .20; D, F = A(0, np.cos(a), np.sin(a)), A(0, np.sin(a), -np.cos(a)); base = A(cx, .535, -13.555)
    wid = lambda h: np.interp(h, [0, .10, .25, .42, .54, .62, .66], [.205, .225, .236, .240, .225, .190, .165]); lum = lambda h: .020*np.exp(-((h-.18)/.13)**2)-.012*np.clip((h-.42)/.24, 0, 1)
    def back(off, w, d, mat, h0, h1, e, wing, rows=29, n=44):
        R = []
        for t in cosp(rows):
            g = egg(t, 3.6); h = h0+(h1-h0)*t; W = (wid(h)+w)*egg(t, 5.5); r = superring(base+D*h+F*(off+lum(h)), X, F, W, d*g, e, n); u = np.abs(r[:, 0]-cx)/W; fr = (r-base-D*h)@F > off+lum(h); r[fr] += np.outer(wing*sm01((u[fr]-.55)/.4)*np.sin(np.pi*t), F); R.append(r)
        loft(R, mat, 3, .2)
    sm01 = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1))
    back(0, 0, .055, FLEECE, -.01, .665, .5, .018); back(-.052, .016, .036, FABRIC, -.03, .685, .4, .03); back(-.088, -.004, .012, PLASTIC, .02, .655, .35, 0, 21, 32)  # the shell at the back is out of the pilots' sight
    # head rest on two rods
    c = A(cx, 1.318, -13.420); R = []
    for t in cosp(23): g = egg(t, 2.6); h = -.098+.196*t; r = superring(c+D*h, X, F, .136*egg(t, 3.2), .048*g, .75, 40); u = np.abs(r[:, 0]-cx)/.132; fr = (r-c-D*h)@F > 0; r[fr] += np.outer(.018*u[fr]**2*g, F); R.append(r)
    loft(R, FABRIC, 3, .2)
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
    def line(*l):  # one joint over several strips, each (points, normals); points that two strips share count once
        P, N = np.concatenate([a for a, _ in l]), np.concatenate([b for _, b in l]); k = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-4]; return P[k], N[k]
    both(lambda m, q: seam(m(SILL[1:, k1]), m(NS_[1:, k1])))
    wall = lambda c, G, i: ((SILL[::-1, c], NS_[::-1, c]), (G[i], -grid_normals(G)[i]), (HEAD[:, c], NH[:, c]))  # from the console over the post to the ceiling
    P, N = line(*wall(k2, POST2, k2-c3)); both(lambda m, q: seam(m(P), m(N)))
    P, N = line(*wall(c5+5, AFT, 5)); seam(np.r_[P, mir(P)[::-1]], np.r_[N, mir(N)[::-1]])  # and across to the other side
    r = 9; both(lambda m, q: seam(m(SILL[r, k1:]), m(NS_[r, k1:])))
    # roller blinds under the side windows
    def blind(m, a, b):
        P = SILL[3, a:b]+NS_[3, a:b]*.013; d = norm(P[-1]-P[0]); L = np.linalg.norm(P[-1]-P[0]); P = np.array([P[0]+d*L*t for t in (0, .01, .02, .5, .98, .99, 1)]); tube(m(P), [.007, .013, .0145, .0145, .0145, .013, .007], LINING, 40)
        o = P[3]+A(0, .016, 0); i = NS_[3, (a+b)//2]; rbox(m(o+i*.004), (.03, .012, .012), SEAL, .3)
    both(lambda m, q: (blind(m, c2+2, c3-1), blind(m, c4+2, c5-1)))
    # visor on its rail, parked over the side window; rail along the heads of the first two windows
    both(lambda m, q: tube(m(spline(HEAD[4, h+6:c1-4:3]+NH[4, h+6:c1-4:3]*.012, 3)), .0045, GREY, 12))
    for r, c in ((4, h+6), (4, h+12), (4, c1-5), (3, c2+4), (3, c3-3)): both(lambda m, q: lathe(m(HEAD[r, c]-NH[r, c]*.004), m(NH[r, c]), [(0, .011), (.007, .010), (.010, .0065), (.018, .006)], GREY, 16))
    def bow(r, c, o):  # point o over the head lining at row r, column c, both with fractions
        w = lambda t: np.array([-t+2*t*t-t**3, 2-5*t*t+3*t**3, t+4*t*t-3*t**3, t**3-t*t])/2; i, j = int(r), int(c); g = lambda G: np.einsum('i,j,ijk', w(r-i), w(c-j), G[i-1:i+3, j-1:j+3]); return g(HEAD)+norm(g(NH))*o
    r0, r1, ca, cb = 3.2, 7.4, c2+2.4, c3-2.2; mr, mc = (r0+r1)/2, (ca+cb)/2; L, H = np.linalg.norm(bow(mr, cb, 0)-bow(mr, ca, 0)), np.linalg.norm(bow(r1, mc, 0)-bow(r0, mc, 0)); q = outline(L, H, .034, 7); q = np.concatenate([a+(b-a)*np.linspace(0, 1, n, endpoint=False)[:, None] for a, b, n in zip(q, np.roll(q, -1, 0), [1]*7+[10]+[1]*7+[4]+[1]*7+[10]+[1]*7+[4])])
    rim = lambda k: np.array([bow(mr+y*k/H*(r1-r0), mc+x*k/L*(cb-ca), .020) for x, y in q]); g = [rim(k) for k in (1, .8, .5, .02)]
    both(lambda m, q: (loft([m(x) for x in g], SEAL, 2), tube(m(np.r_[g[0], g[0][:1]]), .0045, PLASTIC, 14, 0)))
    # assist handle on the post, lever of the sliding window
    def handle(m, q):
        a, b = A(.87775, 1.21638, -14.74825), A(.7908, 1.5059, -14.5429); i = norm(A(-.05, -.01, .05)); j = i*.052; tube(m(bend([a, a+j, b+j, b], .028, 8)), .0115, SEAL, 18)
        for p in (a, b): lathe(m(p-i*.004), m(i), [(0, .024), (.010, .023), (.014, .016)], GREY, 24)
        p, n, _, _ = find(SILL, (1.32, .88, -14.32)); lathe(m(p-n*.003), m(n), [(0, .030), (.010, .029), (.014, .024), (.030, .016), (.032, .010)], GREY, 28); e = p+n*.030; f = A(.02, -.085, -.035); tube(m(spline([e, e+n*.008+f*.15, e+n*.014+f*.55, e+n*.016+f]  , 6)), .0085, SEAL, 16); rbox(m(e+n*.016+f), (.026, .060, .026), RED, .35)
    both(handle)
    # ceiling: map light, air outlet, loudspeaker, grab rail above the side windows
    def ceil(m, q):
        def on(p): o, n, _, _ = find(HEAD, p); u, v = frame_at(n, (0, 0, -1)); return o, n, u, v
        o, n, u, v = on((.60, 1.95, -14.05)); lathe(m(o-n*.004), m(n), [(0, .036), (.007, .035), (.010, .030), (.010, .024), (.004, .022)], LINING, 32); lathe(m(o+n*.002), m(norm(n+v*.35)), [(0, .021), (.008, .021), (.018, .016), (.019, .013)], SEAL, 28); lathe(m(o+n*.002+norm(n+v*.35)*.0185), m(norm(n+v*.35)), [(0, .0125), (.0012, .0115)], WHITE, 24)
        for p in ((.60, 1.95, -13.90), (.62, 2.0, -13.40)): o, n, u, v = on(p); lathe(m(o-n*.004), m(n), [(0, .030), (.006, .029), (.009, .025), (.008, .021), (.014, .018), (.016, .013), (.010, .010)], PLASTIC, 28, .5)
        o, n, u, v = on((.62, 2.0, -13.62)); s = 1 if np.cross(m(u), m(v))@m(n) > 0 else -1; pad(m(o-n*.003), m(u)*s, m(v), .15, .15, .008, LINING, .075, .004)
        for i in range(-5, 6):
            w = np.sqrt(max(.0036-(i*.0105)**2, 0)); 
            if w > .01: a = o+n*.0052+v*i*.0105; tube([m(a-u*w), m(a+u*w)], .0021, SEAL, 6)
        a, _, _, _ = on((1.10, 1.76, -13.52)); b, _, _, _ = on((1.12, 1.78, -13.05)); n = norm(A(-.75, -.6, 0)); tube(m(bend([a, a+n*.055, b+n*.055, b], .03, 8)), .0105, LINING, 16)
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
    # compass on the middle post
    rbox((0, 1.690, -14.503), (.108, .078, .080), SEAL, .22); pad((0, 1.6885, -14.4638), (1, 0, 0), (0, 1, 0), .088, .064, .0018, PLASTIC, .012, .001); tube(spline([(0, 1.72, -14.51), (0, 1.755, -14.515), (0, 1.80, -14.49)], 5), .013, SEAL, 16); rbox((0, 1.690, -14.56), (.05, .045, .06), SEAL, .2)

def main(f):
    s = open(f, encoding='utf8').read(); a, b = '# lining\n', '# lining end\n'
    if s.count(a) != 1 or s.count(b) != 1: sys.exit('no "# lining" and "# lining end" in '+f)
    put('mesh cabin'); shell(); room(); console(); panel_sides(); glareshield(); trim(); seat(-1); seat(1)
    open(f, 'w', encoding='utf8').write(s[:s.index(a)+len(a)]+'\n'.join(OUT)+'\n'+s[s.index(b):]); print(f, len(OUT), 'lines,', sum(map(len, OUT)), 'characters')
if __name__ == '__main__': main(sys.argv[1])
