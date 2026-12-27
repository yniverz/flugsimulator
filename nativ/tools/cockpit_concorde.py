# Cockpit of the Concorde, read by shape_concorde.py. Round gauges come from the list g ([gauges], one picture that several panels show parts of), everything else is written on plates in millimetres (see FORMAT.md, [cockpit])
BG, INKW, LINE = '#4a4d4b', '#e8ebe6', '#8b918e'
X3 = (1, 0, 0)
class Pl: # plate with lettering, knobs and switches
    n = 0
    def __init__(s, o, u, d, W_, H_, ax, ay, sc): s.o, s.u, s.d, s.sc = o, norm(u), norm(d), sc; s.n_ = norm(cross(s.d, s.u)); s.i = Pl.n; Pl.n += 1; w('plate %d %s %s %s %s %s 0' % (s.i, nums(*o), ' '.join('%.7f' % v for v in s.u + s.d), nums(W_, H_), nums(ax, ay), f(sc)))
    def use(s): w('plate %d' % s.i); return s
    def at(s, x, y, z=0): return add(add(add(s.o, mul(s.u, x / 1000)), mul(s.d, y / 1000)), mul(s.n_, z / 1000))
    def text(s, t, x, y, h=3, c=INKW, al=0): w('text "%s" %s %s %d .165' % (t, nums(x, y, h), c, al)); return s
    def hot(s, id_, x, y, z=5, r=.016): w('hot %s %s %s' % (id_, nums(*s.at(x, y, z)), f(r))); return s
    def button(s, x, y, a='', b='', l='', W_=13, H_=10, ts=2.6, face='#17191a'): w('button %s 3 "%s" "%s" "%s" "" %s 2.4 #e8ebe6 #e8ebe6 #5a6063 %s 0' % (nums(x, y, W_, H_), a, b, l, f(ts), face)); return s
    def knob(s, id_, chan, x, y, r=8, z=12, m=46, k=3): # turning knob in its own part
        w('mesh ' + id_); s.use(); w('knob %s 0 %d 3 1.2 %s 45' % (nums(x, y, r, z), m, f(r * .9)), 'mesh cabin'); w('pivot %s %s %s' % (id_, nums(*s.at(x, y)), nums(*s.n_))); MV.append('move %s H %s %s %sd' % (id_, id_, chan, f(k))); s.use(); return s
    def lever(s, id_, chan, hot_, x, y, t='', k=24): # small switch lever
        if t: s.text(t, x, y - 13, 2.8)
        w('mesh ' + id_); s.use(); w('toggle %s %s 0 15 6 0 0' % (id_, nums(x, y)), 'mesh cabin', 'pivot %s %s %s' % (id_, nums(*s.at(x, y)), nums(*s.u))); s.use().hot(hot_, x, y, 8, .017); MV.append('move %s H %s %s %sd' % (id_, id_, chan, f(k))); return s
