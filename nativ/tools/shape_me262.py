#!/usr/bin/env python3
"""Writes flugzeuge/me262.flugzeug, the Messerschmitt Me 262 A-1a of 1944: python3 tools/shape_me262.py flugzeuge/me262.flugzeug
Published figures: span 12.5 m, length 10.6 m, wing 21.7 m2, leading edge swept 18.5 degrees, two Junkers Jumo 004 B with 8.8 kN, 6,473 kg loaded,
about 870 km/h in 6,000 m, 1,200 m/min climb, approach 230 to 250 km/h, no more than Mach .86. The outline between these figures is drawn by eye,
fine handling values are tuned until the plane flies these numbers. The fin carries no emblem on purpose."""
import math, sys
from plane_kit import *
D = math.pi / 180; out = []
def w(*l):
    for x in l: out.extend(x if isinstance(x, list) else [x])
def both(*l): w('both', *l); w('end')
# ---------------------------------------------------------------- hull: a rounded triangle standing on its broad side
OP = Opening(-1.24, .34, .30, 5)
hull = Hull([(-5.15, .035, -.03, -.10, -.065, 2, 2), (-5.08, .105, .04, -.17, -.07, 2, 2), (-4.90, .185, .115, -.245, -.085, 1.95, 2.1), (-4.50, .305, .235, -.365, -.13, 1.9, 2.2), (-4.00, .410, .330, -.460, -.19, 1.8, 2.4), (-3.30, .505, .425, -.545, -.26, 1.72, 2.7), (-2.40, .580, .495, -.598, -.32, 1.66, 3.0), (-1.60, .612, .535, -.615, -.345, 1.64, 3.2),
  (.20, .612, .585, -.612, -.345, 1.64, 3.2), (.90, .580, .600, -.595, -.31, 1.68, 3.0), (1.90, .470, .560, -.515, -.21, 1.78, 2.7), (2.90, .335, .485, -.375, -.09, 1.9, 2.4), (3.90, .200, .395, -.195, .035, 2, 2.1), (4.80, .085, .300, -.010, .125, 2, 2), (5.30, .032, .235, .110, .17, 2, 2), (5.42, .008, .205, .165, .185, 2, 2)], [OP])
w('part body', hull.skin(60, .12))
for a in (26, 58):
    for s in (-1, 1): p = hull.point(-4.42, s * a * D); q = hull.point(-4.62, s * a * D, .004); w(tube([add(q, (0, -.004, .05)), add(q, (0, -.004, -.035))], .027, 3, 14), tube([add(q, (0, -.004, .05)), add(q, (0, -.004, -.028))], .032, 4, 14)) # muzzles of the four MK 108
