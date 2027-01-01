# Heights and land cover on the grid of the game: 20 m near the plane, 160 m further away, 640 m for the whole region and what lies around it.
import math, os
import numpy as np, rasterio
from rasterio import features
from scipy import ndimage as nd
import geo, sources as S

CELL, NT, TILE = 20, 512, 10240          # near tiles: 512 x 512 points, 20 m apart
FCELL, FTILE = 160, 81920                # far tiles: 512 x 512 points, 160 m apart
OCELL = 640                              # overview
TREE, SHRUB, GRASS, CROP, BUILT, BARE, SNOW, WATER, WET, MANG, MOSS = 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100
Q = 8                                    # heights are stored in steps of 1/8 m

def cells(lon, lat, step): return sorted({(int(a), int(b)) for a, b in zip((np.floor(lat / step) * step).astype(int).ravel()[::7].tolist() + (np.floor(lat[[0, 0, -1, -1], [0, -1, 0, -1]] / step) * step).astype(int).tolist(), (np.floor(lon / step) * step).astype(int).ravel()[::7].tolist() + (np.floor(lon[[0, 0, -1, -1], [0, -1, 0, -1]] / step) * step).astype(int).tolist())})
def heights(cache, lon, lat):  # bilinear, sea is 0
    h = np.zeros(lon.shape, 'f4')
    for la, lo in cells(lon, lat, 1):
        f = os.path.join(cache, 'dem', S.dem_name(la, lo)[0] + '.tif'); m = (np.floor(lat) == la) & (np.floor(lon) == lo)
        if not m.any() or not os.path.exists(f): continue
        with rasterio.open(f) as d:
            u, v = (lon[m] - lo) * d.width, (la + 1 - lat[m]) * d.height; i0, i1, j0, j1 = int(u.min()), min(int(u.max()) + 2, d.width), int(v.min()), min(int(v.max()) + 2, d.height)
            a = d.read(1, window=rasterio.windows.Window(i0, j0, i1 - i0, j1 - j0)); h[m] = nd.map_coordinates(a, [v - j0, u - i0], order=1, mode='nearest')
    return h
def cover(cache, lon, lat):  # nearest class; nothing there: water
    c = np.full(lon.shape, WATER, 'u1')
    for la, lo in cells(lon, lat, 3):
        f = os.path.join(cache, 'wc', S.wc_name(la, lo)[0] + '.tif'); m = (np.floor(lat / 3) * 3 == la) & (np.floor(lon / 3) * 3 == lo)
        if not m.any() or not os.path.exists(f): continue
        with rasterio.open(f) as d:
            u, v = ((lon[m] - lo) / 3 * d.width).astype(int).clip(0, d.width - 1), ((la + 3 - lat[m]) / 3 * d.height).astype(int).clip(0, d.height - 1); i0, j0 = int(u.min()), int(v.min())
            a = d.read(1, window=rasterio.windows.Window(i0, j0, int(u.max()) - i0 + 1, int(v.max()) - j0 + 1)); r = a[v - j0, u - i0]; r[r == 0] = WATER; c[m] = r
    return c
def draw(shapes, x0, z0, n, cell, sub):  # share of every grid cell that the shapes cover, sub x sub samples; the point k stands for the cell around k * cell
    if not shapes: return np.zeros((n, n), 'f4')
    s = cell / sub; a = features.rasterize(shapes, out_shape=(n * sub, n * sub), transform=rasterio.Affine(s, 0, x0 - cell / 2, 0, s, z0 - cell / 2), fill=0, default_value=1, dtype='u1'); return a.reshape(n, sub, n, sub).mean((1, 3), dtype='f4')

# The radar satellite sees the tops of the trees and roofs. How much they stand out is worked out from the data itself, region by region (least squares of the small-scale heights against the share of forest and houses), and taken off,
# because the game puts its own trees and houses on the ground.
def ground(h, forest, built, water):
    g = lambda a, s: nd.gaussian_filter(a, s, mode='nearest', truncate=3); step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); dense = step(.45, .8, g(forest, 5)); hi = lambda a: a - g(a, 9)
    V = [g(forest * dense, 1.1), g(forest * (1 - dense), 1.1), g(built, 1.1)]; H = [hi(v) for v in V]; q = hi(h); steep = np.hypot(*np.gradient(g(h, 8), CELL)); w = np.exp(-(steep / .15) ** 2); n = h.shape[0] // 8
    far = lambda a: g((w * a).reshape(n, 8, n, 8).mean((1, 3)), 15)  # mean over about 2.5 km, on a coarse copy
    M = np.empty((n, n, 3, 3)); r = np.empty((n, n, 3, 1)); prior = [15., 6., 4.]
    for i in range(3):
        for j in range(3): M[..., i, j] = far(H[i] * H[j]) + (4e-4 if i == j else 0)
        r[..., i, 0] = far(H[i] * q) + 4e-4 * prior[i]
    c = np.linalg.solve(M, r)[..., 0]; top = (28, 18, 14)
    for i in range(3): h = h - nd.zoom(c[..., i].clip(0, top[i]), 8, order=1, mode='nearest', grid_mode=True) * V[i]
    # on flat land whatever still stands out over less than about 300 m is no hill. Half a metre of noise would show as bumps in low sun
    steep = np.hypot(*np.gradient(g(h, 6), CELL)); s2 = g(h, 3.2); low = g(nd.grey_opening(s2, 15), 4); flat = 1 - step(.025, .07, steep); s1 = g(h, 1.3); k = step(.02, .08, steep); k2 = step(.10, .25, steep)
    out = s2 * (1 - k) + (s1 * (1 - k2) + h * k2) * k; return out * (1 - flat) + np.minimum(out, low + .4) * flat, c[..., 0], c[..., 2]

