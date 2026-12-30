#!/usr/bin/env python3
"""Writes flugzeuge/bu131.flugzeug, the Bücker Bü 131 B "Jungmann" of 1936: python3 tools/shape_bu131.py flugzeuge/bu131.flugzeug
Published figures: span 7.40 m, length 6.62 m, wings 13.5 m2 swept back 11 degrees, interchangeable, ailerons on all four, no flaps, 380 kg empty, 670 kg loaded,
Hirth HM 504 A-2 with 105 hp, 183 km/h, cruise 170 km/h, climb 2.8 m/s. Outline, wings, struts and tail are measured in photos of surviving planes (points in ten pictures solved together with their cameras, about 3 cm),
raised by 6 to 8 cm behind the engine because the cockpits keep their place; wheels and tail wheel are measured with the weight on them and drawn, as in [physics], lower by what the springs give. Fine handling values are tuned until the plane flies these numbers."""
import math, sys
from plane_kit import *
D = math.pi / 180; TAN11 = math.tan(11 * D); out = []
def w(*l):
    for x in l: out.extend(x if isinstance(x, list) else [x])
def both(*l): w('both', *l); w('end')

IVORY, RED = (.60, .50, .31), (.36, .022, .016)
# ---------------------------------------------------------------- hull
R1, R2 = Opening(-.30, .42, .300, 9), Opening(.74, 1.66, .290, 9)
hull = Hull([(-1.80, .215, .125, -.47, -.10, 2.25, 2.6), (-1.60, .243, .188, -.505, -.09, 2.3, 2.7), (-1.30, .270, .252, -.540, -.07, 2.4, 2.9), (-.95, .305, .318, -.565, -.05, 2.4, 3.2), (-.60, .345, .372, -.565, -.02, 2.3, 3.6), (-.30, .365, .410, -.560, 0, 2.2, 3.8),
  (.42, .375, .440, -.558, 0, 2.2, 3.8), (.74, .372, .450, -.553, .01, 2.2, 3.8), (1.20, .3587, .4475, -.522, .01, 2.15, 3.7), (1.66, .335, .440, -.477, .02, 2.1, 3.6), (1.95, .308, .420, -.442, .02, 2.1, 3.4), (2.6, .240, .362, -.358, .02, 2.1, 3.2), (3.3, .165, .292, -.278, .02, 2.1, 3.0), (3.6, .130, .258, -.236, .02, 2.1, 2.9), (3.85, .080, .205, -.201, .02, 2.1, 2.7), (4.055, .018, .150, -.176, .02, 2, 2.6)], [R1, R2])
CH, U0, L0, YU, YL, XJ = .97, -.70, -.35, .780, -.445, .58 # XJ: where the halves of the upper wing are joined to the centre section
def zu(x): return U0 + max(0, abs(x) - XJ) * TAN11
def zl(x): return L0 + max(0, abs(x) - .34) * TAN11
def yu(x): return YU + max(0, abs(x) - XJ) * math.tan(1.5 * D)
def yl(x): return YL + max(0, abs(x) - .34) * math.tan(3.5 * D)
def wing(n, y, z, r): return ['wing ' + n] + [nums(x, y(x), z(x), CH, .11, .03, 0) for x in r]
w('part body')
# ---------------------------------------------------------------- wings with their struts and wires
w('# distance from the centre, height, leading edge, chord, thickness, camber, twist', wing('U', yu, zu, (0, XJ, 3.70)), wing('L', yl, zl, (0, .34, 3.70)))
X = 2.42; cu = [(.545, YU - .035, U0 + .12 * CH), (.545, YU - .016, U0 + .55 * CH)] # where the cabane struts meet the upper wing
# ---------------------------------------------------------------- tail
def hs(x): k = abs(x) / 1.30; return (.080, 3.50 + .10 * k, lerp(.98, .80, k), .07, 0, 0)
w('wing T', *[nums(x, *hs(x)) for x in (0, .5, 1.30)], '# height, x, leading edge, chord, thickness, camber, twist', 'fin F', nums(.06, 0, 3.55, 1, .07, 0, 0), nums(1.05, 0, 3.55, 1, .06, 0, 0))
# ---------------------------------------------------------------- rims, windscreens, headrest, centre section, cabane and all that is inside
exec(open(__file__.replace('shape_bu131.py', 'interior_bu131.py'), encoding='utf-8').read())
# ---------------------------------------------------------------- everything outside: cowling, skins, struts, wires, propeller, gear
exec(open(__file__.replace('shape_bu131.py', 'outside_bu131.py'), encoding='utf-8').read())
# ---------------------------------------------------------------- moving parts
w('hinge ele T -1.2 1.2 .54', 'hinge rud F .1 .8 .52')
both('hinge au% U 1.72 3.34 .77 top=1.7', 'hinge al% L 1.72 3.34 .77 top=1.7', AIL)
w('part elev', ELEV, 'part rud', RUD, PROP, 'part disc', 'quad 20 uv=1', *[nums(x, y, -1.90) for x, y in ((-.985, -.985), (.985, -.985), (.985, .985), (-.985, .985))], GEAR, TAILW)
# front stick, front throttle: the same movement as at the rear
shape = out; out = []
# ---------------------------------------------------------------- cockpit of the rear seat (flown solo from there)
P = Panel((-.31, .425, .748), (1, 0, 0), (0, -1, .10), 620, 290, 3.3)
def board(z, bottom):
    h = Hull(hull.rows); pts = [h.point(z, i / 60 * 2 * math.pi, -.018) for i in range(60)]; pts = [p for p in pts if p[1] > bottom]; right = sorted([p for p in pts if p[0] > 0], key=lambda p: -p[1]); return [((x + .31) * 1000, clamp((.425 - y) * 1000, 0, 288)) for x, y in [(-p[0], p[1]) for p in reversed(right)] + [(p[0], p[1]) for p in right]]
