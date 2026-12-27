#!/usr/bin/env python3
"""Writes flugzeuge/bu131.flugzeug, the Bücker Bü 131 B "Jungmann" of 1936: python3 tools/shape_bu131.py flugzeuge/bu131.flugzeug
Published figures: span 7.40 m, length 6.62 m, wings 13.5 m2 swept back 11 degrees, interchangeable, ailerons on all four, no flaps, 380 kg empty, 670 kg loaded,
Hirth HM 504 A-2 with 105 hp, 183 km/h, cruise 170 km/h, climb 2.8 m/s. The outline between these figures is drawn by eye, fine handling values are tuned until the plane flies these numbers."""
import math, sys
from plane_kit import *
D = math.pi / 180; TAN11 = math.tan(11 * D); out = []
def w(*l):
    for x in l: out.extend(x if isinstance(x, list) else [x])
def both(*l): w('both', *l); w('end')

IVORY, RED = (.60, .50, .31), (.36, .022, .016)
# ---------------------------------------------------------------- hull
R1, R2 = Opening(-.30, .42, .235), Opening(.74, 1.66, .245)
hull = Hull([(-1.80, .175, .165, -.27, -.02, 2.2, 2.4), (-1.74, .215, .200, -.36, -.02, 2.2, 2.5), (-1.60, .245, .225, -.445, -.03, 2.3, 2.7), (-1.30, .270, .250, -.50, -.04, 2.4, 2.9), (-.95, .305, .290, -.535, -.04, 2.4, 3.2), (-.60, .345, .360, -.55, -.02, 2.3, 3.6), (-.30, .365, .410, -.555, 0, 2.2, 3.8),
  (.42, .375, .440, -.550, 0, 2.2, 3.8), (.74, .372, .450, -.540, .01, 2.2, 3.8), (1.66, .335, .440, -.480, .02, 2.1, 3.6), (1.95, .305, .415, -.445, .02, 2.1, 3.4), (2.6, .230, .310, -.335, .03, 2.1, 3.0), (3.3, .145, .215, -.195, .04, 2.1, 2.6), (4.0, .060, .150, -.055, .05, 2, 2.2), (4.22, .022, .115, -.005, .055, 2, 2)], [R1, R2])
CH, U0, L0, YU, YL = .97, -.86, -.26, .985, -.445
def zu(x): return U0 + max(0, abs(x) - .42) * TAN11
def zl(x): return L0 + max(0, abs(x) - .34) * TAN11
def yu(x): return YU + max(0, abs(x) - .42) * math.tan(1.5 * D)
def yl(x): return YL + max(0, abs(x) - .34) * math.tan(3.5 * D)
def wing(n, y, z, r): return ['wing ' + n] + [nums(x, y(x), z(x), CH, .11, .03, 0) for x in r]
def tip(y, z): # rounded tip
    rows = []
    for x, k in ((3.36, 0), (3.47, .05), (3.56, .14), (3.63, .28), (3.68, .48), (3.70, .70)): c = CH * (1 - k); rows.append(nums(x, y(x), z(x) + k * CH * .42, c, .11 * (1 - k * .55), .03 * (1 - k), 0))
    return ['foils 60 0 1'] + rows
w('part body', hull.skin(60, .09, z0=-1.80), loft([[hull.point(-1.80, i / 44 * 2 * math.pi) for i in range(44)], [mix(hull.point(-1.80, i / 44 * 2 * math.pi), (0, -.03, -1.80), .28) for i in range(44)]], 60, crease=.2), loft([[mix(hull.point(-1.80, i / 44 * 2 * math.pi), (0, -.03, -1.80), .28) for i in range(44)], [mix(hull.point(-1.80, i / 44 * 2 * math.pi), (0, -.03, -1.79), .9) for i in range(44)]], 3))
# engine: air inlets, exhaust stubs of the four hanging cylinders on the right, louvres, filler cap
w('box 3 -.105 -.17 -1.806 .075 .15 .012', 'box 3 .105 -.17 -1.806 .075 .15 .012')
for i in range(4): z = -1.52 + i * .155; p = hull.point(z, 118 * D); w(tube([add(p, (-.03, 0, 0)), add(p, (.045, -.02, .01)), add(p, (.075, -.06, .04))], [.022, .021, .020], 87, 10))
for i in range(5):
    for s in (-1, 1): z = -1.42 + i * .085; p = hull.point(z, s * 62 * D); w(tube([add(p, (0, .035, 0)), add(p, (.012 * s, -.045, .02))], .009, 60, 6))
