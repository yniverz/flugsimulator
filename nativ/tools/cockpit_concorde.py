# Cockpit of the Concorde, read by shape_concorde.py. Round gauges come from the list g ([gauges], one picture that several panels show parts of), everything else is written on plates in millimetres (see FORMAT.md, [cockpit])
BG, INKW, LINE = '#626b71', '#f0f3ee', '#b3b9b5'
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
def top_(z, x): # inner skin above the heads
    lo, hi = B.at(z)[3], B.at(z)[1] - .035
    for _ in range(40):
        m = (lo + hi) / 2
        if side(z, m) > abs(x): lo = m
        else: hi = m
    return lo
P4 = [onhull(.02, SILL), onhull(.50, SILL), onhull(.50, HEAD_Y - .06), onhull(.02, HEAD_Y - .06)]; w('pane ' + ' '.join(nums(*p) for p in P4))
# ---------------------------------------------------------------- coaming and main panel
PD = (0, -.985, .17); PZ, PY = -25.655, .714
def board(x0, tx, W_, H_, ty=0, o=None, d=PD, u=X3): # part of the picture of the gauges as a real panel; returns the panel in the coordinates of the picture
    o = o or (x0, PY, PZ); p = Panel(sub(sub(o, mul(norm(u), tx / 1000)), mul(norm(d), ty / 1000)), u, d, 1024, 512, 2); q = [(tx, ty), (tx + W_, ty), (tx + W_, ty + H_), (tx, ty + H_)]
    w('quaduv ' + ' '.join(nums(*p.at(*c)) for c in q) + ' 8 ' + ' '.join('%.5f %.5f' % p.uv(*c) for c in q)); p.edge(q, 14, 52); w(*p.m); p.m = []; return p
def rims(p, k, end=512): # raised edge of the gauges, three short pipes each: few words in the file
    q = Pl(p.o, p.u, p.d, 1024, 512, 0, 3900, 1)
    for x, y, r in [q_ for q_ in RINGS[k] if q_[1] < end]: w('cylinder %s 3 32 0 %s' % (nums(x, y, r + 2.8, r + 2.4, 0, 5), nums(x, y)), 'cylinder %s 3 32 0 %s' % (nums(x, y, r + 2.4, r + .2, 5, 5), nums(x, y)), 'cylinder %s 3 32 0 %s' % (nums(x, y, r + .2, r, 5, .6), nums(x, y)))
CP = board(-.785, 0, 560, 330); rims(CP, 'fl'); FO = board(.225, 0, 560, 330); rims(FO, 'fl'); EN = board(-.2245, E0, 449, 330); rims(EN, 'en')
w('hot mwarn ' + nums(*CP.at(56, 60)) + ' .03')
# gear lever between engine and right panel
gx = .2245; w('mesh gearLv', c_tube([(.205, .392, -25.60), (.205, .392, -25.525)], .005, 4, 10), c_tube([(.193, .392, -25.518), (.217, .392, -25.518)], .017, 3, 22), 'pivot gearLv .205 .392 -25.66 1 0 0', 'mesh cabin', 'hot gear .205 .392 -25.52 .035', 'hot gear %s .06' % nums(*EN.at(E0 + 193, 284))); MV.append('move gearLv H gearLv gearlv -20d')
# autopilot: strip in the coaming with four knobs
AO = (-.28, .838, -25.578); AF = board(0, 0, 560, 72, 342, AO, (0, -1, .10))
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
nv = M_.at(58, 134, -70); w('mesh noseLv', c_tube([M_.at(58, 134, -20), M_.at(58, 134, 42)], .0045, 4, 10), c_loft([[M_.at(58 + (9 - i) * q_[0], 134 + (14 - i) * q_[1], h) for q_ in [(math.copysign(abs(c) ** .5, c), math.copysign(abs(e) ** .5, e)) for c, e in [(math.cos(a * math.pi / 12), math.sin(a * math.pi / 12)) for a in range(24)]]] for h, i in ((40, 3), (40.8, 1), (42.5, 0), (49.5, 0), (51.3, 1), (52, 3))], 45, 3, .3), 'pivot noseLv %s 1 0 0' % nums(*nv), 'mesh cabin'); M_.use().hot('nosev', 58, 134, 45, .05); MV.append('move noseLv H noseLv one -26d H noseLv flapstep 17d')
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
H_F = Pl((-.29, 1.402, -25.334), X3, (0, -.94, .34), 580, 74, 900, 2600, 2); w('paint 74 %s 0' % BG, 'face 0 0 580 74 0 42', 'block 0 0 580 74 -24 -.2 40 40') # handles that shut an engine off when it burns, without function
for i in range(4):
    x = 85 + i * 137; H_F.use(); w('fill %s #101213' % nums(x - 34, 12, 68, 34), 'frame %s %s .6' % (nums(x - 44, 5, 88, 64), LINE)); H_F.text('SHUT DOWN', x, 60, 5)
    w('block %s 0 20 18 18' % nums(x - 15, 14, 30, 26)); H_F.text(str(i + 1), x - 25, 24, 9); w(c_tube([H_F.at(x + a, 33 - abs(a) * .10, 24) for a in (-37, -35, -12, 12, 35, 37)], [.003, .0045, .006, .006, .0045, .003], 18, 14))
