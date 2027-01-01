#!/usr/bin/env python3
# Builds the real world for the multiplayer server from open data (see sources.py) and writes it into one file.
#   pip install numpy scipy rasterio pyarrow "shapely>=2.1"
#   python3 build_map.py muenchen            Munich to the Alps, for trying out
#   python3 build_map.py deutschland         all of Germany
#   python3 build_map.py --box 6.8 50.6 7.6 51.4 --name rheinland      any part of Germany and what is close to it
# Options: --cache <folder> (downloads, default ./cache), --out <folder> (default .), --jobs <processes>, --preview <png>
# The result is <name>.karte; start the server with: node server.js --map <name>.karte
import argparse, gzip, hashlib, json, math, multiprocessing as mp, os, struct, sys, time, zlib
import numpy as np, pyarrow as pa, pyarrow.compute as pc, shapely
import airports, geo, ground, raster, sources as S, structures, vector
from raster import CELL, FCELL, FTILE, NT, OCELL, Q, TILE

REGIONS = {'muenchen': ('München und Alpen', (10.85, 47.42, 12.55, 48.52)), 'deutschland': ('Deutschland', (5.85, 47.25, 15.05, 55.10))}
MARGIN = 215e3  # this much is shown around the region, coarse
VERSION = 1

# ---------------------------------------------------------------- how numbers are stored: difference to what the neighbours suggest, small bytes first, then deflate
def packed(h, q=Q):
    a = np.round(h * q).astype(np.int32) + 4096; p = np.zeros_like(a); p[1:, 1:] = a[:-1, 1:] + a[1:, :-1] - a[:-1, :-1]; p[0, 1:] = a[0, :-1]; p[1:, 0] = a[:-1, 0]; d = a - p; z = ((d << 1) ^ (d >> 31)).astype(np.uint16)
    return (z & 255).astype(np.uint8).tobytes() + (z >> 8).astype(np.uint8).tobytes()
def nibbles(sh): v = [np.round(a * 15).clip(0, 15).astype(np.uint8) for a in sh]; return b''.join((v[i] | v[i + 1] << 4).tobytes() for i in (0, 2, 4))  # forest, fields | houses, bare | water, roads
def tile(h, sh, q=Q): return zlib.compress(packed(h, q) + nibbles(sh), 9)

class Pack:  # magic, place of the index, tiles one after the other, index as compressed JSON
    def __init__(s, path): s.path = path; s.f = open(path + '.neu', 'wb'); s.f.write(b'FLUGKARTE1\n' + bytes(13)); s.at = 24; s.i = {}; s.sha = hashlib.sha256()
    def add(s, key, d): s.f.write(d); s.i[key] = [s.at, len(d)]; s.at += len(d); s.sha.update(key.encode() + d)
    def close(s, meta): d = gzip.compress(json.dumps({**meta, 'id': s.sha.hexdigest()[:16], 'tiles': s.i}, separators=(',', ':'), ensure_ascii=False).encode(), 9); s.f.write(d); s.f.seek(11); s.f.write(struct.pack('<QI', s.at, len(d))); s.f.close(); os.replace(s.path + '.neu', s.path)