w(tube([(0, .29, -.80), (0, .335, -.80)], .032, 4, 14))
# padded edges, deck between the cockpits, headrest
w(tube(hull.rim(R1, .004), .017, 64, 8, caps=0), tube(hull.rim(R2, .004), .017, 64, 8, caps=0))
w(loft([[(math.cos(a / 10 * math.pi) * .135 * k, hull.at(z)[1] - .02 + math.sin(a / 10 * math.pi) * h, z) for a in range(11)] for z, k, h in ((1.70, .75, .13), (1.73, 1, .165), (1.95, .95, .155), (2.3, .7, .10), (2.75, .35, .03))], 60, closed=False, crease=.3))
w(loft([[(math.cos(a / 10 * math.pi) * .10 * k, hull.at(1.70)[1] - .01 + math.sin(a / 10 * math.pi) * .13 * k, z) for a in range(11)] for z, k in ((1.655, .75), (1.67, 1), (1.705, 1.05))], 64, closed=False, caps=1, crease=.3))
# windscreens: three panes in a thin frame
def screen(z, y, hw, h):
    B = [(-hw, y - .075, z + .17), (-hw * .52, y + .005, z), (hw * .52, y + .005, z), (hw, y - .075, z + .17)]; T = [(-hw * 1.0, y + h * .55, z + .21), (-hw * .50, y + h, z + .085), (hw * .50, y + h, z + .085), (hw * 1.0, y + h * .55, z + .21)]; o = []
    for i in range(3): o += quad(B[i], B[i + 1], T[i + 1], T[i], 61)
    o += tube(T, .0055, 4, 6) + tube(B, .008, 3, 6)
    for a, b in zip(B, T): o += tube([a, b], .0055, 4, 6)
    return o
w(screen(-.46, .385, .235, .185), screen(.575, .435, .235, .165))
# ---------------------------------------------------------------- wings with their struts and wires
w('# distance from the centre, height, leading edge, chord, thickness, camber, twist', wing('U', yu, zu, (0, .42, 3.70)), wing('L', yl, zl, (0, .34, 3.70)), 'skin U -.42 .42 2 0 .82 60')
A = lambda x, k, lower: (x, (yl if lower else yu)(x) + (.055 if lower else -.030), (zl if lower else zu)(x) + k * CH)
X = 2.42; strut = lambda a, b, r=.016: tube([a, mix(a, b, .5), b], [r * .8, r, r * .8], 60, 10, 2.4); wire = lambda a, b: tube([a, b], .0045, 4, 5)
c = [(.285, .375, -.62), (.285, .405, -.05)]; cu = [(.40, YU - .03, U0 + .12 * CH), (.40, YU - .03, U0 + .66 * CH)]
both('skin U .42 1.70 4 0 1 60', 'skin U 1.70 3.36 6 0 .75 60', tip(yu, zu), 'skin L .355 1.70 4 0 1 60', 'skin L 1.70 3.36 6 0 .75 60', tip(yl, zl),
  strut(A(X, .13, 1), A(X, .13, 0)), strut(A(X, .66, 1), A(X, .66, 0)), strut(A(X, .66, 1), A(X, .13, 0), .013), strut(c[0], cu[0], .013), strut(c[1], cu[1], .013), strut(c[1], cu[0], .011),
  wire((.34, -.42, L0 + .14 * CH), A(X - .05, .14, 0)), wire((.34, -.42, L0 + .20 * CH), A(X - .05, .18, 0)), wire((.34, -.40, L0 + .66 * CH), A(X - .05, .64, 0)), wire(cu[0], A(X - .05, .14, 1)), wire(cu[1], A(X - .05, .64, 1)),
  tube([(3.665, yu(3.66) + .01, zu(3.66) + .30), (3.715, yu(3.66) + .01, zu(3.66) + .33)], .018, '12/13', 8))
