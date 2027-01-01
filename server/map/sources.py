# Where the map comes from, and how it is fetched. Everything is open data on public servers, nothing needs an account.
#   heights       Copernicus DEM GLO-30           (c) DLR e.V. 2010-2014, (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA
#   land cover    ESA WorldCover 2021 v200        CC BY 4.0
#   roads, buildings, water, airports             Overture Maps Foundation, contains OpenStreetMap data, ODbL
#   runways       OurAirports                     public domain
# Files are kept in the folder of the cache, so a second run and a larger region only fetch what is missing.
import concurrent.futures as cf, csv, io, json, math, os, re, threading, time, urllib.error, urllib.request
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, rasterio
from rasterio.windows import Window

OV = 'https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
DEM = 'https://copernicus-dem-30m.s3.amazonaws.com/'
WC = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/'
OA = 'https://raw.githubusercontent.com/davidmegginson/ourairports-data/main/'
CREDITS = 'Höhen: © DLR e.V. 2010-2014 und © Airbus Defence and Space GmbH 2014-2018, bereitgestellt durch COPERNICUS von EU und ESA. Landbedeckung: ESA WorldCover 2021, CC BY 4.0. Straßen, Gebäude, Gewässer: Overture Maps Foundation und © OpenStreetMap-Mitwirkende, ODbL. Pisten: OurAirports.'

def get(url, a=None, n=None, tries=6):  # whole file, or n bytes from a on; None: there is no such file
    for t in range(tries):
        try:
            r = urllib.request.Request(url, headers={'Range': f'bytes={a}-{a + n - 1}'} if n else {})
            with urllib.request.urlopen(r, timeout=90) as f: d = f.read()
            if n and len(d) != n: raise OSError('short answer')
            return d
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            err = e
        except OSError as e: err = e
        time.sleep(1.5 ** t)
    raise err

def store(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True); tmp = f'{path}.{os.getpid()}.{threading.get_ident()}'
    with open(tmp, 'wb') as f: f.write(data)
    os.replace(tmp, path)

# ---------------------------------------------------------------- Overture: parquet files on S3, only the parts that lie in the region
class Remote(io.RawIOBase):
    def __init__(s, key, size): s.key, s.n, s.p = key, size, 0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def read(s, n=-1):
        n = s.n - s.p if n < 0 else min(n, s.n - s.p)
        if n <= 0: return b''
        d = get(OV + s.key, s.p, n); s.p += len(d); return d

THEMES = {  # name -> folder, columns
    'building': ('theme=buildings/type=building/', ['height', 'num_floors', 'is_underground', 'subtype', 'class', 'roof_shape', 'geometry', 'bbox']),
    'segment': ('theme=transportation/type=segment/', ['subtype', 'class', 'road_flags', 'rail_flags', 'width_rules', 'level_rules', 'access_restrictions', 'geometry', 'bbox']),
    'infra': ('theme=base/type=infrastructure/', ['subtype', 'class', 'names', 'source_tags', 'surface', 'height', 'geometry', 'bbox']),
    'water': ('theme=base/type=water/', ['subtype', 'class', 'is_intermittent', 'geometry', 'bbox']),
}
def release():
    s = get(OV + '?list-type=2&prefix=release/&delimiter=/').decode(); return sorted(re.findall(r'<Prefix>release/([\d.-]+)/', s))[-1]

