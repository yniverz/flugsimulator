#!/usr/bin/env python3
"""Writes flugzeuge/bu131.flugzeug, the Bücker Bü 131 B "Jungmann" of 1936: python3 tools/shape_bu131.py flugzeuge/bu131.flugzeug
Published figures: span 7.40 m, length 6.62 m, wings 13.5 m2 swept back 11 degrees, interchangeable, ailerons on all four, no flaps, 380 kg empty, 670 kg loaded,
Hirth HM 504 A-2 with 105 hp, 183 km/h, cruise 170 km/h, climb 2.8 m/s. Outline, wings, struts and tail are measured in photos of surviving planes (points in ten pictures solved together with their cameras, about 3 cm),
raised by 6 to 8 cm behind the engine because the cockpits keep their place; wheels and tail wheel stand where [physics] has them. Fine handling values are tuned until the plane flies these numbers."""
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
  (.42, .375, .440, -.558, 0, 2.2, 3.8), (.74, .372, .450, -.553, .01, 2.2, 3.8), (1.20, .3587, .4475, -.522, .01, 2.15, 3.7), (1.66, .335, .440, -.477, .02, 2.1, 3.6), (1.95, .308, .420, -.442, .02, 2.1, 3.4), (2.6, .240, .362, -.355, .02, 2.1, 3.2), (3.3, .165, .292, -.255, .02, 2.1, 3.0), (3.6, .130, .258, -.208, .02, 2.1, 2.9), (3.85, .080, .205, -.158, .02, 2.1, 2.7), (4.055, .018, .150, -.105, .02, 2, 2.6)], [R1, R2])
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
P = Panel((-.31, .425, .748), (1, 0, 0), (0, -1, .10), 620, 290, 2.35)
def board(z, bottom):
    h = Hull(hull.rows); pts = [h.point(z, i / 60 * 2 * math.pi, -.018) for i in range(60)]; pts = [p for p in pts if p[1] > bottom]; right = sorted([p for p in pts if p[0] > 0], key=lambda p: -p[1]); return [((x + .31) * 1000, clamp((.425 - y) * 1000, 0, 288)) for x, y in [(-p[0], p[1]) for p in reversed(right)] + [(p[0], p[1]) for p in right]]
O = board(.76, .138); P.face(O); g = P.g; g[0] += ' #2f3338'
def bezel(x, y, r): # case of a gauge: square flange with cut corners on the board, held by four screws of brass, rim around the glass
    rs = lambda pts, zz: [P.at(x + a, y + b, zz) for a, b in pts]; h = r + 3.2; c = r * .36; q = [(sx * (h - c + c * math.sin(t)) if k % 2 == 0 else sx * (h - c + c * math.cos(t)), sy * (h - c + c * math.cos(t)) if k % 2 == 0 else sy * (h - c + c * math.sin(t))) for k, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))) for t in [math.pi / 2 * i / 5 for i in range(6)]]
    q = [mix(p, o_, i / m) for p, o_ in zip(q, q[1:] + q[:1]) for m in [1 if math.dist(p, o_) < r * .4 else 6] for i in range(m)]
    n = 40; R = lambda rr, zz: rs([(math.cos(i / n * 2 * math.pi) * rr, math.sin(i / n * 2 * math.pi) * rr) for i in range(n)], zz); near = lambda rr, zz: rs([(lambda a: (rr * math.cos(a), rr * math.sin(a)))(math.atan2(b, a_)) for a_, b in q], zz)
    P.m.append(cl([rs(q, 0), rs(q, 1.7), rs([(a * .985, b * .985) for a, b in q], 2.3), near(r + .4, 2.3)], 3, 0, .75)); P.m.append(cl([R(r + 2.0, 2.2), R(r + 2.0, 4.6), R(r + 1.5, 5.4), R(r + .8, 5.4), R(r + .2, 3.4), R(r * .985, .6)], 3, 0, .35))
    e = h - c * .30 - 2.6
    for sx in (-1, 1):
        for sy in (-1, 1): a, b = x + sx * e, y + sy * e; P.knob(a, b, 2.5, 3.5, 88, 12); P.m.append('fbox ' + nums(*P.at(a, b, 3.6), .0036, .0006, .0004) + ' 3 .0001 1 0')