O = board(.76, .175); O += [(lerp(O[-1][0], O[0][0], i / 28), 214 + 36 * abs(2 * i / 28 - 1) ** 2.2) for i in range(1, 28)] # lower edge: an arch
P.face(O); g = P.g; g[0] += ' #33363a'
def bezel(x, y, r): # case of a gauge: flange with four ears on the board, held by screws of brass, rim around the glass
    n = 72; R = lambda f_, zz: [P.at(x + math.cos(t) * f_(t), y + math.sin(t) * f_(t), zz) for t in [2 * math.pi * i / n for i in range(n)]]; c = lambda v: lambda t: v
    ear = lambda s: lambda t: (r + 3.6 + (.43 * r - 3.6) * math.exp(-(((t / D) % 90 - 45) / 14.5) ** 2)) * s
    P.m.append(cl([R(ear(1), 0), R(ear(1), 1.9), R(ear(.985), 2.6), R(c(r + .6), 2.6)], 3, 0, .6)); P.m.append(cl([R(c(r + 2.2), 2.4), R(c(r + 2.2), 4.8), R(c(r + 1.6), 5.6), R(c(r + .8), 5.6), R(c(r + .2), 3.4), R(c(r * .985), .6)], 3, 0, .35))
    for k in range(4): a, b = x + (1.33 * r) * math.cos((45 + 90 * k) * D), y + (1.33 * r) * math.sin((45 + 90 * k) * D); P.knob(a, b, r * .035 + 1.7, 3.9, 88, 14); P.m.append('fbox ' + nums(*P.at(a, b, 4.0), .0042, .0007, .0004) + ' 3 .0001 1 0')
def flange(x, y, r, o): # case of the compass: round flange with eight screws
    n = 48; R = lambda rr, zz: [P.at(x + math.cos(i / n * 2 * math.pi) * rr, y + math.sin(i / n * 2 * math.pi) * rr, zz) for i in range(n)]
    P.m.append(cl([R(o, 0), R(o, 3.4), R(o - .8, 4.2), R(r + 3.5, 4.6), R(r + 2.4, 6.4), R(r + 1.2, 6.4), R(r + .3, 4.0), R(r * .985, .6)], 3, 0, .5))
    for i in range(8): a = (i + .5) * math.pi / 4; P.knob(x + math.cos(a) * (o - 5.2), y + math.sin(a) * (o - 5.2), 2.8, 5.4, 88 if i in (1, 2, 5, 6) else 4, 12)
def dial(*a, ring=None): g.append('dial ' + ' '.join(a)); x, y, r = map(float, a[2:5]); bezel(x, y, r)
def marks(x, y, q, size, l): # numbers of an uneven scale: text, angle
    for t, a in l: g.append('text "%s" %s %s %s' % (t, f(x + math.sin(a * D) * q), f(y - math.cos(a * D) * q), f(size)))