MV = []; EYE = (-.45, 1.12, -24.9)
# ---------------------------------------------------------------- gauges: 1024 x 512 mm. Left the flight instruments, right the engines, below them autopilot and flight engineer
g = ['panel 1024 512 2 #33373a']
def dial(t, u, x, y, r, rg, st, *o): g.append('dial "%s" "%s" %s %s %s %s %s %s' % (t, u, f(x), f(y), f(r), rg, st, ' '.join(o)))
RINGS = {'fl': [], 'en': [], 'fe': []}
def D_(k, t, u, x, y, r, rg, st, *o): dial(t, u, x, y, r, rg, st, *o); RINGS[k].append((x, y, r))
D_('fl', 'ALPHA', 'DEG', 56, 60, 34, '-5 25 -140 140', '1 5 5', 'size=8'); g += ['arc 16.5 25 #d02018 1.8', 'hand alpha .80 .06']
D_('fl', 'KNOTS', '', 158, 70, 44, '0 600 -20 320', '10 5 100', 'size=8.5', 'ty=.32'); g += ['hand vmo .92 .03 #e05020', 'hand ias .82 .055 times=.539957', 'counter ias 158 88 22 9.5 digits=3 times=.539957']
g.append('horizon 280 82 56'); RINGS['fl'].append((280, 82, 56))
D_('fl', 'ALT', 'FT', 402, 70, 44, '0 1000 0 360', '20 5 100', 'per=100', 'ring=1', 'size=9', 'ty=.36', 'uy=.52'); g += ['hand alt .82 .05 wrap=1 times=3.28084', 'counter alt 402 84 32 10 times=3.28084 digits=5']
D_('fl', 'VERT SPEED', '1000 FT/MIN', 504, 60, 34, '-6000 6000 -260 80', '500 2 2000', 'per=1000', 'size=8', 'ty=.26'); g += ['hand vsi .80 .055 times=196.85']
D_('fl', 'G', '', 56, 156, 34, '-1 4 -140 140', '.5 2 1', 'size=8'); g += ['arc 2.5 4 #d02018 1.8', 'hand load .80 .06']
D_('fl', 'MACH', '', 158, 180, 44, '0 2.4 -150 150', '.1 2 .4', 'size=8', 'ty=.30'); g += ['arc .93 1.7 #d9a428 1.4', 'arc 2.04 2.04 #d02018 3', 'hand mach .82 .055', 'counter mach 158 198 22 9.5 times=100 digits=3', 'text "x 100" 158 208 4.4']
g.append('compass 280 204 52'); RINGS['fl'].append((280, 204, 52))
D_('fl', 'RADIO', 'FT', 402, 180, 44, '0 2500 0 300', '100 5 500', 'map=0,0,100,60,500,160,1000,215,2500,300', 'size=7.5', 'ty=.30'); g += ['hand radio .82 .055']
D_('fl', 'C G', '%', 504, 156, 34, '50 60 -130 130', '.5 2 2', 'size=8'); g += ['arc 52 54 #2c9a48 1.6', 'arc 57.5 59 #3078c0 1.6', 'hand cg .80 .06']
D_('fl', '', '', 56, 256, 34, '0 12 0 360', '1 3 3', 'ring=1', 'size=8'); g += ['hand hour .50 .08 wrap=1', 'hand min .78 .055 range=0,60,0,360 wrap=1', 'hand sec .84 .02 #d03020 range=0,60,0,360 wrap=1']
D_('fl', 'TOTAL TEMP', '°C', 158, 280, 38, '-60 160 -140 140', '10 2 40', 'size=7.5', 'ty=.24'); g += ['arc 127 160 #d02018 1.8', 'hand tat .80 .06']
g += ['beacon 280 300 24', 'counter dist 310 316 12 7 digits=2']; RINGS['fl'].append((280, 300, 24)); g.append('turnbank 402 280 38'); RINGS['fl'].append((402, 280, 38))
D_('fl', 'FUEL', 'TONNES', 504, 256, 34, '0 100 -140 140', '5 4 20', 'size=8'); g += ['arc 0 6.5 #d02018 1.8', 'hand fuel .80 .06 times=.001']
g += ['text "ILS" 280 270 4.5', 'text "CONCORDE" 230 322 5'] + ['screw %d %d 2.6' % q for q in ((10, 10), (550, 10), (10, 320), (550, 320), (106, 20), (106, 310), (454, 20), (454, 310), (220, 142), (342, 142))]
E0 = 575
for i in range(4):
    x = E0 + 62 + i * 108; g += ['text "%d" %d 9 8' % (i + 1, x)]
    D_('en', 'N1', '%', x, 50, 32, '0 110 -140 140', '5 2 20', 'size=8'); g += ['arc 101 110 #d02018 1.8', 'hand n1%s .80 .06' % 'abcd'[i]]
    D_('en', 'FUEL FLOW', 'T/H', x, 126, 30, '0 28000 -140 140', '1000 5 5000', 'per=1000', 'size=7', 'ty=.24'); g += ['hand flow .80 .06']
    D_('en', 'EGT', '°C', x, 198, 28, '200 900 -140 140', '50 2 200', 'per=100', 'size=7.5'); g += ['arc 780 860 #d9a428 1.6', 'arc 860 900 #d02018 1.6', 'hand egt%d .80 .06' % (1 + i % 2)]
    g += ['lamp reheat .02 %d 86 4 #ffb030 "RHT" size=4' % (x + 46), 'lamp reverse .5 %d 116 4 #50a0ff "REV" size=4' % (x + 46)]
