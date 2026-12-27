#!/usr/bin/env python3
# Cowl openings, propeller, landing gear and small parts of the Cessna 172 for [shape]: writes the lines between "# outside NAME" and "# outside NAME end".
# Usage: python3 tools/outside_c172.py flugzeuge/c172.flugzeug
# No drawing was at hand: the places of the openings follow the hull shader, which paints |x| .12 to .36, |y| below .075 in front of z -2.02 black; everything else is fitted by eye to what I know of a 172 S.
from outside_kit import *
WING = Wing(sys.argv[1], 'W'); K = np.array([(r + [2])[:6] for r in table(sys.argv[1], 'hull H')])
def nose(x, y):  # z of the cowl in front at x, y
    lo, hi = K[0, 0], -1.0
    def inside(z): w, t, b, m, e = (float(np.interp(z, K[:, 0], K[:, i])) for i in range(1, 6)); return (abs(x) / w) ** e + (abs(y - m) / (t - m if y > m else m - b)) ** e <= 1
    if inside(lo): return lo
    for _ in range(40): q = (lo + hi) / 2; lo, hi = (lo, q) if inside(q) else (q, hi)
    return hi
def belly(x, z): w, t, b, m, e = (float(np.interp(z, K[:, 0], K[:, i])) for i in range(1, 6)); return m - (m - b) * max(0, 1 - (abs(x) / w) ** e) ** (1 / e)

block('cowl')
XI, HW, HH, CR = .245, .128, .081, .056
note('air inlets beside the spinner: opening, lip, dark duct, the first cylinder behind it')
raw('both')
for k in range(5): a = (k + .5) / 5 * TAU / 4; dx, dy = HW + .004 - CR * (1 - math.cos(a)), HH + .004 - CR * (1 - math.sin(a)); raw('cut ' + ' '.join(num(v) for v in (XI - dx, XI + dx, -dy, dy, -2.3, -1.95)))
def outline(w, h, r, n, side):  # with points along the straight sides too: the cowl is round there
    q = rounded(w, h, r, n); o = []
    for k, (a, b) in enumerate(zip(q, q[1:] + q[:1])): o += [(a[0] + (b[0] - a[0]) * i / side, a[1] + (b[1] - a[1]) * i / side) for i in range(side)] if k % (n + 1) == n else [a]
    return o
def ring(e, dz, z=None): return [(XI + x, y, nose(XI + x, y) + dz if z is None else z) for x, y in outline(2 * (HW + e), 2 * (HH + e), CR + e, 6, 6)]
LIP = [ring(.022, .004), ring(.017, -.003), ring(.010, -.0075), ring(.002, -.0065), ring(-.004, .002), ring(-.006, .016)]  # not material 0: the shader would paint its corners black
loft(2, [q[2:17] for q in LIP], open=1, crease=.2); loft(1, [q[16:] + q[:3] for q in LIP], open=1, crease=.2)  # red where the stripe runs into it
loft(83, [ring(-.006, .016), ring(-.004, .05), ring(.016, .10), ring(.022, 0, -1.90), ring(.022, 0, -1.76)], crease=.5); loft(86, [ring(.022, 0, -1.76), ring(-.05, 0, -1.755)], caps=2)
lathe(85, [p for k in range(9) for p in ((-.115 + k * .024, .060), (-.111 + k * .024, .080), (-.106 + k * .024, .080), (-.102 + k * .024, .060))], 22, at=(XI, -.005, -1.90), axis='x', crease=.7)
tube(83, [(XI - .06, .045, -1.965, .012), (XI - .02, .07, -1.95, .012), (XI + .06, .07, -1.95, .012)], 8)
raw('end')
note('filter of the engine air below the spinner')
raw('cut -.088 .088 -.236 -.166 -2.3 -1.95')
def slot(e, dz): return [(x, -.201 + y, nose(x, -.201 + y) + dz) for x, y in outline(.17 + 2 * e, .064 + 2 * e, .012 + e, 3, 5)]
loft(0, [slot(.014, .003), slot(.010, -.003), slot(.002, -.003), slot(-.001, .004), slot(-.001, .024)], crease=.3); loft(83, [slot(-.001, .022), slot(-.004, .0225)], caps=2)
for k in range(9): x = -.072 + k * .018; bar(85, (x, -.232, -2.196), (x, -.170, -2.196), .0022, .004, up=(0, 0, 1))
note('outlet of the cooling air in front of the firewall with its lip, exhaust pipe')
raw('cut -.17 .17 -.7 -.44 -1.215 -1.065')
loft(86, [[(x, belly(x, z), z) for x, z in ((-.17, -1.215), (.17, -1.215), (.17, -1.065), (-.17, -1.065))], [(x, -.42, z) for x, z in ((-.17, -1.215), (.17, -1.215), (.17, -1.065), (-.17, -1.065))]], caps=2, crease=.8)
loft(2, [[(x, belly(x, -1.225) - d * k - t, z) for x, t in ((-.175, 0), (-.1, 0), (0, 0), (.1, 0), (.175, 0), (.175, .006), (.1, .006), (0, .006), (-.1, .006), (-.175, .006))] for z, d, k in ((-1.225, 0, 0), (-1.17, .012, 1), (-1.11, .027, 1), (-1.05, .038, 1))], caps=3, crease=.7)
pipe(87, 86, [(.205, -.40, -1.46), (.212, -.52, -1.43), (.224, -.605, -1.38), (.238, -.665, -1.31)], .028)