# ---------------------------------------------------------------- wing: leading edge swept 18.5 degrees, automatic slats, flaps inside and outside of the engines
LE = lambda x: -1.40 + abs(x) * .3346; C = lambda x: lerp(2.45, 1.02, abs(x) / 6.25); Y = lambda x: -.43 + max(0, abs(x) - .5) * .1051
w('# distance from the centre, height, leading edge, chord, thickness, camber, twist', 'wing W', *[nums(x, Y(x), LE(x), C(x), lerp(.115, .09, x / 6.25), .012, 0) for x in (0, .5, 6.25)])
w('skin W -.5 .5 2 0 1 60')
rows = []
for x, k in ((5.98, 0), (6.08, .05), (6.16, .14), (6.22, .30), (6.255, .55)): c = C(x) * (1 - k); rows.append(nums(x, Y(x), LE(x) + k * C(x) * .5, c, .09 * (1 - k * .5), .012 * (1 - k), 0))
both('skin W .5 1.62 4 0 .76 60', 'skin W 1.62 2.48 3 0 1 60', 'skin W 2.48 2.62 1 0 .76 60', 'skin W 2.62 3.55 3 .105 .76 60', 'skin W 3.55 5.98 6 .105 .765 60', 'skin W 5.92 5.98 1 0 1 60', 'foils 60 0 1', *rows, tube([(6.235, Y(6.2), 1.08), (6.285, Y(6.2), 1.12)], .022, '12/13', 8))
w(tube([(-5.55, Y(5.55) - .03, LE(5.55) + .1), (-5.55, Y(5.55) - .05, LE(5.55) - .42)], [.014, .009], 4, 8))
# ---------------------------------------------------------------- tail
fin = [(.30, 3.10, 2.02, .075), (.75, 3.55, 1.66, .075), (1.55, 4.18, 1.02, .075)]
w('# height, x, leading edge, chord, thickness, camber, twist', 'fin F', *[nums(y, 0, z, c, t, 0, 0) for y, z, c, t in fin], 'skin F .30 1.55 6 0 .66 60', 'foils 60 0 .66 upright=1', *(FT := [nums(0, 1.55, 4.18, 1.02, .075), nums(0, 1.68, 4.31, .87, .07), nums(0, 1.79, 4.47, .66, .065), nums(0, 1.86, 4.66, .40, .055), nums(0, 1.885, 4.80, .22, .05)]))
w('wing T', nums(0, .80, 3.78, 1.12, .085, 0, 0), nums(1.95, .80, 4.42, .56, .08, 0, 0), 'skin T -1.80 1.80 8 0 .66 60')
both('foils 60 0 1', nums(1.80, .80, 4.371, .603, .08), nums(1.90, .80, 4.43, .52, .075), nums(1.96, .80, 4.53, .38, .06), nums(1.985, .80, 4.64, .20, .05))
w('hinge elev T -1.8 1.8 .70', 'hinge rud F .35 1.5 .69', tube([(0, .20, 5.37), (0, .20, 5.43)], .022, 14, 10))
# D/F loop behind the canopy
w(tube([(0, .74 + math.cos(a / 16 * 2 * math.pi) * .115, 1.42 + math.sin(a / 16 * 2 * math.pi) * .115) for a in range(18)], .009, 3, 6, caps=0), tube([(0, .56, 1.42), (0, .64, 1.42)], .022, 3, 10))
# ---------------------------------------------------------------- canopy
def arch(z, hw, yb, yt, n=16):
    r = []
    for i in range(n + 1): a = math.pi * (i / n - .5); s, c = math.sin(a), math.cos(a); r.append((math.copysign(abs(s) ** .80, s) * hw, yb + (yt - yb) * abs(c) ** .72 if abs(c) > 1e-9 else yb, z))
    return r
rail = lambda z: hull.point(z, hull.edge(z) or .001)[1] if OP.half(z) > .25 else .385
A0, A1, A2, A3, A4 = arch(-1.10, .305, .385, .985), arch(-.60, .312, .385, 1.005), arch(-.02, .305, .39, .985), arch(.40, .262, .40, .885), arch(.98, .115, .50, .615)
WB = [(-.315, .385, -1.17), (-.145, .505, -1.66), (.145, .505, -1.66), (.315, .385, -1.17)]; WT = [(-.262, .80, -1.10), (-.140, .962, -1.10), (.140, .962, -1.10), (.262, .80, -1.10)]
for i in range(3): w(quad(WB[i], WB[i + 1], WT[i + 1], WT[i], 61))
w(loft([A0, A1, A2], 61, closed=False), loft([A2, A3, A4], 61, closed=False))
fr = lambda pts, r=.013, m=60: tube(pts, r, m, 6)
w(fr(A0, .017), fr(A2, .016), fr(A3, .011), fr(WB, .015), fr([WB[1], WT[1]], .013), fr([WB[2], WT[2]], .013), fr([A0[0], A1[0], A2[0], A3[0], A4[0]], .016), fr([A0[-1], A1[-1], A2[-1], A3[-1], A4[-1]], .016), fr([A2[8], A3[8], A4[8]], .011), fr(A4, .012))
# fairing between windscreen and hull
w(loft([[hull.point(z, a * D, g) for a in (-46, -38, -28, -16, 0, 16, 28, 38, 46)] for z, g in ((-1.80, -.004), (-1.66, .010), (-1.40, .012), (-1.22, .012))], 60, closed=False, crease=.2))
# ---------------------------------------------------------------- inside, also seen through the glass
def tub(z): # inner wall: from the rail down to the floor
    r = [p for p in Hull(hull.rows).ring(z, -.02, 44) if p[1] < .36 and p[1] > -.44]; R_ = sorted([p for p in r if p[0] > 0], key=lambda p: -p[1]); n = 12; o = []
    top = (.302, .383, z); pts = [top] + R_
    for i in range(n): k = i / (n - 1) * (len(pts) - 1); j = min(int(k), len(pts) - 2); o.append(mix(pts[j], pts[j + 1], k - j))
    o = [(min(p[0], .50), p[1], z) for p in o]; return o + [(-p[0], p[1], z) for p in reversed(o)]
