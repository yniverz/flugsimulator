#!/usr/bin/env python3
# Engines (GEnx-2B), pylons, landing gear and wheel wells of the 747-8 for [shape]: writes the lines between "# outside NAME" and "# outside NAME end".
# Usage: python3 tools/outside_b748.py flugzeuge/b748.flugzeug
# Sizes from the real one where I know them: fan about 2.66 m with 18 wide blades, tyres 50 to 52 inches. The rest is fitted to the outline the plane already had (cowlz, cowlr, core and pylon in [paint]).
from outside_kit import *
WING, HULL, BELLY = Wing(sys.argv[1], 'W'), Hull(sys.argv[1], 'H'), bulge(-16.2, 10.9, -1.45, 3.50, 1.60, .30, .66)
ENG = {'a': (11.93, -2.42, 1.15), 'b': (21.18, -1.32, 9.76)}; TIP = 1.322; TEETH = 18

# ---------------------------------------------------------------- engine, all z relative to `at`
LZ, HR = -9.6, 1.425  # front of the lip, its radius there
def cowl(z): return HR + .26 * math.sqrt(max(0, 1 - ((LZ + 2 - min(z, LZ + 2)) / 2) ** 2))
def engine(AT):
    q = [k / 6 for k in range(7)]; inner = [(z, 2 * HR - r) for z, r in ell(LZ, HR, .42, .112, lambda x: x * TAU / 4 * .86, q)]; outer = ell(LZ, HR, 2, .26, lambda x: x * .62, [k / 6 for k in range(7)]); Z1, ze = inner[-1][0], outer[-1][0]
    lathe(71, inner[::-1] + outer[1:], 96, at=AT, crease=.2)
    lathe(33, [(z, cowl(z)) for z in np.linspace(ze, -7.6, 7)] + [(-7.1, 1.6825), (-6.55, 1.66), (-6.55, 1.635)], 96, at=AT)
    note('lining, fan case, lining of the fan duct')
    lathe(70, smooth([(Z1, inner[-1][1]), (-8.9, 1.314), (-8.42, 1.327), (-7.96, 1.3295)], .19), 96, at=AT)  # its last tenth is drawn dark: the strip the blades run in
    lathe(70, smooth([(-7.961, 1.3305), (-7.73, 1.336), (-7.3, 1.375), (-6.9, 1.42), (-6.53, 1.44)], .3), 60, at=AT); lathe(76, [(-6.56, 1.64), (-6.56, 1.40)], 60, at=AT)
    note('splitter, inlet of the core, outlet guide vanes of the fan')
    lathe(76, [(-7.30, .655), (-7.52, .668), (-7.655, .685), (-7.668, .697)] + smooth([(-7.65, .710), (-7.45, .755), (-7.0, .845), (-6.3, .965), (-5.7, 1.030), (-5.1, 1.050), (-4.75, 1.040)], .5), 48, at=AT, crease=.3)
    lathe(76, [(-7.80, .470), (-7.55, .505), (-7.30, .530)], 48, at=AT); lathe(86, [(-7.32, .528), (-7.27, .657)], 48, at=AT)
    vanes(85, 48, .492, .678, -7.60, -7.42, 14, 3, .005, AT); vanes(76, 50, .790, 1.418, -7.28, -6.92, 13, 0, .020, AT)
    note('cowl of the core, hot nozzle with teeth, inside of the nozzle, plug')
    lathe(85, smooth([(-4.80, 1.043), (-4.55, 1.022), (-4.28, .985)], .15) + [(-4.28, .97)], 60, at=AT)
    lathe(72, smooth([(-4.272, .982), (-3.9, .925), (-3.55, .857), (-3.262, .7945)], .15) + [(-3.250, .7905), (-3.248, .7860), (-3.255, .7825)] + smooth([(-4.05, .790), (-3.75, .775), (-3.40, .776)], .3)[::-1], 108, at=AT, chevron=(.13, TEETH, -3.56))
    lathe(86, [(-4.05, .791), (-4.06, .50)], 48, at=AT); vanes(73, 14, .50, .785, -4.05, -3.80, 6, 0, .035, AT, 13)
    lathe(73, smooth([(-4.06, .555), (-3.7, .560), (-3.3, .478), (-2.6, .272), (-2.05, .098)], .25) + [(-1.93, .058), (-1.88, .036), (-1.868, .015), (-1.866, .001)], 40, at=AT)
    note('cascades of the reverser: hidden below the sleeve until it slides back')
    lathe(76, [(-6.55, 1.475)] + [p for k in range(6) for p in ((-6.545 + k * .105, 1.555), (-6.52 + k * .105, 1.49))] + [(-5.925, 1.555), (-5.92, 1.475)], 48, at=AT, crease=.8)