def grid(tx, tz, n, cell, pad):  # points of a block of tiles with a border
    x = (np.arange(-pad, n + pad)) * cell + tx; z = (np.arange(-pad, n + pad)) * cell + tz; X, Z = np.meshgrid(x, z); return x, z, X, Z
def near(cache, bx, bz, nb, water, lakes, roads, fields):  # block of nb x nb near tiles; shapes in metres of the map. Returns height and the six shares
    pad = 160; n = nb * NT; x, z, X, Z = grid(bx * TILE, bz * TILE, n, CELL, pad); lon, lat = geo.inv(X, Z); h = heights(cache, lon, lat)
    share = lambda cl: sum((c == k).astype('f4') for c in C for k in cl) / len(C); C = []
    for a, b in ((-5, -5), (5, -5), (-5, 5), (5, 5)): lo, la = geo.inv(X + a, Z + b); C.append(cover(cache, lo, la))
    f, cr, bu, ba, wa = share((TREE, MANG)), share((CROP,)), share((BUILT,)), share((BARE, SNOW, MOSS)), share((WATER,)); m = n + 2 * pad; wp = draw(water, x[0], z[0], m, CELL, 4)
    # WorldCover knows the sea and every larger lake, the drawn shapes also the rivers; a shape alone decides where there is one near
    w = np.maximum(wp, np.where(nd.maximum_filter(wp, 7) > 0, 0, np.where(nd.uniform_filter(wa, 5) > .8, wa, 0)))
    h, cf, cb = ground(h, f, bu, w); lv = np.zeros_like(h)
    for shape, y in lakes:
        q = features.rasterize([shape], out_shape=h.shape, transform=rasterio.Affine(CELL, 0, x[0] - CELL / 2, 0, CELL, z[0] - CELL / 2), all_touched=True, dtype='u1') if shape.bounds[0] < x[-1] and shape.bounds[2] > x[0] and shape.bounds[1] < z[-1] and shape.bounds[3] > z[0] else None
        if q is not None: lv[q > 0] = y
    h = np.where(lv > 0, np.where(w > .3, lv, np.maximum(h, lv + .2)), h); sea = nd.uniform_filter((h < 1).astype('f4') * w, 9) > .4; h = np.where(sea & (w > .5), 0, np.maximum(h, .8))
    for s in fields:  # airfields: evened out
        if s.bounds[0] > x[-1] or s.bounds[2] < x[0] or s.bounds[1] > z[-1] or s.bounds[3] < z[0]: continue
        k = nd.gaussian_filter(draw([s], x[0], z[0], m, CELL, 1), 3); h = h * (1 - k) + nd.gaussian_filter(h, 7) * k; f, bu = f * (1 - k), bu * (1 - .8 * k); cr = cr * (1 - k); ba = np.where(k > .5, 1 / 15, ba)  # a trace of bare ground marks the airfield: the game puts no single trees there
    r = draw(roads, x[0], z[0], m, CELL, 4); land = 1 - w; o = slice(pad, pad + n); return h[o, o], [a[o, o] for a in (f * land, cr * land, bu * land, ba * land, w, r)], (float(np.median(cf)), float(np.median(cb))), (h, x[0], z[0])
def wide(cache, x0, z0, nx, nz, cell, step_dem, step_wc):  # coarse heights and shares anywhere
    x = np.arange(nx) * cell + x0; z = np.arange(nz) * cell + z0; X, Z = np.meshgrid(x, z); lon, lat = geo.inv(X, Z); h = np.zeros(X.shape, 'f4'); sh = np.zeros((4,) + X.shape, 'f4'); wa = np.ones(X.shape, 'f4')
    for la in range(int(np.floor(lat.min())), int(np.floor(lat.max())) + 1):
        for lo in range(int(np.floor(lon.min())), int(np.floor(lon.max())) + 1):
            m = (np.floor(lat) == la) & (np.floor(lon) == lo)
            if not m.any(): continue
            a = S.coarse(cache, 'dem', (la, lo), step_dem)
            if a is None: continue
            u, v = (lon[m] - lo) * a.shape[1] - .5, (la + 1 - lat[m]) * a.shape[0] - .5; h[m] = nd.map_coordinates(nd.uniform_filter(a, max(1, round(cell / (30 * step_dem)))), [v, u], order=1, mode='nearest')
    d = cell / (10 * step_wc); k = max(1, round(d))
    for la in range(int(np.floor(lat.min() / 3)) * 3, int(np.floor(lat.max())) + 1, 3):
        for lo in range(int(np.floor(lon.min() / 3)) * 3, int(np.floor(lon.max())) + 1, 3):
            m = (np.floor(lat / 3) * 3 == la) & (np.floor(lon / 3) * 3 == lo)
            if not m.any(): continue
            a = S.coarse(cache, 'wc', (la, lo), step_wc)
            if a is None: continue
            v, u = ((la + 3 - lat[m]) / 3 * a.shape[0]).astype(int).clip(0, a.shape[0] - 1), ((lon[m] - lo) / 3 * a.shape[1]).astype(int).clip(0, a.shape[1] - 1)
            for i, cl in enumerate(((TREE, MANG), (CROP,), (BUILT,), (BARE, SNOW, MOSS))): sh[i][m] = nd.uniform_filter(np.isin(a, cl).astype('f4'), k)[v, u]
            wa[m] = nd.uniform_filter(np.isin(a, (WATER, 0)).astype('f4'), k)[v, u]
    return np.maximum(h, np.where(wa > .5, 0, .8)), [*sh, wa, np.zeros(X.shape, 'f4')]