# ---------------------------------------------------------------- tail
def hs(x): k = abs(x) / 1.30; return (.150, 3.42 + .27 * k, lerp(.92, .70, k), .07, 0, 0)
w('wing T', *[nums(x, *hs(x)) for x in (0, .5, 1.30)], 'skin T -1.18 1.18 6 0 .52 60', '# height, x, leading edge, chord, thickness, camber, twist', 'fin F', nums(.06, 0, 3.52, 1.05, .07, 0, 0), nums(.45, 0, 3.67, .92, .07, 0, 0), nums(.95, 0, 3.96, .56, .06, 0, 0), 'skin F .08 .80 4 0 .50 60')
w('foils 60 0 .50 upright=1', nums(0, .80, 3.873, .668, .06), nums(0, .88, 3.945, .55, .055), nums(0, .93, 4.02, .40, .05), nums(0, .955, 4.10, .24, .04))
both('foils 60 0 .54', nums(1.18, .15, 3.665, .72, .07), nums(1.25, .15, 3.71, .60, .065), nums(1.295, .15, 3.80, .42, .05), nums(1.315, .15, 3.90, .24, .04), tube([(.08, -.04, 3.72), (.86, .135, 3.78)], .009, 60, 6, 2), wire((.02, .72, 3.92), (.90, .17, 3.80)))
w(tube([(0, .93, 4.50), (0, .965, 4.52)], .016, 14, 8))
# ---------------------------------------------------------------- inside, also seen from outside
wall = Hull(hull.rows, hull.op); w(wall.skin(40, .16, -.55, 1.78, grow=-.013))
def bulk(z, mat, grow=-.014, y0=-9): r = [p for p in Hull(hull.rows).ring(z, grow) if p[1] > y0]; return loft([r[:-1] if y0 < -8 else r, [add(p, (0, 0, .004)) for p in (r[:-1] if y0 < -8 else r)]], mat, caps=3)
w(bulk(-.53, 40), bulk(1.76, 40), 'box 63 0 -.475 .60 .56 .012 2.30')
def seat(z): return slab((-.20, -.17, z - .30), (.20, -.17, z - .30), (.19, -.20, z + .06), (-.19, -.20, z + .06), .05, 64) + slab((-.19, -.18, z + .06), (.19, -.18, z + .06), (.17, .30, z + .15), (-.17, .30, z + .15), .035, 64) + slab((-.215, -.24, z - .31), (.215, -.24, z - .31), (.205, -.25, z + .08), (-.205, -.25, z + .08), .012, 4)
w(seat(.24), seat(1.46))
for s in (-1, 1):
    for z in (.13, 1.32): w(tube([(.055 * s, .29, z + .272 if z > 1 else z + .245), (.075 * s, .05, z + .20), (.09 * s, -.13, z + .10)], .013, 52, 6, 2.6))
    w(tube([(.285 * s, -.42, -.50), (.295 * s, -.40, .45), (.27 * s, -.36, 1.75)], .011, 4, 8), tube([(.305 * s, .15, -.50), (.325 * s, .17, .45), (.29 * s, .17, 1.75)], .010, 4, 8)); w(*[tube([(.312 * s, .16, z), (.29 * s, -.40, z + .20)], .009, 4, 8) for z in (-.42, .47, 1.02)])
# ---------------------------------------------------------------- moving parts
w('hinge ele T -1.2 1.2 .54', 'hinge rud F .1 .8 .52')
both('hinge au% U 1.72 3.34 .77 top=1.7', 'hinge al% L 1.72 3.34 .77 top=1.7', 'part au%', 'skin U 1.72 3.35 4 .74 1 60 nose=.04', 'part al%', 'skin L 1.72 3.35 4 .74 1 60 nose=.04')
w('part elev'); both('skin T .05 1.18 4 .505 1 60 nose=.05', 'foils 60 .525 1', nums(1.18, .15, 3.665, .72, .07), nums(1.25, .15, 3.71, .60, .065), nums(1.295, .15, 3.80, .42, .05), nums(1.315, .15, 3.90, .24, .04))
w('part rud', 'skin F .08 .80 5 .485 1 2 nose=.05', 'foils 2 .485 1 upright=1', nums(0, .80, 3.873, .668, .06), nums(0, .88, 3.945, .55, .055), nums(0, .93, 4.02, .40, .05), nums(0, .955, 4.10, .24, .04))
w('part prop', 'lathe 2 seg=24 crease=.4', *[nums(-1.83 - .19 * k, .135 * math.sqrt(1 - k * k * .995)) for k in (0, .2, .4, .6, .75, .88, .96, 1)], 'prop 63 .98 -1.90 2', 'part disc', 'quad 20 uv=1', *[nums(x, y, -1.90) for x, y in ((-.985, -.985), (.985, -.985), (.985, .985), (-.985, .985))])
G = (.88, -1.09, -.60)
both('part gear%', 'wheel .88 -1.09 -.60 .21 .12', tube([(.82, -1.09, -.60), (.78, -1.09, -.60)], .035, 4, 12), tube([(.80, -1.09, -.60), (.56, -.77, -.68), (.30, -.44, -.76)], [.026, .036, .040], 60, 10, 1.6), tube([(.79, -1.09, -.59), (.29, -.50, -.10)], .017, 60, 8, 1.8), tube([(.79, -1.10, -.60), (.03, -.80, -.55)], .016, 60, 8, 1.8))
w(tube([(-.03, -.80, -.55), (.03, -.80, -.55)], .025, 4, 8)); w(tube([(0, -.80, -.55), (-.2, -.53, -.66)], .014, 60, 8, 1.8), tube([(0, -.80, -.55), (.2, -.53, -.66)], .014, 60, 8, 1.8))
w('part tailw', 'wheel 0 -.215 4.20 .085 .055', tube([(0, -.215, 4.20), (.045, -.18, 4.17), (.02, -.03, 4.08)], .012, 4, 8), tube([(0, -.215, 4.20), (-.045, -.18, 4.17), (-.02, -.03, 4.08)], .012, 4, 8), tube([(-.05, -.215, 4.20), (.05, -.215, 4.20)], .010, 4, 8))
# front stick, front throttle: the same movement as at the rear
shape = out; out = []
# ---------------------------------------------------------------- cockpit of the rear seat (flown solo from there)
P = Panel((-.31, .425, .748), (1, 0, 0), (0, -1, .10), 620, 290, 2.35)
def board(z, bottom):
    h = Hull(hull.rows); pts = [h.point(z, i / 60 * 2 * math.pi, -.018) for i in range(60)]; pts = [p for p in pts if p[1] > bottom]; right = sorted([p for p in pts if p[0] > 0], key=lambda p: -p[1]); return [((x + .31) * 1000, clamp((.425 - y) * 1000, 0, 288)) for x, y in [(-p[0], p[1]) for p in reversed(right)] + [(p[0], p[1]) for p in right]]