def sleeve(AT):
    lathe(33, [(-6.54, 1.635)] + smooth([(-6.54, 1.660), (-6.0, 1.625), (-5.4, 1.545), (-4.72, 1.4105)], .2), 96, at=AT)
    note('teeth of bare metal at its end')
    lathe(85, smooth([(-4.72, 1.4105), (-4.5, 1.358), (-4.295, 1.3045)], .15) + [(-4.281, 1.3000), (-4.278, 1.2945), (-4.286, 1.2900)] + smooth([(-4.46, 1.300), (-4.72, 1.3175)], .13), 108, at=AT, chevron=(.20, TEETH, -4.72), crease=.3)
    lathe(76, smooth([(-6.53, 1.44), (-6.1, 1.430), (-5.4, 1.378), (-4.72, 1.3175)], .4), 60, at=AT); lathe(76, [(-6.535, 1.44), (-6.537, 1.64)], 60, at=AT)
for n, AT in ENG.items(): block('engine ' + n); engine(AT); block('sleeve ' + n); sleeve(AT)

block('fan'); note('fan: 18 wide, swept blades of carbon fibre with a metal edge, hub, blunt cone')
K = np.array([(.415, .46, 12, 62, .046, -.005, 0), (.58, .50, 24, 46, .037, .005, .5), (.76, .55, 35, 31, .029, .012, .9), (.94, .585, 44, 20, .022, .014, 1.0), (1.10, .600, 51, 12, .017, .012, .5), (1.22, .590, 56, 8, .0135, .012, -.6), (TIP, .555, 60, 5, .0105, .020, -2.2)])
S = [[float(np.interp(r, K[:, 0], K[:, i])) for i in range(7)] for r in (.415, .54, .665, .79, .915, 1.04, 1.15, 1.245, TIP)]
loft(75, blade(S, 6, .0018), caps=2, crease=.3, around=TEETH)
lathe(39, [(-.742, .001), (-.738, .020), (-.722, .052), (-.68, .106), (-.60, .176), (-.50, .243), (-.40, .299), (-.31, .345), (-.235, .378), (-.222, .381), (-.210, .388), (0, .418), (.17, .444), (.20, .446), (.20, .30)], 56, crease=.45)
raw('uvxy'); OUT['fan a'] = OUT['fan b'] = OUT.pop('fan')

# ---------------------------------------------------------------- pylons: rows relative to the engine
def pylon(AT):
    X, Y, Z = AT; W = lambda z: WING.under(X, Z + z) - Y; T = (-7.45, .015, 1.55, 1.42), (-7.2, .09, 1.715, 1.42), (-6.8, .15, 1.79, 1.42), (-6.3, .205, 1.88, 1.42), (-5.7, .25, 1.98, 1.42), (-5.1, .285, 2.10, 1.44), (-4.7, .305, 2.20, 1.36), (-4.4, .312, 2.20, 1.10), (-4.15, .316, 2.10, 1.03), (-3.8, .316, None, 1.035), (-3.3, .310, None, 1.06), (-2.7, .295, None, 1.09), (-2.0, .268, None, 1.13), (-1.3, .228, None, 1.18), (-.6, .175, None, 1.25), (.1, .115, None, 1.33), (.7, .055, None, 1.42), (1.05, .012, None, 1.49)
    R = []
    for z, w, t, b in T: u = W(z); b = min(b, u - .03) if t is None else b; R.append([(X + x, Y + y, Z + z) for x, y, _ in rail(z, w, t if t is not None else u + .16, b, 18)])
    loft(31, R, caps=3, crease=.55)
    note('it goes on inside the fan duct, a second wall stands at the bottom')
    loft(76, [rail(z, w, 1.52, b) for z, w, b in ((-6.86, .015, .84), (-6.75, .07, .85), (-6.4, .13, .90), (-5.7, .22, .98), (-4.9, .285, 1.00), (-4.3, .300, .97))], caps=1, crease=.5, at=AT)
    loft(76, [rail(z, w, -.80, -1.47 if z < -5.4 else -1.36) for z, w in ((-6.86, .015), (-6.75, .055), (-6.2, .095), (-5.6, .10), (-5.1, .06), (-4.80, .012))], caps=3, crease=.5, at=AT)
