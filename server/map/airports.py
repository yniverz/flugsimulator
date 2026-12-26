# Airfields: names and sizes from OurAirports, where the runways lie from OpenStreetMap (through Overture), what is missing there from OurAirports.
import math, re
import numpy as np, pyarrow.compute as pc, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
import geo, raster, sources as S

PAVED = {'asphalt', 'concrete', 'paved', 'concrete:plates', 'tarmac', 'paving_stones', 'metal'}
def num(s, d=0.):
    m = re.match(r'\s*([\d.]+)', str(s or '')); return float(m[1]) if m and m[1] != '.' else d
def bearing(a, b): return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1]))) % 360  # on the map, z points south
def off(a, b): return abs((a - b + 180) % 360 - 180)
def joined(l):  # pieces of one runway that lie in one line; only those whose ends are close can belong together, so each such group is looked at alone
    l = list(l); up = list(range(len(l)))
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for a, b in cKDTree([q for r in l for q in r['p']]).query_pairs(41) if l else (): a, b = sorted((top(a // 2), top(b // 2))); up[b] = a
    g = {}
    for i, r in enumerate(l): g.setdefault(top(i), []).append(r)
    return [r for i in sorted(g) for r in (chain(g[i]) if len(g[i]) > 1 else g[i])]
def chain(l):
    i = 0
    while i < len(l):
        for j in range(i + 1, len(l)):
            a, b = l[i], l[j]; h = bearing(a['p'][0], a['p'][1]); k = bearing(b['p'][0], b['p'][1]); d = min(off(h, k), off(h, k + 180))
            if d > 3 or min(math.dist(p, q) for p in a['p'] for q in b['p']) > 40: continue
            P = a['p'] + b['p']; p, q = max(((p, q) for p in P for q in P), key=lambda t: math.dist(*t))
            if math.dist(p, q) > (math.dist(*a['p']) + math.dist(*b['p'])) * 1.1 + 40: continue
            if off(bearing(p, q), h) > 90: p, q = q, p
            big = a if math.dist(*a['p']) >= math.dist(*b['p']) else b; l[i] = {**big, 'p': [p, q], 'w': max(a['w'], b['w']), 'ref': a['ref'] or b['ref']}; del l[j]; i = -1; break
        i += 1
    return l
def build(cache, ov, bb, log=print):
    ap, rw = S.ourairports(cache); size = {'large_airport': 2, 'medium_airport': 1, 'small_airport': 0}; A = []
    for a in ap:
        if a['type'] not in size: continue
        lo, la = float(a['longitude_deg']), float(a['latitude_deg'])
        if bb[0] <= lo <= bb[2] and bb[1] <= la <= bb[3]: x, z = map(float, geo.fwd(lo, la)); A.append(dict(id=a['icao_code'] or a['gps_code'] or a['ident'], ident=a['ident'], name=a['name'], town=a['municipality'], size=size[a['type']], x=x, z=z, lon=lo, lat=la, runways=[]))
    t = ov.read('infra', bb, lambda t: t.filter(pc.equal(t['subtype'], 'airport'))); items = t.to_pylist(); L = []; areas = []; names = []
    for r in items:
        g = shapely.transform(shapely.from_wkb(r['geometry']), lambda c: np.column_stack(geo.fwd(c[:, 0], c[:, 1]))); tags = dict(r['source_tags'] or [])
        if r['class'] in ('airport', 'military_airport', 'private_airport', 'international_airport', 'regional_airport', 'municipal_airport', 'airstrip') and g.geom_type in ('Polygon', 'MultiPolygon'): areas.append(g); names.append((r['names'] or {}).get('primary'))
        if r['class'] not in ('runway', 'airstrip') or 'odell' in str(r['names']) or tags.get('model_aerodrome'): continue
        su = r['surface'] or tags.get('surface') or ''; ref = (tags.get('ref') or tags.get('old_ref') or '').replace(' ', ''); wi = num(tags.get('width'))
        if g.geom_type == 'LineString': p = [g.coords[0], g.coords[-1]]
        elif g.geom_type == 'Polygon' and r['class'] == 'runway': c = list(shapely.minimum_rotated_rectangle(g).exterior.coords); c = c[:4]; c = c[1:] + c[:1] if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else c; mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); p = [mid(c[0], c[1]), mid(c[2], c[3])]; wi = wi or min(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
        else: continue
        L.append(dict(p=[tuple(q[:2]) for q in p], w=wi, ref=ref, hard=su in PAVED or 'asphalt' in su or 'concrete' in su, conc='concrete' in su, lit=tags.get('lit') == 'yes'))
    L = [r for r in joined(L) if math.dist(*r['p']) >= 250 and not (0 < r['w'] < 6)]
    for r in L:  # to the closest airfield
        m = Point((r['p'][0][0] + r['p'][1][0]) / 2, (r['p'][0][1] + r['p'][1][1]) / 2); home = min(A, key=lambda a: math.hypot(a['x'] - m.x, a['z'] - m.y), default=None)
        if home and math.hypot(home['x'] - m.x, home['z'] - m.y) < (4500 if home['size'] else 2500): home['runways'].append(r)
    by = {a['ident']: a for a in A}
    for q in rw:
        a = by.get(q['airport_ident'])
        if not a or q['closed'] == '1' or 'H' in q['le_ident']: continue
        name = q['le_ident'] + '/' + q['he_ident']; hard = q['surface'][:3].upper() in ('ASP', 'CON', 'PEM', 'BIT', 'PER'); conc = q['surface'][:3].upper() == 'CON'; full = all(q[k] for k in ('le_latitude_deg', 'le_longitude_deg', 'he_latitude_deg', 'he_longitude_deg'))
        p = [tuple(map(float, geo.fwd(float(q[e + '_longitude_deg']), float(q[e + '_latitude_deg'])))) for e in ('le', 'he')] if full else None; same = [r for r in a['runways'] if r['ref'] in (name, '/'.join(reversed(name.split('/')))) or (p and off(bearing(*p) % 180 * 2, bearing(*r['p']) % 180 * 2) < 8 and LineString(r['p']).distance(Point((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2)) < 90)]
        if not same and p and math.dist(*p) >= 250: same = [dict(p=p, w=0, ref=name, hard=hard, conc=conc, lit=False)]; a['runways'] += same
        for r in same[:1]: r['ref'] = r['ref'] or name; r['w'] = r['w'] or num(q['width_ft']) * .3048; r['lit'] = r['lit'] or q['lighted'] == '1'; r['disp'] = {q[e + '_ident']: num(q[e + '_displaced_threshold_ft']) * .3048 for e in ('le', 'he')}; r['hard'] = r['hard'] or hard; r['conc'] = r['conc'] or conc
    for g, n in zip(areas, names):  # the name on the spot, if the map knows it: "Flughafen Muenchen" instead of "Munich Airport"
        if not n or len(n) > 48: continue
        c = [a for a in A if g.contains(Point(a['x'], a['z']))]
        if len(c) == 1: c[0]['name'] = n
    out = []
    for a in A:
        rs = []
        for r in a['runways']:
            p, q = r['p']; h = bearing(p, q); true = (h + geo.turn(a['lon'])) % 360; n = [s for s in r['ref'].upper().split('/') if re.fullmatch(r'\d{1,2}[LRCG]?', s)]
            if len(n) != 2: k = round(true / 10) % 36 or 36; n = [f'{k:02d}', f'{(k + 17) % 36 + 1:02d}']
            if off(int(re.match(r'\d+', n[0])[0]) * 10, true) > 90: p, q = q, p  # the first name belongs to the first end
            ln = math.dist(p, q); lon, lat = geo.inv(*(np.array([p[i] + (q[i] - p[i]) * np.linspace(.02, .98, 60) for i in (0, 1)]))); s = np.linspace(.02, .98, 60); y = raster.heights(cache, np.atleast_2d(lon), np.atleast_2d(lat))[0]
            if y.max() <= 0: continue
            w = np.ones(60)
            for _ in range(8): c = np.polyfit(s, y, 1, w=w); w = 1 / np.maximum(np.abs(np.polyval(c, s) - y), .4) ** .5
            wi = r['w'] if 6 <= r['w'] <= 90 else 45 if a['size'] == 2 else 30 if r['hard'] and ln > 1200 else 18 if r['hard'] else 30; di = r.get('disp', {})
            rs.append(dict(n=n, p=[p, q], w=wi, e=[float(c[1]), float(c[0] + c[1])], surf=2 if r['conc'] else 1 if r['hard'] else 0, lit=bool(r['lit'] or (a['size'] and r['hard'])), ils=bool(a['size'] and r['hard'] and ln > 1700), disp=[di.get(n[0], 0.), di.get(n[1], 0.)], len=ln))
        if not rs: continue
        rs.sort(key=lambda r: (r['surf'] == 0, -r['len'])); keep = []
        for r in rs:  # the same strip twice (two sources, or a strip for gliders on the runway): the first counts
            if all(LineString(r['p']).intersection(LineString(k['p']).buffer(max(k['w'], r['w']) * .5)).length < .5 * r['len'] for k in keep): keep.append(r)
        a['runways'] = keep; a['elev'] = sum(keep[0]['e']) / 2; out.append(a)
    out.sort(key=lambda a: (-a['size'], a['name'])); log(f"airports: {len(out)} with {sum(len(a['runways']) for a in out)} runways, {len(A) - len(out)} without a usable runway"); return out, areas, items
def text(ap):
    o = []
    for a in ap:
        t = a.get('tower', (a['x'], a['z'])); o.append('A\t%s\t%s\t%.1f\t%.1f\t%.2f\t%d\t%.1f\t%.1f' % (a['id'], a['name'].replace('\t', ' '), a['x'], a['z'], a['elev'], a['size'], *t))
        for r in a['runways']: (x0, z0), (x1, z1) = r['p']; o.append('R\t%s\t%s\t%.2f\t%.2f\t%.2f\t%.2f\t%.1f\t%.2f\t%.2f\t%d\t%d\t%.0f\t%.0f' % (*r['n'], x0, z0, x1, z1, r['w'], *r['e'], r['surf'], r['lit'] + 2 * r['ils'], *r['disp']))
    return '\n'.join(o) + '\n'