D_('en', 'NOSE', '', E0 + 72, 284, 34, '0 19.5 -100 100', '19.5 1 0', 'map=0,-100,7,-40,12,20,19.5,100'); g += ['text "UP" %d 296 5' % (E0 + 54), 'text "0" %d 262 5' % (E0 + 60), 'text "5" %d 264 5' % (E0 + 82), 'text "12.5" %d 296 5' % (E0 + 90), 'hand flaps .72 .07'] + ['arc %s %s #e9ead8 1' % (v, v) for v in ('0', '7', '12', '19.5')]
g += ['area %d 246 130 76 #17191a round=6 edge=.8' % (E0 + 128), 'text "LANDING GEAR" %d 256 5' % (E0 + 193)]
for x, y, t_ in ((E0 + 160, 296, 'LEFT'), (E0 + 193, 276, 'NOSE'), (E0 + 226, 296, 'RIGHT')): g += ['lamp gear .99 %d %d 5 #30d060 "%s" size=4' % (x - 6, y, t_), 'lamp gear .01 %d %d 5 #ff4030 below=1' % (x + 7, y)]
D_('en', 'LOAD', 'TONNES', E0 + 310, 284, 34, '80 190 -140 140', '10 2 20', 'size=7.5'); g += ['arc 111 111 #2c9a48 2.4', 'arc 185 190 #d02018 1.8', 'hand mass .80 .06']
g += ['area %d 246 80 76 #17191a round=6 edge=.8' % (E0 + 360), 'lamp lowfuel .5 %d 268 5 #ff5030 "LOW FUEL" size=4.4' % (E0 + 400), 'lamp park .5 %d 290 5 #ffb030 "PARK BRAKE" size=4.4' % (E0 + 400), 'lamp ground .5 %d 311 4 #30d060 "GROUND" size=4.4' % (E0 + 400)]
# strip of the autopilot, part of the coaming
g += ['area 0 340 560 76 #2b2f31 round=0']
for t_, ch, x, dg, k in (('KNOTS', 'selspd', 100, 3, 1), ('MACH x 100', 'selmach', 160, 3, 100), ('HEADING', 'selhdg', 232, 3, 1), ('ALTITUDE FT', 'selalt', 372, 5, 1)): g += ['text "%s" %d 349 5' % (t_, x), 'area %d 354 %d 15 #050505 round=1 edge=.5' % (x - 22, 44), 'counter %s %d 361.5 40 13 digits=%d times=%s' % (ch, x, dg, f(k))]
for t_, ch, x in (('A/THR', 'athr', 40), ('AUTOPILOT', 'ap', 302), ('LAND', 'ils', 516)): g += ['area %d 372 40 26 #111314 round=3 edge=.7' % (x - 20), 'text "%s" %d 391 5' % (t_, x), 'lamp %s .5 %d 380 4 #40e070' % (ch, x)]
g += ['text "VERT SPEED" 446 349 5']
# flight engineer: fuel, centre of gravity, temperature
D_('fe', 'CENTRE OF GRAVITY', '% C0', E0 + 90, 430, 62, '50 60 -130 130', '.2 5 1', 'size=9', 'ty=.26'); g += ['arc 52 54 #2c9a48 1.8', 'arc 57.5 59 #3078c0 1.8', 'hand cg .82 .045']
D_('fe', 'TOTAL FUEL', 'TONNES', E0 + 222, 430, 50, '0 100 -140 140', '2 5 10', 'size=8'); g += ['arc 0 6.5 #d02018 1.8', 'hand fuel .82 .05 times=.001']
D_('fe', 'OIL', '°C', E0 + 318, 392, 32, '0 200 -130 130', '10 2 50', 'size=7'); g += ['hand oilt .80 .06']; D_('fe', 'OIL', 'BAR', E0 + 318, 470, 32, '0 10 -130 130', '1 5 5', 'size=7'); g += ['hand oilp .80 .06']
D_('fe', 'TMO', '°C', E0 + 400, 392, 32, '-60 160 -140 140', '10 2 40', 'size=7'); g += ['arc 127 160 #d02018 1.8', 'hand tat .80 .06']; D_('fe', 'MACH', '', E0 + 400, 470, 32, '0 2.4 -150 150', '.1 2 .4', 'size=7'); g += ['arc 2.04 2.04 #d02018 3', 'hand mach .80 .06']
# ---------------------------------------------------------------- inner skin, follows the hull
w('eye ' + nums(*EYE), 'art 4096 #22262a', 'mesh cabin')
B = Hull([(-26.6, .870, .66, -.980, -.12, 2.1, 2.1), (-26.2, .920, .95, -1.02, -.10, 2.15, 2.15), (-25.8, .965, 1.24, -1.05, -.06, 2.2, 2.2), (-25.4, 1.005, 1.46, -1.08, -.02, 2.25, 2.25), (-25.0, 1.045, 1.595, -1.115, .02, 2.3, 2.3), (-23.8, 1.145, 1.76, -1.20, .11, 2.25, 2.25), (-21.8, 1.285, 1.89, -1.30, .24, 2.1, 2.1), (-19.8, 1.385, 1.94, -1.34, .29, 2, 2)])
SILL, HEAD_Y, FLOOR, REAR = .70, 1.46, -.18, -22.75
def side(z, y, g_=-.035): # inner half width of the hull at this height, 0 above it
    hw, t, b, m, eu, el = B.at(z); t += g_; b -= g_; hw += g_; e, h = (eu, t - m) if y > m else (el, m - b); u = abs(y - m) / h; return hw * (1 - u ** e) ** (1 / e) if u < 1 else 0.0
ZC = -24.9
def onhull(az, y, g_=-.035): # point of the inner skin in this direction from the middle, at this height
    lo, hi = -26.6, -23.6
    for _ in range(50):
        m = (lo + hi) / 2
        if math.atan2(side(m, y, g_), ZC - m) < az: lo = m
        else: hi = m
    return (side(lo, y, g_), y, lo)
