# Writes ../navaids.txt: radio beacons (VOR, DME, NDB, TACAN) in and around Germany from OurAirports (public domain), one line each: identifier, name, kind, kHz, longitude, latitude.
# Only needed when the list should become newer: python3 map/navaids.py [navaids.csv]. The server turns the places into metres on its map and sends them to the games.
import csv, io, sys, urllib.request
URL = 'https://raw.githubusercontent.com/davidmegginson/ourairports-data/main/navaids.csv'; BOX = (4.5, 46.3, 16.5, 56.0)
text = open(sys.argv[1], encoding='utf8').read() if len(sys.argv) > 1 else urllib.request.urlopen(URL).read().decode('utf8'); L = []
for q in csv.DictReader(io.StringIO(text)):
    try: lon, lat, khz = float(q['longitude_deg']), float(q['latitude_deg']), int(q['frequency_khz'] or 0)
    except ValueError: continue
    kind = {'VOR': 'VOR', 'VOR-DME': 'VOR-DME', 'VORTAC': 'VOR-DME', 'DME': 'DME', 'NDB': 'NDB', 'NDB-DME': 'NDB', 'TACAN': 'TACAN'}.get(q['type']); ident = ''.join(c for c in q['ident'].upper() if c.isascii() and c.isalnum())
    if not kind or not 1 <= len(ident) <= 5 or not (BOX[0] < lon < BOX[2] and BOX[1] < lat < BOX[3]): continue
    L.append([ident, ' '.join(q['name'].split())[:40], kind, khz, lon, lat])
out = []
for q in sorted(L, key=lambda q: (q[0], {'VOR-DME': 0, 'VOR': 1, 'TACAN': 2, 'DME': 3, 'NDB': 4}[q[2]])): # a VOR and a DME at the same place are one beacon
    twin = next((o for o in out if o[0] == q[0] and abs(o[4] - q[4]) < .02 and abs(o[5] - q[5]) < .013), None)
    if twin and {twin[2], q[2]} <= {'VOR', 'DME', 'VOR-DME'}: twin[2] = 'VOR-DME'; continue
    if not twin or twin[2] != q[2]: out.append(q)
open(__file__.rsplit('/', 2)[0] + '/navaids.txt' if '/' in __file__ else '../navaids.txt', 'w', encoding='utf8').write(''.join(f'{i}\t{n}\t{k}\t{f}\t{x:.5f}\t{y:.5f}\n' for i, n, k, f, x, y in out)); print(len(out), 'beacons')
