# What the planes of the computer need on the ground: the net of taxiways, the places where planes stand, and a free spot for the control tower.
import heapq, math
import numpy as np, shapely
from shapely.geometry import LineString, Point
import geo, raster, vector

def net(taxi):  # points and connections; ends that nearly touch are joined
    P, E, at = [], {}, {}
    def node(p):
        k = (round(p[0] / 1.5), round(p[1] / 1.5))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = at.get((k[0] + i, k[1] + j))
                if q is not None and math.dist(P[q], p) < 1.6: return q
        at[k] = len(P); P.append((p[0], p[1])); return len(P) - 1
    for g in taxi:
        c = [node(p) for p in g.coords]
        for a, b in zip(c, c[1:]):
            if a != b: E.setdefault(a, set()).add(b); E.setdefault(b, set()).add(a)
    return P, E
def split(P, E, a, b, p):  # a new point on the connection a - b
    for q in (a, b):
        if math.dist(P[q], p) < 4: return q
    n = len(P); P.append(p); E[a].discard(b); E[b].discard(a); E[n] = {a, b}; E[a].add(n); E[b].add(n); return n
def nearest(P, E, p, most):
    best = (most, None)
    for a in E:
        for b in E[a]:
            if a >= b: continue
            (x0, z0), (x1, z1) = P[a], P[b]
            if min(x0, x1) - best[0] > p[0] or max(x0, x1) + best[0] < p[0] or min(z0, z1) - best[0] > p[1] or max(z0, z1) + best[0] < p[1]: continue
            dx, dz = x1 - x0, z1 - z0; t = max(0, min(1, ((p[0] - x0) * dx + (p[1] - z0) * dz) / max(dx * dx + dz * dz, 1e-9))); q = (x0 + dx * t, z0 + dz * t); d = math.dist(p, q)
            if d < best[0]: best = (d, (a, b, q))
    return best
def build(ap, items, ov, log=print):
    taxi, gates, aprons = [], [], []
    for r in items:
        if r['class'] not in ('taxiway', 'airport_gate', 'apron'): continue
        g = vector.flat(shapely.from_wkb(r['geometry']))
        if r['class'] == 'taxiway' and g.geom_type == 'LineString': taxi.append(g)
        elif r['class'] == 'airport_gate' and g.geom_type == 'Point': gates.append((g.x, g.y))
        elif r['class'] == 'apron' and g.geom_type in ('Polygon', 'MultiPolygon'): aprons.append(g)
    tt = shapely.STRtree(taxi) if taxi else None; at = shapely.STRtree(aprons) if aprons else None; out = []; ns = 0
    for k, a in enumerate(ap):
        reach = max([1500] + [r['len'] for r in a['runways']]); home = Point(a['x'], a['z']).buffer(reach); mine = [taxi[i] for i in tt.query(home, 'intersects')] if tt else []; P, E = net(mine); ap_ = [aprons[i] for i in at.query(home, 'intersects')] if at else []; R = {}
        for j, r in enumerate(a['runways']):  # where taxiways meet a runway
            (x0, z0), (x1, z1) = r['p']; L = r['len']; ux, uz = (x1 - x0) / L, (z1 - z0) / L
            for n in list(E):
                u, v = (P[n][0] - x0) * ux + (P[n][1] - z0) * uz, -(P[n][0] - x0) * uz + (P[n][1] - z0) * ux
                if -5 < u < L + 5 and abs(v) < max(r['w'] / 2, 9): R[n] = (j, u)
        S = []; far = lambda p, m: all(math.dist(p, s[:2]) > m for s in S); lines = shapely.union_all(mine) if mine else None; strips = shapely.union_all([LineString(r['p']).buffer(r['w'] / 2 + 45) for r in a['runways']])
        def stand(p, h, size, link):  # link: point of the net from which it is reached
            if not strips.contains(Point(p)): S.append((p[0], p[1], h, size, link))
        if E:
            for g in gates:
                if not home.contains(Point(g)): continue
                d, q = nearest(P, E, g, 190)
                if not q or d < 45: continue
                f = q[2]; ux, uz = (g[0] - f[0]) / d, (g[1] - f[1]) / d; c = max(42, d - 30); p = (f[0] + ux * c, f[1] + uz * c)  # the nose stays some metres in front of the building
                if far(p, 44): stand(p, math.degrees(math.atan2(ux, -uz)) % 360, 2 if d > 95 and far(p, 72) else 1, split(P, E, *q))
            for g in ap_:  # rows on the aprons, where no gates are drawn
                small = a['size'] == 0; step = 21 if small or g.area < 9000 else 52; b = g.buffer(-(9 if step < 30 else 24))
                if b.is_empty or len(S) > 60: continue
                x0, z0, x1, z1 = b.bounds; n = 0
                for z in np.arange(z0, z1 + 1, step):
                    for x in np.arange(x0, x1 + 1, step):
                        p = (float(x), float(z))
                        if n >= 12 or not b.contains(Point(p)) or not far(p, step * .95 if step < 30 else 48) or (lines is not None and lines.distance(Point(p)) < (13 if step < 30 else 40)): continue
                        d, q = nearest(P, E, p, 160)
                        if not q or d < 10: continue
                        f = q[2]; stand(p, math.degrees(math.atan2(p[0] - f[0], -(p[1] - f[1]))) % 360, 0 if step < 30 else 1, split(P, E, *q)); n += 1
        seen = set(); st = list(R)  # only what a runway can be reached from
        while st:
            n = st.pop()
            if n in seen: continue
            seen.add(n); st += list(E.get(n, ()))
        S = [s for s in S if s[4] in seen]; use = sorted(seen); num = {n: i for i, n in enumerate(use)}
        # the tower: the free spot closest to the middle
        c = (a['x'], a['z']); D = 25; bb = geo.inv(np.array([c[0] - 900, c[0] + 900]), np.array([c[1] + 900, c[1] - 900])); no = [LineString(r['p']).buffer(r['w'] / 2 + (150 if a['size'] else 60)) for r in a['runways']] + [g.buffer(38 if a['size'] else 18) for g in mine] + [g.buffer(6) for g in ap_]; t = ov.read('building', (float(min(bb[0])), float(min(bb[1])), float(max(bb[0])), float(max(bb[1])))); no += list(shapely.buffer(vector.shape(t), 9)) if t else []; no = shapely.STRtree(no); spot = None
        for i in sorted(((x, z) for x in range(-32, 33) for z in range(-32, 33)), key=lambda q: q[0] ** 2 + q[1] ** 2):
            p = (c[0] + i[0] * D, c[1] + i[1] * D)
            if not len(no.query(Point(p), 'intersects')): spot = p; break
        a['tower'] = spot or c; ns += len(S)
        if not S: continue
        out.append(f"G\t{a['id']}\n" + ''.join(f'N\t{P[n][0]:.1f}\t{P[n][1]:.1f}' + (f'\t{R[n][0]}\t{R[n][1]:.0f}' if n in R else '') + '\n' for n in use) + ''.join(f'E\t{num[n]}\t{num[m]}\n' for n in use for m in E[n] if n < m) + ''.join(f'S\t{s[0]:.1f}\t{s[1]:.1f}\t{s[2]:.0f}\t{s[3]}\t{num[s[4]]}\n' for s in S))
    log(f'ground: {len(out)} airfields with taxiways, {ns} stands'); return ''.join(out)