KEPT = {}  # lists of parts, long ones, read once
class Overture:
    def __init__(s, cache, rel=None, log=print):
        s.log = log; f = os.path.join(cache, 'overture.json')
        if not rel and os.path.exists(f): rel = json.load(open(f))['release']
        s.rel = rel or release(); store(f, json.dumps({'release': s.rel}).encode()); s.dir = os.path.join(cache, 'overture', s.rel)
    def index(s, theme):  # every row group with its box
        f = os.path.join(s.dir, theme + '.json')
        if f in KEPT: return KEPT[f]
        if os.path.exists(f): KEPT[f] = json.load(open(f)); return KEPT[f]
        p = f'release/{s.rel}/' + THEMES[theme][0]; t = get(OV + '?list-type=2&max-keys=1000&prefix=' + p).decode(); files = list(zip(re.findall(r'<Key>([^<]+)', t), map(int, re.findall(r'<Size>(\d+)', t))))
        def one(kv):
            m = pq.ParquetFile(Remote(*kv), pre_buffer=False).metadata; g0 = m.row_group(0); at = {g0.column(i).path_in_schema: i for i in range(g0.num_columns)}; o = []
            for g in range(m.num_row_groups):
                st = [m.row_group(g).column(at['bbox.' + c]).statistics for c in ('xmin', 'ymin', 'xmax', 'ymax')]; o.append([kv[0], kv[1], g, st[0].min, st[1].min, st[2].max, st[3].max])
            return o
        with cf.ThreadPoolExecutor(24) as ex: r = [q for l in ex.map(one, files) for q in l]
        store(f, json.dumps(r).encode()); return r
    def parts(s, theme, bb): return [q for q in s.index(theme) if q[3] <= bb[2] and q[5] >= bb[0] and q[4] <= bb[3] and q[6] >= bb[1]]
    def _file(s, theme, q): return os.path.join(s.dir, {'segment': 'segment2'}.get(theme, theme), f'{os.path.basename(q[0])[:10]}-{q[2]:03d}.parquet')
    def fetch(s, theme, bb):  # downloads what is missing
        todo = [q for q in s.parts(theme, bb) if not os.path.exists(s._file(theme, q))]; done = 0; t0 = time.time()
        def one(q):
            t = pq.ParquetFile(Remote(q[0], q[1]), pre_buffer=True).read_row_group(q[2], columns=THEMES[theme][1]); b = io.BytesIO(); pq.write_table(t, b, compression='zstd'); store(s._file(theme, q), b.getvalue())
        with cf.ThreadPoolExecutor(12) as ex:
            for _ in ex.map(one, todo):
                done += 1
                if done % 100 == 0: s.log(f'  {theme}: {done} of {len(todo)} parts, {time.time() - t0:.0f} s')
        if todo: s.log(f'{theme}: {len(todo)} parts fetched in {time.time() - t0:.0f} s')
    def read(s, theme, bb, keep=None):  # table of everything that touches the box
        o = []
        for q in s.parts(theme, bb):
            t = pq.read_table(s._file(theme, q)); b = t['bbox'].combine_chunks()
            xa, xb, ya, yb = (b.field(c).to_numpy(zero_copy_only=False) for c in ('xmin', 'xmax', 'ymin', 'ymax')); m = (xa <= bb[2]) & (xb >= bb[0]) & (ya <= bb[3]) & (yb >= bb[1])
            t = t.filter(pa.array(m)); o.append(keep(t) if keep else t)
        return pa.concat_tables(o, promote_options='permissive') if o else None

# ---------------------------------------------------------------- pictures: one file per degree (heights) or three degrees (land cover)
def dem_name(lat, lon): n = f"Copernicus_DSM_COG_10_{'N' if lat >= 0 else 'S'}{abs(lat):02d}_00_{'E' if lon >= 0 else 'W'}{abs(lon):03d}_00_DEM"; return n, f'{DEM}{n}/{n}.tif'
def wc_name(lat, lon): n = f"ESA_WorldCover_10m_2021_v200_{'N' if lat >= 0 else 'S'}{abs(lat):02d}{'E' if lon >= 0 else 'W'}{abs(lon):03d}_Map"; return n, f'{WC}{n}.tif'
def fetch_all(cache, kind, cells, log=print):
    name = dem_name if kind == 'dem' else wc_name; todo = []
    for c in cells:
        n, u = name(*c); f = os.path.join(cache, kind, n + '.tif')
        if not os.path.exists(f) and not os.path.exists(f + '.none'): todo.append((f, u))
    def one(q):
        d = get(q[1]); store(q[0] + ('' if d else '.none'), d or b'')
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(one, todo))
    if todo: log(f'{kind}: {len(todo)} files fetched')
def coarse(cache, kind, cell, step, log=print):  # one picture made smaller by step, read directly from the overviews inside the file; for the surroundings. None: sea
    name = dem_name if kind == 'dem' else wc_name; n, u = name(*cell); f = os.path.join(cache, f'{kind}{step}', n + '.npy')
    if os.path.exists(f): a = np.load(f); return a if a.size else None
    full = os.path.join(cache, kind, n + '.tif'); a = np.zeros((0, 0), 'f4')
    for t in range(5):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif', GDAL_HTTP_MAX_RETRY=4), rasterio.open(full if os.path.exists(full) else '/vsicurl/' + u) as d:
                a = d.read(1, out_shape=(d.height // step, d.width // step), resampling=rasterio.enums.Resampling.average if kind == 'dem' else rasterio.enums.Resampling.nearest)
            break
        except rasterio.errors.RasterioIOError as e:
            if get(u, 0, 16) is None: break  # there is no such file: only sea
            if t == 4: raise
            time.sleep(1 + t)
    b = io.BytesIO(); np.save(b, a); store(f, b.getvalue()); return a if a.size else None

def ourairports(cache):
    o = []
    for n in ('airports.csv', 'runways.csv'):
        f = os.path.join(cache, n)
        if not os.path.exists(f): store(f, get(OA + n))
        o.append(list(csv.DictReader(open(f, encoding='utf8'))))
    return o
