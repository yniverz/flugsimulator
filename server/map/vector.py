# Roads, streams, railways, taxiways, paved areas and buildings, in tiles of 5.12 km. The game paints the lines and areas onto the ground and puts a box with a roof on every building.
import re, struct, zlib
import numpy as np, pyarrow as pa, pyarrow.compute as pc, shapely, shapely.ops
import geo

VT, SUB = 5120, 1280
MOTORWAY, TRUNK, PRIMARY, SECONDARY, TERTIARY, STREET, SERVICE, TRACK, SQUARE, RAIL, STREAM, TAXIWAY, TAXIGRASS = range(13)
ROAD = {'motorway': (MOTORWAY, 5.6), 'trunk': (TRUNK, 4.2), 'primary': (PRIMARY, 3.7), 'secondary': (SECONDARY, 3.3), 'tertiary': (TERTIARY, 3.0), 'residential': (STREET, 2.7), 'unclassified': (STREET, 2.5), 'living_street': (STREET, 2.4), 'service': (SERVICE, 1.7), 'track': (TRACK, 1.4), 'pedestrian': (SQUARE, 2.6)}  # class, half width in metres
flat = lambda g: shapely.transform(g, lambda c: np.column_stack(geo.fwd(c[:, 0], c[:, 1])))
shape = lambda t: flat(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)))
only = lambda col, l: (lambda t: t.filter(pc.is_in(t[col], pa.array(l))))

def open_parts(g, flags):  # cuts the tunnels out; None: nothing is left
    cut = []
    for f in flags or []:
        if f['values'] and 'is_tunnel' in f['values']:
            if not f['between']: return None
            cut.append(f['between'])
    if not cut: return g
    o = []; at = 0.
    for a, b in sorted(cut):
        if a - at > .01: o.append(shapely.ops.substring(g, at, a, normalized=True))
        at = max(at, b)
    if at < .99: o.append(shapely.ops.substring(g, at, 1, normalized=True))
    return o or None
def lines(ov, bb, apron):  # (geometry, class, half width)
    G, C, H = [], [], []; add = lambda g, c, h: (G.append(g), C.append(c), H.append(h))
    t = ov.read('segment', bb, lambda t: t.filter(pc.or_(pc.is_in(t['class'], pa.array(list(ROAD))), pc.and_(pc.equal(t['subtype'], 'rail'), pc.is_in(t['class'], pa.array(['standard_gauge', 'narrow_gauge', 'light_rail', 'unknown']))))))
    if t:
        for g, s, c, f, rf in zip(shape(t), t['subtype'].to_pylist(), t['class'].to_pylist(), t['road_flags'].to_pylist(), t['rail_flags'].to_pylist()):
            if s == 'rail' and c == 'unknown': continue
            p = open_parts(g, f if s == 'road' else rf)
            if p is None: continue
            k, h = ROAD[c] if s == 'road' else (RAIL, 2.0)
            if s == 'road' and k < STREET and any('is_link' in (q['values'] or []) for q in f or []): h = min(h, 2.7); k = max(k, TERTIARY)
            for q in (p if isinstance(p, list) else [p]): add(q, k, h)
    t = ov.read('water', bb, lambda t: t.filter(pc.is_in(t['class'], pa.array(['river', 'canal', 'stream', 'ditch', 'drain']))))
    if t:
        for g, c in zip(shape(t), t['class'].to_pylist()):
            if g.geom_type in ('LineString', 'MultiLineString'): add(g, STREAM, {'river': 5, 'canal': 4, 'stream': 1.3}.get(c, .9))
    for g, k, h in apron: add(g, k, h)
    return G, C, H
def areas(ov, bb):  # paved ground: aprons and large car parks
    t = ov.read('infra', bb, lambda t: t.filter(pc.or_(pc.equal(t['class'], 'apron'), pc.equal(t['class'], 'parking')))); o = []
    if t:
        for g, c, s in zip(shape(t), t['class'].to_pylist(), t['surface'].to_pylist()):
            if g.geom_type in ('Polygon', 'MultiPolygon') and g.area > (150 if c == 'apron' else 500) and 'grass' not in str(s): o.append((g, 0 if c == 'apron' else 1))
    return o