def bat(P_, x, y, k): w('cylinder %s 4 18 1 %s' % (nums(x, y, 5.5, 5, 0, 2.5), nums(x, y)), 'cylinder %s 45 16 1 %s' % (nums(x, y, 2.6, 4.0, 2, 19), nums(x, y + k * 7))) # switch with a white grip, without function
# ---------------------------------------------------------------- flight engineer: wall of instruments on the right behind the co-pilot
FW = .80; FX = lambda y: .80 - .16 * max(0, y - .55); FD = norm((.22, -1, 0)); FO_ = (.70, 1.40, -24.36)
F_ = Pl(FO_, (0, 0, 1), FD, 1300, 960, 2250, 0, 1.4); w('paint 960 %s 0' % BG, 'face 0 0 1300 960 0 42', 'block 0 0 1300 960 -40 -.2 40 40')
FE = board(0, E0, 449, 167, 345, F_.at(40, 330, 4), FD, (0, 0, 1)); rims(FE, 'fe'); FN = board(0, E0, 449, 232, 0, F_.at(40, 40, 4), FD, (0, 0, 1)); rims(FN, 'en', 232); F_.use()
w('frame 520 30 750 420 %s .8' % LINE); F_.text('FUEL', 895, 46, 9)
TK = [('9', 560, 220), ('10', 640, 220), ('5', 740, 110), ('6', 830, 110), ('1', 740, 220), ('2', 830, 220), ('3', 950, 220), ('4', 1040, 220), ('7', 950, 110), ('8', 1040, 110), ('5A', 740, 330), ('7A', 1040, 330), ('11', 1200, 220)]
w('line #d8b040 2 2 560 380 1200 380', 'line #d8b040 2 2 560 248 560 380', 'line #d8b040 2 2 1200 248 1200 380', 'line #d8b040 2 2 640 248 640 380', 'line #d8b040 2 2 785 248 785 380', 'line #d8b040 2 2 995 248 995 380')
for t_, x, y in TK: w('circle %s #0b0c0d %s 1.2' % (nums(x, y, 30), LINE), 'arc %s -2.4 2.4 #e8ebe6 1.2' % nums(x, y, 23)); F_.text(t_, x, y + 13, 9); w('line #e8ebe6 1.6 2 %s' % nums(x, y, x + 15 * math.sin(len(t_) + x), y - 15 * abs(math.cos(x))))
for i in range(11): F_.button(560 + i * 64, 416, ('PUMP', 'AUTO')[i % 2], '', '', 34, 20, 6, face='#4e3f14' if i % 2 else '#17191a')
for r, (t_, y) in enumerate((('AIR CONDITIONING', 530), ('ELECTRICS', 670), ('ENGINE CONTROL', 810))):
    w('frame 30 %d 1240 125 %s .8' % (y, LINE)); F_.text(t_, 650, y + 12, 8)
    for i in range(16): F_.button(80 + i * 76, y + 42, ('ON', 'OFF', 'AUTO', 'TRIP')[(i * 3 + r) % 4], '', '', 34, 20, 6, face=('#17191a', '#4e3f14', '#17191a', '#43130f')[(i * 3 + r) % 4])
    for i in range(11): bat(F_, 150 + i * 100, y + 90, (i * 7 + r) % 3 - 1)
    for i in range(12): w('knob %s %d 46 3 1.2 12 45' % (nums(100 + i * 100, y + 90, 15, 14), (i * 41 + r * 30) % 140 - 70))