O = board(.76, .138); P.face(O); g = P.g; g[0] += ' #2f3338'
def dial(*a, ring=None): g.append('dial ' + ' '.join(a)); x, y, r = map(float, a[2:5]); P.ring(x, y, r)
R0 = 37
dial('"km/h"', '""', '128', '110', '35', '0 260 -160 160', '10 2 40', 'size=8.4', 'uy=.3'); g += ['arc 82 185 #2c9a48 1.6', 'arc 185 300 #d9b428 1.6', 'arc 256 256 #d02018 2.6', 'hand ias .80 .055']
g.append('turnbank 217 100 37'); P.ring(217, 100, 37); g.append('compass 310 94 40'); P.ring(310, 94, 40)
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
sw = P.at(78, 214); P.knob(78, 214, 13, 5, 3, 24); w(*P.m); P.m = []
w('mesh mag', c_box(P.at(78, 214, 9), (.007, .026, .012), 4), 'pivot mag ' + nums(*P.at(78, 214)) + ' ' + nums(*P.n), 'hot mag ' + nums(*P.at(78, 214, 8)) + ' .022')
w('mesh cabin', c_box((-.315, .10, 1.06), (.012, .10, .22), 3), c_box((-.305, -.06, 1.06), (.012, .07, .16), 3))
w('mesh thr', c_tube([(-.300, .06, 1.06), (-.292, .20, 1.06)], .0055, 4), c_rbox((-.288, .215, 1.06), (.026, .036, .026), 18, .4), 'pivot thr -.300 .06 1.06 1 0 0', 'hot thr -.288 .21 1.05 .05')
w('mesh trimL', c_tube([(-.300, -.09, 1.06), (-.292, .01, 1.06)], .005, 4), c_rbox((-.288, .02, 1.06), (.022, .026, .022), 3, .4), 'pivot trimL -.300 -.09 1.06 1 0 0', 'hot trimw -.288 .02 1.06 .04')
w('mesh stick', c_tube([(0, -.44, 1.05), (0, -.05, 1.07), (0, .10, 1.10)], [.013, .012, .012], 4, 12), c_tube([(0, .085, 1.097), (0, .14, 1.11), (0, .20, 1.12)], [.015, .019, .015], 3, 14))
w('mesh stickF', c_tube([(0, -.44, -.12), (0, -.05, -.10), (0, .10, -.07)], [.013, .012, .012], 4, 12), c_tube([(0, .085, -.073), (0, .14, -.06), (0, .20, -.05)], [.015, .019, .015], 3, 14))
w('mesh pedals', c_tube([(-.19, -.36, .86), (.19, -.36, .86)], .012, 4, 10), *[c_rbox((.17 * s, -.32, .86), (.085, .10, .022), 3, .3) for s in (-1, 1)])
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