def dial(*a, ring=None): g.append('dial ' + ' '.join(a)); x, y, r = map(float, a[2:5]); bezel(x, y, r)
R0 = 37
dial('"km/h"', '""', '128', '110', '35', '0 260 -160 160', '10 2 40', 'size=8.4', 'uy=.3'); g += ['arc 82 185 #2c9a48 1.6', 'arc 185 300 #d9b428 1.6', 'arc 256 256 #d02018 2.6', 'hand ias .80 .055']
g.append('turnbank 217 100 37'); bezel(217, 100, 37); g.append('compass 310 94 40'); bezel(310, 94, 40)
dial('"HÖHE"', '"x 100 m"', '403', '100', '37', '0 1000 0 360', '20 5 100', 'per=100', 'ring=1', 'size=9'); g += ['hand alt .80 .05 wrap=1', 'hand alt .50 .08 range=0,10000,0,360 wrap=1']
dial('"STEIGEN"', '"m/s"', '492', '110', '35', '-6 6 -250 70', '.5 2 2', 'size=8', 'uy=.4'); g += ['hand vsi .78 .05']
dial('"U/min"', '"x 100"', '255', '205', '38', '0 3000 -135 135', '100 5 500', 'per=100', 'size=9'); g += ['arc 1900 2530 #2c9a48 1.6', 'arc 2530 2530 #d02018 2.6', 'hand rpm .78 .05']
dial('""', '""', '358', '204', '33', '0 12 0 360', '1 3 3', 'ring=1', 'size=9'); g += ['hand hour .50 .08 wrap=1', 'hand min .78 .055 range=0,60,0,360 wrap=1', 'hand sec .84 .02 #d03020 range=0,60,0,360 wrap=1']
dial('"ÖL °C"', '""', '170', '212', '25', '0 120 -120 120', '20 1 40', 'size=6.6', 'ty=-.55'); g += ['arc 40 90 #2c9a48 1.4', 'hand oilt .75 .06']
dial('"ÖL kg/cm²"', '""', '443', '212', '25', '0 8 -120 120', '1 2 2', 'size=6.6', 'ty=-.55'); g += ['arc 3 5.5 #2c9a48 1.4', 'hand oilp .75 .06']
dial('"KRAFTSTOFF"', '"Liter"', '512', '206', '22', '0 90 -120 120', '10 3 30', 'size=5.6', 'uy=.55'); g += ['hand fuel .75 .06 times=1.39']
g += ['text "D-EBUE" 105 171 9.5', 'text "KUNSTFLUG ERLAUBT" 105 183 4.2', 'text "Höchstgeschwindigkeit 300 km/h" 105 191 3.6'] + ['screw %s %s 2.2' % (x, y) for x, y in ((62, 84), (558, 84), (52, 236), (568, 236), (262, 28), (358, 28))]
w('eye 0 .645 1.40', 'mesh cabin'); w(*P.m); P.m = []
F = Panel((-.31, .385, -.285), (1, 0, 0), (0, -1, .10), 620, 290, 2.35); F.face([(x, y) for x, y in O]); w(*F.m) # the front board shows the same gauges
# magneto switch, fuel cock, levers on the left, cushion edge
sw = P.at(78, 214); P.knob(78, 214, 17.5, 2.2, 3, 32); P.knob(78, 214, 11, 7, 3, 24); w(*P.m); P.m = []
w('mesh mag', turned(P.at(78, 214, 6.5), P.at(78, 214, 11), [(0, .0062), (.7, .0062), (1, .0045)], 4, 18), ct([P.at(78, 219, 9), P.at(78, 205, 10), P.at(78, 194, 13)], [.0036, .0034, .0040], 4, 12), turned(P.at(78, 197, 12.2), P.at(78, 187, 14.8), BALL(.0050, 7), 4, 14), 'pivot mag ' + nums(*P.at(78, 214)) + ' ' + nums(*P.n), 'hot mag ' + nums(*P.at(78, 214, 8)) + ' .022')
w('mesh cabin', *fittings(P, O))
w('mesh thr', *lever((-.300, .06, 1.06), (-.292, .20, 1.06), .0050, ((-.2925, .196, 1.06), (-.2872, .234, 1.06), BALL(.0145, 10)), 18, 20), 'pivot thr -.300 .06 1.06 1 0 0', 'hot thr -.288 .21 1.05 .05')
w('mesh trimL', *lever((-.300, -.09, 1.06), (-.292, .01, 1.06), .0045, ((-.2925, .006, 1.06), (-.2872, .035, 1.06), BALL(.0120, 9)), 3), 'pivot trimL -.300 -.09 1.06 1 0 0', 'hot trimw -.288 .02 1.06 .04')
w('mesh stick', *grip(1.05), 'mesh stickF', *grip(-.12, 0), 'mesh pedals', *rudderbar())
w('move cabin', 'move mag H mag engoff -40d', 'move thr H thr one 22d H thr throttle -46d', 'move trimL H trimL trim -26d', 'move stick R 0 -.44 1.05 1 0 0 sticky 13d R 0 -.44 1.05 0 0 1 stickx -15d', 'move stickF R 0 -.44 -.12 1 0 0 sticky 13d R 0 -.44 -.12 0 0 1 stickx -15d', 'move pedals R 0 -.36 .86 0 1 0 pedal 16d')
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
move tailw T 0 1 0 comp0 R 0 0 4.14 0 1 0 steer 1
'''
open(sys.argv[1], 'w', encoding='utf-8').write(HEAD + '\n[gauges]                # instrument panel in millimetres\n' + '\n'.join(g) + '\n\n[shape]\n' + '\n'.join(shape) + '\n\n' + MOVE + '\n[cockpit]\n' + '\n'.join(cockpit) + '\n')
