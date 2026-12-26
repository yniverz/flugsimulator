# Makes the keys of the flight computer and the route buttons of the autopilot panel in the plane files clickable: reads where a button is painted and adds "hot" lines and lamps for it. Ran once, changes nothing when run again.
import re, sys, shlex
def num(v): s = f'{v:.5f}'.rstrip('0').rstrip('.'); return re.sub(r'^(-?)0\.', r'\1.', s) or '0'
def patch(path, keys, rows, lamps, renames=(), names=None):
    L = open(path, encoding='utf8').read().split('\n'); eye = next(l for l in L if l.startswith('eye ')).split()[1:4]; eye = [float(v) for v in eye]; plates = {}; cur = None; hots = []; row = {}
    for i, l in enumerate(L):
        w = shlex.split(l) if l.startswith(('plate ', 'button ')) else None
        if not w: continue
        if w[0] == 'plate':
            if len(w) > 4:
                o, u, d = ([float(v) for v in w[k:k + 3]] for k in (2, 5, 8)); n = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]; s = sum(v * v for v in n) ** .5; n = [v / s for v in n]
                if sum((e - a) * b for e, a, b in zip(eye, o, n)) < 0: n = [-v for v in n]
                plates[w[1]] = (o, u, d, n)
            cur = plates[w[1]]; continue
        x, y, z, a, b = float(w[1]), float(w[2]), float(w[5]), w[6], w[7]; o, u, d, n = cur; at = [o[k] + u[k] * x / 1000 + d[k] * y / 1000 + n[k] * z / 1000 for k in range(3)]; size = min(float(w[3]), float(w[4])) / 1000; ident = keys.get((a, b)) or keys.get(a)
        if a == 'VNAV': ident = 'vnav' if float(w[4]) > 12 else 'mcPERF'; lamps = {**lamps, 'VNAV': 'mVNAV'} if ident == 'vnav' else {k: v for k, v in lamps.items() if k != 'VNAV'} # on the autopilot panel, on the computer
        if a == '-' and rows and float(w[3]) in rows[0]:
            g = (cur[0][0], round(y, 1)); side = row.setdefault((id(cur), round(y, 1)), []); side.append((x, at, size))
        if ident: hots.append((ident, at, max(size * .62, .0045)))
        if (a, b) in lamps or a in lamps:
            lid = lamps.get((a, b)) or lamps[a]
            if not w[9] and '""' in l: # the fourth text of the line names the lamp
                parts = re.findall(r'"[^"]*"|\S+', l); parts[9] = f'"{lid}"'; L[i] = ' '.join(parts)
    ys = sorted({k[1] for k in row}); groups = {}
    for (c, y), v in row.items(): groups.setdefault(c, []).append((y, sorted(v, key=lambda q: q[0])))
    for v in groups.values():
        v.sort(key=lambda q: q[0]); step = None
        # two units side by side: left key, right key, left key, right key; a third one stands below them
        blocks = [v[k:k + 6] for k in range(0, len(v), 6)]
        for b in blocks:
            for r, (y, keys_) in enumerate(b):
                for q, (x, at, size) in enumerate(keys_): hots.append((('mcL' if q % 2 == 0 else 'mcR') + str(r), at, size * .8))
    text = '\n'.join(L)
    for a, b in renames:
        if a in text: text = text.replace(a, b, 1)
        elif b not in text: sys.exit(f'{path}: {a} is missing')
    new = [f'hot {i} {" ".join(num(v) for v in at)} {num(r)}' for i, at, r in hots]; new = [q for q in new if q not in text]; cells = [f'lampcell {n} {x} {y}' for n, (x, y) in (names or {}).items() if f'lampcell {n} ' not in text]
    if cells: k = text.index('lampcell '); text = text[:k] + '\n'.join(cells) + '\n' + text[k:]
    if new: k = text.rindex('\nhot ') + 1; k = text.index('\n', k) + 1; text = text[:k] + '\n'.join(new) + '\n' + text[k:]
    open(path, 'w', encoding='utf8').write(text); print(path, len(new), 'places,', len(cells), 'lamps')
d = sys.argv[1] + '/'
patch(d + 'a320.flugzeug', {('F-PLN', ''): 'mcFPLN', 'DIR': 'mcDIR', 'PROG': 'mcPROG', 'PERF': 'mcPERF', '↑': 'mcUP', '↓': 'mcDN', ('INIT', ''): 'mcINIT', ('AIR', 'PORT'): 'mcARR'}, ((8.0,),), {})
patch(d + 'b748.flugzeug', {'LEGS': 'mcFPLN', 'RTE': 'mcFPLN', 'PROG': 'mcPROG', ('INIT', 'REF'): 'mcINIT', ('DEP', 'ARR'): 'mcARR', ('PREV', 'PAGE'): 'mcUP', ('NEXT', 'PAGE'): 'mcDN', 'EXEC': 'mcEXEC', 'LNAV': 'lnav', 'FLCH': 'flch', 'WPT': 'ndWPT', 'STA': 'ndSTA'}, ((10.0,),), {'LNAV': 'mLNAV', 'FLCH': 'mFLCH', 'WPT': 'ndWPT', 'STA': 'ndSTA'},
      [('hot kHdg -.033 3.66899', 'hot hdgsel -.033 3.66899'), ('hot kHdg -.033 3.63633', 'hot hdghold -.033 3.63633')], {'mLNAV': (1920, 896), 'mVNAV': (1984, 896), 'mFLCH': (768, 928), 'ndWPT': (832, 928), 'ndSTA': (896, 928)})
p = d + 'c172.flugzeug'; t = open(p, encoding='utf8').read(); q = 'hot apnav .0971 .1042 -.78663 .018\nhot kAlt .1758 .1042 -.78663 .018\n'
if q not in t: k = t.index('\n', t.index('hot ap ')) + 1; open(p, 'w', encoding='utf8').write(t[:k] + q + t[k:]); print(p)