def bar(pts, r, m=52, n=8): # rail that runs level: rings stand upright, so nothing twists
    rs = []
    for i, p in enumerate(pts): t = norm(sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)])); a = norm(cross((0, 1, 0), t)); rs.append([add(p, add(mul(a, math.cos(k / n * 2 * math.pi) * r), (0, math.sin(k / n * 2 * math.pi) * r, 0))) for k in range(n)])
    return c_loft(rs, m, 3, .9)
ZS = [-26.55, -26.3, -26.0, -25.7, -25.4, -25.0, -24.6, -24.2, -23.8, -23.4, -23.0, REAR]
for s in (-1, 1):
    w(c_loft([[(s * side(z, y), y, z) for y in (FLOOR, .0, .2, .4, .55, SILL if z < -24.6 else .85)] for z in ZS], 40, 4, .4))
    w(c_loft([[(s * side(z, y), y, z) for y in (.80, 1.0, 1.2, 1.35, HEAD_Y)] for z in [-24.62, -24.2, -23.8, -23.4, -23.0, REAR]], 50, 4, .4))
    for az in (.50, 1.03, 1.48, 1.90): # window posts, sill and upper edge
        P_ = [onhull(az, lerp(SILL - .02, HEAD_Y + .01, i / 6)) for i in range(7)]; w(c_tube([(s * p[0], p[1], p[2]) for p in P_], .021 if az < 1 else .018, 52, 8, 1.4))
    for y in (SILL - .01, HEAD_Y): w(bar([(s * p[0], p[1], p[2]) for p in (onhull(.02 + a * .105, y) for a in range(19))], .020))
w(c_tube([(0, y, onhull(.012, y)[2]) for y in (SILL - .02, .85, 1.0, 1.15, 1.3, HEAD_Y)], .019, 52, 8, 1.4))
def top_(z, x): # inner skin above the heads
    lo, hi = B.at(z)[3], B.at(z)[1] - .035
    for _ in range(40):
        m = (lo + hi) / 2
        if side(z, m) > abs(x): lo = m
        else: hi = m
    return lo
w(c_loft([[(k / 8 * side(z, HEAD_Y), max(top_(z, k / 8 * side(z, HEAD_Y) * .999), HEAD_Y), z) for k in range(-8, 9)] for z in (-25.38, -25.2, -25.0, -24.6, -24.2, -23.8, -23.4, -23.0, REAR)], 50, 4, .5))
w(c_box((0, FLOOR - .01, -24.65), (2.1, .02, 3.9), 44), c_quad((-1.2, FLOOR, REAR), (1.2, FLOOR, REAR), (1.2, 1.9, REAR), (-1.2, 1.9, REAR), 50), c_box((0, .72, REAR - .02), (.62, 1.78, .03), 40), c_tube([(.24, .75, REAR - .05), (.24, .85, REAR - .05)], .012, 4, 8))
for s in (-1, 1): q = onhull(.27, SILL), onhull(.27, HEAD_Y)
P4 = [onhull(.02, SILL), onhull(.50, SILL), onhull(.50, HEAD_Y - .06), onhull(.02, HEAD_Y - .06)]; w('pane ' + ' '.join(nums(*p) for p in P4))
# ---------------------------------------------------------------- coaming and main panel
def cw(z, y): return max(side(z, y) - .01, .2)
def hood(z, y0, y1, k=1): return [(x * cw(z, .66) * k, lerp(y0, y1, 1 - abs(x) ** 3), z) for x in [i / 10 for i in range(-10, 11)]]
w(c_loft([hood(-26.48, .60, .665), hood(-26.1, .69, .735), hood(-25.72, .745, .795), hood(-25.60, .750, .800), hood(-25.585, .745, .795), hood(-25.59, .728, .778)], 9, 4, .5))
PD = (0, -.985, .17); PZ, PY = -25.655, .714
def board(x0, tx, W_, H_, ty=0, o=None, d=PD, u=X3): # part of the picture of the gauges as a real panel; returns the panel in the coordinates of the picture
    o = o or (x0, PY, PZ); p = Panel(sub(sub(o, mul(norm(u), tx / 1000)), mul(norm(d), ty / 1000)), u, d, 1024, 512, 2); q = [(tx, ty), (tx + W_, ty), (tx + W_, ty + H_), (tx, ty + H_)]
    w('quaduv ' + ' '.join(nums(*p.at(*c)) for c in q) + ' 8 ' + ' '.join('%.5f %.5f' % p.uv(*c) for c in q)); p.edge(q, 14, 52); w(*p.m); p.m = []; return p