block('pylons'); [pylon(a) for a in ENG.values()]
note('fairings of the flap tracks: they grow out of the lower side of the wing and end behind it')
for q in ((6.1, -1.20, 4.80, .342, .56), (9.0, .49, 6.09, .323, .53), (15.1, 4.44, 9.44, .285, .47), (18.5, 6.84, 11.54, .266, .43)): track(WING, *q)
note('strakes on the side of the hull'); [strake(33, a, 145, cowl, -8.7, -7.35, .26, .028) for a in ENG.values()]
note('probes on the nose')
for y, z in ((.15, -33.6), (-.20, -33.4)): x = HULL.side(y, z); bar(85, (x - .03, y, z), (x + .15, y - .02, z - .05), .085, .018, .045, .012); tube(85, [(x + .15, y - .02, z + .01, .012), (x + .15, y - .02, z - .20, .009)], 8)

# ---------------------------------------------------------------- landing gear
def shaft(mat, rows, x, z, seg=24, caps=None): tube(mat, [(x, y, z(y), r) for y, r in rows], seg, caps)
WY, RT, WT, RIM = -4.64, .66, .50, .305
def bogie(x, z, top, za, zb):  # leg with four wheels: z(y), top of the leg, z of the axles
    zm = (za + zb) / 2
    note('leg, beam between the axles, torque links')
    shaft(82, [(top, .20), (top - .35, .205), (top - .42, .180), (-2.75, .176), (-2.79, .205), (-3.02, .205), (-3.06, .178), (-3.36, .176), (-3.40, .200), (-3.54, .200), (-3.57, .180), (-3.58, .14)], x, z); shaft(80, [(-3.52, .128), (-4.32, .128)], x, z); shaft(82, [(-4.22, .145), (-4.25, .165), (-4.42, .175), (-4.62, .165), (-4.70, .12)], x, z)
    tube(82, [(x, WY + .03, za - .16, .085), (x, WY + .03, za - .13, .125), (x, WY + .03, za + .12, .125), (x, WY + .05, zm - .15, .150), (x, WY + .05, zm + .15, .150), (x, WY + .03, zb - .12, .125), (x, WY + .03, zb + .13, .125), (x, WY + .03, zb + .16, .085)], 18)
    for a in (za, zb):
        tube(82, [(-.62, WY, a, .075), (-.18, WY, a, .085), (-.16, WY, a, .115), (.16, WY, a, .115), (.18, WY, a, .085), (.62, WY, a, .075)], 16, at=(x, 0, 0))
        for s in (-1, 1): brake(x + s * .19, x + s * .56, WY, a, .250, s)
    scissors((x, -3.46, z(-3.4) + .19), (x, -3.92, z(-3.9) + .56), (x, -4.36, z(-4.3) + .19), .105, .040)
    for s in (-1, 1):
        hose([(x + s * .10, top - .25, z(top) - .20), (x + s * .11, -2.9, z(-2.9) - .225), (x + s * .11, -3.5, z(-3.5) - .22), (x + s * .17, -4.0, z(-4) - .28), (x + s * .14, -4.35, zm - .25), (x + s * .15, -4.50, za + .22)], .014); hose([(x + s * .16, -4.42, zm + .02), (x + s * .17, -4.50, zm + .30), (x + s * .20, -4.55, zb - .10)], .013)
    hose([(x + .04, top - .25, z(top) - .205), (x + .04, -3.42, z(-3.4) - .215)], .010, 85)
    for y in (-2.3, -3.2): bar(85, (x - .14, y, z(y) - .205), (x + .14, y, z(y) - .205), .035, .035)