def taxiways(items, ap):  # with a width that suits the airfield, where the map does not tell
    from shapely.geometry import Point
    o = []; big = [(a['x'], a['z'], a['size']) for a in ap]
    for r in items:
        if r['class'] != 'taxiway': continue
        g = flat(shapely.from_wkb(r['geometry'])); tags = dict(r['source_tags'] or [])
        if g.geom_type != 'LineString': continue
        c = g.centroid; size = min(((x - c.x) ** 2 + (z - c.y) ** 2, -s) for x, z, s in big)[1] * -1 if big else 0; su = str(r['surface'] or tags.get('surface') or ''); m = re.match(r'[\d.]+', tags.get('width', '')); w = float(m[0]) / 2 if m and m[0] != '.' and 4 <= float(m[0]) <= 60 else (3.6, 7.5, 11.5)[size]
        lane = tags.get('aeroway') == 'taxilane'; o.append((g, TAXIGRASS if any(q in su for q in ('grass', 'ground', 'dirt', 'unpaved')) or (not su and size == 0) else TAXIWAY, w * (.8 if lane else 1)))
    return o

GABLE = {'gabled', 'hipped', 'gambrel', 'saltbox', 'half_hipped', 'mansard', 'pyramidal'}
def buildings(ov, bb):  # x, z, direction of the longer side, long and short side, height to the eaves, kind
    t = ov.read('building', bb, lambda t: t.filter(pc.invert(pc.fill_null(t['is_underground'], False))))
    if not t: return None
    g = shape(t); a = shapely.area(g); ok = a > 12; g, a = g[ok], a[ok]; t = t.filter(pa.array(ok)); num = lambda c: t[c].to_numpy(zero_copy_only=False).astype(float); h, f = num('height'), num('num_floors'); cl = np.array([c or '' for c in t['class'].to_pylist()]); st = np.array([c or '' for c in t['subtype'].to_pylist()]); ro = np.array([c or '' for c in t['roof_shape'].to_pylist()])
    p = shapely.get_coordinates(shapely.centroid(g)); known = np.where(h > 1.5, h, np.where(f > 0, f * 3.1 + 1.2, np.nan)); small = np.isin(cl, ('garage', 'garages', 'shed', 'carport', 'hut', 'kiosk', 'roof', 'service', 'shelter', 'greenhouse')) | (a < 45)
    gx, gz = (p // 400).astype(np.int64).T; key = gx * 100003 + gz; near = np.full(len(g), np.nan); o = np.argsort(key, kind='stable'); b = np.flatnonzero(np.r_[True, np.diff(key[o]) != 0, True])  # what stands around tells the height where the map does not
    for i, j in zip(b[:-1], b[1:]):
        q = o[i:j]; v = known[q][~small[q] & ~np.isnan(known[q])]
        if len(v) >= 4: near[q] = np.median(v)
    guess = np.where(a < 260, 5.6, np.where(a < 900, 8.5, 8.)); guess = np.where(np.isnan(near), guess, np.clip(near, 3.5, 28) * np.where(a < 140, .75, 1)); guess = np.where(small, 2.7, guess); guess = np.where(np.isin(cl, ('barn', 'farm_auxiliary', 'cowshed', 'stable', 'farm')), 6.2, guess); guess = np.where(np.isin(cl, ('industrial', 'warehouse', 'hangar', 'supermarket')), np.maximum(8, np.minimum(guess, 12)), guess); y = np.where(np.isnan(known), guess, known); y = np.clip(y, 2.2, 400)
    gable = np.isin(ro, list(GABLE)) | ((ro == '') & ~small & (a < 700) & ~np.isin(cl, ('industrial', 'warehouse', 'office', 'retail', 'commercial', 'hangar', 'supermarket', 'school', 'university', 'hospital', 'parking', 'train_station')) & (y < 24)); church = np.isin(cl, ('church', 'cathedral', 'chapel', 'monastery')); gable |= church | np.isin(cl, ('barn', 'farm_auxiliary', 'cowshed', 'stable', 'farm'))
    y = np.where(gable & ~np.isnan(known) & (h > 1.5), y * .74, y)  # the map tells the height of the ridge, the game wants the eaves
    ind = np.isin(cl, ('industrial', 'warehouse', 'hangar', 'supermarket', 'garage', 'garages', 'service', 'storage_tank', 'silo', 'greenhouse', 'parking', 'carport', 'roof', 'shed')) | small; kind = np.where(np.isin(cl, ('barn', 'farm_auxiliary', 'cowshed', 'stable')), 3, np.where(ind, 2, np.where((y > 26) | (np.isin(cl, ('office', 'commercial', 'terminal', 'train_station', 'transportation')) & ~gable), 1, 0)))
    y = np.where(church & np.isnan(known), 10, y); X = [(g, y, gable, kind)]; tower = church & (a > 90)
    # houses with wings: cut across the longer side as long as the boxes fit clearly better than one
    for _ in range(3):
        g, y, gable, kind = X[-1]; e = shapely.oriented_envelope(g); a, ea = shapely.area(g), shapely.area(e); bad = (a / np.maximum(ea, 1) < .80) & (a > 130)
        if not bad.any(): break
        c = shapely.get_coordinates(e[bad]).reshape(-1, 5, 2); u, v = c[:, 1] - c[:, 0], c[:, 2] - c[:, 1]; lng = (np.hypot(*u.T) >= np.hypot(*v.T))[:, None]; A = np.where(lng, c[:, 0], c[:, 1]); U = np.where(lng, u, v); V = np.where(lng, v, c[:, 0] - c[:, 1]); half = [shapely.polygons(np.stack([A + U * s, A + U * (s + .5), A + U * (s + .5) + V, A + U * s + V], 1)) for s in (0, .5)]; b = shapely.make_valid(g[bad]); parts = [shapely.intersection(b, q) for q in half]; pa_ = [shapely.area(q) for q in parts]; pe = [shapely.area(shapely.oriented_envelope(q)) for q in parts]; good = (pe[0] + pe[1] < ea[bad] * .88) & (np.minimum(*pa_) > 12); i = np.flatnonzero(bad)[good]
        if not len(i): break
        rest = np.ones(len(g), bool); rest[i] = False; X[-1] = (np.concatenate([g[rest], parts[0][good], parts[1][good]]), *(np.concatenate([w[rest], w[i], w[i]]) for w in (y, gable, kind)))
        X.append(X[-1])
    g, y, gable, kind = X[-1]; c = shapely.get_coordinates(shapely.oriented_envelope(g)); n = shapely.get_num_coordinates(shapely.oriented_envelope(g)); keep = n == 5; c = c[np.repeat(keep, n)].reshape(-1, 5, 2); y, gable, kind = y[keep], gable[keep], kind[keep]; a = shapely.area(g)[keep]; u, v = c[:, 1] - c[:, 0], c[:, 2] - c[:, 1]; lu, lv = np.hypot(*u.T), np.hypot(*v.T); l = lu >= lv; d = np.where(l[:, None], u, v); sx, sz = np.maximum(lu, lv), np.minimum(lu, lv); fit = np.clip(a / np.maximum(sx * sz, 1), .5, 1) ** .5; m = (c[:, 0] + c[:, 2]) / 2; out = np.column_stack([m, np.arctan2(d[:, 1], d[:, 0]) % np.pi, sx * fit, sz * fit, y, kind + 4 * gable])
    if tower.any():  # church towers
        q = np.flatnonzero(tower); T = []; gg = flat(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)[q]))
        for s, hh in zip(gg, h[q]):
            c = np.asarray(shapely.oriented_envelope(s).exterior.coords); u, v = c[1] - c[0], c[2] - c[1]
            if np.hypot(*u) < np.hypot(*v): u, v = v, -u; c = np.roll(c[:4], -1, 0)
            L, B = np.hypot(*u), np.hypot(*v); w = min(max(B * .42, 4), 10); u /= max(L, 1); west = c[0] + v / 2 if u[0] > 0 else c[0] + v / 2 + u * L; west = west + u * (w / 2 if u[0] > 0 else -w / 2); T.append([*west, np.arctan2(u[1], u[0]) % np.pi, w, w, min(max(hh * .85 if hh > 14 else 14 + L * .55, 14), 75), 4])
        out = np.vstack([out, T])
    return out[(out[:, 3] > 2.5) & (out[:, 4] > 2)]