def rims(p, k): # raised edge of the gauges, three short pipes each: few words in the file
    q = Pl(p.o, p.u, p.d, 1024, 512, 0, 3900, 1)
    for x, y, r in RINGS[k]: w('cylinder %s 3 32 0 %s' % (nums(x, y, r + 2.8, r + 2.4, 0, 5), nums(x, y)), 'cylinder %s 3 32 0 %s' % (nums(x, y, r + 2.4, r + .2, 5, 5), nums(x, y)), 'cylinder %s 3 32 0 %s' % (nums(x, y, r + .2, r, 5, .6), nums(x, y)))
CP = board(-.785, 0, 560, 330); rims(CP, 'fl'); FO = board(.225, 0, 560, 330); rims(FO, 'fl'); EN = board(-.2245, E0, 449, 330); rims(EN, 'en')
w(c_quad((-.86, .73, -25.690), (.86, .73, -25.690), (.86, .33, -25.622), (-.86, .33, -25.622), 40), c_quad((-.86, .33, -25.622), (.86, .33, -25.622), (.86, .33, -25.75), (-.86, .33, -25.75), 40), c_quad((-.86, .33, -25.75), (.86, .33, -25.75), (.86, -.18, -26.2), (-.86, -.18, -26.2), 44))
w('hot mwarn ' + nums(*CP.at(56, 60)) + ' .03')
# gear lever between engine and right panel
gx = .2245; w('mesh gearLv', c_tube([(.205, .392, -25.60), (.205, .392, -25.525)], .005, 4, 10), c_tube([(.193, .392, -25.518), (.217, .392, -25.518)], .017, 3, 22), 'pivot gearLv .205 .392 -25.66 1 0 0', 'mesh cabin', 'hot gear .205 .392 -25.52 .035', 'hot gear %s .06' % nums(*EN.at(E0 + 193, 284))); MV.append('move gearLv H gearLv gearlv -20d')
# autopilot: strip in the coaming with four knobs
AO = (-.28, .838, -25.578); AF = board(0, 0, 560, 72, 342, AO, (0, -1, .10)); w(c_box((0, .801, -25.64), (.575, .085, .11), 52))
A_ = Pl(add(AO, (0, 0, .001)), X3, (0, -1, .10), 560, 72, 0, 3900, 1)
for id_, ch, x, k in (('kSpd', 'selspd', 130, 3), ('kHdg', 'selhdg', 232, 3), ('kAlt', 'selalt', 372, 8), ('kVs', 'vscale', 446, 60)): A_.knob(id_, ch, x, 48, 8.5, 14, 46, k); A_.hot(id_, x, 40, 10, .024)
for id_, x in (('athr', 40), ('ap', 302), ('appr', 516)): A_.hot(id_, x, 42, 5, .022)
# ---------------------------------------------------------------- pedestal between the seats: four thrust levers, nose, trim, radios
PW, PL = 420, 1060; pd_ = (0, -.07, 1); PO = (-PW / 2000, .335, -25.60); M_ = Pl(PO, X3, pd_, PW, PL, 0, 0, 2); w('paint %d %s 0' % (PL, BG), 'face 0 0 %d %d 0 42' % (PW, PL), 'block 0 0 %d %d -480 -.2 40 40' % (PW, PL))
w('shade 118 40 184 190 3', 'fill 118 40 184 190 #1a1c1d', 'frame 118 40 184 190 %s .6' % LINE); M_.text('THRUST', 210, 32, 5).text('REHEAT', 104, 56, 4, INKW, 0).text('MAX DRY', 102, 80, 4).text('IDLE', 104, 208, 4).text('REVERSE', 102, 222, 4)
for i in range(4): w('fill %s #050606' % nums(143 + i * 42, 48, 7, 170)); M_.text(str(i + 1), 146.5 + i * 42, 242, 5)
piv = M_.at(210, 128, -110)
for i in range(4):
    x = 146.5 + i * 42; n_ = 'lev%d' % (i + 1); q = lambda a, z_, h: add(M_.at(x + a, 128 + z_, h), (0, 0, 0)); w('mesh ' + n_, c_tube([q(0, 0, -30), q(0, 0, 66)], .0055, 4, 10), c_rbox(q(0, 0, 78), (.030, .036, .040), 3, .4), c_rbox(q(0, -24, 58), (.020, .030, .014), 45, .4), 'pivot %s %s 1 0 0' % (n_, nums(*piv))); MV.append('move %s H %s one 22d H %s lever -.92d' % (n_, n_, n_))