def wheels(x, zz):
    for a in zz:
        for s in (-1, 1): wheel((x + s * .56, WY, a), RT, WT, RIM, s, 44, 12, .30)
block('wing gear'); GX = 5.5; lz = lambda y: .095 + .07 * min(1, (-1.5 - y) / 2.4)
bogie(GX, lz, -1.42, -.57, .90)
tube(82, [(GX, -1.55, -.52, .10), (GX, -1.55, -.44, .135), (GX, -1.55, .70, .135), (GX, -1.55, .78, .10)], 18)
note('side stay, drag stay, jack')
bar(82, (GX - .14, -2.70, .145), (4.36, -2.30, .145), .115, .14, .10, .125); bar(82, (4.36, -2.30, .145), (3.25, -1.92, .145), .10, .125, .115, .15); tube(85, [(4.36, -2.30, .04, .045), (4.36, -2.30, .25, .045)], 12); tube(82, [(4.36, -2.26, .145, .030), (GX - .16, -1.75, .13, .028)], 10)
bar(82, (GX - .02, -2.45, -.06), (GX - .16, WING.under(GX - .16, -1.45) + .06, -1.45), .10, .12)
tube(82, [(GX - .15, -2.25, -.10, .055), (GX - .17, -2.24, -.10, .078), (4.76, -1.98, -.10, .078), (4.74, -1.97, -.10, .055)], 16); tube(80, [(4.77, -1.984, -.10, .040), (4.30, -1.80, -.10, .040)], 14)
note('door on the leg')
o = [(-.70, 1.0), (.70, 1.0), (.75, .94), (.75, -.62), (.66, -.92), (.56, -1.0), (-.56, -1.0), (-.66, -.92), (-.75, -.62), (-.75, .94)]
plate(31, 82, [(-a, b) for a, b in o][::-1], (6.045, -2.75, .095), (0, 0, -1), (0, 1, 0), .042, .008)
for y in (-1.95, -2.45, -3.05, -3.5): bar(82, (5.988, y, -.60 + (.10 if y < -3.4 else 0)), (5.988, y, .79 - (.10 if y < -3.4 else 0)), .035, .042)
for z in (-.32, .51): bar(82, (5.985, -1.80, z), (5.985, -3.62, z), .028, .032, up=(1, 0, 0))
for y in (-2.2, -3.3):
    for z in (-.12, .34): tube(82, [(GX + .15, y, .13, .026), (5.985, y - .02, z, .022)], 8)
block('wing wheels'); wheels(GX, (-.57, .90))
block('body gear'); BX = 1.92; bz = lambda y: 3.085 + .15 * min(1, (-1.6 - y) / 2.3)
bogie(BX, bz, -1.52, 2.50, 3.97)
tube(82, [(BX - .52, -1.62, 3.085, .10), (BX - .44, -1.62, 3.085, .135), (BX + .44, -1.62, 3.085, .135), (BX + .52, -1.62, 3.085, .10)], 18)
note('drag stay in two forks')
for s in (-1, 1): bar(82, (BX + s * .11, -2.95, 3.12), (BX + s * .15, -2.42, 2.22), .070, .11); bar(82, (BX + s * .15, -2.42, 2.22), (BX + s * .22, -1.92, 1.42), .070, .11)
tube(85, [(BX - .24, -2.42, 2.22, .042), (BX + .24, -2.42, 2.22, .042)], 12); tube(82, [(BX, -2.42, 2.22, .030), (BX, -1.85, 2.86, .030)], 10)
block('body wheels'); wheels(BX, (2.50, 3.97))