w(loft([tub(z) for z in (-1.36, -1.1, -.8, -.5, -.2, .1, .36)], 40, closed=False, crease=.6))
for z in (-1.36, .345): t = tub(z); w(loft([t, [add(p, (0, 0, .004)) for p in t]], 40, caps=3))
w(slab((-.23, -.26, -.62), (.23, -.26, -.62), (.22, -.30, -.16), (-.22, -.30, -.16), .09, 64), slab((-.225, -.24, -.16), (.225, -.24, -.16), (.20, .46, .02), (-.20, .46, .02), .06, 64), slab((-.25, -.36, -.64), (.25, -.36, -.64), (.24, -.38, -.12), (-.24, -.38, -.12), .02, 40), slab((-.20, .44, .035), (.20, .44, .035), (.13, .84, .10), (-.13, .84, .10), .022, 40), slab((-.10, .60, .035), (.10, .60, .035), (.09, .76, .06), (-.09, .76, .06), .05, 64))
for s in (-1, 1): w(tube([(.075 * s, .47, .0), (.095 * s, .20, -.10), (.12 * s, -.18, -.24)], .013, 52, 6, 2.6))
w('box 41 0 -.445 -.52 .84 .012 1.64')
# ---------------------------------------------------------------- engines
EX, EY = 2.05, -.62
prof = [(-2.17, .232), (-2.185, .250), (-2.17, .272), (-2.08, .312), (-1.88, .354), (-1.55, .392), (-1.05, .425), (-.40, .437), (.30, .422), (.85, .380), (1.30, .322), (1.62, .272)]
def ellip(z, r, n=40): k = 1 + .05 * clamp((z + 1.6) / 1.2, 0, 1) * clamp((1.2 - z) / 1.2, 0, 1); return (z, EX, EY, r * (2 - k), r * k)
both('part eng%', 'rings 62 seg=44 crease=.2', *[nums(*ellip(z, r)) for z, r in prof], 'lathe 76 seg=36 at=%s,%s,0' % (f(EX), f(EY)), nums(-2.17, .232), nums(-1.95, .238), nums(-1.62, .245), 'lathe 3 seg=36 caps=2 at=%s,%s,0' % (f(EX), f(EY)), nums(-1.63, .245), nums(-1.62, .10),
  'lathe 73 seg=28 caps=1 at=%s,%s,0' % (f(EX), f(EY)), *[nums(z, r) for z, r in ((-2.21, .045), (-2.20, .075), (-2.12, .108), (-1.95, .128), (-1.62, .135))], 'lathe 5 seg=16 caps=2 at=%s,%s,0' % (f(EX), f(EY)), nums(-2.212, .034), nums(-2.205, .030),
  'lathe 72 seg=36 at=%s,%s,0' % (f(EX), f(EY)), nums(1.62, .272), nums(1.60, .258), nums(1.10, .275), 'lathe 3 seg=36 caps=2 at=%s,%s,0' % (f(EX), f(EY)), nums(1.11, .275), nums(1.10, .08), 'lathe 73 seg=28 caps=2 at=%s,%s,0' % (f(EX), f(EY)), *[nums(z, r) for z, r in ((1.10, .150), (1.40, .158), (1.62, .125), (1.80, .060), (1.86, .010))],
  loft([[(EX + sx * wd, y, z) for sx, y in ((-1, EY + .30), (-1, Y(EX) + .05), (1, Y(EX) + .05), (1, EY + .30))] for z, wd in ((-1.25, .02), (-1.0, .16), (-.5, .24), (.6, .24), (1.15, .13), (1.42, .02))], 62, caps=3, crease=.7))