w('mesh cabin')
exec(open(__file__.replace('shape_concorde.py', 'flightdeck_concorde.py'), encoding='utf-8').read())
# ---------------------------------------------------------------- columns with the curved wheels, pedals
for s, n_ in ((-1, 'L'), (1, 'R')): # control column: a thick grey tube, in front of it a black boss with a white ring, from it two arms to the handles, together like an M
    x = .45 * s; w('mesh yk' + n_); ct(spline([(x, FLOOR, -25.52), (x, .10, -25.498), (x, .30, -25.455), (x, .42, -25.418), (x, .468, -25.392)], 4), [.045] * 14 + [.044, .042, .037], 40, 28); w(c_box((x, .15, -25.4405), (.004, .50, .0015), 44)); w('pivot yk%s %s 0 1 0' % (n_, nums(x, .47, -25.35)))
    w('mesh wh' + n_); ct([(x, .47, z) for z in (-25.385, -25.345, -25.335, -25.3315)], [.043, .046, .046, .0425], 3, 36); ct([(x, .47, z) for z in (-25.3335, -25.3290, -25.3285)], [.0455, .0445, .0415], 45, 36, 0); ct([(x, .47, z) for z in (-25.332, -25.3275, -25.3255)], [.0405, .040, .031], 3, 36)
    cl([[(x + a, .47 + b, -25.347 + c) for a, c in rrect(hx_, hz, .010, 3)] for b, hx_, hz in ((.030, .034, .014), (.050, .031, .015), (.070, .034, .016), (.086, .040, .015), (.093, .036, .010))], 3, 1, 3, crease=.3); w(c_rbox((x, .47 + .092, -25.340), (.034, .012, .020), 4, .15))
    for q in (-1, 1): # arm, handle across its upper end
        P = [(x + q * a, .47 + b, -25.345 + c) for a, b, c in ((.018, .072, 0), (.046, .106, .004), (.071, .138, .010), (.087, .162, .015))]; ct(spline(P, 3), [.0155] * 10, 3, 20)
        P = [(x + q * a, .47 + b, -25.330 + c) for a, b, c in ((.068, .171, .002), (.080, .168, .002), (.106, .152, .006), (.130, .126, .014), (.146, .097, .024), (.151, .086, .028))]; ct(spline(P, 3), [.010, .0135, .0145] + [.0145] * 11 + [.0135, .012], 3, 22)
        w('box %s .024 .070 .020 %d 1 %s' % (nums(x + q * .066, .47 + .134, -25.322), 3, nums(0, 0, -q * math.sin(.36), math.cos(.36)))) # block with switches
        if q == s: w('box %s .015 .034 .005 4 1 %s' % (nums(x + q * .073, .47 + .144, -25.3105), nums(0, 0, -q * math.sin(.36), math.cos(.36)))); ct([(x + q * .056, .47 + .117, -25.313), (x + q * .056, .47 + .117, -25.307), (x + q * .056, .47 + .117, -25.305)], [.006, .006, .004], 45, 14)
    ct([(x - .072, .47 + .174, -25.332), (x - .067, .47 + .181, -25.329)], [.0055, .005], 18, 12); w('pivot wh%s %s 0 0 1' % (n_, nums(x, .47, -25.33)))
    MV.append('move yk%s R %s -.18 -25.52 1 0 0 yokep 9d' % (n_, f(x))); MV.append('move wh%s R %s -.18 -25.52 1 0 0 yokep 9d R %s .47 -25.33 0 0 1 yoker -60d' % (n_, f(x), f(x)))
for n_, q in (('L', -1), ('R', 1)): # pedals hang on arms that come out of the ceiling of the well
    w('mesh ped' + n_)
    for x in (-.45 + .11 * q, .45 + .11 * q): w(c_rbox((x, -.02, -26.0), (.10, .13, .025), 52, .12), *[c_rbox((x, -.066 + i * .023, -25.987), (.086, .009, .008), 3, .25) for i in range(5)]); ct(spline([(x, -.01, -26.008), (x, .10, -26.03), (x, .40, -26.13)], 3), .013, 4, 10)
w('mesh cabin')
for x in (-.45, .45): cl([[(x + math.cos(a / 20 * 2 * math.pi) * r, y, -25.505 + math.sin(a / 20 * 2 * math.pi) * r * 1.15) for a in range(20)] for y, r in ((FLOOR, .088), (FLOOR + .012, .086), (FLOOR + .018, .070), (FLOOR + .034, .076), (FLOOR + .042, .064), (FLOOR + .060, .070), (FLOOR + .070, .058), (FLOOR + .088, .063), (FLOOR + .098, .050), (FLOOR + .106, .046))], 51, 1, crease=.2) # leather gaiter
w('move cabin', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal', *MV)