w('mesh cabin'); M_.use().hot('thr', 210, 128, 70, .10)
# nose and visor on the left, parking brake and trim on the right
w('frame 22 40 72 190 %s .6' % LINE); M_.text('VISOR', 58, 30, 4.4); w('fill 54 62 8 146 #050606')
for y, t_ in ((74, 'UP'), (112, 'VISOR'), (152, '5°'), (194, 'DOWN')): M_.text(t_, 80, y, 3.6)
nv = M_.at(58, 134, -70); w('mesh noseLv', c_tube([M_.at(58, 134, -20), M_.at(58, 134, 42)], .0045, 4, 10), c_loft([[M_.at(58 + sx, 134 + sy, h) for sx, sy in ((-9, -14), (9, -14), (9, 14), (-9, 14))] for h in (40, 52)], 45, 3, .7), 'pivot noseLv %s 1 0 0' % nums(*nv), 'mesh cabin'); M_.use().hot('nosev', 58, 134, 45, .05); MV.append('move noseLv H noseLv one -26d H noseLv flapstep 17d')
w('frame 326 40 72 190 %s .6' % LINE); M_.text('PARK BRAKE', 362, 32, 4); w('fill 358 62 8 60 #050606'); w('mesh pkLv', c_tube([M_.at(362, 92, -20), M_.at(362, 92, 34)], .0045, 4, 10), c_tube([M_.at(348, 92, 38), M_.at(376, 92, 38)], .008, 18, 14), 'pivot pkLv %s 1 0 0' % nums(*M_.at(362, 92, -40)), 'mesh cabin'); M_.use().hot('park', 362, 92, 30, .035); MV.append('move pkLv H pkLv one -14d H pkLv park 28d')
M_.text('PITCH TRIM', 362, 146, 4); w('mesh trimW', c_tube([M_.at(355, 186, -6), M_.at(369, 186, -6)], .036, 3, 30), *[c_tube([M_.at(354, 186 + math.cos(a / 6 * 2 * math.pi) * 28, -6 + math.sin(a / 6 * 2 * math.pi) * 28), M_.at(370, 186 + math.cos(a / 6 * 2 * math.pi) * 28, -6 + math.sin(a / 6 * 2 * math.pi) * 28)], .004, 18 if a else 45, 8) for a in range(6)], 'pivot trimW %s 1 0 0' % nums(*M_.at(362, 186, -6)), 'mesh cabin'); M_.use().hot('trimw', 362, 186, 20, .045); MV.append('move trimW H trimW trim 5')
def radio(x, y, t_): # radio panel with two windows
    w('frame %s %s .6' % (nums(x, y, 180, 92), LINE)); M_.text(t_, x + 90, y + 9, 4.4)
    for k in (0, 1): w('shade %s 2' % nums(x + 16 + k * 84, y + 18, 64, 20), 'fill %s #050505' % nums(x + 16 + k * 84, y + 18, 64, 20)); M_.text(('121.50', '118.10', '110.30', '113.80')[(int(x / 50) + k + int(y / 100)) % 4], x + 48 + k * 84, y + 28.5, 9, '#e8a040'); w('knob %s 20 46 3 1.2 7 45' % nums(x + 30 + k * 84, y + 64, 11, 12), 'knob %s -30 46 3 1.2 5 45' % nums(x + 66 + k * 84, y + 64, 8, 12))