both('part fan%', 'fan 74 17', nums(.125, 0, -1.70, .30, -1.64), nums(.24, .10, -1.69, .28, -1.65))
# ---------------------------------------------------------------- moving parts
both('hinge fi% W .62 1.60 .77', 'hinge fo% W 2.64 3.90 .77', 'hinge ail% W 3.95 5.9 .775 top=4', 'part fi%', 'skin W .58 1.61 3 .74 1 60 nose=.05', 'part fo%', 'skin W 2.50 3.92 4 .74 1 60 nose=.05', 'part ail%', 'skin W 3.93 5.91 5 .745 1 60 nose=.05', 'part sl%', 'skin W 2.63 3.54 3 0 .115 60', 'skin W 3.57 5.90 6 0 .115 60')
w('part elev'); both('skin T .10 1.79 5 .645 1 60 nose=.05')
w('part rud', 'skin F .34 1.55 6 .645 1 60 nose=.05', 'foils 60 .645 1 upright=1', *FT)
# undercarriage: the main legs fold inwards, the nose leg folds back
both('part mg%', tube([(1.27, -.42, .42), (1.27, -.86, .42)], .055, 82, 14), tube([(1.27, -.84, .42), (1.27, -1.33, .42)], .040, 80, 14), tube([(1.27, -1.33, .42), (1.13, -1.33, .42)], .035, 82, 12), tube([(1.27, -.62, .42), (1.27, -.50, .02)], .025, 82, 8), tube([(1.25, -.86, .50), (1.22, -1.05, .56), (1.25, -1.27, .48)], .014, 82, 8),
  'part md%', slab((1.375, -.47, .12), (1.375, -.47, .70), (1.375, -1.36, .74), (1.375, -1.36, .10), .012, 60), 'part mw%', 'wheel 1.11 -1.33 .42 .42 .21')
