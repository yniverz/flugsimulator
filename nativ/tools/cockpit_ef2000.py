# Cockpit of the Eurofighter, read by shape_ef2000.py. Panels are plates in millimetres (see FORMAT.md, [cockpit]), the screens come from core/glassef.cpp
BG, INKW, LINE = '#33373a', '#e8ebe6', '#7d8487'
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
M_ = Pl((-.41, .738, -5.985), X3, PD, 820, 560, 0, 0, 2.6); w('paint 560 %s 0' % BG, 'face 0 0 820 560 0 42', 'block 0 0 820 560 -14 -.2 44 44')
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
M_.text('EUROFIGHTER', 410, 348, 4.2, LINE).text('9 g / -3 g   M 2,0   FAHRWERK 290 KT', 410, 358, 3.2, LINE)
for x, y in ((12, 12), (808, 12), (12, 360), (808, 360), (310, 108), (510, 108)): w('screw %s 3' % nums(x, y))
# ---------------------------------------------------------------- hood, projector and glass of the head-up display
def hood(z, k, y=0.0): return [(px_ * k, py_ + y, z) for px_, py_ in ((-.452, .500), (-.450, .640), (-.436, .722), (-.360, .752), (-.180, .760), (0, .762), (.180, .760), (.360, .752), (.436, .722), (.450, .640), (.452, .500))]
w(c_loft([hood(-6.74, .64, -.075), hood(-6.55, .80, -.035), hood(-6.25, .93, -.006), hood(-5.99, 1, 0), hood(-5.935, 1.0, -.004), hood(-5.925, .985, -.018), hood(-5.99, .96, -.030)], 44, 4, .5))
w(c_rbox((0, .765, -6.03), (.20, .075, .20), 3, .25), c_quad((-.075, .8035, -6.10), (.075, .8035, -6.10), (.070, .8035, -5.965), (-.070, .8035, -5.965), 37))
Z = -5.86; T0, T1, HW_ = 1.086, .7594, .19
for s in (-1, 1): w(c_tube([(s * .098, .760, -5.96), (s * .185, .790, Z), (s * .1915, .90, Z), (s * .1915, 1.03, Z)], [.007, .006, .004, .003], 3, 8))
w(c_tube([(-.19, T1 + .02, Z), (.19, T1 + .02, Z)], .005, 3, 8), 'mesh hud', 'quaduv %s %s %s %s 66 0 0 .25 0 .25 %.6f 0 %.6f' % (nums(-HW_, T0, Z), nums(HW_, T0, Z), nums(HW_, T1, Z), nums(-HW_, T1, Z), 440 / 1024, 440 / 1024), 'mesh cabin')
w(c_rbox((-.29, .775, -5.99), (.100, .030, .050), 3, .3), c_rbox((.29, .775, -5.99), (.100, .030, .050), 3, .3))
for k, (t_, x) in enumerate((('KRAFTSTOFF', 150), ('SAUERSTOFF', 670))): # blind panels below the screens
    M_.use(); w('frame %s %s .5' % (nums(x - 90, 380, 180, 120), LINE)); M_.text(t_, x, 390, 4)
    for i in range(8): M_.button(x - 60 + (i % 4) * 40, 415 + (i // 4) * 40, '', '', '', 20, 14)
# ---------------------------------------------------------------- consoles at the sides, sills with handles
for s in (-1, 1):
    C_ = Pl((-.545 if s < 0 else .245, .262, -5.86), X3, (0, 0, 1), 300, 1080, 0 if s < 0 else 900, 1600, 2.2); w('paint 1080 %s 0' % BG, 'face 0 0 300 1080 0 42', 'block 0 0 300 1080 -220 -.2 40 40')
    X = lambda v: v if s < 0 else 300 - v
    for y0, h, t_ in (((60, 200, 'TRIEBWERKE'), (300, 170, 'FUNK'), (490, 170, 'KRAFTSTOFF'), (680, 170, 'BORDNETZ')) if s < 0 else ((40, 150, 'NAVIGATION'), (210, 170, 'IFF'), (400, 170, 'KLIMA'), (590, 170, 'SAUERSTOFF'))): # blind panels with keys
        w('frame %s %s .5' % (nums(70, y0, 170, h), LINE)); C_.text(t_, 155, y0 + 8, 4)
        if s < 0 and y0 == 60: continue
        for i in range(8): C_.button(90 + (i % 4) * 40, y0 + 40 + (i // 4) * 44, '', '', '', 20, 14)
        w('knob %s 30 46 3 1.2 7 45' % nums(100, y0 + h - 34, 8, 12), 'knob %s -40 46 3 1.2 7 45' % nums(200, y0 + h - 34, 8, 12))
    w(c_tube([(.468 * s, .52, -6.02), (.462 * s, .535, -5.7), (.462 * s, .54, -5.2), (.452 * s, .56, -4.6)], .016, 44, 8))
# ---------------------------------------------------------------- two throttles side by side, stick in the middle, pedals
for n, x in (('thrL', -.345), ('thrR', -.300)): w('mesh ' + n, c_tube([(x, .20, -5.55), (x, .385, -5.55)], .008, 4), c_rbox((x, .405, -5.55), (.042, .050, .085), 3, .45), c_rbox((x + (.012 if n == 'thrR' else -.012), .425, -5.585), (.014, .014, .014), 45, .5), 'pivot %s %s .10 -5.55 1 0 0' % (n, f(x)))
w('hot thr -.322 .405 -5.55 .06', 'mesh cabin', c_box((-.322, .2645, -5.55), (.075, .004, .26), 3))
w('mesh stick', c_tube([(0, -.14, -5.66), (0, .10, -5.665), (0, .19, -5.645)], [.022, .018, .016], 3, 14), c_tube([(0, .175, -5.65), (0, .23, -5.64), (0, .29, -5.642), (0, .345, -5.662), (0, .372, -5.672)], [.019, .024, .021, .027, .020], 3, 18), c_box((0, .335, -5.692), (.014, .026, .014), 18), c_tube([(-.012, .37, -5.665), (-.012, .386, -5.668)], .005, 45, 10), c_tube([(.013, .368, -5.655), (.013, .380, -5.656)], .006, 18, 10))
w('mesh cabin', c_rbox((0, -.17, -5.66), (.17, .20, .22), 40, .2), c_tube([(0, -.09, -5.66), (0, -.04, -5.66)], [.055, .03], 44, 20))
for s, n in ((-1, 'pedL'), (1, 'pedR')): w('mesh ' + n, c_rbox((.17 * s, -.12, -6.28), (.12, .16, .03), 3, .3), c_tube([(.17 * s, -.32, -6.30), (.17 * s, -.14, -6.29)], .014, 4), 'pivot %s %s -.32 -6.3 1 0 0' % (n, f(.17 * s)))
w('move cabin', 'move hud', 'move thrL H thrL one 20d H thrL throttle -44d', 'move thrR H thrR one 20d H thrR throttle -44d', 'move stick R 0 -.14 -5.66 1 0 0 sticky 11d R 0 -.14 -5.66 0 0 1 stickx -11d', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal', *MV)