block('nose gear'); nz = lambda y: -27.61 - .35 * min(1, (-1.5 - y) / 2.55); NW = (-4.67, -27.96)
shaft(82, [(-1.44, .165), (-2.0, .165), (-2.05, .140), (-2.9, .137), (-2.94, .170), (-3.24, .170), (-3.28, .140), (-3.70, .137), (-3.73, .158), (-3.86, .158), (-3.88, .115)], 0, nz, 22); shaft(80, [(-3.84, .092), (-4.50, .092)], 0, nz, 20); shaft(82, [(-4.42, .105), (-4.45, .122), (-4.74, .122), (-4.79, .085)], 0, nz, 18)
tube(82, [(-.50, *NW, .066), (-.14, *NW, .072), (-.13, *NW, .10), (.13, *NW, .10), (.14, *NW, .072), (.50, *NW, .066)], 16); tube(82, [(-.45, -1.55, -27.61, .085), (.45, -1.55, -27.61, .085)], 16)
note('steering jacks, torque links, drag stay, tow lug, lights')
for s in (-1, 1): tube(82, [(s * .10, -3.09, -28.04, .045), (s * .11, -3.09, -28.04, .066), (s * .38, -3.09, -27.98, .066), (s * .39, -3.09, -27.978, .045)], 14); tube(80, [(s * .05, -3.09, -28.05, .034), (s * .14, -3.09, -28.03, .034)], 10)
scissors((0, -3.80, -27.76), (0, -4.17, -27.46), (0, -4.52, -27.80), .080, .030)
for s in (-1, 1): bar(82, (s * .11, -3.32, -27.76), (s * .18, -2.60, -26.96), .065, .090); bar(82, (s * .18, -2.60, -26.96), (s * .26, -1.86, -26.36), .065, .090)
tube(85, [(-.28, -2.60, -26.96, .036), (.28, -2.60, -26.96, .036)], 12); tube(82, [(0, -2.60, -26.96, .026), (0, -1.95, -27.42, .026)], 8)
bar(82, (0, -4.67, -28.04), (0, -4.69, -28.20), .08, .07); tube(85, [(-.08, -4.69, -28.18, .028), (.08, -4.69, -28.18, .028)], 10)
hose([(.08, -1.8, -27.78), (.085, -2.9, -28.0), (.10, -3.8, -28.09), (.17, -4.15, -28.12), (.11, -4.5, -28.10)], .013); hose([(-.08, -1.8, -27.78), (-.085, -3.75, -28.08)], .010, 85)
bar(82, (-.26, -2.62, -27.93), (.26, -2.62, -27.93), .05, .07)
for s in (-1, 1): lamp((s * .20, -2.62, -28.06), .115, l=.12); lamp((s * .20, -2.36, -28.02), .075, l=.09)
block('nose wheels')
for s in (-1, 1): wheel((s * .42, *NW), .63, .46, .300, s, 44, 12)

# ---------------------------------------------------------------- wheel wells
WELL = {'main': (.12, 1.72, -1.8, 1.6), 'body': (.97, 2.87, 1.85, 4.95)}; NOSE = {'nose': (0, .70, -30.95, -27.57), 'rear nose': (0, .58, -27.57, -26.35)}
block('wells'); note('wheel wells: openings below the doors, closed boxes with frames above them')
for v in WELL.values(): raw('cut ' + ' '.join(num(x) for x in (v[0], v[1], -4, -1.6, v[2], v[3])))
for v in NOSE.values(): raw('cut ' + ' '.join(num(x) for x in (v[0], v[1], -3.2, -.4, v[2], v[3])))
shell(*WELL['main'], BELLY, -.25, 4); shell(*WELL['body'], BELLY, -.25, 4, 2.6); shell(*NOSE['nose'], HULL.under, -.22, 5); shell(*NOSE['rear nose'], HULL.under, -.22, 1)
for n, (x0, x1, z0, z1) in list(WELL.items()) + list(NOSE.items()):  # pipes in the wells, only drawn while the doors are open
    block(n + ' bay'); y = -.36
    for k, (f, r, m) in enumerate(((.62, .020, 85), (.70, .014, 85), (.80, .016, 83))): x = x0 + (x1 - x0) * f; L = z1 - z0; hose([(x, y, z0 + .04), (x + .02, y - .02, z0 + L * .35), (x - .02, y + .01, z0 + L * .7), (x, y, z1 - .04)], r, m)
write(sys.argv[1])