# ---------------------------------------------------------------- shapes from Overture
flat = lambda g: shapely.transform(g, lambda c: np.column_stack(geo.fwd(c[:, 0], c[:, 1])))
WIDTH = {'motorway': 6.2, 'trunk': 5, 'primary': 4.4, 'secondary': 3.9, 'tertiary': 3.4}  # half of it, metres
def has_tunnel(flags): return any('is_tunnel' in (f['values'] or []) and not f['between'] for f in flags or [])
def shapes(ov, bb):
    t = ov.read('water', bb, lambda t: t.filter(pc.and_(pc.is_in(t['subtype'], pa.array(['water', 'river', 'canal', 'lake', 'reservoir', 'pond', 'ocean'])), pc.invert(pc.is_in(t['class'], pa.array(['ditch', 'drain', 'wastewater', 'stream']))))))
    water = []; lakes = []
    if t:
        for g, cl, dry in zip(flat(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))), t['class'].to_pylist(), t['is_intermittent'].to_pylist()):
            if dry or cl == 'ocean': continue
            if g.geom_type in ('LineString', 'MultiLineString'):
                if cl in ('river', 'canal'): water.append(g.buffer(4 if cl == 'canal' else 5, cap_style='flat'))
            elif g.geom_type in ('Polygon', 'MultiPolygon') and g.area > 600:
                water.append(g)
                if cl not in ('river', 'canal') and g.area > 5000: lakes += list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    t = ov.read('segment', bb, lambda t: t.filter(pc.is_in(t['class'], pa.array(list(WIDTH)))))
    roads = [g.buffer(WIDTH[c], cap_style='flat', quad_segs=2) for g, c, f in zip(flat(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))), t['class'].to_pylist(), t['road_flags'].to_pylist()) if not has_tunnel(f)] if t else []
    return water, lakes, roads
def level(cache, g):  # height of a lake: the middle one of the heights inside, the same for every block it lies in
    b = g.bounds; n = 14; x, z = np.meshgrid(np.linspace(b[0], b[2], n + 2)[1:-1], np.linspace(b[1], b[3], n + 2)[1:-1]); m = shapely.contains_xy(g, x, z)
    if not m.any(): c = g.representative_point(); x, z = np.array([[c.x]]), np.array([[c.y]])
    else: x, z = np.atleast_2d(x[m]), np.atleast_2d(z[m])
    return float(np.median(raster.heights(cache, *geo.inv(x, z))))

def box_deg(x0, z0, x1, z1, m=0): lo, la = geo.inv(np.array([x0 - m, x1 + m, x0 - m, x1 + m, (x0 + x1) / 2, (x0 + x1) / 2]), np.array([z0 - m, z0 - m, z1 + m, z1 + m, z0 - m, z1 + m])); return float(lo.min()), float(la.min()), float(lo.max()), float(la.max())
def block(job):
    cache, rel, bx, bz, nb, want, strips, pavement, gates = job; bb = box_deg(bx * TILE, bz * TILE, (bx + nb) * TILE, (bz + nb) * TILE, 3400); ov = S.Overture(cache, rel, lambda *a: 0)
    water, lakes, roads = shapes(ov, bb); h, sh, info, (wide_, ox, oz) = raster.near(cache, bx, bz, nb, water, [(g, level(cache, g)) for g in lakes], roads, strips); o = []
    for j in range(nb):
        for i in range(nb):
            if (bx + i, bz + j) not in want: continue
            s = np.s_[j * NT:(j + 1) * NT, i * NT:(i + 1) * NT]; o.append((f'n_{bx + i}_{bz + j}', tile(h[s], [a[s] for a in sh])))
    from scipy import ndimage as nd
    height = lambda x, z: nd.map_coordinates(wide_, [(np.asarray(z) - oz) / CELL, (np.asarray(x) - ox) / CELL], order=1, mode='nearest'); M = 1200; built = structures.build(ov, box_deg(bx * TILE - M, bz * TILE - M, (bx + nb) * TILE + M, (bz + nb) * TILE + M), height)
    for (x, z), (d, e) in vector.tiles(ov, bb, [(2 * (bx + i) + u, 2 * (bz + j) + v) for j in range(nb) for i in range(nb) if (bx + i, bz + j) in want for v in (0, 1) for u in (0, 1)], pavement, built, strips, gates).items(): o += [(f'v_{x}_{z}', d)] + ([(f'x_{x}_{z}', e)] if e else [])
    return o, info, (bx, bz, h[::16, ::16].astype('f4'), [a[::16, ::16] for a in sh])