# Layout, sizes and scales follow the board of D-EQXA, German instruments of the thirties: magneto drum and clock on the left, rate of climb, compass, fuel and oil pressure, oil temperature above, speed, turn and bank, height, revolutions below.
# No fuel gauge: the real one is a rod on the tank in front of the windscreen.
dial('""', '""', '217', '77', '40', '-10 10 -270 90', '1 5 5', 'size=8'); g += ['text "Steigt" 217 62 6', 'text "m/s" 217 85.5 4.6', 'text "Sinkt" 217 92 6', 'hand vsi .78 .05']
g.append('compass 310 65 35'); flange(310, 65, 35, 47); P.m.append('fbox ' + nums(*P.at(310, 118, 3), .040, .012, .006) + ' 3 .0015 2 0'); P.knob(310, 118, 2.6, 7.4, 4, 12)
dial('""', '""', '403', '90', '32', '-10 10 335 25', '1 2 0', 'map=-10,335,-.001,195,0,165,10,25'); marks(403, 90, 21, 6, (('0,5', 335), ('0,25', 265), ('0', 180), ('5', 95), ('10', 25))); g += ['text "kg/cm²" 403 82 4.4'] # fuel on the left, oil on the right half
g += ['arc %s %s %s 1.8' % (a, b, c) for a, b, c in ((3, 0, '#8d5146'), (5.5, 3, '#2c9a48'), (10, 5.5, '#8d5146'), (-.001, -3, '#d9c23a'), (-3, -6, '#2c9a48'), (-6, -10, '#d9c23a'))] + ['hand oilp .74 .055', 'hand oilp .66 .055 times=.06 range=0,.5,195,335'] # the game has no fuel pressure: that hand goes with the oil pump
dial('""', '""', '482', '109', '29', '0 125 -66 78', '5 5 50', 'size=7'); g += ['text "°C" 482 121 9', 'arc 40 90 #2c9a48 1.8', 'hand oilt .78 .06']
dial('""', '""', '131', '119', '28', '0 12 0 360', '1 3 3', 'ring=1', 'size=8'); g += ['hand hour .50 .08 wrap=1', 'hand min .78 .055 range=0,60,0,360 wrap=1', 'hand sec .84 .02 #d03020 range=0,60,0,360 wrap=1']
dial('""', '""', '208', '162', '37', '50 350 187 514', '10 5 50', 'map=0,180,50,187,100,225,150,276,200,326,250,390,300,454,350,514', 'size=7'); g += ['text "km/h" 208 175 6', 'arc 82 185 #2c9a48 1.8', 'arc 185 300 #d9b428 1.8', 'arc 300 300 #d02018 2.6', 'hand ias .80 .055']
g.append('turnbank 311 166 39'); bezel(311, 166, 39); g += ['text "DREHT" 311 155 4.8', 'text "HÄNGT" 311 200 4', 'text "L" 286 152 5.5', 'text "R" 336 152 5.5']
dial('""', '""', '407', '174', '39', '0 1 180 540', '.01 5 0', 'ring=1'); marks(407, 174, 26, 6.4, [('0,%d' % i, 180 + 36 * i) for i in range(1, 10)]); g += ['text "km" 407 184 6.4', 'hand alt .82 .05 range=0,1000,180,540 wrap=1', 'counter alt 407 194.5 14 8 digits=2 times=.01', 'text "x 100 m" 407 201.5 3.2']; P.knob(407, 219, 6, 12, 3, 20)
dial('""', '""', '507', '187', '40', '600 3500 202 518', '100 5 0', 'map=0,180,600,202,1000,243,1500,297,2000,360,2500,419,3000,467,3500,518'); marks(507, 187, 26.5, 7.6, (('6', 202), ('10', 243), ('15', 297), ('20', 0), ('25', 59), ('30', 107), ('35', 158))); g += ['text "U/min" 507 199 6', 'text "x 100" 507 205.5 4.6', 'arc 1900 2530 #2c9a48 1.8', 'arc 2530 2530 #d02018 2.6', 'hand rpm .78 .05']
g += ['area 356 37 34 10.5 #101214 round=1 edge=.4', 'text "D-EBUE" 373 42.6 7', 'area 106 152.5 56 13 #101214 round=.8 edge=.35', 'text "FLUGANWEISUNG" 134 156.6 5', 'text "BEACHTEN!" 134 162.2 5', 'area 114 171 42 27 #dcdccf round=.6'] + ['text "%s" 135 %s 2.3 #202225' % (t, y) for t, y in (('Kompass', 174), ('FÜR   N  30  60  O 120 150', 178.4), ('STEUERE  1  31  61  91 121 150', 182.6), ('FÜR   S 210 240  W 300 330', 187.6), ('STEUERE 179 209 239 270 301 331', 191.8))] + ['screw %s %s 2.4' % (x, y) for x, y in ((40, 226), (580, 226))]
w('eye 0 .645 1.40', 'mesh cabin'); w(*P.m); P.m = []
F = Panel((-.31, .385, -.285), (1, 0, 0), (0, -1, .10), 620, 290, 3.3); F.face([(x, y) for x, y in O]); w(*F.m) # the front board shows the same gauges
# magneto switch, fuel cock, levers on the left, cushion edge
MX, MY, MR, MZ, MA = 82, 167, 36.6, -10.6, 73 * D # drum of the magneto switch: middle, radius, depth of its axis behind the board, half of the arc
md = lambda x, t, r=MR: P.at(x, MY - r * math.sin(t), MZ + r * math.cos(t)); ma = [MA * (1 - i / 12) for i in range(25)]
w(cl([[md(x, t) for t in ma] for x in (67, 97)], 44, 4, .3)); [w(cl([[md(x, t) for t in ma], [P.at(x, MY - MR * math.sin(t), 0) for t in ma]], 44, 4, .3)) for x in (67, 97)]
w(cl([[md(x, t, MR + h) for t in [lerp(56, -56, i / 14) * D for i in range(15)]] for x, h in ((87.6, -.2), (87.9, .7), (88.8, .7), (89.1, .15), (91.9, .15), (92.2, .7), (93.1, .7), (93.4, -.2))], 3, 4, .6)) # slot of the lever
for y in (128.5, 205.5): w(cl([[P.at(x, y + e, z) for x, z in ((68, 0), (68, 2.6), (69, 3.2), (95, 3.2), (96, 2.6), (96, 0))] for e in (-5, 5)], 44, 3, .7)); P.knob(82, y, 2.4, 4.4, 88, 12)
w(*P.m); P.m = []; w(ct(curve([P.at(76, 209, 4), P.at(73, 226, 10), P.at(72, 250, 14), P.at(76, 262, 15), P.at(80, 250, 14), P.at(82, 228, 10), P.at(83, 209, 4)], 5), .0011, 4, 5)) # chain of the key
T_ = 45 * D
w('mesh mag', ct([md(90.5, T_, 34), md(90.5, T_, 44)], .0024, 4, 10), turned(md(83.5, T_, 45), md(97.5, T_, 45), [(0, .0030), (.04, .0042), (.96, .0042), (1, .0030)], 4, 14), 'pivot mag ' + nums(*P.at(90.5, MY, MZ)) + ' 1 0 0', 'hot mag ' + nums(*P.at(84, MY, 28)) + ' .032')
w('mesh cabin', *fittings(P, O))
w('mesh thr', *lever((-.300, .06, 1.06), (-.292, .20, 1.06), .0050, ((-.2925, .196, 1.06), (-.2872, .234, 1.06), BALL(.0145, 10)), 18, 20), 'pivot thr -.300 .06 1.06 1 0 0', 'hot thr -.288 .21 1.05 .05')
w('mesh trimL', *lever((-.300, -.09, 1.06), (-.292, .01, 1.06), .0045, ((-.2925, .006, 1.06), (-.2872, .035, 1.06), BALL(.0120, 9)), 3), 'pivot trimL -.300 -.09 1.06 1 0 0', 'hot trimw -.288 .02 1.06 .04')
w('mesh stick', *grip(1.05), 'mesh stickF', *grip(-.12, 0), 'mesh pedals', *rudderbar())
w('move cabin', 'move mag H mag engoff 90d', 'move thr H thr one 22d H thr throttle -46d', 'move trimL H trimL trim -26d', 'move stick R 0 -.44 1.05 1 0 0 sticky 13d R 0 -.44 1.05 0 0 1 stickx -15d', 'move stickF R 0 -.44 -.12 1 0 0 sticky 13d R 0 -.44 -.12 0 0 1 stickx -15d', 'move pedals R 0 -.36 .86 0 1 0 pedal 16d')
cockpit = out

HEAD = open(__file__.replace('shape_bu131.py', 'head_bu131.txt'), encoding='utf-8').read()
MOVE = '''[move]
move body
both
move au% H au% ail% 21d
move al% H al% ail% 21d
move gear% T 0 1 0 comp%
end
move elev H ele ele
move rud H rud rud
move prop R 0 0 0 0 0 1 prop -1
both
move ailf% T 0 1 0 ail% .022
move ailw% T 0 1 0 ail% -.022
end
move tailw T 0 1 0 comp0 R 0 0 3.61 0 1 0 steer 1
'''
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + '\n[gauges]                # instrument panel in millimetres\n' + '\n'.join(g) + '\n\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