def u16(v): v = np.asarray(v).astype(np.int64) & 65535; return (v & 255).astype(np.uint8).tobytes() + (v >> 8).astype(np.uint8).tobytes()
def step(v): d = np.diff(np.asarray(v, np.int64), prepend=0) & 65535; d = np.where(d > 32767, d - 65536, d); return u16((d << 1) ^ (d >> 63))  # difference to the point before, small numbers for both directions
def tiles(ov, bb, want, apron):  # want: numbers of the 5.12 km tiles; returns {(x, z): bytes}
    G, C, H = lines(ov, bb, apron); C, H = np.array(C, np.uint8), np.array(H); G = np.array(G, object); G = shapely.simplify(G, .3) if len(G) else G; tree = shapely.STRtree(G) if len(G) else None; ar = areas(ov, bb); at = shapely.STRtree([g for g, _ in ar]) if ar else None; B = buildings(ov, bb); o = {}
    if B is not None: bx, bz = np.floor(B[:, 0] / VT).astype(int), np.floor(B[:, 1] / VT).astype(int)
    for X, Z in want:
        x0, z0 = X * VT, Z * VT; box = shapely.box(x0 - 14, z0 - 14, x0 + VT + 14, z0 + VT + 14); cl, hw, n, px, pz = [], [], [], [], []
        if tree is not None:
            i = np.sort(tree.query(box, predicate='intersects')); p = shapely.clip_by_rect(G[i], x0 - 14, z0 - 14, x0 + VT + 14, z0 + VT + 14)
            for k, g in zip(i, p):
                for q in (g.geoms if hasattr(g, 'geoms') else [g]):
                    if q.geom_type != 'LineString' or q.length < 1: continue
                    c = np.asarray(q.coords); cl.append(C[k]); hw.append(H[k]); n.append(len(c)); px.append(c[:, 0]); pz.append(c[:, 1])
        tc, tx, tz = [], [], []
        if at is not None:
            for k in at.query(box, predicate='intersects'):
                q = shapely.intersection(shapely.make_valid(shapely.simplify(ar[k][0], .5)), box)
                for s in (q.geoms if hasattr(q, 'geoms') else [q]):
                    if s.geom_type != 'Polygon' or s.area < 20: continue
                    for tr in shapely.constrained_delaunay_triangles(s).geoms: c = np.asarray(tr.exterior.coords)[:3]; tc.append(ar[k][1]); tx += c[:, 0].tolist(); tz += c[:, 1].tolist()
        cat = lambda l: np.concatenate(l) if l else np.zeros(0); q8 = lambda v, a: np.round((np.asarray(v, float) - a + 64) * 8).astype(np.int64); nb = []; body = []
        if B is not None:
            b = B[(bx == X) & (bz == Z)]; s = (np.floor((b[:, 1] - z0) / SUB) * 4 + np.floor((b[:, 0] - x0) / SUB)).astype(int)
            for k in range(16): q = b[s == k]; q = q[np.argsort(-q[:, 3] * q[:, 4] * (1 + (q[:, 5] > 20)))][:65535]; nb.append(len(q)); body.append(q)
            b = np.vstack(body) if body else np.zeros((0, 7))
        else: b = np.zeros((0, 7)); nb = [0] * 16
        d = struct.pack('<BBHII16H', 1, 0, len(cl), sum(n), len(tc), *nb) if len(cl) < 65536 else None; L = np.array(hw) if hw else np.zeros(0); d += np.array(cl, np.uint8).tobytes() + np.round(L * 10).clip(1, 255).astype(np.uint8).tobytes() + u16(n) + step(q8(cat(px), x0)) + step(q8(cat(pz), z0)) + np.array(tc, np.uint8).tobytes() + step(q8(tx, x0)) + step(q8(tz, z0))
        d += u16(np.round((b[:, 0] - x0) * 8)) + u16(np.round((b[:, 1] - z0) * 8)) + (np.round(b[:, 2] / np.pi * 256).astype(np.int64) & 255).astype(np.uint8).tobytes() + u16(np.round(b[:, 3] * 10)) + u16(np.round(b[:, 4] * 10)) + u16(np.round(b[:, 5] * 10)) + b[:, 6].astype(np.uint8).tobytes()
        if len(cl) or len(tc) or len(b): o[(X, Z)] = zlib.compress(d, 9)
    return o