both('part wd%', slab((.03, -.622, -.06), (.50, -.612, -.06), (.50, -.612, .90), (.03, -.622, .90), .012, 60), 'part well%', quad((.03, -.625, -.04), (.50, -.615, -.04), (.50, -.615, .88), (.03, -.625, .88), 3), quad((.50, -.616, .08), (1.24, -.505, .15), (1.24, -.505, .70), (.50, -.616, .76), 3))
w('part ng', tube([(0, -.24, -3.42), (0, -.90, -3.48)], .050, 82, 14), tube([(0, -.88, -3.48), (0, -1.10, -3.50)], .036, 80, 14))
for s in (-1, 1): w(tube([(0, -1.08, -3.50), (.105 * s, -1.12, -3.50), (.105 * s, -1.42, -3.50)], .024, 82, 10))
w('part nw', 'wheel 0 -1.42 -3.50 .33 .15')
w('part nd', slab((-.185, -.545, -3.62), (-.185, -.575, -2.30), (-.18, -1.02, -2.42), (-.18, -.98, -3.55), .012, 60), 'part nwell', quad((-.18, -.552, -3.64), (.18, -.552, -3.64), (.18, -.606, -2.0), (-.18, -.606, -2.0), 3))
shape = out; out = []
# ---------------------------------------------------------------- cockpit
PW, PH, PS = 740, 500, 2.0
P = Panel((-.37, .485, -1.045), (1, 0, 0), (0, -1, .10), PW, PH, PS); g = P.g; g[0] += ' #1d1f21'
half = [(0, 0), (150, 0), (205, 18), (252, 60), (292, 108), (322, 190), (345, 300), (352, 420), (352, 498)]
O = [(370 - x, y) for x, y in reversed(half)] + [(370 + x, y) for x, y in half[1:]]; P.face(O); P.edge(O, 16, 3)
def dial(t, u, x, y, r, rg, st, *o): g.append('dial "%s" "%s" %s %s %s %s %s %s' % (t, u, f(x), f(y), f(r), rg, st, ' '.join(o))); P.ring(x, y, r, 6, 3, 3.4)
# left: blind flying group in a white frame; right: engines
g.append('area 98 60 262 222 #232628 round=14 edge=1.6'); L, M, R_, Y1, Y2, r = 145, 229, 313, 112, 214, 36
dial('km/h', '', L, Y1, r, '0 1000 0 330', '20 5 100', 'per=100', 'size=8', 'uy=.4'); g += ['text "x 100" %d %d 4' % (L, Y1 + 15), 'arc 230 250 #d9b428 1.6', 'arc 950 950 #d02018 2.6', 'hand ias .80 .055']
g.append('horizon %d %d %d' % (M, Y1, r)); P.ring(M, Y1, r, 6, 3, 3.4)
dial('', 'm/s', R_, Y1, r, '-15 15 -248 68', '1 5 5', 'size=8'); g += ['hand vsi .80 .05']
dial('km', '', L, Y2, r, '0 1000 0 360', '20 5 100', 'per=100', 'ring=1', 'size=8.5'); g += ['hand alt .80 .05 wrap=1', 'counter alt %d %d 18 9 times=.001 digits=2' % (L, Y2 + 15)]
g.append('compass %d %d %d' % (M, Y2, r)); P.ring(M, Y2, r, 6, 3, 3.4)
g.append('beacon %d %d %d' % (R_, Y2, r)); P.ring(R_, Y2, r, 6, 3, 3.4); g += ['text "AFN 2" %d %d 4.4' % (R_, Y2 + 23), 'counter dist %d %d 16 7 digits=2' % (R_, Y2 - 23)]
for x, n in ((437, 1), (517, 2)):
    dial('U/min', 'x 1000', x, 98, 33, '0 10000 -140 140', '500 2 2000', 'per=1000', 'size=8'); g += ['arc 6000 8700 #2c9a48 1.5', 'arc 8700 8700 #d02018 2.6', 'hand rpm%d .78 .055' % n]
    dial('GAS °C', 'x 100', x, 177, 28, '200 900 -130 130', '50 2 200', 'per=100', 'size=7'); g += ['arc 700 750 #d9b428 1.5', 'arc 750 900 #d02018 1.5', 'hand egt%d .78 .06' % n]
    dial('ÖL', 'kg/cm²', x, 244, 22, '0 10 -120 120', '1 5 5', 'size=6.4'); g += ['hand oilp .78 .07']; g.append('text "%s" %d 58 6' % ('LINKS' if n == 1 else 'RECHTS', x))
