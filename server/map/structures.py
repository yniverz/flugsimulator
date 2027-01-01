# Bridges, tunnels and the ramps that lead to them. The map knows where a road runs on a bridge or in a tunnel and what lies above what, but no heights. Those are worked out here:
# a bridge goes straight from one end to the other and has to clear everything it crosses, a tunnel has to be deep enough to be covered, and the roads that lead there rise and fall no steeper than roads do.
import heapq, math
import numpy as np, pyarrow as pa, pyarrow.compute as pc, shapely
import geo, vector

DAM, BRIDGE, CUT, TUNNEL = range(4)  # kinds of pieces: a ramp on a dam, a bridge, a ramp between walls that leads down, the first metres of a tunnel
STEP, NEAR, INSIDE = 10., 260., 40.  # distance of the points; how far the roads around a bridge are looked at; length of a tunnel that is drawn
PATHS = ('footway', 'cycleway', 'path', 'steps', 'bridleway')  # only as something that a bridge has to clear
def spans(flags, name, n):  # shares of a way with this flag
    o = []
    for f in flags or []:
        if f['values'] and name in f['values']: o.append(tuple(f['between']) if f['between'] else (0., 1.))
    return o
def value(rules, t):  # level at the share t
    for r in rules or []:
        if r['between'] is None or r['between'][0] - 1e-6 <= t <= r['between'][1] + 1e-6: return r['value'] or 0
    return 0
class Net:  # points and the pieces between them; ways that share a point of the map share it here
    def __init__(s): s.at, s.x, s.z, s.e = {}, [], [], []  # piece: a, b, length, way, kind (0, 1 bridge, -1 tunnel), level
    def node(s, x, z):
        k = (round(x * 10), round(z * 10)); i = s.at.get(k)
        if i is None: i = s.at[k] = len(s.x); s.x.append(x); s.z.append(z)
        return i
