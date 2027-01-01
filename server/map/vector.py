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

def open_parts(g, flags):  # cuts the tunnels out and bridges apart: [(shape, on a bridge)]
    cut = []; on = []
    for f in flags or []:
        if f['values'] and 'is_tunnel' in f['values']:
            if not f['between']: return []
            cut.append(f['between'])
        if f['values'] and 'is_bridge' in f['values']: on.append(f['between'] or (0., 1.))
    if not cut and not on: return [(g, False)]
    o = []; at = sorted({0., 1., *(v for s in cut + on for v in s)}); inside = lambda l, m: any(a <= m <= b for a, b in l)
    for a, b in zip(at, at[1:]):
        m = (a + b) / 2
        if (b - a) * g.length > .05 and not inside(cut, m): o.append((shapely.ops.substring(g, a, b, normalized=True), inside(on, m)))
    return o
def oneway(acc):  # only in the direction in which it is drawn
    return any(a.get('access_type') == 'denied' and (a.get('when') or {}).get('heading') == 'backward' and not any(v for k, v in a['when'].items() if k != 'heading') for a in acc or [])
def lines(ov, bb, apron):  # (geometry, class, half width, 1 one way | 2 on a bridge)
    G, C, H, F = [], [], [], []; add = lambda g, c, h, f=0: (G.append(g), C.append(c), H.append(h), F.append(f))
    t = ov.read('segment', bb, lambda t: t.filter(pc.or_(pc.is_in(t['class'], pa.array(list(ROAD))), pc.and_(pc.equal(t['subtype'], 'rail'), pc.is_in(t['class'], pa.array(['standard_gauge', 'narrow_gauge', 'light_rail', 'unknown']))))))
    if t:
        for g, s, c, f, rf, acc in zip(shape(t), t['subtype'].to_pylist(), t['class'].to_pylist(), t['road_flags'].to_pylist(), t['rail_flags'].to_pylist(), t['access_restrictions'].to_pylist()):
            if s == 'rail' and c == 'unknown': continue
            p = open_parts(g, f if s == 'road' else rf)
            if not p: continue
            k, h = ROAD[c] if s == 'road' else (RAIL, 2.0)
            if s == 'road' and k < STREET and any('is_link' in (q['values'] or []) for q in f or []): h = min(h, 2.7); k = max(k, TERTIARY)
            for q, br in p: add(q, k, h, oneway(acc) + 2 * br)
    t = ov.read('water', bb, lambda t: t.filter(pc.is_in(t['class'], pa.array(['river', 'canal', 'stream', 'ditch', 'drain']))))
    if t:
        for g, c in zip(shape(t), t['class'].to_pylist()):
            if g.geom_type in ('LineString', 'MultiLineString'): add(g, STREAM, {'river': 5, 'canal': 4, 'stream': 1.3}.get(c, .9))
    for g, k, h in apron: add(g, k, h)
    return G, C, H, F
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
# what a building is, for its looks. 0 is a house
TYPES = {1: 'apartments residential dormitory', 3: 'garage garages shed carport hut service shelter kiosk toilets outbuilding allotment_house cabin transformer_tower static_caravan guardhouse', 4: 'industrial manufacture', 5: 'warehouse', 6: 'hangar', 7: 'terminal', 8: 'office commercial government', 9: 'retail supermarket', 10: 'school university college kindergarten library', 11: 'hospital', 12: 'church cathedral chapel monastery', 13: 'farm farm_auxiliary barn cowshed stable sty', 14: 'parking', 15: 'train_station transportation', 16: 'hotel', 17: 'storage_tank silo digester slurry_tank', 18: 'greenhouse glasshouse', 19: 'sports_centre sports_hall stadium grandstand', 20: 'public civic fire_station military museum', 21: 'roof'}
TYPE = {c: k for k, l in TYPES.items() for c in l.split()}
def types(g, a, cl, st, field, aprons, gates):  # field: land of airfields; gates: where passengers board
    o = np.array([TYPE.get(c, 0) for c in cl]); open_ = (cl == '') | np.isin(cl, ('industrial', 'commercial')); by = lambda s, k: np.where((cl == '') & (st == s), k, o); o = by('industrial', 4); o = by('commercial', 8); o = by('agricultural', 13); o = by('education', 10); o = by('medical', 11); o = by('transportation', 15)
    if field:
        near = lambda l, d: np.isin(np.arange(len(g)), np.unique(shapely.STRtree(l).query(g, 'dwithin', distance=d)[0])) if l else np.zeros(len(g), bool); on = near(field, 0); ap = on & near(aprons, 45); gt = on & near(gates, 70)
        o = np.where(on & open_ & (a > 120), np.where(a > 400, 8, 3), o); o = np.where(ap & open_ & (a > 260), 6, o); o = np.where(on & (cl == 'warehouse') | ap & open_ & (a > 9000), 5, o); o = np.where(gt & (open_ | np.isin(cl, ('transportation', 'terminal'))) & (a > 700), 7, o)
    big = (o == 0) & (cl == '') & (a > 700); key = (shapely.get_coordinates(shapely.centroid(g)) // 300).astype(np.int64) @ np.array([100003, 1]); work = {}  # large ones that nobody has described: what their neighbours are
    for k, v in zip(key.tolist(), np.where(np.isin(o, (4, 5, 8, 9)), a, np.where(np.isin(o, (1,)) | (cl == 'house'), -a, 0)).tolist()): work[k] = work.get(k, 0) + v
    return np.where(big, np.array([4 if work[k] > 0 else 1 for k in key.tolist()]), o)
def buildings(ov, bb, field=(), gates=()):  # x, z, direction of the longer side, long and short side, height to the eaves, kind, type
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
    typ = types(g, a, cl, st, list(field), [q for q, k in areas(ov, bb) if k == 0] if field else [], list(gates)); flat_ = np.isin(typ, (5, 6, 7, 8, 9, 14)) & (ro == ''); gable = gable & ~flat_; kind = np.where(flat_ & (kind == 0), np.where(np.isin(typ, (7, 8)), 1, 2), kind); y = np.where(np.isnan(known) & (typ == 6), np.clip(a ** .5 * .32, 5, 24), np.where(np.isnan(known) & (typ == 7), np.maximum(y, 14), y))
    y = np.where(np.isnan(known) & (typ == 21), np.clip(a ** .5 * .12 + 2.2, 2.6, 9), y)
    y = np.where(church & np.isnan(known), 10, y); X = [(g, y, gable, kind, typ)]; tower = church & (a > 90)
    # houses with wings: cut across the longer side as long as the boxes fit clearly better than one
    for _ in range(3):
        g, y, gable, kind, typ = X[-1]; e = shapely.oriented_envelope(g); a, ea = shapely.area(g), shapely.area(e); bad = (a / np.maximum(ea, 1) < .80) & (a > 130)
        if not bad.any(): break
        c = shapely.get_coordinates(e[bad]).reshape(-1, 5, 2); u, v = c[:, 1] - c[:, 0], c[:, 2] - c[:, 1]; lng = (np.hypot(*u.T) >= np.hypot(*v.T))[:, None]; A = np.where(lng, c[:, 0], c[:, 1]); U = np.where(lng, u, v); V = np.where(lng, v, c[:, 0] - c[:, 1]); half = [shapely.polygons(np.stack([A + U * s, A + U * (s + .5), A + U * (s + .5) + V, A + U * s + V], 1)) for s in (0, .5)]; b = shapely.make_valid(g[bad]); parts = [shapely.intersection(b, q) for q in half]; pa_ = [shapely.area(q) for q in parts]; pe = [shapely.area(shapely.oriented_envelope(q)) for q in parts]; good = (pe[0] + pe[1] < ea[bad] * .88) & (np.minimum(*pa_) > 12); i = np.flatnonzero(bad)[good]
        if not len(i): break
        rest = np.ones(len(g), bool); rest[i] = False; X[-1] = (np.concatenate([g[rest], parts[0][good], parts[1][good]]), *(np.concatenate([w[rest], w[i], w[i]]) for w in (y, gable, kind, typ)))
        X.append(X[-1])
    g, y, gable, kind, typ = X[-1]; c = shapely.get_coordinates(shapely.oriented_envelope(g)); n = shapely.get_num_coordinates(shapely.oriented_envelope(g)); keep = n == 5; c = c[np.repeat(keep, n)].reshape(-1, 5, 2); y, gable, kind, typ = y[keep], gable[keep], kind[keep], typ[keep]; a = shapely.area(g)[keep]; u, v = c[:, 1] - c[:, 0], c[:, 2] - c[:, 1]; lu, lv = np.hypot(*u.T), np.hypot(*v.T); l = lu >= lv; d = np.where(l[:, None], u, v); sx, sz = np.maximum(lu, lv), np.minimum(lu, lv); fit = np.clip(a / np.maximum(sx * sz, 1), .5, 1) ** .5; m = (c[:, 0] + c[:, 2]) / 2; out = np.column_stack([m, np.arctan2(d[:, 1], d[:, 0]) % np.pi, sx * fit, sz * fit, y, kind + 4 * gable, typ])
    if tower.any():  # church towers
        q = np.flatnonzero(tower); T = []; gg = flat(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)[q]))
        for s, hh in zip(gg, h[q]):
            c = np.asarray(shapely.oriented_envelope(s).exterior.coords); u, v = c[1] - c[0], c[2] - c[1]
            if np.hypot(*u) < np.hypot(*v): u, v = v, -u; c = np.roll(c[:4], -1, 0)
            L, B = np.hypot(*u), np.hypot(*v); w = min(max(B * .42, 4), 10); u /= max(L, 1); west = c[0] + v / 2 if u[0] > 0 else c[0] + v / 2 + u * L; west = west + u * (w / 2 if u[0] > 0 else -w / 2); T.append([*west, np.arctan2(u[1], u[0]) % np.pi, w, w, min(max(hh * .85 if hh > 14 else 14 + L * .55, 14), 75), 4, 12])
        out = np.vstack([out, T])
    return out[(out[:, 3] > 2.5) & (out[:, 4] > 2)]

