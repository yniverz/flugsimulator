# Cockpit of the Eurofighter, read by shape_ef2000.py. Panels are plates in millimetres (see FORMAT.md, [cockpit]), the screens come from core/glassef.cpp
BG, INKW, LINE, BLK = '#6f787f', '#ffffff', '#4a5156', '#303336' # blue-grey paint, lettering, joints, black upper panels. The game lets everything lighter than #747474 glow at night like lettering: paint has to stay below
def hazard(x, y, a, b, k=4.2): # yellow plate with black slanting bars
    w('fill %s #d9a61e' % nums(x, y, a, b)); q = -b
    while q < a:
        p = [(clamp(q + t, 0, a), clamp(q + t, 0, a) - q) for t in (0, b)]
        if p[1][0] - p[0][0] > .3: w('line #141414 %s 2 %s' % (f(k * .62), nums(x + p[0][0], y + p[0][1], x + p[1][0], y + p[1][1])))
        q += k * 1.9
class Pl:
    n = 0
    def __init__(s, o, u, d, W_, H_, ax, ay, sc): s.o, s.u, s.d, s.sc = o, norm(u), norm(d), sc; s.n_ = norm(cross(s.d, s.u)); s.i = Pl.n; Pl.n += 1; w('plate %d %s %s %s %s %s 0' % (s.i, nums(*o), ' '.join('%.7f' % v for v in s.u + s.d), nums(W_, H_), nums(ax, ay), f(sc)))
    def use(s): w('plate %d' % s.i); return s
    def at(s, x, y, z=0): return add(add(add(s.o, mul(s.u, x / 1000)), mul(s.d, y / 1000)), mul(s.n_, z / 1000))
    def text(s, t, x, y, h=3, c=INKW, al=0): w('text "%s" %s %s %d %s' % (t, nums(x, y, h), c, al, '.165' if s.i else '.20')); return s
    def hot(s, id_, x, y, z=5, r=.016): w('hot %s %s %s' % (id_, nums(*s.at(x, y, z)), f(r))); return s
    def button(s, x, y, a='', b='', l='', W_=13, H_=10, ts=2.6, face='#17191a'): w('button %s 3 "%s" "%s" "%s" "" %s 2.4 #e8ebe6 #e8ebe6 #5a6063 %s 0' % (nums(x, y, W_, H_), a, b, l, f(ts), face)); return s
    def screen(s, x, y, W_, H_, u0, v0, u1, v1, z): w('screen ' + nums(x, y, W_, H_, u0, v0, u1, v1, z)); return s
    def knob(s, id_, chan, x, y, r=8, z=12, m=46, k=3, l=''): # turning knob in its own part
        if l: s.text(l, x, y - r - 5, 2.6)
        w('mesh ' + id_); s.use(); w('knob %s 0 %d 3 1.2 %s 45' % (nums(x, y, r, z), m, f(r * .9)), 'mesh cabin'); w('pivot %s %s %s' % (id_, nums(*s.at(x, y)), nums(*s.n_))); MV.append('move %s H %s %s %sd' % (id_, id_, chan, f(k))); return s