def main():
    p = argparse.ArgumentParser(); p.add_argument('region', nargs='?'); p.add_argument('--box', nargs=4, type=float); p.add_argument('--name'); p.add_argument('--cache', default='cache'); p.add_argument('--out', default='.'); p.add_argument('--jobs', type=int, default=max(1, min(mp.cpu_count(), 8))); p.add_argument('--release'); p.add_argument('--preview'); a = p.parse_args(); t0 = time.time()
    if a.box: key, title, bb = a.name or 'karte', a.name or 'Karte', tuple(a.box)
    elif a.region in REGIONS: key = a.region; title, bb = REGIONS[key]
    else: sys.exit('Region: ' + ', '.join(REGIONS) + ', or --box west south east north --name <name>')
    log = lambda *q: print(f'[{time.time() - t0:5.0f} s]', *q, flush=True); lo = np.linspace(bb[0], bb[2], 40); la = np.linspace(bb[1], bb[3], 40); X, Z = geo.fwd(*np.meshgrid(lo, la))
    x0, x1, z0, z1 = (int(np.floor(v / TILE)) for v in (X.min(), X.max(), Z.min(), Z.max())); ij = [(i, j) for j in range(z0, z1 + 1) for i in range(x0, x1 + 1)]
    if key == 'deutschland': edge = border(a.cache, log); ij = [q for q in ij if edge.intersects(shapely.box(q[0] * TILE, q[1] * TILE, (q[0] + 1) * TILE, (q[1] + 1) * TILE))]
    want = set(ij); log(f'{title}: {len(want)} tiles of {TILE / 1000:g} km'); ov = S.Overture(a.cache, a.release, log); nb = 4; wide = box_deg((x0 - x0 % nb) * TILE, (z0 - z0 % nb) * TILE, (x1 - x1 % nb + nb) * TILE, (z1 - z1 % nb + nb) * TILE, 4000)  # the blocks that are worked on reach a little further
    for t in ('infra', 'water', 'segment', 'building'): ov.fetch(t, wide)
    deg = [box_deg(i * TILE, j * TILE, (i + 1) * TILE, (j + 1) * TILE, 3600) for i, j in want]; one = lambda s: sorted({(la, lo) for b in deg for la in range(int(math.floor(b[1] / s)) * s, int(math.floor(b[3])) + 1, s) for lo in range(int(math.floor(b[0] / s)) * s, int(math.floor(b[2])) + 1, s)})
    S.fetch_all(a.cache, 'dem', one(1), log); S.fetch_all(a.cache, 'wc', one(3), log); log('everything is here')
    ap, areas, items = airports.build(a.cache, ov, wide, log); taxi = vector.taxiways(items, ap); gates = [g for g in (flat(shapely.from_wkb(r['geometry'])) for r in items if r['class'] == 'airport_gate') if g.geom_type == 'Point']; ap = [q for q in ap if (math.floor(q['x'] / TILE), math.floor(q['z'] / TILE)) in want]; strips = [(g if g.area < 4e7 else None) for g in areas]; strips = [g for g in strips if g] + [shapely.LineString(r['p']).buffer(r['w'] / 2 + 60) for q in ap for r in q['runways']]
    land = ground.build(ap, items, ov, log); os.makedirs(a.out, exist_ok=True); pk = Pack(os.path.join(a.out, key + '.karte')); jobs = [(a.cache, ov.rel, i, j, nb, want, [g for g in strips if g.intersects(shapely.box(i * TILE - 4000, j * TILE - 4000, (i + nb) * TILE + 4000, (j + nb) * TILE + 4000))], [q for q in taxi if q[0].intersects(shapely.box(i * TILE - 100, j * TILE - 100, (i + nb) * TILE + 100, (j + nb) * TILE + 100))], [q for q in gates if i * TILE - 300 < q.x < (i + nb) * TILE + 300 and j * TILE - 300 < q.y < (j + nb) * TILE + 300]) for j in range(z0 - z0 % nb, z1 + 1, nb) for i in range(x0 - x0 % nb, x1 + 1, nb) if any((i + u, j + v) in want for u in range(nb) for v in range(nb))]
    jobs = [(q[0], q[1], q[2], q[3], q[4], {w for w in want if 0 <= w[0] - q[2] < nb and 0 <= w[1] - q[3] < nb}, q[6], q[7], q[8]) for q in jobs]; small = []; n = 0
    with mp.get_context('spawn').Pool(a.jobs, maxtasksperchild=8) as pool:
        for out, info, s in pool.imap_unordered(block, jobs):
            for k, d in out: pk.add(k, d)
            small.append(s); n += 1; log(f'block {n} of {len(jobs)}: trees {info[0]:.1f} m, houses {info[1]:.1f} m taken off, {pk.at / 1e6:.0f} MB so far')
    # far tiles and overview. Where near tiles exist the far ones follow them, so nothing jumps between the two
    fx = range(math.floor((x0 * TILE - MARGIN) / FTILE), math.floor(((x1 + 1) * TILE + MARGIN) / FTILE) + 1); fz = range(math.floor((z0 * TILE - MARGIN) / FTILE), math.floor(((z1 + 1) * TILE + MARGIN) / FTILE) + 1); near = {(w[0] * TILE // FTILE, w[1] * TILE // FTILE) for w in want}
    reach = {(i, j) for i in fx for j in fz if any(abs(i - u) <= 2 and abs(j - v) <= 2 for u, v in near)}; log(f'{len(reach)} far tiles')
    fh = np.zeros((len(fz) * NT // 4, len(fx) * NT // 4), 'f4'); fs = np.zeros((6,) + fh.shape, 'f4'); fs[4] = 1; m = FTILE // OCELL
    with mp.get_context('spawn').Pool(a.jobs) as pool:
        for i, j, h, sh in pool.imap_unordered(far, [(a.cache, i, j, (i, j) in reach) for j in fz for i in fx]):
            u, v = (i - fx[0]) * FTILE, (j - fz[0]) * FTILE; full = h.shape[0] == NT; c = FCELL if full else OCELL
            for bx, bz, bh, bs in small:  # paste the near blocks, 320 m apart, enlarged
                ax, az = bx * TILE - i * FTILE, bz * TILE - j * FTILE
                if ax >= FTILE or az >= FTILE or ax + nb * TILE <= 0 or az + nb * TILE <= 0: continue
                paste(h, sh, bx, bz, bh, bs, i, j, c, want)
            if full: pk.add(f'f_{i}_{j}', tile(h, sh, 2)); h, sh = h[::4, ::4], [q[::4, ::4] for q in sh]
            s = np.s_[v // OCELL:v // OCELL + m, u // OCELL:u // OCELL + m]; fh[s] = h
            for k in range(6): fs[k][s] = sh[k]
    pk.add('o', zlib.compress(struct.pack('<iiii', fx[0] * FTILE, fz[0] * FTILE, fh.shape[1], fh.shape[0]) + packed(fh, .5) + nibbles(fs), 9)); log(f'overview: {fh.shape[1]} x {fh.shape[0]}, {pk.i["o"][1] / 1e6:.2f} MB')
    pk.add('ground', zlib.compress(land.encode(), 9)); pk.add('airports', zlib.compress(airports.text(ap).encode(), 9))
    pk.close(dict(format=VERSION, key=key, name=title, credits=S.CREDITS, box=[x0 * TILE, z0 * TILE, (x1 + 1) * TILE, (z1 + 1) * TILE], overture=ov.rel, built=time.strftime('%Y-%m-%d'))); log(f'{pk.path}: {os.path.getsize(pk.path) / 1e6:.1f} MB, {len(pk.i)} tiles')
    if a.preview: preview(a.preview, fh, fs)
def far(job):
    cache, i, j, full = job; n, c = (NT, FCELL) if full else (FTILE // OCELL, OCELL); h, sh = raster.wide(cache, i * FTILE, j * FTILE, n, n, c, 4, 16); return i, j, h, sh
def paste(h, sh, bx, bz, bh, bs, i, j, c, want):
    n = h.shape[0]; x = i * FTILE + np.arange(n) * c; z = j * FTILE + np.arange(n) * c; tx, tz = np.floor(x / TILE).astype(int), np.floor(z / TILE).astype(int); nb = bh.shape[0] * 16 // NT
    ok = np.array([[(p, q) in want and 0 <= p - bx < nb and 0 <= q - bz < nb for p in range(tx[0], tx[-1] + 1)] for q in range(tz[0], tz[-1] + 1)]); m = ok[(tz - tz[0])[:, None], (tx - tx[0])[None, :]]
    if not m.any(): return
    from scipy import ndimage as nd
    Z, X = np.nonzero(m); u, v = (x[X] - bx * TILE) / 320, (z[Z] - bz * TILE) / 320; h[m] = nd.map_coordinates(bh, [v, u], order=1, mode='nearest')
    for k in range(6): sh[k][m] = nd.map_coordinates(bs[k], [v, u], order=1, mode='nearest')
def border(cache, log):  # Germany with 12 km around it, from Overture's divisions
    import io, pyarrow.parquet as pq, re
    f = os.path.join(cache, 'deutschland.wkb')
    if not os.path.exists(f):
        ov = S.Overture(cache); p = f'release/{ov.rel}/theme=divisions/type=division_area/'; t = S.get(S.OV + '?list-type=2&prefix=' + p).decode(); best = None
        for k, n in zip(re.findall(r'<Key>([^<]+)', t), map(int, re.findall(r'<Size>(\d+)', t))):
            q = pq.ParquetFile(S.Remote(k, n)); md = q.metadata; at = {md.row_group(0).column(i).path_in_schema: i for i in range(md.num_columns)}
            for g in range(md.num_row_groups):
                st = lambda c: md.row_group(g).column(at[c]).statistics  # nearly all parts can be left out without reading them
                if st('country') and not st('country').min <= 'DE' <= st('country').max or st('bbox.xmax') and (st('bbox.xmax').max < 15 or st('bbox.xmin').min > 6 or st('bbox.ymax').max < 54.9 or st('bbox.ymin').min > 47.4): continue
                c = q.read_row_group(g, columns=['subtype', 'country', 'class']); m = [r['subtype'] == 'country' and r['country'] == 'DE' for r in c.to_pylist()]
                if not any(m): continue
                for w in q.read_row_group(g, columns=['geometry'])['geometry'].filter(pa.array(m)).to_pylist():
                    s = shapely.from_wkb(w); best = s if best is None or s.area > best.area else best
        S.store(f, shapely.to_wkb(best)); log('border of Germany fetched')
    return shapely.simplify(flat(shapely.from_wkb(open(f, 'rb').read())), 300).buffer(12000)
def preview(path, h, s):
    import rasterio
    gy, gx = np.gradient(h, OCELL); l = np.clip(.75 + 2.2 * (gx + gy), .25, 1.3)[..., None]; c = np.array([150, 175, 110.]) * np.ones(h.shape + (3,))
    for k, col in ((1, (205, 195, 130)), (0, (60, 100, 55)), (3, (190, 185, 180)), (2, (190, 110, 100)), (4, (70, 120, 170))): w = s[k][..., None]; c = c * (1 - w) + np.array(col) * w
    c = np.where(s[4][..., None] > .5, c, c * l).clip(0, 255).astype('u1')
    with rasterio.open(path, 'w', driver='PNG', width=h.shape[1], height=h.shape[0], count=3, dtype='uint8') as d: d.write(c.transpose(2, 0, 1))
if __name__ == '__main__': main()