block('light and small parts')
note('landing light: two lamps in a recess of the leading edge')
raw('cut -2.09 -1.81 .9 1.2 -.6 -.40'); U = [.7 * (k / 14) ** 2 * (1.6 - .6 * k / 14) for k in range(4)]; s = .07 / 1.63; f = (s - U[2]) / (U[3] - U[2])  # the wing has corners at these places
q = {x: [WING.y(x, U[2], sd) * (1 - f) + WING.y(x, U[3], sd) * f for sd in (-1, 1)] for x in (1.81, 2.09)}
put('quad 85', [(-2.09, q[2.09][0], -.4005), (-1.81, q[1.81][0], -.4005), (-1.81, q[1.81][1], -.4005), (-2.09, q[2.09][1], -.4005)])
for x in (2.09, 1.81): F = [(-x, q[x][1], -.4)] + [(-x, WING.y(x, U[k], 1), -.47 + 1.63 * U[k]) for k in (2, 1, 0)] + [(-x, WING.y(x, U[k], -1), -.47 + 1.63 * U[k]) for k in (1, 2)] + [(-x, q[x][0], -.4)]; loft(85, [F, [(a - math.copysign(.002, -1.95 - a), b, c) for a, b, c in F]], caps=3)
ym = sum(q[1.81]) / 2
for x in (-2.015, -1.885): lathe(85, [(.030, .020), (.012, .043), (-.004, .050), (-.006, .046)], 20, at=(x, ym, -.432), crease=.5); lathe(14, [(-.003, .047), (-.008, .032), (-.010, .001)], 20, at=(x, ym, -.432))
note('caps of the tanks, antennas')
raw('both')
x = 1.42; z = WING.z(x, .27); y = WING.y(x, .27, 1); lathe(85, [(-.006, .052), (.002, .052), (.004, .048), (.004, .020), (.009, .017), (.010, .001)], 24, at=(x, y, z), axis='y', crease=.6)
tube(83, [(.012, 1.575, 5.06, .008), (.05, 1.585, 5.09, .005), (.40, 1.60, 5.42, .003)], 6)
raw('end')
for x, z in ((0, .9), (.2, .9)): y = WING.y(x, (z + .47) / 1.63, 1); lathe(83, [(-.01, .024), (.004, .022), (.012, .012), (.014, .001)], 14, at=(x, y, z), axis='y')
put('foils 1 0 1', [(0, belly(0, 1.0) + .01, .95, .11, .10), (0, belly(0, 1.0) - .085, .99, .06, .09)], upright=1)

block('struts')
note('wing struts, main gear legs of spring steel, brake lines, steps')
A, B = np.array((.55, -.42, -.05)), np.array((2.62, 1.035, .12)); D = norm(B - A)
U = norm(np.cross(D, (0, 0, 1))); V = np.array((0, 0, 1.)); V = norm(V - D * D[2]); strut = lambda a, r, k: [A + D * a + U * (math.cos(t) * r) + V * (math.sin(t) * r * k) for t in (TAU * i / 24 for i in range(24))]; T = np.linalg.norm(B - A)
loft(1, [strut(T * f, .032, 2.3) for f in (0, .05, .15, .3, .45, .6, .75, .9, 1)], caps=1)  # no fairing at the lower end: the lining of the cabin is wider than the hull there, it would show inside
loft(1, [strut(T + .03, .046, 2.15), strut(T - .035, .045, 2.15), strut(T - .075, .040, 2.2), strut(T - .115, .0322, 2.3)])
L = [(.42, -.532, .30, .034), (.62, -.605, .303, .033), (.85, -.755, .309, .030), (1.08, -.955, .316, .027), (1.215, -1.065, .32, .025)]; put('tube 1', curve(L, 4), seg=18, asp=1.9)
put('tube 1', [(.415, -.537, .30, .040), (.45, -.543, .30, .046), (.51, -.560, .301, .040), (.545, -.574, .302, .0355)], seg=18, asp=1.7)
hose([(.45, -.545, .37), (.62, -.63, .372), (.87, -.782, .372), (1.10, -.985, .375), (1.20, -1.06, .375)], .005)
bar(83, (.70, -.655, .245), (.70, -.655, .365), .085, .010); bar(85, (.70, -.68, .305), (.70, -.657, .305), .03, .05, up=(0, 0, 1))

block('propeller')
note('spinner with its bulkhead, metal propeller')
lathe(85, [(-2.222, .10), (-2.222, .1535), (-2.226, .1555)], 48, crease=.6)
lathe(2, [(-2.226, .1555)] + [(-2.226 - .294 * a, .1555 * (1 - a ** 2.05) ** .62) for a in (.12, .25, .38, .5, .61, .71, .8, .875, .93, .97, .992)] + [(-2.521, .001)], 48)
put('prop 11 .952 -2.32 2', metal=1)