dial('KRAFTSTOFF', 'kg x 100', 591, 214, 31, '0 2200 -130 130', '100 5 500', 'per=100', 'size=7', 'ty=.18', 'uy=.42'); g += ['arc 0 350 #d02018 1.5', 'hand fuel .78 .06']; g += ['lamp lowfuel .5 591 262 4 #ff5030 "REST" size=4']
dial('', '', 598, 138, 24, '0 12 0 360', '1 3 3', 'ring=1', 'size=6.5'); g += ['hand hour .50 .08 wrap=1', 'hand min .78 .055 range=0,60,0,360 wrap=1', 'hand sec .84 .02 #d03020 range=0,60,0,360 wrap=1']
g.append('turnbank 229 332 34'); P.ring(229, 332, 34, 6, 3, 3.4)
dial('g', '', 145, 332, 28, '-4 10 -140 140', '1 2 2', 'size=7'); g += ['hand load .78 .06']
dial('KLAPPEN', 'Grad', 313, 332, 28, '0 60 -90 90', '10 1 20', 'size=7', 'ty=-.25', 'uy=.5'); g += ['hand flaps .78 .06']
g += ['area 420 300 200 84 #17191a round=6 edge=.8', 'text "FAHRWERK" 520 310 5.5', 'text "LINKS" 455 366 4', 'text "BUG" 520 366 4', 'text "RECHTS" 585 366 4']
for x in (455, 520, 585): g += ['lamp gear .99 %d 330 5 #30d060 "AUS" size=4' % x, 'lamp gear .01 %d 352 5 #ff4030 below=1' % x]
g += ['text "Me 262 A-1a" 370 16 6', 'text "Höchstgeschwindigkeit 950 km/h unter 8000 m" 370 408 5', 'text "Fahrwerk 400 km/h · Klappen 20° 400, 55° 350 km/h" 370 418 5', 'text "Gashebel langsam bewegen!" 370 430 6 #e0b040'] + ['screw %s %s 2.6' % q for q in ((180, 26), (560, 26), (62, 200), (678, 200), (40, 400), (700, 400), (370, 300), (370, 200), (110, 72), (348, 72), (110, 270), (348, 270))]
w('eye 0 .765 -.37', 'mesh cabin'); w(*P.m); P.m = []
# hood over the panel, Revi 16 B gunsight, side consoles
hood = lambda z, k: [(x, y, z) for x, y in ((-.335 * k, .33), (-.285 * k, .392), (-.215 * k, .458), (-.15 * k, .492), (0, .500), (.15 * k, .492), (.215 * k, .458), (.285 * k, .392), (.335 * k, .33))]
w(c_loft([hood(-1.40, .98), hood(-1.02, 1), hood(-1.01, 1.0)], 44, 4, .2), c_loft([hood(-1.01, 1.0), [(x * .97, y - .012, -1.012) for x, y, _ in hood(0, 1)]], 3, 4, .2))
w(c_rbox((0, .530, -1.09), (.085, .075, .15), 3, .25), c_tube([(0, .565, -1.10), (0, .600, -1.10)], [.030, .027], 3, 18), c_rbox((.055, .535, -1.07), (.03, .035, .06), 3, .3)); G = [(-.034, .610, -1.115), (.034, .610, -1.115), (.034, .690, -1.055), (-.034, .690, -1.055)]
w(c_tube(G[:1] + [G[3], G[2], G[1]], .0032, 3, 6), c_tube([(-.034, .575, -1.09), G[0]], .005, 3, 6), c_tube([(.034, .575, -1.09), G[1]], .005, 3, 6))
for s in (-1, 1): w(c_rbox((.41 * s, .045, -.55), (.17, .05, 1.10), 40, .15), c_box((.41 * s, .071, -.55), (.14, .004, 1.04), 44), c_quad((.327 * s, .05, -1.08), (.327 * s, .05, -.02), (.327 * s, -.40, -.02), (.327 * s, -.40, -1.08), 40))
for i in range(9): z = -.98 + (i // 3) * .085; x = .375 + (i % 3) * .035; w(c_box((x, .078, z), (.026, .012, .062), 3), c_box((x, .087, z - .014), (.012, .012, .010), 4))
for z in (-.66, -.54, -.42): w(c_tube([(.41, .07, z), (.41, .098, z)], [.022, .019], 3, 18))
w(c_tube([(-.44, .073, -.32), (-.44, .10, -.32)], .010, 4, 10), c_tube([(-.495, .10, -.32)] * 1 + [(-.385, .10, -.32)], .006, 4, 8), c_box((-.40, .083, -.92), (.05, .02, .09), 3))
# throttles, trim wheel, flap and gear buttons, stick, pedals
for n, x in (('thrL', -.415), ('thrR', -.375)): w('mesh ' + n, c_tube([(x, .05, -.62), (x, .165, -.62)], .006, 4), c_rbox((x, .180, -.62), (.030, .040, .036), 3, .4), 'pivot %s %s .02 -.62 1 0 0' % (n, f(x)))
w('hot thr -.395 .18 -.62 .055', 'mesh trimW', c_tube([(-.352, .035, -.36), (-.332, .035, -.36)], .085, 3, 30), *[c_tube([(-.333, .035 + math.cos(a / 8 * 2 * math.pi) * .07, -.36 + math.sin(a / 8 * 2 * math.pi) * .07), (-.326, .035 + math.cos(a / 8 * 2 * math.pi) * .07, -.36 + math.sin(a / 8 * 2 * math.pi) * .07)], .008, 4 if a else 18, 8) for a in range(8)], 'pivot trimW -.34 .035 -.36 1 0 0', 'hot trimw -.33 .06 -.36 .06')
w('mesh flapLv', c_tube([(-.455, .07, -.80), (-.455, .135, -.80)], .005, 4), c_box((-.455, .145, -.80), (.030, .022, .014), 45), 'pivot flapLv -.455 .04 -.80 1 0 0', 'hot flaps -.455 .13 -.80 .04')
w('mesh gearLv', c_tube([(-.385, .07, -.80), (-.385, .135, -.80)], .005, 4), c_tube([(-.392, .147, -.80), (-.378, .147, -.80)], .017, 18, 18), 'pivot gearLv -.385 .04 -.80 1 0 0', 'hot gear -.385 .13 -.80 .035')
sx = P.at(655, 330); w('mesh cabin', c_loft([[P.at(655 + math.cos(i / 24 * 2 * math.pi) * 17, 330 + math.sin(i / 24 * 2 * math.pi) * 17, z) for i in range(24)] for z in (0, 5)], 3, 2, .4), 'mesh mag', c_box(P.at(655, 330, 10), (.008, .028, .012), 4), 'pivot mag ' + nums(*sx) + ' ' + nums(*P.n), 'hot eng ' + nums(*P.at(655, 330, 8)) + ' .024'); g.append('text "ANLASSER" 655 306 4.4')
w('mesh stick', c_tube([(0, -.42, -.72), (0, -.12, -.72), (0, .03, -.70)], [.016, .015, .014], 40, 14), c_tube([(0, .015, -.703), (0, .07, -.695), (0, .125, -.70), (0, .165, -.715)], [.017, .021, .019, .021], 3, 16), c_box((0, .150, -.737), (.012, .022, .012), 18), 'mesh pedL', c_rbox((-.17, -.27, -1.16), (.10, .13, .025), 3, .3), c_tube([(-.17, -.42, -1.18), (-.17, -.28, -1.17)], .012, 4), 'mesh pedR', c_rbox((.17, -.27, -1.16), (.10, .13, .025), 3, .3), c_tube([(.17, -.42, -1.18), (.17, -.28, -1.17)], .012, 4))
w('move cabin', 'move thrL H thrL one 24d H thrL throttle -50d', 'move thrR H thrR one 24d H thrR throttle -50d', 'move trimW H trimW trim 4', 'move flapLv H flapLv one -22d H flapLv flapstep 22d', 'move gearLv H gearLv gearlv 22d', 'move mag H mag engoff -40d', 'move stick R 0 -.42 -.72 1 0 0 sticky 12d R 0 -.42 -.72 0 0 1 stickx -13d', 'move pedL T 0 0 .05 pedal', 'move pedR T 0 0 -.05 pedal')
cockpit = out
HEAD = open(__file__.replace('shape_me262.py', 'head_me262.txt'), encoding='utf-8').read()
MOVE = '''[move]
curve slat flapdeg 0 0 15 1
move body
both
move fi% H fi% flap
move fo% H fo% flap
move ail% H ail% ail% 20d
move sl% T 0 -.045 -.075 slat
move eng%
move fan% T 2.05 -.62 0 one R 0 0 0 0 0 1 fan%
move well% ? stay .01
move wd% R .03 -.622 0 0 0 1 doors -82d
move mg% ! swing .999 T 0 1 0 comp% R 1.27 -.42 .42 0 0 1 swing -90d
move md% T 0 1 0 comp% R 1.27 -.42 .42 0 0 1 swing -90d
move mw% ! swing .999 T 0 1 0 comp% R 1.27 -.42 .42 0 0 1 swing -90d R 1.11 -1.33 .42 1 0 0 wheel% -1
end
move elev H elev ele
move rud H rud rud
move nwell ? stay .01
move nd R -.185 -.56 0 0 0 1 swing 88d
move ng ! swing .999 T 0 1 0 comp0 R 0 -.24 -3.42 1 0 0 swing -92d R 0 0 -3.50 0 1 0 steer -1
move nw ! swing .999 T 0 1 0 comp0 R 0 -.24 -3.42 1 0 0 swing -92d R 0 0 -3.50 0 1 0 steer -1 R 0 -1.42 -3.50 1 0 0 wheel0 -1
'''
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + '\n[gauges]                # instrument panel in millimetres\n' + '\n'.join(g) + '\n\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