def build(ov, bb, height, log=None):  # height(x, z): ground of the game. Returns [(class, half width, kind, flags, start in metres, points x y z)]
    R = vector.ROAD; t = ov.read('segment', bb, lambda t: t.filter(pc.or_(pc.is_in(t['class'], pa.array(list(R) + list(PATHS))), pc.and_(pc.equal(t['subtype'], 'rail'), pc.is_in(t['class'], pa.array(['standard_gauge', 'narrow_gauge', 'light_rail']))))))
    if not t: return []
    G = vector.shape(t); W = []
    for g, s, c, f, rf, lv, acc in zip(G, t['subtype'].to_pylist(), t['class'].to_pylist(), t['road_flags'].to_pylist(), t['rail_flags'].to_pylist(), t['level_rules'].to_pylist(), t['access_restrictions'].to_pylist()):
        if g.geom_type != 'LineString' or g.length < 1: continue
        fl = f if s == 'road' else rf; br, tu = spans(fl, 'is_bridge', 0), spans(fl, 'is_tunnel', 0)
        if spans(fl, 'is_indoor', 0) or c == 'steps' and tu: continue
        k, h = (-1, 1.2) if c in PATHS else R[c] if s == 'road' else (vector.RAIL, 2.0)
        if s == 'road' and 0 <= k < vector.STREET and spans(f, 'is_link', 0): h = min(h, 2.7); k = max(k, vector.TERTIARY)
        if k in (-1, vector.SERVICE, vector.SQUARE): tu = []  # cellars and passages for people are left away
        W.append((g, k, h, br if k >= 0 else [], tu, lv, vector.oneway(acc)))
    S = [i for i, w in enumerate(W) if w[3] or w[4]]
    if not S: return []
    tree = shapely.STRtree([w[0] for w in W]); near = set()
    for i in S:
        for a, b in W[i][3] + W[i][4]: near.update(tree.query(shapely.ops.substring(W[i][0], a, b, normalized=True).buffer(NEAR)).tolist())
    N = Net(); way = {}
    for i in sorted(near):
        g, k, h, br, tu, lv, ow = W[i]; c = np.asarray(g.coords)[:, :2]; run = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; L = run[-1]
        cuts = sorted({*run.tolist(), *(q * L for s in br + tu for q in s)}); p = [cuts[0]]
        for v in cuts[1:]:
            if v - p[-1] < .05: continue
            n = max(1, math.ceil((v - p[-1]) / STEP)) if k >= 0 else 1; a = p[-1]; p += [a + (v - a) * j / n for j in range(1, n + 1)]
        X, Z = np.interp(p, run, c[:, 0]), np.interp(p, run, c[:, 1]); way[i] = q = []
        for j in range(len(p)):
            n = N.node(X[j], Z[j])
            if j and n != q[-1]:
                m = (p[j] + p[j - 1]) / 2 / L; kind = 1 if any(a <= m <= b for a, b in br) else -1 if any(a <= m <= b for a, b in tu) else 0; l = value(lv, m); N.e.append((q[-1], n, p[j] - p[j - 1], i, kind, max(l, 1) if kind > 0 else min(l, -1) if kind < 0 else l))
            if not q or n != q[-1]: q.append(n)
    x, z = np.array(N.x), np.array(N.z); ground = height(x, z); n = len(x); E = N.e; adj = [[] for _ in range(n)]
    for j, e in enumerate(E):
        if W[e[3]][1] >= 0: adj[e[0]].append((e[1], e[2], j)); adj[e[1]].append((e[0], e[2], j))
    # bridges and tunnels: straight between the points where they leave the ground
    free = np.array([bool(a) and all(E[j][4] for _, _, j in a) for a in adj]); base = ground.copy(); q = np.flatnonzero(free)
    if len(q):
        from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
        num = np.full(n, -1); num[q] = np.arange(len(q)); r, c, v, y = [], [], [], np.zeros(len(q))
        for i in q:
            s = 1e-6; y[num[i]] += 1e-6 * ground[i]
            for m, l, _ in adj[i]:
                w = 1 / max(l, .1); s += w
                if num[m] >= 0: r.append(num[i]); c.append(num[m]); v.append(-w)
                else: y[num[i]] += w * ground[m]
            r.append(num[i]); c.append(num[i]); v.append(s)
        base[q] = spsolve(coo_matrix((v, (r, c)), shape=(len(q), len(q))).tocsc(), y)
    grade = lambda j: {vector.MOTORWAY: .035, vector.TRUNK: .04, vector.RAIL: .018}.get(W[E[j][3]][1], .06)
    def spread(src, sign):  # how much every point has to be lifted (or lowered), falling off with the slope a road may have
        o = np.zeros(n); h = [(-v, i) for i, v in src.items() if v > 0]; heapq.heapify(h)
        while h:
            v, i = heapq.heappop(h); v = -v
            if v <= o[i]: continue
            o[i] = v
            for m, l, j in adj[i]:
                w = v - l * grade(j) * (1.6 if sign < 0 else 1)
                if w > max(o[m], .02): heapq.heappush(h, (-w, m))
        for _ in range(12):  # round at the top and at the foot
            a = o.copy()
            for i in np.flatnonzero(o > 0):
                k = adj[i]
                if len(k) > 1: a[i] = .5 * o[i] + .5 * sum(o[m] for m, _, _ in k) / len(k)
            o = a
        return o
    seg = shapely.linestrings(np.stack([np.column_stack([x[[e[0] for e in E]], z[[e[0] for e in E]]]), np.column_stack([x[[e[1] for e in E]], z[[e[1] for e in E]]])], 1)); st = shapely.STRtree(seg); up, down = np.zeros(n), np.zeros(n); B = [j for j, e in enumerate(E) if e[4] > 0]; low = {}
    wt = ov.read('water', bb, lambda t: t.filter(pc.is_in(t['class'], pa.array(['river', 'canal', 'stream'])))); wl = [g for g in vector.shape(wt) if g.geom_type == 'LineString'] if wt else []; ws = shapely.STRtree(wl) if wl else None; src = {}
    lev = np.array([e[5] for e in E]); ea, eb = np.array([e[0] for e in E]), np.array([e[1] for e in E]); el = np.maximum(np.array([e[2] for e in E]), .1); cls = np.array([W[e[3]][1] for e in E]); tun = np.array([e[4] < 0 for e in E]); B = np.array(B, int); pair = []
    if len(B):  # every place where something runs under a bridge
        i, k = st.query(seg[B], 'intersects'); j = B[i]; m = (lev[k] < lev[j]) & ~tun[k] & (ea[k] != ea[j]) & (ea[k] != eb[j]) & (eb[k] != ea[j]) & (eb[k] != eb[j]); j, k = j[m], k[m]; p = shapely.intersection(seg[j], seg[k]); m = shapely.get_type_id(p) == 0; j, k, p = j[m], k[m], p[m]; px, pz = shapely.get_x(p), shapely.get_y(p); pair = list(zip(j.tolist(), k.tolist(), (np.hypot(px - x[ea[j]], pz - z[ea[j]]) / el[j]).tolist(), (np.hypot(px - x[ea[k]], pz - z[ea[k]]) / el[k]).tolist()))
    clear = lambda c: 3.9 if c < 0 or c in (vector.TRACK, vector.SERVICE) else 7.2 if c == vector.RAIL else 6.0; wet = set(B[np.unique(st_w[0])].tolist()) if len(B) and ws is not None and (st_w := ws.query(seg[B], 'intersects')).size else set()
    for level in sorted(set(lev[B].tolist())) if len(B) else []:  # from below to above: what lies on top has to clear the finished height of what is under it
        need = {}
        for j, k, u, v in pair:
            if lev[j] != level: continue
            a, b = ea[j], eb[j]; f0, f1 = ea[k], eb[k]; d = (base[f0] + up[f0]) * (1 - v) + (base[f1] + up[f1]) * v + clear(cls[k]) - base[a] * (1 - u) - base[b] * u
            if cls[j] == vector.RAIL and cls[k] >= 0 and cls[k] != vector.RAIL and d > 1.5:  # a railway hardly climbs, the road below dives instead
                for m in (f0, f1): low[m] = max(low.get(m, 0), d - 1.5)
                d = 1.5
            need[j] = max(need.get(j, 0), d)
        for j in wet:
            if lev[j] == level: a, b = ea[j], eb[j]; need[j] = max(need.get(j, 0), max(ground[a], ground[b]) + 2.6 - (base[a] + base[b]) / 2)
        for j, d in need.items():
            if d > .2:
                for m in (ea[j], eb[j]): src[m] = max(src.get(m, 0), min(d, 14.))
        up = np.maximum(up, spread(src, 1))
    for e in E:  # tunnels have to be covered, already a few metres behind the mouth
        if e[4] >= 0 or W[e[3]][1] < 0: continue
        for m, o in ((e[0], e[1]), (e[1], e[0])):
            d = 6.4 - (max(ground[m], ground[o] if not free[m] else -1e9) - base[m])
            if d > .3: low[m] = max(low.get(m, 0), min(d, 9.))
    down = spread(low, -1); y = base + up - down; out = []
    # the distance to the mouth, to draw only the beginning of a tunnel
    mouth = np.full(n, 1e9); h = [(0., i) for i in range(n) if adj[i] and not free[i] and any(E[j][4] < 0 for _, _, j in adj[i])]; heapq.heapify(h)
    while h:
        v, i = heapq.heappop(h)
        if v >= mouth[i] or v > 400: continue
        mouth[i] = v
        for m, l, j in adj[i]:
            if E[j][4] < 0: heapq.heappush(h, (v + l, m))
    last = None
    for a, b, l, w, kind, lv in E:
        g, k, hw = W[w][:3]
        if k < 0: last = None; continue
        d = max(abs(y[a] - ground[a]), abs(y[b] - ground[b])); up_ = y[a] + y[b] - ground[a] - ground[b] > 0
        t_ = BRIDGE if kind > 0 else (TUNNEL if min(mouth[a], mouth[b]) < INSIDE else None) if kind < 0 else None if d < .07 else DAM if up_ else CUT
        if t_ is None: last = None; continue
        if last and last[0] == w and last[1] == t_ and out[-1][5][-1][3] == a: out[-1][5].append((x[b], y[b], z[b], b, run + l)); run += l
        else:
            if not last or last[0] != w: run = 0.
            out.append([k, hw, t_, 1 if W[w][6] else 0, run, [(x[a], y[a], z[a], a, run), (x[b], y[b], z[b], b, run + l)]]); run += l
        last = (w, t_)
    for s in out:  # which end of a tunnel is its mouth
        s[3] |= 2 if s[2] == TUNNEL and mouth[s[5][0][3]] < .5 else 0; s[3] |= 4 if s[2] == TUNNEL and mouth[s[5][-1][3]] < .5 else 0
    if log: log(f'structures: {sum(s[2] == BRIDGE for s in out)} bridges, {sum(s[2] == TUNNEL for s in out)} ends of tunnels, {sum(s[2] == DAM for s in out)} dams, {sum(s[2] == CUT for s in out)} ramps down')
    return [(k, hw, t_, f, s0, np.array([q[:3] for q in p])) for k, hw, t_, f, s0, p in out]