def u16(v): v = np.asarray(v).astype(np.int64) & 65535; return (v & 255).astype(np.uint8).tobytes() + (v >> 8).astype(np.uint8).tobytes()
def step(v): d = np.diff(np.asarray(v, np.int64), prepend=0) & 65535; d = np.where(d > 32767, d - 65536, d); return u16((d << 1) ^ (d >> 63))  # difference to the point before, small numbers for both directions
def more(x0, z0, flags, types_, built):  # what newer games know in addition, a tile of its own (x_...), so that older ones can use the map too: for every line of the v tile 1 one way | 2 on a bridge, for every building its type, then bridges, ramps and tunnels
    box = (x0 - 14, z0 - 14, x0 + VT + 14, z0 + VT + 14); S, P = [], []
    for k, h, kind, f, s0, p in built:
        if p[:, 0].max() < box[0] or p[:, 0].min() > box[2] or p[:, 2].max() < box[1] or p[:, 2].min() > box[3]: continue
        a = np.minimum(p[:-1], p[1:]); b = np.maximum(p[:-1], p[1:]); m = (p[:-1] + p[1:]) / 2; ok = (m[:, 0] >= x0) & (m[:, 0] < x0 + VT) & (m[:, 2] >= z0) & (m[:, 2] < z0 + VT); run = s0 + np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, (0, 2)], axis=0).T))]; i = 0  # every piece belongs to the tile of its middle
        while i < len(ok):
            if not ok[i]: i += 1; continue
            j = i
            while j < len(ok) and ok[j]: j += 1
            S.append((k, int(round(h * 10)), kind, f & (1 | (2 if i == 0 else 0) | (4 if j == len(ok) else 0)) | (8 if i else 0) | (16 if j < len(ok) else 0), j - i + 1 + (i > 0) + (j < len(ok)), int(run[i]) & 65535)); P.append(p[max(i - 1, 0):j + 2]); i = j  # 8, 16: goes on in the next tile, one more point at this end tells in which direction
    p = np.concatenate(P) if P else np.zeros((0, 3)); s = np.array(S, int).reshape(-1, 6); q = lambda v: np.round(v).astype(np.int64)
    return struct.pack('<BBHIHHI', 1, 0, len(flags), len(types_), len(S), 0, len(p)) + np.array(flags, np.uint8).tobytes() + np.asarray(types_, np.uint8).tobytes() + b''.join(s[:, c].astype(np.uint8).tobytes() for c in range(4)) + u16(s[:, 4]) + u16(s[:, 5]) + u16(q((p[:, 0] - x0 + 64) * 8)) + u16(q((p[:, 2] - z0 + 64) * 8)) + u16(q((p[:, 1] + 200) * 16)), bool(len(S) or any(flags) or len(types_))