radio(22, 262, 'VHF 1'); radio(218, 262, 'VHF 2'); radio(22, 366, 'VOR / ILS 1'); radio(218, 366, 'VOR / ILS 2')
for c_ in (0, 1): # inertial navigation: display and keys
    x = 22 + c_ * 196; w('frame %s %s .6' % (nums(x, 470, 180, 150), LINE), 'shade %s 2' % nums(x + 14, 484, 152, 22), 'fill %s #050505' % nums(x + 14, 484, 152, 22)); M_.text('N 53 20.4', x + 50, 495, 7.5, '#e8a040').text('E 010 12.7', x + 128, 495, 7.5, '#e8a040').text('INS %d' % (c_ + 1), x + 90, 477, 4)
    for i in range(12): M_.button(x + 90 + (i % 3) * 28, 526 + (i // 3) * 22, '123456789C0E'[i], '', '', 20, 15, 6)
    w('knob %s 0 46 3 1.2 9 45' % nums(x + 38, 550, 14, 13), 'knob %s 60 46 3 1.2 7 45' % nums(x + 38, 594, 9, 12))
w('frame 22 640 376 110 %s .6' % LINE); M_.text('ENGINE INTAKES', 210, 650, 4.6)
for i in range(4): M_.text(str(i + 1), 66 + i * 96, 664, 5); w('knob %s %d 46 3 1.2 9 45' % (nums(66 + i * 96, 690, 13, 13), i * 9 - 14)); M_.button(66 + i * 96, 728, 'AUTO', '', '', 24, 14, 4.4)
w('frame 22 770 376 90 %s .6' % LINE); M_.text('PANEL', 110, 784, 4.4).text('FLOOD', 210, 784, 4.4).text('AUTOBRAKE', 310, 784, 4.4).knob('kInt', 'integ', 110, 820, 11, 13, 46, 1).hot('integ', 110, 820, 8, .022).knob('kFlood', 'flood', 210, 820, 11, 13, 46, 1).hot('flood', 210, 820, 8, .022).knob('kAb', 'abrk', 310, 820, 12, 13, 46, 40).hot('ab', 310, 820, 8, .024)
for x, y in ((10, 10), (410, 10), (10, 1050), (410, 1050), (10, 250), (410, 250), (10, 630), (410, 630)): w('screw %s 3' % nums(x, y))
# ---------------------------------------------------------------- overhead panel
O_ = Pl((-.33, 1.475, -24.55), X3, (0, -.09, -1), 660, 760, 900, 0, 2); w('paint 760 %s 0' % BG, 'face 0 0 660 760 0 42', 'block 0 0 660 760 -60 -.2 40 40')
w('frame 20 540 620 200 %s .6' % LINE); O_.text('EXTERNAL LIGHTS', 200, 554, 5).text('ENGINES', 520, 554, 5)
for k, (id_, ch, hot_, t_) in enumerate((('s_land', 'land', 'ltg', 'LANDING'), ('s_nav', 'nav', 'l_nav', 'NAV'), ('s_strobe', 'strobe', 'l_strobe', 'STROBE'), ('s_beacon', 'beacon', 'l_beacon', 'BEACON'))): O_.lever(id_, ch, hot_, 70 + k * 80, 620, t_)
for i in range(4): O_.text(str(i + 1), 440 + i * 50, 575, 5).button(440 + i * 50, 600, 'START', '', '', 30, 18, 5, '#3a1512').button(440 + i * 50, 640, 'HP VALVE', '', '', 34, 18, 4.4); O_.hot('eng', 440 + i * 50, 610, 4, .024)
O_.lever('s_belts', 'belts', 'l_belts', 70, 700, 'SEAT BELTS').lever('s_smoke', 'smoke', 'l_smoke', 150, 700, 'NO SMOKING')
for r, (t_, y) in enumerate((('FLYING CONTROLS', 20), ('HYDRAULICS', 190), ('ANTI-ICING', 360))): # blind panels
    w('frame 20 %d 620 150 %s .6' % (y, LINE)); O_.text(t_, 330, y + 12, 5)
    for i in range(10): O_.button(60 + i * 60, y + 46, ('ON', 'AUTO', 'NORM')[(i + r) % 3], '', '', 30, 18, 5)
    for i in range(8): w('knob %s %d 46 3 1.2 9 45' % (nums(75 + i * 73, y + 106, 13, 13), (i * 37 + r * 50) % 120 - 60))
# ---------------------------------------------------------------- flight engineer: wall of instruments on the right behind the co-pilot
FW = .80; FX = lambda y: .80 - .16 * max(0, y - .55); FD = norm((.22, -1, 0)); FO_ = (.70, 1.40, -24.36)
F_ = Pl(FO_, (0, 0, 1), FD, 1300, 960, 2250, 0, 1.4); w('paint 960 %s 0' % BG, 'face 0 0 1300 960 0 42', 'block 0 0 1300 960 -40 -.2 40 40')
FE = board(0, E0, 449, 167, 345, F_.at(40, 330, 4), FD, (0, 0, 1)); rims(FE, 'fe'); FN = board(0, E0, 449, 232, 0, F_.at(40, 40, 4), FD, (0, 0, 1)); rims(FN, 'en'); F_.use()
w('frame 520 30 750 420 %s .8' % LINE); F_.text('FUEL', 895, 46, 9)
TK = [('9', 560, 220), ('10', 640, 220), ('5', 740, 110), ('6', 830, 110), ('1', 740, 220), ('2', 830, 220), ('3', 950, 220), ('4', 1040, 220), ('7', 950, 110), ('8', 1040, 110), ('5A', 740, 330), ('7A', 1040, 330), ('11', 1200, 220)]
w('line #d8b040 2 2 560 380 1200 380', 'line #d8b040 2 2 560 248 560 380', 'line #d8b040 2 2 1200 248 1200 380', 'line #d8b040 2 2 640 248 640 380', 'line #d8b040 2 2 785 248 785 380', 'line #d8b040 2 2 995 248 995 380')
for t_, x, y in TK: w('circle %s #0b0c0d %s 1.2' % (nums(x, y, 30), LINE), 'arc %s -2.4 2.4 #e8ebe6 1.2' % nums(x, y, 23)); F_.text(t_, x, y + 13, 9); w('line #e8ebe6 1.6 2 %s' % nums(x, y, x + 15 * math.sin(len(t_) + x), y - 15 * abs(math.cos(x))))
for i in range(11): F_.button(560 + i * 64, 416, ('PUMP', 'AUTO')[i % 2], '', '', 34, 20, 6)
for r, (t_, y) in enumerate((('AIR CONDITIONING', 530), ('ELECTRICS', 670), ('ENGINE CONTROL', 810))):
    w('frame 30 %d 1240 125 %s .8' % (y, LINE)); F_.text(t_, 650, y + 12, 8)
    for i in range(16): F_.button(80 + i * 76, y + 42, ('ON', 'OFF', 'AUTO', 'TRIP')[(i * 3 + r) % 4], '', '', 34, 20, 6)
    for i in range(12): w('knob %s %d 46 3 1.2 12 45' % (nums(100 + i * 100, y + 90, 15, 14), (i * 41 + r * 30) % 140 - 70))
w('mesh cabin', c_box((.74, .43, -23.72), (.40, .03, 1.25), 46), c_box((.88, .12, -23.72), (.14, .62, 1.25), 40))
# ---------------------------------------------------------------- seats, columns with the curved wheels, pedals, side consoles
def q_rbox(c, s, m, r, ax, ang): h = ang / 2; return 'rbox %s %d %s 1 %s' % (nums(*c, *s), m, f(r), ' '.join('%.6f' % v for v in (*mul(ax, math.sin(h)), math.cos(h))))
def seat(x, z, a=0): # a: which way it looks, 0 forward, 1 to the right
    P_ = lambda sx, y, sz: (x + (-sz if a else sx), y, z + (sx if a else sz)); S_ = lambda sx, sy, sz: (sz, sy, sx) if a else (sx, sy, sz); ax = (0, 0, -1) if a else (1, 0, 0)
    ax = (0, 0, 1) if a else (1, 0, 0)
    w(q_rbox(P_(0, .33, 0), S_(.48, .13, .50), 49, .35, ax, 0), q_rbox(P_(0, .40, -.01), S_(.36, .05, .40), 48, .5, ax, 0), q_rbox(P_(0, .68, .27), S_(.47, .66, .13), 49, .35, ax, .20), q_rbox(P_(0, .69, .215), S_(.34, .54, .06), 48, .5, ax, .20), q_rbox(P_(0, 1.10, .35), S_(.27, .19, .09), 49, .45, ax, .15), c_tube([(x, FLOOR, z), (x, .28, z)], .08, 4, 14))
    for s in (-1, 1): w(q_rbox(P_(.28 * s, .56, .03), S_(.05, .045, .36), 3, .4, ax, 0))
for x in (-.45, .45): seat(x, -24.78)
seat(.16, -23.75, 1)
for s, n_ in ((-1, 'L'), (1, 'R')): # control column; the wheel is shaped like the horns of a ram
    x = .45 * s; w('mesh yk' + n_, c_tube([(x, FLOOR, -25.52), (x, .30, -25.44), (x, .47, -25.36)], [.030, .028, .026], 3, 14), 'pivot yk%s %s 0 1 0' % (n_, nums(x, .47, -25.35)))
    H_ = lambda q: [(x + q * a, .47 + b, -25.33 + c) for a, b, c in ((0, 0, 0), (.055, -.018, .012), (.100, .000, .020), (.128, .045, .022), (.135, .095, .018), (.122, .140, .010), (.096, .158, .004))]
    w('mesh wh' + n_, c_rbox((x, .47, -25.335), (.085, .060, .035), 3, .4), *[c_tube(H_(q), [.012, .013, .014, .0155, .016, .016, .014], 3, 12) for q in (-1, 1)], c_box((x, .47, -25.315), (.045, .022, .004), 45), c_tube([(x - .118, .118 + .47, -25.312), (x - .118, .47 + .122, -25.304)], .007, 18, 10), 'pivot wh%s %s 0 0 1' % (n_, nums(x, .47, -25.33)))
    MV.append('move yk%s R %s -.18 -25.52 1 0 0 yokep 9d' % (n_, f(x))); MV.append('move wh%s R %s -.18 -25.52 1 0 0 yokep 9d R %s .47 -25.33 0 0 1 yoker -60d' % (n_, f(x), f(x)))
w('mesh pedL', *[c_rbox((x - .11, -.02, -26.0), (.10, .13, .025), 3, .3) for x in (-.45, .45)], 'mesh pedR', *[c_rbox((x + .11, -.02, -26.0), (.10, .13, .025), 3, .3) for x in (-.45, .45)], 'mesh cabin')
for s in (-1, 1): w(c_rbox((.88 * s, .34, -25.0), (.20, .06, 1.15), 46, .2), c_box((.90 * s, .08, -25.0), (.14, .48, 1.15), 40), *[c_box((.87 * s, .374, -25.4 + i * .11), (.09, .010, .07), 3) for i in range(6)])
w('move cabin', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal', *MV)
