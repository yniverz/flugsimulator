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
# ---------------------------------------------------------------- main panel: three screens, the middle one lower; left the key panel and the data entry panel, right the standby instrument
M_ = Pl((-.41, .738, -5.985), X3, PD, 820, 560, 0, 0, 2.6); w('paint 560 %s 0' % BG, 'fill 0 0 820 126 ' + BLK, 'fill 0 96 106 240 ' + BLK, 'fill 714 96 106 240 ' + BLK, 'fill 0 392 296 168 #1a1c1e', 'fill 524 392 296 168 #1a1c1e', 'face 0 0 820 560 0 42', 'block 0 0 820 560 -14 -.2 44 44', *['line #44494c .7 %d %s' % (len(q) // 2, nums(*q)) for q in ((0, 126, 820, 126), (106, 336, 300, 336, 306, 376, 514, 376, 520, 336, 714, 336))])
def mhdd(cx, cy, i): # frame with soft keys at the sides and below, turning knobs in the lower corners, lock below
    a = 159; x, y = cx - a / 2, cy - a / 2; F_ = (x - 16, y - 5, a + 32, a + 25); w('shade %s 3' % nums(*F_), 'fill %s #707980' % nums(*F_), 'block %s -1 9 44 42' % nums(*F_)); M_.screen(x, y, a, a, i * 512, 0, i * 512 + 512, 512, 9.6)
    for bx, by in [(x + q, y + 12 + k * 26.4) for q in (-8, a + 8) for k in range(6)] + [(cx + k * 23, y + a + 10) for k in range(-2, 3)]: w('fill %s #3a4044' % nums(bx - 5.3, by - 5.3, 10.6, 10.6), 'block %s 9 11.5 3 3' % nums(bx - 4.6, by - 4.6, 9.2, 9.2))
    for k in (-1, 1): w('knob %s 0 46 1 1 4 45' % nums(cx + k * (a / 2 + 5), y + a + 11, 6, 17), 'line #cfd3d3 .5 2 %s' % nums(cx + k * 64 - 2, y + a + 10, cx + k * 64 + 2, y + a + 10))
    w('cylinder %s 7 6 -1 4 4 18 1 %s' % (nums(cx, y + a + 25), nums(cx, y + a + 25)), 'cylinder %s 3 3 4 7 4 12 1 %s' % (nums(cx, y + a + 25), nums(cx, y + a + 25)))
mhdd(196, 214, 1); mhdd(410, 272, 2); mhdd(624, 214, 3)
M_.hot('ndrange', 410, 272, 10, .07).hot('terr', 331, 364, 10, .02).hot('mwarn', 624, 214, 10, .06)
# key panel above the left screen: autopilot in the first two rows, page keys below
def tkey(x, y, t_, a=19, b=11): w('fill %s #3c4246' % nums(x - a / 2 - .8, y - b / 2 - .8, a + 1.6, b + 1.6)); M_.button(x, y, t_, '', '', a, b, 3.0 if len(t_) < 4 else 2.4, '#121415')
for k, (id_, x, y) in enumerate((('ap', 152, 28), ('athr', 152, 45), ('appr', 268, 28))): w('fill %s #3c4246' % nums(x - 12, y - 7, 24, 14), 'block %s 0 3 3 3' % nums(x - 11.2, y - 6.2, 22.4, 12.4)); M_.screen(x - 10, y - 5, 20, 10, k * 64, 480, k * 64 + 64, 512, 3.3); M_.hot(id_, x, y, 4, .0115)
for x, t_ in ((182, 'HDG'), (205, 'TRK'), (228, 'ALT')): tkey(x, 28, t_)
for i, r_ in enumerate((('A/S', 'EMIT', 'RAD1', 'RAD2', 'DAS', 'NAV', 'AIDS'), ('ENG', 'FUEL', 'HYD', 'ELEC', 'MIDS', 'INT', 'XPDR'), ('ACUE', 'STOR', 'CHKL', 'FREQ', 'WPT', 'HDD', 'MISC'))):
    for j, t_ in enumerate(r_): tkey(126 + j * 26.5, 68 + i * 19, t_)
# data entry panel at the left edge: stands at an angle and faces the pilot
DE = Pl(M_.at(3, 14, 44), sub(M_.at(95, 14, 9), M_.at(3, 14, 44)), PD, 98.4, 226, 2300, 1000, 3); w('paint 226 #26292c 0', 'face 0 0 98.4 226 0 42', 'line #44494c .6 5 3 3 95 3 95 223 3 223 3 3')
_o = [M_.at(3, 14, 44), M_.at(95, 14, 9), M_.at(95, 240, 9), M_.at(3, 240, 44)]; _u = [M_.at(3, 14, -4), M_.at(95, 14, -4), M_.at(95, 240, -4), M_.at(3, 240, -4)]; w(*[c_quad(_o[i], _o[(i + 1) % 4], _u[(i + 1) % 4], _u[i], 44) for i in range(4)])
DE.use(); w('knob 18 24 7 9 20 44 1 .9 5 45', 'knob 80 32 7 11 -30 44 3 .9 5 45', 'fill 41 13 17 14 #121415', 'block 42 14 15 12 0 3 3 3', 'fill 66 9 19 10 #121415', 'block 67 10 17 8 0 3 3 3'); DE.text('DWP', 49, 34, 2.8).text('MB', 76, 23.5, 2.8)
for x, t_ in ((36, 'CMD'), (60, 'DWP')): DE.button(x, 46, t_, '', '', 15, 9, 2.6, '#121415')
w('fill 21 60 56 38 #0b1512', 'block 19.5 58.5 59 41 -.2 1.6 44 42', 'line #1f4a3c .6 2 25 72 60 72', 'line #1f4a3c .6 2 25 84 50 84')
for i, t_ in enumerate(('1', '2', '3', '4', '5', '6', '7', '8', '9', 'N', '0', 'E', 'S', '.', 'W', '-', 'CLR', '/', ':', 'ENT')): x, y = 18.5 + (i % 4) * 20.5, 116 + (i // 4) * 20; w('fill %s #4a5156' % nums(x - 8, y - 7.3, 16, 14.6)); DE.button(x, y, t_ if t_ not in ':' else '', '', '', 14.6, 13.2, 3.6 if len(t_) < 2 else 2.8, '#121415')
for q in ((5, 5), (93, 5), (5, 221), (93, 221)): w('screw %s 2' % nums(*q))
# right: attention lamp, standby instrument (shows the live picture of the attitude ball), strip with the gated lever, low height lamp
M_.use(); w('shade 540 21 42 16 2', 'block 540 21 42 15 0 6 44 3'); M_.screen(542, 23, 18, 11, 450, 483, 457, 509, 6.3).hot('mwarn', 551, 28.5, 7, .013); w('fill 562 23 18 11 #0f2a18', 'face 562 23 18 11 6.2 42')
w('shade 548 40 88 84 3', 'fill 548 40 88 84 #2b2e31', 'block 548 40 88 84 -1 12 44 42', 'fill 557 47 70 70 #050606', 'face 557 47 70 70 12.2 42', *['screw %s 2.2' % nums(*q) for q in ((553, 45), (631, 45), (553, 119), (631, 119))]); M_.screen(559, 49, 66, 66, 512 + 92, 62, 512 + 420, 390, 12.6)
for x, y in ((661, 104), (685, 104)): w('fill %s #3c4246' % nums(x - 9, y - 8, 18, 16), 'block %s 0 4 3 3' % nums(x - 8, y - 7, 16, 14))
w('fill 706 98 26 9 #5a2a10'); M_.text('LOW HT', 719, 93, 2.6)
w('shade 730 128 64 190 3', 'fill 730 128 64 190 #202326', 'block 730 128 64 190 -1 14 44 42', 'fill 756 196 10 96 #050606', *['fill %s #050606' % nums(766, 206 + k * 24, 14, 8) for k in range(4)], 'line #ffffff 1 2 752 192 752 296', *['line #ffffff .8 2 %s' % nums(747, 196 + k * 16, 752, 196 + k * 16) for k in range(7)], 'fill 740 140 18 14 #0b0c0d', 'fill 766 140 18 14 #0b0c0d', 'face 730 128 64 190 14.2 42', 'screw 736 134 2.2', 'screw 788 134 2.2', 'screw 736 312 2.2', 'screw 788 312 2.2', 'knob 761 286 7 14 0 3 1 1 4 45'); M_.text('EMGY', 762, 168, 3).text('NORM', 762, 184, 2.8)
w('fill 700 344 16 13 #0f2a18', 'block 698 342 20 17 0 5 44 42'); M_.text('LAMPS', 708, 366, 2.4)
hazard(520, 137, 20, 30); w('block 523.5 145 13 13 0 5 3 3')
for x, y in ((8, 344), (812, 344), (302, 382), (518, 382), (112, 330), (708, 330)): w('screw %s 3' % nums(x, y))
# box below the head-up display: thick above, thinner below. Keys and a small display in front, below it the round openings and turning knobs. The display carries the four values of the autopilot
b0, b1 = M_.at(318, 4, 46), M_.at(318, 182, 22); HB = Pl(b0, X3, sub(b1, b0), 184, 1000 * math.dist(b0, b1), 2300, 1800, 3); BH = 1000 * math.dist(b0, b1); w('paint %s #26292c 0' % f(BH), 'fill 0 88 184 100 #151719', 'fill 30 28 124 58 #070d0c', 'face 0 0 184 %s 0 42' % f(BH), 'line #44494c .8 2 0 88 184 88')
_e = lambda x, y, z: M_.at(x, y, z); w(*[c_loft([[_e(x, 4, 46), _e(x, 182, 22), _e(x, 182, -3), _e(x, 4, -3)], [_e(x + d_, 6, 44), _e(x + d_, 180, 20), _e(x + d_, 180, -3), _e(x + d_, 6, -3)]], 44, 0, .9) for x, d_ in ((318, -2), (502, 2))], *[c_quad(_e(x, 6, 44), _e(x, 180, 20), _e(x, 180, -3), _e(x, 6, -3), 44) for x in (316, 504)], c_quad(_e(318, 182, 22), _e(502, 182, 22), _e(502, 182, -3), _e(318, 182, -3), 44), c_quad(_e(318, 4, 46), _e(502, 4, 46), _e(502, 4, -3), _e(318, 4, -3), 44)); HB.use()
for i in range(5): x = 44 + i * 24; w('fill %s #4a5156' % nums(x - 9.6, 11.4, 19.2, 14.2), 'fill %s #27414c' % nums(x - 8, 12.6, 16, 11.8), 'block %s -.1 3 3 42' % nums(x - 8.6, 12, 17.2, 13))
for x in (15, 169):
    for k in range(3): w('fill %s #3c4246' % nums(x - 9, 34 + k * 18, 18, 12), 'block %s 0 3 3 3' % nums(x - 8, 35 + k * 18, 16, 10))
w('block 28.5 26.5 127 61 -.2 2 44 42')
for k, (t_, id_, ch, kk, x, y, kx, ky) in enumerate((('FAHRT KT', 'kSpd', 'selspd', 3, 60, 40, 24, 112), ('KURS', 'kHdg', 'selhdg', 3, 124, 40, 62, 148), ('HOHE FT', 'kAlt', 'selalt', 8, 60, 67, 122, 148), ('V/S X100', 'kVs', 'vscale', 60, 124, 67, 160, 112))):
    HB.use(); HB.text(t_, x, y - 4, 3.0); HB.screen(x - 24, y, 48, 14, k * 128, 446, k * 128 + 128, 478, 2.3); HB.text(t_, kx, ky - 14, 2.8); HB.knob(id_, ch, kx, ky, 8, 13, 44, kk); HB.hot(id_, kx, ky, 8, .018)
for x in (70, 114): w('circle %s 13 #050606 #33383b 1.6' % nums(x, 112), 'cylinder %s 14.5 14 .2 3 3 36 0 %s' % (nums(x, 112), nums(x, 112)))
w('line #ffffff .7 2 78 164 106 164', 'fill 82 154 20 7 #050606')
# ring of the emergency handle below the left screen
RG = [M_.at(120 + 13 * math.cos(q / 20 * 2 * math.pi), 352 + 13 * math.sin(q / 20 * 2 * math.pi), 12) for q in range(21)]; w(c_tube(RG, .0036, 3, 10)); M_.use(); w('cylinder 120 352 9 8 0 9 44 20 1 120 352', 'fill 115 347 10 10 #0f2a18')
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
for t in (1, -1): w(c_quad((.0921 * t, .3725, -5.9005), (.0921 * t, .100, -5.788), (.098 * t, -.335, -5.80), (.098 * t, -.335, -5.96), 46), c_quad((.0921 * t, .3725, -5.9005), (.098 * t, -.335, -5.96), (.0921 * t, .30, -5.96), (.0921 * t, .374, -5.96), 46))
# ---------------------------------------------------------------- consoles at the sides, sills with handles
SY, SZ0, SY1, SZ1 = .262, -5.706, .424, -5.898 # sloping front of the consoles: lower edge, upper edge
for s in (-1, 1):
    C_ = Pl((-.545 if s < 0 else .245, .2622, -5.86), X3, (0, 0, 1), 300, 1080, 0 if s < 0 else 700, 1600, 2.2); w('paint 1080 #5f676d 0', 'face 0 0 300 1080 0 42', 'line #44494c .7 2 62 0 62 1080', 'line #44494c .7 2 248 0 248 1080')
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
    for y0, h, t_ in (((172, 160, 'FUNK'), (342, 134, 'ABWURF'), (490, 170, 'TRIEBWERKE'), (680, 170, 'BORDNETZ'), (870, 185, '')) if s < 0 else ((172, 160, 'LICHT'), (342, 150, 'NAVIGATION'), (502, 170, 'KLIMA'), (682, 170, 'SAUERSTOFF'), (862, 190, ''))): # raised panels, each held by four fasteners
        w('shade %s 2' % nums(68, y0, 174, h), 'fill %s #727b82' % nums(68, y0, 174, h), 'block %s -.2 1.3 44 42' % nums(68, y0, 174, h))
        for q in ((75, y0 + 7), (235, y0 + 7), (75, y0 + h - 7), (235, y0 + h - 7)): w('screw %s 2.6' % nums(*q))
        if t_: C_.text(t_, 155, y0 + 8, 4)
        if t_ == 'ABWURF': hazard(76, y0 + 22, 26, 36); tog(89, y0 + 42, 1, 46); tog(130, y0 + 42, 1); hazard(76, y0 + 80, 26, 36); w('block %s 1.2 6 3 3' % nums(82, y0 + 91, 14, 14)); tog(130, y0 + 98, -1)
        elif t_ == 'LICHT': # position, flash and warning lights, brightness of the flood lights and of the lettering
            for id_, hot, ch, n_, x in (('s_nav', 'l_nav', 'nav', 'POSITION', 98), ('s_strobe', 'l_strobe', 'strobe', 'BLITZER', 155), ('s_beacon', 'l_beacon', 'beacon', 'WARNLICHT', 212)):
                C_.text(n_, x, y0 + 24, 3.2); w('mesh ' + id_); C_.use(); w('toggle %s %s 0 15 6 0 0' % (id_, nums(x, y0 + 46)), 'mesh cabin', 'pivot %s %s 1 0 0' % (id_, nums(*C_.at(x, y0 + 46)))); C_.use().hot(hot, x, y0 + 46, 8, .017); MV.append('move %s H %s %s 24d' % (id_, id_, ch))
            C_.knob('kFlood', 'flood', 120, y0 + 112, 9, 13, 46, 1).hot('flood', 120, y0 + 112, 8, .018).text('FLUTLICHT', 120, y0 + 88, 3.2); C_.knob('kInt', 'integ', 190, y0 + 112, 9, 13, 46, 1).hot('integ', 190, y0 + 112, 8, .018).text('SCHRIFT', 190, y0 + 88, 3.2)
        elif t_ == 'FUNK':
            win(88, y0 + 20, 70, 16)
            for i in range(12): key(92 + (i % 4) * 21, y0 + 62 + (i // 4) * 20, 15, 13)
            key(98, y0 + 138, 24, 12); key(130, y0 + 138, 24, 12)
        elif t_ == 'TRIEBWERKE': # guarded main switch of the engines
            tog(98, y0 + 46, -1, 18); C_.text('AN/AUS', 98, y0 + 24, 3.2).hot('eng', 98, y0 + 46, 8, .02); hazard(198, y0 + 30, 24, 36)
            for i in (1, 2, 3): tog(96 + i * 38, y0 + 48, 1 if i != 2 else -1, 46 if i == 3 else '')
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
    # sloping front up to the main panel, with a round air outlet at its inner edge
    SP = Pl((-.535 if s < 0 else .245, SY1, SZ1), X3, (0, SY - SY1, SZ0 - SZ1), 290, 1000 * math.hypot(SY1 - SY, SZ1 - SZ0), 1400, 1600 if s < 0 else 2400, 3); H_ = 1000 * math.hypot(SY1 - SY, SZ1 - SZ0); w('paint %s #69727a 0' % f(H_), 'face %s 0 245 %s 0 42' % (45 if s < 0 else 0, f(H_))); X = lambda v: v if s < 0 else 290 - v
    xi = .245 * s; w('tri %s %s %s 50' % (nums(xi, SY - .001, SZ0), nums(xi, SY1, SZ1), nums(xi, SY - .001, SZ1)), c_quad((xi, SY1, SZ1), (.490 * s, SY1, SZ1), (.490 * s, SY1 + .012, -5.914), (xi, SY1 + .012, -5.914), 50), 'tri %s %s %s 50' % (nums(xi, SY1, SZ1), nums(xi, SY1 + .012, -5.914), nums(xi, SY1 - .10, -5.885)), c_quad((xi, SY - .001, SZ1), (xi, SY1, SZ1), (xi, SY1, -5.93), (xi, SY - .001, -5.93), 50)); SP.use()
    w('circle %s 31 #101112 #2a2d30 2' % nums(X(240), 42), 'cylinder %s 33 32 .2 4 3 44 0 %s' % (nums(X(240), 42), nums(X(240), 42)), 'cylinder %s 24 20 .2 5.5 44 40 1 %s' % (nums(X(240), 42), nums(X(240), 42)), *['cylinder %s 4 4 0 3.4 4 12 1 %s' % (nums(X(240) + a_ * 26, 42 + b_ * 26), nums(X(240) + a_ * 26, 42 + b_ * 26)) for a_ in (-1, 1) for b_ in (-1, 1)])
    for q in ((56, 10), (276, 88), (56, H_ - 10), (276, H_ - 10), (150, 10), (150, H_ - 10)): w('screw %s 2.6' % nums(X(q[0]), q[1]))
    if s < 0: # gear lever below its three green lamps, landing light, parking brake
        w('line #4a5156 .8 5 194 84 280 84 280 240 194 240 194 84', 'fill 212 92 52 15 #1a1c1e', 'block 210.5 90.5 55 18 -.2 1.6 44 42')
        for k, x in ((4, 224), (3, 238), (5, 252)): SP.screen(x - 4.5, 95.5, 9, 7, k * 64 + 2, 483, k * 64 + 12, 509, 2)
        SP.text('FAHRWERK', 237, 118, 3.2).text('EIN', 268, 138, 2.8).text('AUS', 268, 186, 2.8); SP.hot('gear', 238, 158, 28, .030)
        g0 = SP.at(238, 158, -12); q = lambda x, y, z: SP.at(238 + x, 158 + y, z); w('cylinder 238 158 17 15 0 5 3 32 1 238 158', 'mesh gearLv'); SP.use(); w(c_tube([q(0, 0, 0), q(0, 0, 20), q(0, 3, 30), q(0, 10, 37)], [.0085, .0075, .0085, .0095], 3, 16), c_tube([q(-9, 14, 38), q(-8, 14, 38), q(8, 14, 38), q(9, 14, 38)], [.0105, .0125, .0125, .0105], 3, 26), 'pivot gearLv %s 1 0 0' % nums(*g0), 'mesh cabin'); MV.append('move gearLv H gearLv gearlv -26d'); SP.use()
        hazard(130, 34, 44, 34); w('block 145 44 14 14 0 5 3 3', 'line #e8ebe6 .6 4 104 92 104 86 178 86 178 92'); SP.text('ABWURF', 152, 28, 3)
        w('toggle cabin 116 110 1 11 4 0 0', 'block 158 103 14 14 0 4 3 3'); hazard(84, 116, 22, 34); w('block 86 118 18 30 0 9 46 46')
        SP.text('LANDELICHT', 160, 152, 3.0); w('mesh s_land'); SP.use(); w('toggle s_land 160 176 0 15 6 0 0', 'mesh cabin', 'pivot s_land %s 1 0 0' % nums(*SP.at(160, 176))); SP.use().hot('ltg', 160, 176, 8, .017); MV.append('move s_land H s_land land 24d')
        SP.button(152, 218, 'PARK', 'BREMSE', '', 30, 17, 3.6, '#3a3212').hot('park', 152, 218, 4, .017)
    else: # small display below the outlet, placard
        w('fill %s #060808' % nums(X(270), 92, 62, 74), 'block %s -.2 2 44 42' % nums(X(271.5), 90.5, 65, 77), 'fill %s #26292c' % nums(X(262), 180, 46, 44), *['line #8a9296 .5 2 %s' % nums(X(258), 188 + k * 8, X(222), 188 + k * 8) for k in range(5)])
        for k in range(2): w('block %s 0 4 3 3' % nums(X(192) - 6, 98 + k * 20, 12, 12)); w('toggle cabin %s 1 11 4 0 0' % nums(X(170), 110 + k * 40))
# ---------------------------------------------------------------- two throttles side by side, stick in the middle, pedals
# ring of points round a line through the grip: centre, half sizes across and along, turned about the upright axis
def oval(c, rx, rz, e=1.0, n=18, flat=0.0, dy=0.0): # e < 1 squares it, flat cuts the side to the pilot, dy tilts it
    o = []
    for i in range(n): a = i / n * 2 * math.pi; s_, c_ = math.sin(a), math.cos(a); X, Z_ = math.copysign(abs(c_) ** e, c_) * rx, math.copysign(abs(s_) ** e, s_) * rz; Z_ = min(Z_, rz * (1 - flat)); o.append((c[0] + X, c[1] + dy * Z_ / rz, c[2] + Z_))
    return o
GR = curve([(-.056, -.010), (-.055, .010), (-.042, .029), (-.016, .035), (.014, .032), (.040, .020), (.052, .002), (.048, -.018), (.026, -.029), (-.004, -.030), (-.034, -.028), (-.050, -.022)], 3, True) # side view of the grip: one rounded block for both engines
XM = -.3225 # the two halves meet here without a gap: each engine has its own part, both follow the same lever
for n, x, s in (('thrL', -.345, -1), ('thrR', -.300, 1)):
    g = lambda dx, k: [(XM + s * dx, .405 + b * k, -5.55 + a * k) for a, b in GR]
    w('mesh ' + n, c_loft([[(x + a * k, y, -5.55 + b * k) for a, b in rrect(-.0055, .0055, -.017, .017, .004, 2)] for y, k in ((.20, 1), (.39, .85))], 46, 0, .5), c_loft([g(0, 1), g(.018, 1.0), g(.034, .985), g(.044, .95), g(.0505, .87), g(.0545, .74), g(.0565, .52), g(.057, .10)], 3, 2, .3))
    P3 = lambda dx, a, b: (XM + s * dx, .405 + b, -5.55 + a)
    if s < 0: w(c_tube([P3(.020, -.036, .030), P3(.020, -.040, .042)], [.0095, .0080], 44, 18), c_tube([P3(.036, -.012, .032), P3(.036, -.013, .041)], [.0060, .0050], 3, 14), c_tube([P3(.052, -.020, .004), P3(.066, -.020, .006)], [.0095, .0080], 44, 18))
    else: w(c_tube([P3(.018, -.030, .031), P3(.018, -.034, .041)], [.0075, .0065], 44, 16), c_tube([P3(.036, -.030, .030), P3(.036, -.033, .038)], [.0055, .0045], 3, 14), 'fbox %s 44 .002 2 0' % nums(*P3(.026, .004, .036), .016, .008, .022))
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
w('mesh cabin', c_loft([[(a * k, y, -5.665 + b) for a, b in rrect(-.098, .098, -.140, .125, .02, 4)] for y, k in ((-.336, 1.02), (.040, .96), (.052, .95), (.0585, .92), (.060, .88))], 46, 2, .35), c_loft([[(a * k, .0605 + h, -5.655 + b * k) for a, b in rrect(-.076, .076, -.088, .088, .020, 3)] for h, k in ((-.003, 1), (.0015, 1), (.0022, .97))], 46, 2, .5), *[c_tube([(x, .062, -5.655 + z), (x, .0636, -5.655 + z)], .0034, 4, 10) for x in (-.066, .066) for z in (-.078, .078)]) # body in front of the seat that carries the stick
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