def tiles(ov, bb, want, apron, built=(), field=(), gates=()):  # want: numbers of the 5.12 km tiles; returns {(x, z): (bytes, bytes of more)}
    G, C, H, F = lines(ov, bb, apron); C, H = np.array(C, np.uint8), np.array(H); G = np.array(G, object); G = shapely.simplify(G, .3) if len(G) else G; tree = shapely.STRtree(G) if len(G) else None; ar = areas(ov, bb); at = shapely.STRtree([g for g, _ in ar]) if ar else None; B = buildings(ov, bb, field, gates); o = {}
    if B is not None: bx, bz = np.floor(B[:, 0] / VT).astype(int), np.floor(B[:, 1] / VT).astype(int)
    for X, Z in want:
        x0, z0 = X * VT, Z * VT; box = shapely.box(x0 - 14, z0 - 14, x0 + VT + 14, z0 + VT + 14); cl, hw, n, px, pz, fl = [], [], [], [], [], []
        if tree is not None:
            i = np.sort(tree.query(box, predicate='intersects')); p = shapely.clip_by_rect(G[i], x0 - 14, z0 - 14, x0 + VT + 14, z0 + VT + 14)
            for k, g in zip(i, p):
                for q in (g.geoms if hasattr(g, 'geoms') else [g]):
                    if q.geom_type != 'LineString' or q.length < 1: continue
                    c = np.asarray(q.coords); cl.append(C[k]); hw.append(H[k]); fl.append(F[k]); n.append(len(c)); px.append(c[:, 0]); pz.append(c[:, 1])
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
            b = np.vstack(body) if body else np.zeros((0, 8))
        else: b = np.zeros((0, 8)); nb = [0] * 16
        d = struct.pack('<BBHII16H', 1, 0, len(cl), sum(n), len(tc), *nb) if len(cl) < 65536 else None; L = np.array(hw) if hw else np.zeros(0); d += np.array(cl, np.uint8).tobytes() + np.round(L * 10).clip(1, 255).astype(np.uint8).tobytes() + u16(n) + step(q8(cat(px), x0)) + step(q8(cat(pz), z0)) + np.array(tc, np.uint8).tobytes() + step(q8(tx, x0)) + step(q8(tz, z0))
        d += u16(np.round((b[:, 0] - x0) * 8)) + u16(np.round((b[:, 1] - z0) * 8)) + (np.round(b[:, 2] / np.pi * 256).astype(np.int64) & 255).astype(np.uint8).tobytes() + u16(np.round(b[:, 3] * 10)) + u16(np.round(b[:, 4] * 10)) + u16(np.round(b[:, 5] * 10)) + b[:, 6].astype(np.uint8).tobytes()
        if len(cl) or len(tc) or len(b): e, some = more(x0, z0, fl, b[:, 7], built); o[(X, Z)] = zlib.compress(d, 9), zlib.compress(e, 9) if some else None
    return o
