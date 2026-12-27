# Cockpit of the Eurofighter, read by shape_ef2000.py. Panels are plates in millimetres (see FORMAT.md, [cockpit]), the screens come from core/glassef.cpp
BG, INKW, LINE = '#5b6063', '#e8ebe6', '#3c4144'
class Pl:
    n = 0
    def __init__(s, o, u, d, W_, H_, ax, ay, sc): s.o, s.u, s.d, s.sc = o, norm(u), norm(d), sc; s.n_ = norm(cross(s.d, s.u)); s.i = Pl.n; Pl.n += 1; w('plate %d %s %s %s %s %s 0' % (s.i, nums(*o), ' '.join('%.7f' % v for v in s.u + s.d), nums(W_, H_), nums(ax, ay), f(sc)))
    def use(s): w('plate %d' % s.i); return s
    def at(s, x, y, z=0): return add(add(add(s.o, mul(s.u, x / 1000)), mul(s.d, y / 1000)), mul(s.n_, z / 1000))
    def text(s, t, x, y, h=3, c=INKW, al=0): w('text "%s" %s %s %d .165' % (t, nums(x, y, h), c, al)); return s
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
M_ = Pl((-.41, .738, -5.985), X3, PD, 820, 560, 0, 0, 2.6); w('paint 560 %s 0' % BG, 'face 0 0 820 560 0 42', 'block 0 0 820 560 -14 -.2 44 44', *['line #44494c .7 %d %s' % (len(q) // 2, nums(*q)) for q in ((0, 96, 820, 96), (100, 96, 100, 372, 720, 372, 720, 96), (308, 96, 308, 128, 322, 142, 322, 372), (512, 96, 512, 128, 498, 142, 498, 372))])
def mhdd(cx, cy, i): # frame with soft keys around the screen
    a = 159; x, y = cx - a / 2, cy - a / 2; w('shade %s 3' % nums(x - 16, y - 16, a + 32, a + 34), 'block %s -1 9 52 52' % nums(x - 16, y - 16, a + 32, a + 34)); M_.screen(x, y, a, a, i * 512, 0, i * 512 + 512, 512, 9.6)
    for k in range(6):
        for (bx, by) in ((x + 14 + k * 26.2, y - 8), (x - 8, y + 14 + k * 26.2), (x + a + 8, y + 14 + k * 26.2)): w('block %s 9 12 3 3' % nums(bx - 4.5, by - 4.5, 9, 9))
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
w(c_quad((-.072, .8036, -6.08), (.072, .8036, -6.08), (.072, .8026, -5.965), (-.072, .8026, -5.965), 37))
Z = -5.86; T0, T1, HW_ = 1.086, .7594, .19
w(c_tube([(-.192, T1 + .006, Z), (.192, T1 + .006, Z)], .0045, 44, 12), 'mesh hud', 'quaduv %s %s %s %s 66 0 0 .25 0 .25 %.6f 0 %.6f' % (nums(-HW_, T0, Z), nums(HW_, T0, Z), nums(HW_, T1, Z), nums(-HW_, T1, Z), 440 / 1024, 440 / 1024), 'mesh cabin')
for k, (t_, x) in enumerate((('KRAFTSTOFF', 150), ('SAUERSTOFF', 670))): # blind panels below the screens
    M_.use(); w('frame %s %s .5' % (nums(x - 90, 380, 180, 120), LINE)); M_.text(t_, x, 390, 4)
    for i in range(8): M_.button(x - 60 + (i % 4) * 40, 415 + (i // 4) * 40, '', '', '', 20, 14)
# ---------------------------------------------------------------- consoles at the sides, sills with handles
for s in (-1, 1):
    C_ = Pl((-.545 if s < 0 else .245, .2622, -5.86), X3, (0, 0, 1), 300, 1080, 0 if s < 0 else 900, 1600, 2.2); w('paint 1080 %s 0' % BG, 'face 0 0 300 1080 0 42', 'line #44494c .7 2 62 0 62 1080', 'line #44494c .7 2 248 0 248 1080')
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
        w('shade %s 2' % nums(68, y0, 174, h), 'fill %s #4c5256' % nums(68, y0, 174, h), 'block %s -.2 1.3 44 42' % nums(68, y0, 174, h))
        for q in ((75, y0 + 7), (235, y0 + 7), (75, y0 + h - 7), (235, y0 + h - 7)): w('screw %s 2.6' % nums(*q))
        if t_: C_.text(t_, 155, y0 + 8, 4)
        if t_ == 'TRIEBWERKE': tog(92, 112, -1, 18); tog(92, 160, 1); tog(116, 160, 1); rot(103, 214, 9, -40)
        elif t_ == 'FUNK':
            win(88, y0 + 20, 70, 16)
            for i in range(12): key(92 + (i % 4) * 21, y0 + 62 + (i // 4) * 20, 15, 13)
            key(98, y0 + 138, 24, 12); key(130, y0 + 138, 24, 12)
        elif t_ == 'KRAFTSTOFF':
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
            tog(178, y0 + 50, 1); tog(208, y0 + 50, -1); rot(192, y0 + 118, 12, 40); key(104, y0 + 124, 30, 14, '#3a1512')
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
    if s < 0: w(c_tube([(x - .008, .428, -5.578), (x - .009, .438, -5.580)], [.0085, .0075], 46, 14), c_tube([(x - .009, .436, -5.580), (x - .009, .441, -5.581)], [.004, .0055], 3, 12), c_tube([(x + .009, .430, -5.556), (x + .009, .4365, -5.557)], .0055, 45, 14))
    else: w(c_tube([(x - .006, .429, -5.582), (x - .006, .437, -5.584)], .0060, 18, 14), c_tube([(x + .011, .429, -5.570), (x + .011, .4385, -5.572)], [.0085, .0075], 46, 14), c_tube([(x + .001, .428, -5.548), (x + .001, .4335, -5.549)], .0055, 3, 14))
    w('pivot %s %s .10 -5.55 1 0 0' % (n, f(x)))
# quadrant of the throttles: raised cover with two slots
w('hot thr -.322 .405 -5.55 .06', 'mesh cabin', c_loft([[(-.3225 + a * k, .2622 + h, -5.55 + b * k2) for a, b in rrect(-.046, .046, -.145, .145, .012, 3)] for h, k, k2 in ((0, 1.03, 1.01), (.010, 1, 1), (.0125, .97, .99), (.0135, .93, .98))], 44, 2, .4))
for x in (-.345, -.300): w(c_loft([[(x + a, .2759, -5.55 + b) for a, b in rrect(-.009 * k, .009 * k, -.118 * k, .118 * k, .008 * k, 3)] for k in (1, .3)], 5, 2, .4))
for z in (-5.665, -5.62, -5.575, -5.53, -5.485, -5.44): w(c_quad((-.326, .2761, z), (-.319, .2761, z), (-.319, .2761, z + .0015), (-.326, .2761, z + .0015), 45))
# stick: shaft, shaped grip with shelf for the hand, trigger, three thumb switches
w('mesh stick', c_tube([(0, -.14, -5.66), (0, .10, -5.665), (0, .172, -5.650)], [.019, .0155, .0145], 44, 18), c_loft([oval((cx, y, z), rx, rz, e, 20, fl, dy) for y, cx, z, rx, rz, e, fl, dy in (
    (.158, 0, -5.652, .0165, .0175, 1, 0, 0), (.163, 0, -5.651, .0205, .0225, 1, 0, 0), (.172, .002, -5.650, .0235, .0265, 1, 0, 0), (.180, .003, -5.649, .0225, .0255, 1, 0, 0), (.189, .001, -5.647, .0185, .0215, .95, 0, 0), (.215, 0, -5.643, .0175, .0215, .92, 0, 0), (.245, 0, -5.641, .0190, .0240, .90, 0, 0), (.275, 0, -5.643, .0182, .0228, .90, 0, 0),
    (.300, 0, -5.647, .0172, .0212, .88, 0, 0), (.320, 0, -5.652, .0185, .0218, .86, 0, .001), (.340, 0, -5.658, .0235, .0245, .82, 0, -.003), (.356, 0, -5.663, .0270, .0270, .78, 0, -.006), (.368, 0, -5.666, .0275, .0275, .76, 0, -.008), (.376, 0, -5.668, .0262, .0262, .78, 0, -.009), (.380, 0, -5.669, .0230, .0230, .82, 0, -.008), (.3815, 0, -5.669, .017, .017, .9, 0, -.006))], 3, 2, .3))
top = lambda x, z, h: (x, .3815 - .35 * (z + 5.669) + h, z + .33 * h)
for x, z, r, h, m, seg in ((0, -5.681, .0062, .008, 3, 14), (-.0135, -5.664, .0056, .0075, 46, 14), (.0135, -5.664, .0056, .0075, 46, 14), (0, -5.655, .0048, .004, 18, 14)): w(c_tube([top(x, z, -.003), top(x, z, h * .45), top(x, z, h * .55), top(x, z, h)], [r * .75, r * .7, r, r * .85], m, seg))
w(c_loft([[(a * k, y, z + b) for a, b in rrect(-.0062, .0062, -.004, .004, .003, 2)] for y, z, k in ((.338, -5.684, 1), (.328, -5.6875, 1), (.316, -5.6855, .95), (.305, -5.680, .9), (.297, -5.6765, .8))], 18, 3, .3)) # trigger
w('mesh cabin', c_loft([[(a * k, y, -5.66 + b * k) for a, b in rrect(-.085, .085, -.11, .11, .03, 4)] for y, k in ((-.336, 1.12), (-.325, 1.02), (-.30, 1), (-.10, .92), (-.085, .90), (-.078, .85), (-.076, .78))], 19, 2, .35)) # foot of the stick and its bellows
w(c_tube([(0, y, -5.66) for y in (-.078, -.066, -.061, -.0605, -.064, -.072)], [.074, .073, .068, .062, .0585, .057], 44, 32, 1, 0), c_tube([(0, -.0755, -5.66), (0, -.0745, -5.66)], .058, 5, 24))
bl = [(-.070, .043)] + [(-.062 + i * .0085, lerp(.045, .023, i / 13) + (.006 if i % 2 else 0)) for i in range(14)] + [(.056, .0205), (.060, .0195)] # the bellows tilt with the stick
w('mesh stick', c_tube([(0, y, lerp(-5.66, -5.664, clamp(y / .06, 0, 1))) for y, r in bl], [r for y, r in bl], 9, 24), 'mesh cabin')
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