MV = []
w('eye 0 .98 -5.15', 'art 4096 #22262a', 'mesh cabin')
X3 = (1, 0, 0); PD = (0, -.97, .243)
# ---------------------------------------------------------------- main panel: three screens, controls of the autopilot on top, gear and warnings at the sides
M_ = Pl((-.41, .738, -5.985), X3, PD, 820, 560, 0, 0, 2.6); w('paint 560 %s 0' % BG, 'fill 0 0 820 96 ' + BLK, 'fill 0 96 100 280 ' + BLK, 'fill 720 96 100 280 ' + BLK, 'fill 0 392 296 168 #1a1c1e', 'fill 524 392 296 168 #1a1c1e', 'face 0 0 820 560 0 42', 'block 0 0 820 560 -14 -.2 44 44', *['line #44494c .7 %d %s' % (len(q) // 2, nums(*q)) for q in ((0, 96, 820, 96), (100, 96, 100, 372, 720, 372, 720, 96), (308, 96, 308, 128, 322, 142, 322, 372), (512, 96, 512, 128, 498, 142, 498, 372))])
def mhdd(cx, cy, i): # frame with soft keys around the screen
    a = 159; x, y = cx - a / 2, cy - a / 2; w('shade %s 3' % nums(x - 16, y - 16, a + 32, a + 34), 'fill %s #707980' % nums(x - 16, y - 16, a + 32, a + 34), 'block %s -1 9 44 42' % nums(x - 16, y - 16, a + 32, a + 34), *['screw %s 1.8' % nums(x + q * a, y + r * a) for q, r in ((-.07, -.07), (1.07, -.07), (-.07, 1.08), (1.07, 1.08))]); M_.screen(x, y, a, a, i * 512, 0, i * 512 + 512, 512, 9.6)
    for k in range(6):
        for (bx, by) in ((x + 14 + k * 26.2, y - 8), (x - 8, y + 14 + k * 26.2), (x + a + 8, y + 14 + k * 26.2)): w('fill %s #3a4044' % nums(bx - 5.3, by - 5.3, 10.6, 10.6), 'block %s 9 11.5 3 3' % nums(bx - 4.6, by - 4.6, 9.2, 9.2))
    for k in (0, 1): w('knob %s 0 46 1 1 4 45' % nums(x + 12 + k * (a - 24), y + a + 10, 5, 15))
mhdd(196, 214, 1); mhdd(410, 238, 2); mhdd(624, 214, 3)
M_.hot('ndrange', 410, 238, 10, .07).hot('terr', 331, 330, 10, .02).hot('mwarn', 624, 214, 10, .06)
# autopilot: four windows with a knob each, three lit keys
for k, (n, id_, ch, x, kk) in enumerate((('FAHRT KT', 'kSpd', 'selspd', 236, 3), ('KURS', 'kHdg', 'selhdg', 296, 3), ('HÖHE FT', 'kAlt', 'selalt', 524, 8), ('V/S X100', 'kVs', 'vscale', 584, 60))):
    n = n.replace('Ö', 'O'); w('fill %s #050606' % nums(x - 24, 21, 48, 16)); M_.screen(x - 23, 22, 46, 13, k * 128, 444, k * 128 + 128, 480, .5); M_.text(n, x, 15, 3.2); M_.knob(id_, ch, x, 56, 8.5, 13, 46, kk); M_.hot(id_, x, 56, 10, .022)
for k, (id_, x) in enumerate((('ap', 372), ('athr', 410), ('appr', 448))): w('shade %s 2' % nums(x - 15, 30, 30, 18), 'block %s 0 4 3 3' % nums(x - 14, 31, 28, 16)); M_.screen(x - 12.5, 32.5, 25, 13, k * 64, 480, k * 64 + 64, 512, 4.3); M_.hot(id_, x, 39, 5, .018)
M_.text('AP', 372, 25, 3).text('AUTOSCHUB', 410, 25, 3).text('ILS', 448, 25, 3)
# left edge: undercarriage with three lamps; right edge: lights, brightness; below: engines, parking brake
M_.text('FAHRWERK', 60, 128, 3.4)
for k, x, y in ((3, 60, 142), (4, 47, 158), (5, 73, 158)): M_.screen(x - 10, y - 5, 20, 10, k * 64, 480, k * 64 + 64, 512, .6)
w('fill 54 176 12 74 #050606'); M_.text('EIN', 80, 182, 2.8).text('AUS', 80, 244, 2.8).hot('gear', 60, 214, 30, .035)
w('mesh gearLv'); M_.use(); g0 = M_.at(60, 213, -20); w(c_tube([g0, M_.at(60, 213, 32)], .0042, 4, 10), c_tube([M_.at(52, 213, 38), M_.at(68, 213, 38)], .0125, 3, 22), c_tube([M_.at(51.6, 213, 38), M_.at(52, 213, 38)], .0085, 18, 18), 'pivot gearLv %s 1 0 0' % nums(*g0), 'mesh cabin'); M_.use(); MV.append('move gearLv H gearLv gearlv -26d')
w('shade 742 128 36 20 2'); M_.screen(742, 128, 36, 20, 448, 480, 512, 512, 1); M_.text('WARNUNG', 760, 122, 3).hot('mwarn', 760, 138, 5, .02)
for k, (id_, hot, t_, y) in enumerate((('s_land', 'ltg', 'LANDELICHT', 178), ('s_nav', 'l_nav', 'POSITION', 218), ('s_strobe', 'l_strobe', 'BLITZER', 258), ('s_beacon', 'l_beacon', 'WARNLICHT', 298))): # small levers
    M_.text(t_, 760, y - 15, 2.8); w('mesh ' + id_); M_.use(); w('toggle %s 760 %s 0 15 6 0 0' % (id_, f(y)), 'mesh cabin', 'pivot %s %s 1 0 0' % (id_, nums(*M_.at(760, y)))); M_.use().hot(hot, 760, y, 8, .017); MV.append('move %s H %s %s 24d' % (id_, id_, {'s_land': 'land', 's_nav': 'nav', 's_strobe': 'strobe', 's_beacon': 'beacon'}[id_]))
M_.knob('kFlood', 'flood', 742, 338, 6, 10, 46, 1, 'FLUT').hot('flood', 742, 338, 6, .016); M_.knob('kInt', 'integ', 778, 338, 6, 10, 46, 1, 'SCHRIFT').hot('integ', 778, 338, 6, .016)
M_.button(48, 300, 'TRIEBW', 'AN/AUS', '', 26, 16, 3.4, '#3a1512').hot('eng', 48, 300, 4, .02).button(48, 332, 'PARK', 'BREMSE', '', 26, 16, 3.4, '#3a3212').hot('park', 48, 332, 4, .02)
M_.text('EUROFIGHTER', 410, 348, 4.2, '#a9afb0').text('9 g / -3 g   M 2,0   FAHRWERK 290 KT', 410, 358, 3.2, '#a9afb0')
for x, y in ((12, 12), (808, 12), (12, 360), (808, 360), (310, 108), (510, 108)): w('screw %s 3' % nums(x, y))
# ---------------------------------------------------------------- lens and glass of the head-up display, the housing and its arms are in interior_ef2000.py
w(c_loft([[(x, .7634, z) for x, z in HL] for HL in (rrect(-.100, .100, -6.085, -5.965, .02, 4), rrect(-.099, .099, -6.084, -5.966, .02, 4))], 3, 2, .5)) # lens of the projector, flush in the deck
Z = -5.86; T0, T1, HW_ = 1.086, .7594, .19
w(c_tube([(-.192, T1 + .006, Z), (.192, T1 + .006, Z)], .0045, 44, 12), 'mesh hud', 'quaduv %s %s %s %s 66 0 0 .25 0 .25 %.6f 0 %.6f' % (nums(-HW_, T0, Z), nums(HW_, T0, Z), nums(HW_, T1, Z), nums(-HW_, T1, Z), 440 / 1024, 440 / 1024), 'mesh cabin', c_loft([[(x * k, .93 + (y - .93) * k, -5.8635) for x, y in HG] for k in (1, .999)], 61, 2, .5)) # the plate itself: clear glass, a little behind the picture
# pedestal between the legs: sloping panel with keys below the middle screen, body that carries the stick; all of it without function
PE = Pl((-.092, .372, -5.900), X3, (0, -.272, .112), 184, 294, 2300, 0, 3); w('paint 294 #727b82 0', 'face 0 0 184 294 0 42', 'line #4a5156 .8 5 6 6 178 6 178 288 6 288 6 6')
for q in ((11, 11), (173, 11), (11, 283), (173, 283), (11, 147), (173, 147)): w('screw %s 2.4' % nums(*q))
for i in range(3): w('knob %s 0 13 3 1 5 45' % nums(34 + i * 24, 34 + (i % 2) * 10, 7))
hazard(126, 20, 38, 38); w('circle 145 39 14 #1a1c1e #1a1c1e 1', 'cylinder 145 39 12 11.5 .3 5 46 28 0 145 39', 'block 138.5 32.5 13 13 .3 4 3 3')
for i in range(3):
    for j in range(4): PE.button(28 + i * 24, 78 + j * 21, W_=15, H_=12, ts=2.4)
for i in range(4): PE.button(120 + (i % 2) * 26, 82 + (i // 2) * 24, W_=17, H_=13, ts=2.4)
for i in range(3): w('toggle cabin %s 1 11 4 0 0' % nums(118 + i * 21, 140))
w('line #e8ebe6 .6 4 20 170 20 174 84 174 84 170')
for t in (1, -1): w(c_quad((.0921 * t, .3725, -5.9005), (.0921 * t, .100, -5.788), (.098 * t, -.335, -5.80), (.098 * t, -.335, -5.96), 50), c_quad((.0921 * t, .3725, -5.9005), (.098 * t, -.335, -5.96), (.0921 * t, .30, -5.96), (.0921 * t, .374, -5.96), 50))
# ---------------------------------------------------------------- consoles at the sides, sills with handles
for s in (-1, 1):
    C_ = Pl((-.545 if s < 0 else .245, .2622, -5.86), X3, (0, 0, 1), 300, 1080, 0 if s < 0 else 900, 1600, 2.2); w('paint 1080 #5f676d 0', 'face 0 0 300 1080 0 42', 'line #44494c .7 2 62 0 62 1080', 'line #44494c .7 2 248 0 248 1080')
    X = lambda v: v if s < 0 else 300 - v
    for x_ in (9, 291): # fasteners along both edges
        for y in range(25, 1080, 105): w('screw %s 2.6' % nums(X(x_), y))
    def key(x, y, a=16, b=12, fc='#17191a'): C_.button(x, y, '', '', '', a, b, 2.6, fc)
    def rot(x, y, r=8, ang=30, m=46): # turning switch with a scale
        for q in range(-120, 121, 40): t = q * D; w('line #e8ebe6 .6 2 %s' % nums(x + math.sin(t) * r * 1.45, y - math.cos(t) * r * 1.45, x + math.sin(t) * r * 1.75, y - math.cos(t) * r * 1.75))
        w('knob %s %d %d 3 1.2 %s 45' % (nums(x, y, r, 13), ang, m, f(r * .9)))
    def tog(x, y, p=1, guard=''): # lever, or a hinged cover above it
        w('toggle cabin %s %d 13 5 0 0' % (nums(x, y), p))
        if guard: w('block %s 1.2 12 %s %s' % (nums(x - 6.5, y - 13, 13, 25), guard, guard), 'cylinder %s 3 3 1.2 5 3 12 1 %s' % (nums(x, y - 15), nums(x, y - 15)))
    def win(x, y, a, b): w('fill %s #08090a' % nums(x, y, a, b), 'block %s 1.2 3.2 3 5' % nums(x, y, a, b))
    for y0, h, t_ in (((60, 200, 'TRIEBWERKE'), (300, 170, 'FUNK'), (490, 170, 'KRAFTSTOFF'), (680, 170, 'BORDNETZ'), (870, 185, '')) if s < 0 else ((40, 150, 'NAVIGATION'), (210, 170, 'IFF'), (400, 170, 'KLIMA'), (590, 170, 'SAUERSTOFF'), (780, 270, ''))): # raised panels, each held by four fasteners
        w('shade %s 2' % nums(68, y0, 174, h), 'fill %s #727b82' % nums(68, y0, 174, h), 'block %s -.2 1.3 44 42' % nums(68, y0, 174, h))
        for q in ((75, y0 + 7), (235, y0 + 7), (75, y0 + h - 7), (235, y0 + h - 7)): w('screw %s 2.6' % nums(*q))
        if t_: C_.text(t_, 155, y0 + 8, 4)
        if y0 in (60, 40): w('circle 200 26 17 #101112 #2a2d30 3', 'cylinder 200 26 19 19 .2 3 3 32 0 200 26', *['line #2f3336 1.1 2 %s' % nums(200 - math.sqrt(225 - q * q), 26 + q, 200 + math.sqrt(225 - q * q), 26 + q) for q in (-11, -7, -3, 1, 5, 9, 13)]) # loudspeaker
        if t_ == 'TRIEBWERKE': hazard(80, 92, 24, 36); tog(92, 112, -1, 18); tog(92, 160, 1); tog(116, 160, 1); rot(103, 214, 9, -40)
        elif t_ == 'FUNK':
            win(88, y0 + 20, 70, 16)
            for i in range(12): key(92 + (i % 4) * 21, y0 + 62 + (i // 4) * 20, 15, 13)
            key(98, y0 + 138, 24, 12); key(130, y0 + 138, 24, 12)
        elif t_ == 'KRAFTSTOFF':
            hazard(84, y0 + 30, 24, 36); hazard(198, y0 + 30, 24, 36)
            for i in range(4): tog(96 + i * 38, y0 + 48, 1 if i != 2 else -1, 46 if i in (0, 3) else '')
            w('line #e8ebe6 .7 4 %s' % nums(96, y0 + 82, 96, y0 + 90, 210, y0 + 90, 210, y0 + 82), 'line #e8ebe6 .7 2 %s' % nums(153, y0 + 90, 153, y0 + 104)); rot(153, y0 + 128, 13, 0); key(98, y0 + 130, 22, 14); key(208, y0 + 130, 22, 14)
        elif t_ == 'BORDNETZ':
            for i in range(8): tog(96 + (i % 4) * 38, y0 + 46 + (i // 4) * 44, 1 if i not in (3, 6) else -1)
            for i in range(4): key(96 + i * 38, y0 + 136, 22, 13)
        elif t_ == 'NAVIGATION':
            win(86, y0 + 20, 138, 15)
            for i in range(18): key(94 + (i % 6) * 24.4, y0 + 56 + (i // 6) * 26, 17, 15)
        elif t_ == 'IFF':
            for i in range(4): win(92 + i * 34, y0 + 26, 20, 14); w('knob %s 0 3 1 1 4 45' % nums(102 + i * 34, y0 + 56, 5, 9))
            rot(112, y0 + 108, 12, -80); rot(196, y0 + 108, 12, 40); tog(154, y0 + 100, 1, 18); key(112, y0 + 148, 26, 12); key(196, y0 + 148, 26, 12)
        elif t_ == 'KLIMA':
            for x_, q in ((108, -20), (200, 60)): rot(x_, y0 + 62, 15, q); w('arc %s -2.1 -.4 #4d7fb8 1.4' % nums(x_, y0 + 62, 29), 'arc %s .4 2.1 #b8503c 1.4' % nums(x_, y0 + 62, 29))
            for i in range(4): tog(98 + i * 37, y0 + 130, 1 if i % 2 else -1)
        elif t_ == 'SAUERSTOFF':
            w('circle %s #08090a #22262a 2' % nums(110, y0 + 56, 22), 'arc %s -2.2 2.2 #e8ebe6 .9' % nums(110, y0 + 56, 17), 'line #e8ebe6 1.2 2 %s' % nums(110, y0 + 56, 122, y0 + 45)); w('cylinder %s 24 24 1.3 4 3 40 0 %s' % (nums(110, y0 + 56), nums(110, y0 + 56)))
            hazard(86, y0 + 110, 36, 28); tog(178, y0 + 50, 1); tog(208, y0 + 50, -1); rot(192, y0 + 118, 12, 40); key(104, y0 + 124, 30, 14, '#3a1512')
        else: # covers and sockets beside the seat
            w('block %s 1.3 4 44 42' % nums(84, y0 + 20, 92, h - 40))
            for q in ((90, y0 + 26), (170, y0 + 26), (90, y0 + h - 26), (170, y0 + h - 26)): w('screw %s 2.2' % nums(*q))
            for i in range(3): w('cylinder %s 10 9 1.3 7 46 20 1 %s' % (nums(206, y0 + 38 + i * 40), nums(206, y0 + 38 + i * 40)), 'cylinder %s 6 6 7 7.3 5 16 1 %s' % (nums(206, y0 + 38 + i * 40), nums(206, y0 + 38 + i * 40)))
# ---------------------------------------------------------------- two throttles side by side, stick in the middle, pedals
# ring of points round a line through the grip: centre, half sizes across and along, turned about the upright axis
def oval(c, rx, rz, e=1.0, n=18, flat=0.0, dy=0.0): # e < 1 squares it, flat cuts the side to the pilot, dy tilts it
    o = []
    for i in range(n): a = i / n * 2 * math.pi; s_, c_ = math.sin(a), math.cos(a); X, Z_ = math.copysign(abs(c_) ** e, c_) * rx, math.copysign(abs(s_) ** e, s_) * rz; Z_ = min(Z_, rz * (1 - flat)); o.append((c[0] + X, c[1] + dy * Z_ / rz, c[2] + Z_))
    return o
GR = curve([(-.053, -.004), (-.051, .012), (-.036, .027), (-.012, .031), (.014, .026), (.036, .013), (.045, -.002), (.040, -.018), (.022, -.026), (.004, -.022), (-.014, -.026), (-.032, -.022), (-.045, -.020)], 2, True) # side view of a throttle grip: thumb rest in front, two finger hollows below
for n, x, s in (('thrL', -.345, -1), ('thrR', -.300, 1)):
    g = lambda dx, k: [(x + s * dx, .405 + b * k, -5.55 + a * (1 + (k - 1) * .6)) for a, b in GR]
    w('mesh ' + n, c_loft([[(x + a * k, y, -5.55 + b * k) for a, b in rrect(-.0055, .0055, -.017, .017, .004, 2)] for y, k in ((.20, 1), (.39, .85))], 46, 0, .5), c_loft([g(-.0205, .55), g(-.0212, .90), g(-.0195, 1), (g)(.012, 1), g(.018, .95), g(.022, .82), g(.024, .60)], 3, 3, .35))
    if s < 0: w(c_tube([(x - .008, .428, -5.578), (x - .009, .438, -5.580)], [.0085, .0075], 46, 14), c_tube([(x - .009, .436, -5.580), (x - .009, .441, -5.581)], [.004, .0055], 3, 12), c_tube([(x + .009, .430, -5.556), (x + .009, .4365, -5.557)], .0055, 46, 14))
    else: w(c_tube([(x - .006, .429, -5.582), (x - .006, .437, -5.584)], .0060, 46, 14), c_tube([(x + .011, .429, -5.570), (x + .011, .4385, -5.572)], [.0085, .0075], 46, 14), c_tube([(x + .001, .428, -5.548), (x + .001, .4335, -5.549)], .0055, 3, 14))
    w('pivot %s %s .10 -5.55 1 0 0' % (n, f(x)))
# quadrant of the throttles: raised cover with two slots
w('hot thr -.322 .405 -5.55 .06', 'mesh cabin', c_loft([[(-.3225 + a * k, .2622 + h, -5.55 + b * k2) for a, b in rrect(-.046, .046, -.145, .145, .012, 3)] for h, k, k2 in ((0, 1.03, 1.01), (.010, 1, 1), (.0125, .97, .99), (.0135, .93, .98))], 44, 2, .4))
for x in (-.345, -.300): w(c_loft([[(x + a, .2759, -5.55 + b) for a, b in rrect(-.009 * k, .009 * k, -.118 * k, .118 * k, .008 * k, 3)] for k in (1, .3)], 5, 2, .4))
for z in (-5.665, -5.62, -5.575, -5.53, -5.485, -5.44): w(c_quad((-.326, .2761, z), (-.319, .2761, z), (-.319, .2761, z + .0015), (-.326, .2761, z + .0015), 45))
# stick: shaft, shaped grip with shelf for the hand, trigger, three thumb switches
SZ = -5.655 # axis of the grip
w('mesh stick', c_tube([(0, -.14, -5.66), (0, .10, -5.658), (0, .150, SZ)], [.019, .018, .018], 44, 18),
  c_tube([(0, y, SZ) for y in (.142, .1425, .147, .152, .164, .166, .1665)], [.026, .030, .0315, .0290, .0290, .0305, .027], 4, 36, 1, 0), # metal collar
  *[c_loft([[(math.cos(a + b) * r, y, SZ + math.sin(a + b) * r) for b in (-.05, .05) for r in ((.0285, .0312) if b < 0 else (.0312, .0285))] for y in (.1645, .1690)], 4, 3, .9) for a in [k * math.pi / 14 for k in range(28)]],
  c_loft([oval((cx, y, SZ + z), rx, rz, e, 28, 0, dy) for y, cx, z, rx, rz, e, dy in (
    (.160, 0, 0, .0262, .0262, 1, 0), (.176, 0, 0, .0262, .0265, 1, 0), (.196, 0, 0, .0258, .0265, .95, 0), (.216, 0, .001, .0245, .0268, .92, 0), (.236, -.001, .003, .0240, .0272, .90, 0), (.256, -.003, .005, .0250, .0285, .90, 0), (.274, -.005, .005, .0262, .0290, .88, 0), (.288, -.006, .003, .0262, .0280, .86, 0),
    (.298, -.006, .001, .0258, .0270, .84, 0), (.302, -.0055, 0, .0235, .0250, .86, 0), (.306, -.002, -.003, .0205, .0225, .9, 0), (.318, 0, -.006, .0190, .0220, .95, 0), (.332, 0, -.012, .0200, .0225, .95, 0), (.345, 0, -.020, .0215, .0215, .95, 0))], 3, 3, .3)) # hand part with a shoulder for the thumb on the left
HN_ = norm((0, .62, .785)); HV = norm(cross(HN_, (1, 0, 0))); HV = HV if HV[1] > 0 else mul(HV, -1); HC = (0, .3520, SZ - .006)
hp = lambda x, v, d: add(HC, add((x, 0, 0), add(mul(HV, v), mul(HN_, d)))) # head: x to the right, v up along its face, d out of the face
HO = curve([(-.016, -.044), (0, -.047), (.016, -.044), (.026, -.030), (.040, -.014), (.045, .006), (.041, .026), (.026, .040), (0, .044), (-.026, .040), (-.041, .026), (-.045, .006), (-.040, -.014), (-.026, -.030)], 2, True)
w(c_loft([[hp(x * k, (v - .004) * k * m + .004 - o, d) for x, v in HO] for d, k, m, o in ((.0002, .30, 1, 0), (0, .90, 1, 0), (-.0012, .965, 1, 0), (-.004, 1, 1, 0), (-.018, 1.02, 1, 0), (-.034, 1.0, .98, .001), (-.050, .93, .95, .003), (-.063, .80, .92, .006), (-.073, .60, .90, .008), (-.079, .34, .9, .010), (-.081, .06, .9, .010))], 3, 3, .3))
pin = lambda x, v, r, h, m, seg=16, b=-.001: c_tube([hp(x, v, d) for d in (b, h * .6, h)], [r, r, r * .84], m, seg)
w(pin(-.0215, .010, .0118, .0035, 44, 24), pin(-.0215, .010, .0070, .0050, 3, 18), *[c_loft([[hp(-.0215 + math.cos(a + b) * r, .010 + math.sin(a + b) * r, d) for b in (-.26, .26) for r in ((.0080, .0115) if b < 0 else (.0115, .0080))] for d in (.002, .0085)], 3, 3, .9) for a in [k * math.pi / 2.5 + .3 for k in range(5)]]) # five-toothed hat
w(c_loft([[hp(.0065 + a, .030 + b, d) for a, b in rrect(-.0080 * k, .0080 * k, -.0130 * k, .0130 * k, .002, 2)] for d, k in ((-.002, 1), (.0060, 1), (.0078, .9))], 44, 3, .5), *[c_loft([[hp(.0065 + a, .030 - .0105 + q * .0026 + b, d) for a, b in ((-.0070, -.0008), (.0070, -.0008), (.0070, .0008), (-.0070, .0008))] for d in (.007, .0092)], 3, 3, .9) for q in range(9)]) # ribbed slide
w(c_loft([[hp(.0230 + a, .008 + b, d) for a, b in rrect(-.0095 * k, .0095 * k, -.0120 * k, .0120 * k, .0015, 2)] for d, k in ((-.002, 1), (.0012, 1), (.0016, .94))], 44, 3, .5), c_loft([[hp(.0200 + a, .008 + b, d) for a, b in rrect(-.0048 * k, .0048 * k, -.0105 * k, .0105 * k, .0012, 2)] for d, k in ((-.001, 1), (.0060, 1), (.0070, .85))], 3, 3, .5))
w(pin(-.0095, -.0135, .0052, .0012, 44), pin(-.0095, -.0135, .0036, .0042, 3), pin(.0030, -.0295, .0092, .0012, 5, 24), pin(.0030, -.0295, .0052, .0034, 44, 20), pin(.0030, -.0295, .0030, .0040, 3))
w(c_tube([(-.0215, y, SZ - .004) for y in (.297, .311, .3115, .314, .3165, .319, .3215, .324, .3255)], [.0034, .0034, .0055, .0066, .0062, .0070, .0062, .0056, .003], 3, 16), c_tube([(-.0135, .2985, SZ + .016), (-.0135, .3035, SZ + .016)], [.0052, .0040], 44, 16)) # knob and button on the shoulder
w(c_loft([[(a, y, SZ + b) for a, b in curve([(-.026, -.022), (-.026, .010), (-.014, .032), (.012, .038), (.038, .034), (.050, .020), (.048, -.006), (.034, -.022), (0, -.027)], 2, True)] for y in (.196, .1975, .208, .2105)], 3, 3, .5), c_tube([(.036, .206, SZ - .004), (.036, .232, SZ - .004)], .0042, 44, 14),
  c_loft([[(.0385 + a * k, y, SZ + b * k) for a, b in rrect(-.0100, .0100, -.022, .022, .008, 3)] for y, k in ((.229, .92), (.231, 1), (.2345, 1), (.2365, .92))], 3, 3, .5)) # shelf for the hand, paddle
w(c_loft([[(a * k, y, SZ + z + b) for a, b in rrect(-.0060, .0060, -.004, .004, .003, 2)] for y, z, k in ((.330, -.036, 1), (.318, -.041, 1), (.306, -.040, .95), (.296, -.034, .85))], 3, 3, .3), 'fbox %s 44 .0015 2 0' % nums(0, .255, SZ - .030, .014, .022, .012)) # trigger, switch for the ring finger
w('mesh cabin', c_loft([[(a * k, y, -5.665 + b) for a, b in rrect(-.098, .098, -.140, .125, .02, 4)] for y, k in ((-.336, 1.02), (.040, .96), (.052, .95), (.0585, .92), (.060, .88))], 50, 2, .35), c_loft([[(a * k, .0605 + h, -5.655 + b * k) for a, b in rrect(-.076, .076, -.088, .088, .020, 3)] for h, k in ((-.003, 1), (.0015, 1), (.0022, .97))], 46, 2, .5), *[c_tube([(x, .062, -5.655 + z), (x, .0636, -5.655 + z)], .0034, 4, 10) for x in (-.066, .066) for z in (-.078, .078)]) # body in front of the seat that carries the stick
bl = [(.050, .040), (.064, .0415)] + [(.068 + i * .0062, .0335 - i * .0005 + (.0035 if i % 2 else 0)) for i in range(12)] + [(.143, .027)] # rubber boot, moves with the stick
w('mesh stick', c_tube([(0, y, lerp(-5.659, SZ, y / .15)) for y, r in bl], [r for y, r in bl], 9, 28), 'mesh cabin')
for s, n in ((-1, 'pedL'), (1, 'pedR')): # pedals: tread with ribs, brake part above, arm
    x = .17 * s; pl = lambda a, y, h: (x + a, y, -6.284 - (y + .12) * .16 + h)
    w('mesh ' + n, c_loft([[pl(a * k, -.118 + b * k, h) for a, b in rrect(-.058, .058, -.082, .082, .014, 3)] for h, k in ((-.010, .94), (-.006, 1), (.006, 1), (.010, .96))], 44, 3, .4), *[c_loft([[pl(a * k, y + b * k, h) for a, b in rrect(-.050, .050, -.0045, .0045, .004, 2)] for h, k in ((.009, 1), (.0135, .8))], 4, 2, .5) for y in (-.18, -.155, -.13, -.105, -.08, -.055)], c_tube([(x, -.32, -6.30), (x, -.19, -6.295), (x, -.12, -6.300)], [.014, .012, .012], 4, 14), 'pivot %s %s -.32 -6.3 1 0 0' % (n, f(x)))
# ---------------------------------------------------------------- what only the pilot sees: controls without function on the consoles and the walls
w('mesh cabin')
def stripes(P, r, k=2, seg=8, skip=0): # yellow bands round a black tube: material 11 is yellow where u is 1
    R_ = []
    for i, p in enumerate(P): d = norm(sub(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)])); u = (1, 0, 0) if abs(d[2]) > .8 else (0, 0, 1); s_ = norm(cross(d, u)); u = cross(s_, d); R_.append([add(mul(s_, math.cos(j / seg * 2 * math.pi)), mul(u, math.sin(j / seg * 2 * math.pi))) for j in range(seg)])
    for i in range(skip, len(P) - 1 - skip, k):
        for j in range(seg): a, b = R_[i], R_[i + 1]; e = (j + 1) % seg; w('sq %s 11 1 0 1 0 1 0 1 0 %s %s' % (' '.join(nums(*add(q, mul(n_, r))) for q, n_ in ((P[i], a[j]), (P[i + 1], b[j]), (P[i + 1], b[e]), (P[i], a[e]))), ' '.join('%.2f' % v for v in a[j]), ' '.join('%.2f' % v for v in a[e])))
stripes(EH, .0091, 3, 8, 3)
# handle that throws the canopy off (left wall), air hose with its coupling (right), blind placards on the equipment boxes
CJ = curve([inward(.300, -5.72, .004), inward(.330, -5.715, .030), inward(.372, -5.715, .036), inward(.400, -5.715, .028), inward(.410, -5.72, .002)], 5); CJ = [(-x, y, z) for x, y, z in CJ]; w(c_tube(CJ, .0068, 3, 12)); stripes(CJ, .0073, 4, 8, 2)
HS = even(curve([(.372, .262, -4.90), (.372, .300, -4.905), (.350, .335, -4.93), (.305, .345, -4.97), (.262, .325, -5.00), (.240, .285, -5.015), (.236, .235, -5.02)], 10), 46)
w(c_tube([(.372, .262, -4.90), (.372, .284, -4.902)], [.024, .021], 4, 22), c_tube(HS, [.0145 if i % 2 else .0118 for i in range(47)], 9, 16))
w('move cabin', 'move hud', 'move thrL H thrL one 20d H thrL throttle -44d', 'move thrR H thrR one 20d H thrR throttle -44d', 'move stick R 0 -.14 -5.66 1 0 0 sticky 11d R 0 -.14 -5.66 0 0 1 stickx -11d', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal', *MV)