# ---------------------------------------------------------------- wheels in fairings
def spat(cx, wy, wz, R, w, z0, L, W, yc, up, dn, n=22, m=26):  # fairing from z0, L long, W half its width, and the wheel in its open bottom
    def sec(q): f = max((2.969 * q ** .5 - 1.26 * q - 3.516 * q * q + 2.843 * q ** 3 - 1.036 * q ** 4) * (.78 + .22 * min(q / .28, 1)), .02); c = yc + .06 * max(q - .35, 0); return W * f, c + up * f, c - dn * f ** .75
    def low(x, z): a, t, b = sec((z - z0) / L); return (t + b) / 2 - (t - b) / 2 * max(0, 1 - (abs(x) / a) ** 2.5) ** .4
    S = np.linspace(wz - R * .97, wz + R * .97, 11); half = lambda z: min(w / 2 + .014, sec((z - z0) / L)[0] * .86)
    def full(z): a, t, b = sec((z - z0) / L); return [(cx + x, y, zz) for x, y, zz in rail(z, a, t, b, m, .80)]
    def above(z):  # the same section without the opening
        a, t, b = sec((z - z0) / L); w0 = math.asin(min(1, ((abs((low(half(z), z) - (t + b) / 2)) / ((t - b) / 2)) ** 1.25))); o = []
        for k in range(m): p = -w0 + (math.pi + 2 * w0) * k / (m - 1); c, q = math.cos(p), math.sin(p); o.append((cx + math.copysign(abs(c) ** .8, c) * a, (t + b) / 2 + math.copysign(abs(q) ** .8, q) * (t - b) / 2, z))
        return o
    F = [z0 + L * (k / n) ** 1.45 for k in range(n + 1)]; A = [z for z in F if z < S[0] - .008] + [S[0]]; B = [S[-1]] + [z for z in F if z > S[-1] + .008]
    tuck = lambda z: [(cx + (x - cx) * .985, yc + (y - yc) * .985, zz) for x, y, zz in full(z)]  # a little further in, so that no slit shows at the joint
    loft(1, [full(z) for z in A] + [tuck(S[0] + .015)], caps=1, crease=.2); loft(1, [tuck(S[-1] - .015)] + [full(z) for z in B], caps=2, crease=.2); loft(1, [above(z) for z in S], open=1, crease=.2)
    o = [(half(z), z) for z in S] + [(half(S[-1]) * u, S[-1]) for u in (.6, .2, -.2, -.6)] + [(-half(z), z) for z in S[::-1]] + [(half(S[0]) * u, S[0]) for u in (-.6, -.2, .2, .6)]; loft(86, [[(cx + x, low(x, z), z) for x, z in o], [(cx + x, yc + .04, z) for x, z in o], [(cx + x * .6, yc + .10, wz + (z - wz) * .7) for x, z in o]], caps=2, crease=.8)
    h = w / 2; rim = R * .42; H = R - rim; T = [(.80, .00), (.95, .14), (1.0, .36), (.98, .58), (.90, .76), (.74, .90), (.46, .975), (.18, .998)]; T = [(-a, b) for a, b in T] + [(a, b) for a, b in T[::-1]]; lathe(79, [(x * h, rim + H * y) for x, y in T], 40, at=(cx, wy, wz), axis='x', crease=.3); lathe(78, [(-h * .8, rim), (-h * .4, rim * .8), (0, .001)], 20, at=(cx, wy, wz), axis='x')
block('nose gear')
note('wheel in its fairing, strut with polished piston, torque links, damper, steering rods')
spat(0, -1.12, -1.35, .18, .13, -1.675, .84, .098, -1.070, .150, .168)
tube(82, [(0, -.40, -1.291, .040), (0, -.52, -1.303, .040), (0, -.53, -1.304, .050), (0, -.575, -1.308, .050), (0, -.585, -1.309, .041), (0, -.70, -1.320, .041), (0, -.708, -1.321, .049), (0, -.742, -1.324, .049), (0, -.748, -1.3245, .034)], 20)
tube(80, [(0, -.74, -1.324, .0275), (0, -.90, -1.338, .0275)], 18, step=.06); tube(82, [(0, -.872, -1.3365, .038), (0, -.885, -1.338, .044), (0, -.96, -1.342, .046)], 18)
scissors((0, -.724, -1.275), (0, -.80, -1.195), (0, -.888, -1.292), .034, .013)
for s in (-1, 1): tube(85, [(s * .050, -.555, -1.300, .006), (s * .115, -.47, -1.18, .006)], 8)
tube(82, [(-.075, -.605, -1.362, .010), (-.072, -.605, -1.362, .015), (.030, -.605, -1.362, .015), (.033, -.605, -1.362, .010)], 10); tube(80, [(.03, -.605, -1.362, .006), (.085, -.605, -1.362, .006)], 8)
block('main gear')
spat(1.27, -1.105, .32, .195, .15, -.065, .94, .116, -1.050, .165, .176)
write(sys.argv[1])
