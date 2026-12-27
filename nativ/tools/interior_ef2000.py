# Canopy, tub, ejection seat and glareshield of the Eurofighter, read by shape_ef2000.py. All of this lies in [shape]: it is seen from the seat and through the glass from outside
def num(v, d=3):
    s = ('%.*f' % (d, v)).rstrip('0').rstrip('.'); s = s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s; return '0' if s in ('', '-0', '-') else s
def sheet3(rs, mat, crease=.35, closed=False, caps=0, d=3): # loft with short numbers, d digits after the point
    return ['loft %s%s%s crease=%s' % (mat, '' if closed else ' open=1', ' caps=%d' % caps if caps else '', f(crease))] + [' '.join(num(v, d) for p in r for v in p) for r in rs]
def pipe(pts, r, mat, seg=12, asp=1, caps=1, d=4):
    r = r if isinstance(r, (list, tuple)) else [r] * len(pts); return ['tube %s seg=%d%s%s' % (mat, seg, ' asp=' + f(asp) if asp != 1 else '', '' if caps else ' caps=0')] + [' '.join(num(v, d) for v in (*p, q)) for p, q in zip(pts, r)]
def curve(P, n, closed=False): # smooth line through points of any dimension (centripetal is not needed, the points are even), n steps per piece
    N = len(P); o = []; g = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))])
    for i in range(N if closed else N - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, e)))
    return o if closed else o + [tuple(P[-1])]
def rrect(a0, a1, b0, b1, r, n=3): # rectangle with round corners, closed, from the corner a0 b0 round to a0 b1
    return [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, q in ((a0 + r, b0 + r, 180), (a1 - r, b0 + r, 270), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90)) for t in [(q + 90 * i / n) * D for i in range(n + 1)]]
def even(line, n): # n + 1 points at equal distance along a line
    L = [0]
    for a, b in zip(line, line[1:]): L.append(L[-1] + math.dist(a, b))
    o = []; j = 0
    for i in range(n + 1):
        s = L[-1] * i / n
        while j < len(L) - 2 and s > L[j + 1]: j += 1
        o.append(mix(line[j], line[j + 1], (s - L[j]) / (L[j + 1] - L[j] or 1)))
    return o
# ---------------------------------------------------------------- glass: windscreen and canopy share one smooth outline z, half width, height; the bow stands at ZB
GL = [(-7.14, .030, .470), (-7.08, .10, .515), (-6.96, .250, .620), (-6.72, .360, .815), (-6.44, .428, 1.000), (-6.14, .466, 1.150), (-5.90, .482, 1.232), (-5.60, .492, 1.300), (-5.20, .494, 1.340), (-4.80, .484, 1.335), (-4.40, .452, 1.282), (-4.00, .390, 1.190), (-3.65, .28, 1.080), (-3.38, .11, .965), (-3.33, .03, .945)]; ZB = -5.905
def glass(z, g=0.0): hw, yt = smooth_table(GL, z); return hw, surf(z, hw), max(yt, surf(z, 0) + .004)
def bend(line, n, k=.7): # like even(), but the share k of the points goes where the line bends
    A = [0]; B = [0]; N = len(line)
    for i in range(1, N):
        A.append(A[-1] + math.dist(line[i - 1], line[i])); t = 0
        if 5 < i < N - 5: u, v = sub(line[i], line[i - 5]), sub(line[i + 5], line[i]); t = math.acos(clamp((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v) or 1), -1, 1))
        B.append(B[-1] + t)
    S_ = [(1 - k) * a / A[-1] + k * b / B[-1] for a, b in zip(A, B)]; o = []; j = 0
    for i in range(n + 1):
        while j < N - 2 and i / n > S_[j + 1]: j += 1
        o.append(mix(line[j], line[j + 1], (i / n - S_[j]) / (S_[j + 1] - S_[j] or 1)))
    return o
def bow(z, n, g=0.0, k=.7): # half of the arch from the foot to the top, moved outwards by g
    hw, yb, yt = glass(z); q = [(hw * math.sin(a) ** .8, yb + (yt - yb) * math.cos(a) ** .78 if a < math.pi / 2 - 1e-6 else yb) for a in [math.pi / 2 * (1 - i / 400) ** 1.6 for i in range(401)]]; q = bend(even(q, 200), n, k); o = []
    for i in range(n + 1): a, b = q[max(i - 1, 0)], q[min(i + 1, n)] if i < n else (-q[n - 1][0], q[n - 1][1]); t = norm((b[0] - a[0], b[1] - a[1], 0)); o.append((q[i][0] + t[1] * g, q[i][1] - t[0] * g, z))
    return o
full = lambda h: [(-x, y, z) for x, y, z in h[:-1]] + h[::-1]
def zline(a, b, n, p=1.0): return [lerp(a, b, (i / n) ** p) for i in range(n + 1)]
w(sheet3([full(bow(z, 22)) for z in [-7.14, -7.08, -7.02, -6.94, -6.84, -6.72, -6.58, -6.43, -6.28, -6.13, -6.01, ZB]], 61, d=4), sheet3([full(bow(z, 22)) for z in [ZB, -5.80, -5.66, -5.50, -5.33, -5.15, -4.97, -4.79, -4.61, -4.43, -4.25, -4.07, -3.90, -3.74, -3.60, -3.48, -3.38, -3.33]], 61, d=4))
def base(z0, z1, n): return even([(glass(z)[0], z) for z in zline(z0, z1, 200)], n)
def along(line, sec, mat, d=4, crease=.35, sink=0): # section (outwards, up from the skin, 1 = sits on the skin) carried along a line x z on the hull
    rs = []
    for i, (x, z) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]; t = norm((b[0] - a[0], 0, b[1] - a[1])); n = (t[2], 0, -t[0]) if x > 0 else (0, 0, math.copysign(1, z + 5.4)); r = []; down = .08 if sink and i in (0, len(line) - 1) else 0
        for u, v in sec: X, Z = max(x + n[0] * u, 0), z + n[2] * u; r.append((X, surf(Z, min(X, .56)) + v if u > .02 else surf(z, x) + v - down, Z))
        rs.append(r)
    return sheet3(rs, mat, crease, d=d)
def swept(z0, z1, dz, g0, g1, r, mat, n=32): # arch with a rounded section between the planes z0 z1 (at the foot, dz further at the top) and the distances g0 g1 from the glass
    sec = rrect(z0, z1, g0, g1, r, 2); A = {}; rs = []
    for i in range(n + 1): rs.append([(lambda p: (p[0], p[1], q[0]))(A.setdefault((round(q[0], 5), round(q[1], 5)), bow(q[0], n, q[1]))[i]) for q in sec])
    return sheet3(rs, mat, .3, True, d=4)
B0 = [(0, -7.145)] + base(-7.13, ZB, 20); B1 = base(ZB, -3.34, 30) + [(0, -3.325)]
both(along(B0 + B1[1:], [(.038, -.013), (.024, .008), (.014, .018), (.003, .024), (-.006, .023), (-.008, .0)], 60), # painted foot of the glass outside
     along([B0[4]] + B0[4:] + [B0[-1]], [(-.004, .0), (-.005, .026), (-.010, .032), (-.018, .032), (-.024, .026), (-.026, .0)], 44, sink=1), # frame of the windscreen inside
     along([B1[0]] + B1[:-3] + [B1[-4]], [(-.007, .010), (-.006, .046), (-.011, .054), (-.021, .056), (-.031, .052), (-.035, .044), (-.034, .012), (-.028, .006)], 52, sink=1), # sill rail of the canopy, seal below
     along([B1[0]] + B1[:-3] + [B1[-4]], [(-.030, .0), (-.036, .004), (-.036, .011), (-.030, .014)], 9),
     swept(ZB - .040, ZB - .004, 0, -.018, .0050, .006, 44), swept(ZB + .003, ZB + .045, 0, -.025, .0050, .008, 52), # bow of the windscreen, front frame of the canopy
     sheet3([[(p[0], p[1], z) for p, z in zip(ps, zs)] for zs in [[ZB - .044, ZB - .0405, ZB - .037, ZB - .008, ZB - .0045, ZB - .001, ZB + .0025, ZB + .006, ZB + .040, ZB + .044, ZB + .048]] for ps in zip(*[bow(z, 32, g) for z, g in zip(zs, (.0, .0050, .0060, .0060, .0052, .0025, .0052, .0060, .0060, .0050, .0))])], 60, .3, d=4))
for z in (-5.62, -5.22, -4.80, -4.42): # hooks that lock the canopy
    hw = glass(z)[0] - .046; y = surf(z, hw); both(sheet3([[(hw + a, y + b, z + c) for a, b in rrect(-.006, .006, -.01, h, .003, 2)] for c, h in ((-.032, .004), (-.031, .008), (-.020, .010), (-.012, .013), (-.006, .024), (0, .028), (.014, .028), (.018, .025), (.020, .004))], 46, .4, True, 3, 4))
# mirrors and handles on the bow
def tilt(c, X, Y, Z): return lambda a, b, e: tuple(c[i] + X[i] * a + Y[i] * b + Z[i] * e for i in range(3))
gm = bow(ZB + .03, 60, 0, 0)
for k_, hw_ in ((.60, .052), (.84, .056)): # flat mirrors in black shells, close to the front arch of the canopy
    i_ = int(k_ * 60); mt = norm(sub(gm[i_ + 2], gm[i_ - 2])); mo = (mt[1], -mt[0], 0); mo = mo if mo[0] + mo[1] > 0 else mul(mo, -1); mc = add(gm[i_], add(mul(mo, -.046), (0, 0, .046))); mz = norm(sub((-.04, 1.0, -5.0), mc)); mx = norm(sub(mt, mul(mz, sum(a * b for a, b in zip(mt, mz))))); my = cross(mz, mx); P_ = tilt(mc, mx, my, mz)
    both(sheet3([[P_(a * k, b * k, e) for a, b in rrect(-hw_, hw_, -.019, .019, .012, 4)] for k, e in ((.60, -.016), (.88, -.013), (1, -.004), (1.02, .002), (1, .0045), (.96, .0035))], 3, .35, True, 1, 4), sheet3([[P_(a * k, b * k, .0036) for a, b in rrect(-hw_ * .96, hw_ * .96, -.0178, .0178, .011, 4)] for k in (1, .99)], 4, .3, True, 2, 4), *[pipe([P_(q, .012, -.010), add(P_(q, .012, -.020), mul(mo, .022))], .006, 44, 10) for q in (-.02, .02)])
ga = bow(ZB, 60, 0, 0); gh = lambda k, g: (lambda i: (lambda a, b, t: (lerp(a[0], b[0], t) - g * .92, lerp(a[1], b[1], t) - g * .12, ZB + .024 + g * .25))(ga[int(i)], ga[int(i) + 1], i - int(i)))(k * 60)
both(pipe([gh(lerp(.235, .455, t), .020 + .042 * min(1, (1 - abs(2 * t - 1) ** 6))) for t in (0, .008, .02, .04, .07, .11, .17, .25, .35, .5, .65, .75, .83, .89, .93, .96, .98, .992, 1)], .0072, 44, 12))
# ---------------------------------------------------------------- sill: one skin from the foot of the glass over the edge of the hull into the tub; in front and behind it is the dark deck below the glass
LX, LC, LL, LE_ = .414, -5.400, 1.050, 5.5
lip = even([(LX * abs(math.cos(a)) ** (2 / LE_), LC + math.copysign(abs(math.sin(a)) ** (2 / LE_), a) * LL) for a in [math.pi * (i / 1200 - .5) for i in range(1201)]], 300)
ring_ = [(-.001, -7.14)] + [(glass(z)[0] - .001, z) for z in zline(-7.13, -3.34, 400)] + [(-.001, -3.33)]
def shoot(p, n): # where the line from the edge of the opening meets the foot of the glass
    for (x0, z0), (x1, z1) in zip(ring_, ring_[1:]):
        dx, dz = x1 - x0, z1 - z0; q = n[0] * dz - n[1] * dx
        if abs(q) < 1e-9: continue
        t = ((x0 - p[0]) * dz - (z0 - p[1]) * dx) / q; k = ((x0 - p[0]) * n[1] - (z0 - p[1]) * n[0]) / q
        if t > 0 and -1e-6 <= k <= 1 + 1e-6: return t
    return .5
st = []; ii = [0, 6, 12, 18, 24, 28, 31, 33, 35, 37, 39, 41, 44, 48, 60, 80, 100, 125, 150]; ii += [300 - i for i in reversed(ii[:-1])]
for i in ii:
    p = lip[i]; a, b = lip[max(i - 3, 0)], lip[min(i + 3, 300)]; n = norm((b[1] - a[1], 0, -(b[0] - a[0]))); n = (0, -1) if i == 0 else (0, 1) if i == 300 else (n[0], n[2]); t = shoot(p, n); q = lambda u: (max(p[0] + n[0] * u, 0), p[1] + n[1] * u); r = []
    for u, v in [(t, .003)] + [(.03 + (t - .03) * k, .009) for k in (.85, .7, .5, .3, .14)] + [(.026, .007), (.012, .005), (.004, -.001), (0, -.010), (-.001, -.034), (.006, -.044), (.022, -.050)]: x, z = q(u); r.append((x, surf(z, x) + v, z))
    st.append(r)
both(sheet3(st, 52, .3))
# ---------------------------------------------------------------- tub: wall, floor, bulkheads
XW, YF = .548, -.34
def side(z):
    yt = surf(z, .437); W_, T_, B_, M_z, et, eb = hull.at(z)
    def k(y, x): q = min(1, (y - M_z) / (T_ - M_z) if y > M_z else (M_z - y) / (M_z - B_)); e = et if y > M_z else eb; return min(x, W_ * (1 - q ** e) ** (1 / e) - (.013 if y < yt - .01 else .004))
    return [(k(y, x), y, z) for x, y in ((.437, yt + .003), (.455, lerp(yt, .262, .18)), (.490, lerp(yt, .262, .45)), (.522, lerp(yt, .262, .75)), (.536, .285), (.538, .268), (XW, .240), (XW, .0), (.530, -.20), (.500, -.30), (.470, YF + .012), (.440, YF))]
ZT = (-6.445, -6.32, -6.2, -6.05, -5.9, -5.5, -5.1, -4.7, -4.355)
def bulk(z): # end wall from the outline of the tub to the middle
    o = [[(p[0], p[1], z) for p in side(z)]]; return o + [[(p[0] * k, (surf(z, p[0] * k) + .003 if i == 0 else p[1]), z) for i, p in enumerate(o[0])] for k in (.66, .33, 0)]
both(sheet3([side(z) for z in ZT], 50, .3), sheet3([[side(z)[-1], (.2, YF, z), (0, YF, z)] for z in (ZT[0], ZT[-1])], 52), sheet3(bulk(ZT[0]), 52), sheet3(bulk(ZT[-1]), 50))
both(sheet3([[(x, y, z) for x, y in ((.246, YF), (.246, .240), (.2475, .252), (.253, .2595), (.262, .2612), (x_, .2612))] for z, x_ in ((ZT[0], .44), (-5.93, .546), (ZT[-1], .546))], 50, .3), # body of the consoles
     sheet3([[(x, y, z) for x, y in ((.2435, .2595), (.2435, .2660), (.2455, .2690), (.249, .2702), (.2525, .2690), (.2545, .2660), (.2545, .2595))] for z in (-5.84, ZT[-1])], 44, .3, d=4)) # its rounded edge
w(sheet3([[(x, YF + .004 + h, z) for h, z in ((0, -5.98), (.006, -5.97), (.006, -5.46), (0, -5.45))] for x in (-.235, .235)], 44, .5))
for x in (-.17, .17): w('box 19 %s %s -6.06 .10 .004 .20' % (num(x), num(YF + .012)))
both(*[sheet3([[(x + a, YF + b, z) for a, b in ((-.005, 0), (-.003, .013), (.003, .013), (.005, 0))] for z in (-5.96, -5.47)], 44, .9, d=4) for x in (.04, .08, .12, .16, .20)])
# wall behind the instrument panel from side to side, it also closes the gaps beside the panel; behind it the dark body of the panel for the look from outside
pz = lambda y: -5.985 + (.738 - y) / .97 * .243 - .006
def wall(y, z): # distance of the side wall from the middle at this height
    q = side(z)
    for a, b in zip(q, q[1:]):
        if b[1] <= y <= a[1]: return lerp(a[0], b[0], (a[1] - y) / (a[1] - b[1] or 1))
    return q[0][0]
HP = even(curve([(0, .762), (.180, .760), (.300, .758), (.375, .7555), (.418, .744), (.443, .712), (.451, .655), (.452, .57), (.452, .49)], 12), 120); HP = [HP[i] for i in (0, 14, 28, 42, 54, 61, 65, 68, 70, 72, 74, 76, 78, 80, 82, 84, 87, 91, 97, 106, 113, 117, 120)] # dense in the corner
hx_ = lambda y: next((lerp(a[0], b[0], (a[1] - y) / (a[1] - b[1])) for a, b in zip(HP, HP[1:]) if b[1] <= y < a[1]), .452)
both(sheet3([[(min(x, hx_(y) - .003), y, pz(y) + dz) for y in (.17, .262, .45, .60, .70, .752)] for x, dz in ((0, -.012), (.40, -.012), (.425, -.010), (.445, -.004), (.455, .008), (.460, .028))] , 44, .3), sheet3([[(wall(y, -5.88) - q, y, pz(y) + dz) for y in (.17, .262, .30, .36, .42, .47)] for q, dz in ((.10, -.012), (.042, -.012), (.024, -.009), (.010, .002), (.003, .016), (-.002, .034))], 50, .3))
# rails of the seat on the rear bulkhead, tubes of the catapult
both(sheet3([[(x, y, z + e) for x, e in ((.165, .06), (.165, .005), (.169, 0), (.190, 0), (.194, .005), (.194, .06))] for y, z in ((YF, -4.70), (.70, -4.452))], 19, .5), pipe([(.095, -.33, -4.80), (.095, .84, -4.535)], .030, 19, 18), pipe([(.095, .55, -4.602), (.095, .575, -4.596)], .035, 44, 18))
for y in (-.05, .22, .42): both(sheet3([[(.20, y - .014, -4.362), (.20, y - .012, -4.374), (.20, y + .012, -4.374), (.20, y + .014, -4.362)], [(.545, y - .014, -4.362), (.545, y - .012, -4.374), (.545, y + .012, -4.374), (.545, y + .014, -4.362)]], 19, .8))
# ---------------------------------------------------------------- Martin-Baker Mk 16A: bucket, cushions, head box between two containers, harness
PB = [(-5.452, .085), (-5.448, .118), (-5.432, .143), (-5.405, .156), (-5.36, .160), (-5.28, .154), (-5.18, .147), (-5.08, .141), (-4.99, .139), (-4.955, .142)]
def pan(x, z, up=0.0): # upper side of the seat cushion
    a = abs(x); k = clamp((z + 5.452) / .06, 0, 1); y = smooth_table(PB, z)[0] - k * .011 * math.exp(-((a - .088) / .050) ** 2) + k * .010 * clamp((a - .13) / .06, 0, 1) ** 2; return y - .022 * (1 - math.sqrt(max(0, 1 - clamp((a - .180) / .0245, 0, 1) ** 2))) + up
def back(x, t, up=0.0): # front side of the cushion behind the back, t from the lower end to the upper one
    a = abs(x) / lerp(.205, .172, clamp((t - .35) / .65, 0, 1) ** 1.5); d = .052 + .016 * math.exp(-((t - .24) / .20) ** 2) + .016 * clamp((a - .45) / .4, 0, 1) ** 2 * (1 - .5 * t)
    for g in (.40, .62, .82): d -= .007 * math.exp(-((t - g) / .011) ** 2)
    e = min(1, math.hypot(1 - clamp(min(t, 1 - t) / .035, 0, 1), clamp((a - .86) / .14, 0, 1))); d -= .034 * (1 - math.sqrt(1 - e * e)); # rounded edge all round
    y, z = lerp(.150, .805, t), lerp(-4.925, -4.700, t); return (x, y - .325 * (d + up), z - .946 * (d + up))
both(sheet3([[(x, pan(x, z), z) for x in (0, .03, .06, .09, .12, .15, .175, .188, .197, .2025, .2045)] + [(.2045, pan(.2045, z) - .035, z)] for z in (-5.452, -5.449, -5.441, -5.425, -5.40, -5.36, -5.30, -5.22, -5.13, -5.04, -4.95)], 40, .3, d=4))
TS = sorted({0, .004, .012, .022, .035, .08, .14, .20, .27, .34, .47, .55, .70, .76, .90, .965, .978, .988, .996, 1} | {g + e for g in (.40, .62, .82) for e in (-.024, -.010, 0, .010, .024)})
both(sheet3([[(lambda p: p)(back(k * lerp(.205, .172, clamp((t - .35) / .65, 0, 1) ** 1.5), t)) for k in (0, .16, .32, .47, .60, .72, .82, .88, .93, .97, 1)] for t in TS], 40, .3))
BK = curve([(-5.445, .045), (-5.440, .150), (-5.395, .188), (-5.25, .196), (-5.10, .205), (-4.985, .240), (-4.915, .330), (-4.865, .470), (-4.810, .640), (-4.765, .775), (-4.715, .835)], 3) # side of the bucket: arm rest, then the edge beside the back
def rim_(xc, dp): # rounded beam along BK
    rs = []
    for i, (z, y) in enumerate(BK):
        a, b = BK[max(i - 1, 0)], BK[min(i + 1, len(BK) - 1)]; tz, ty = norm((b[0] - a[0], b[1] - a[1], 0))[:2]; X = xc - .030 * clamp((y - .35) / .45, 0, 1); rs.append([(X + p, y + q * tz, z - q * ty) for p, q in ((-.010, -dp), (-.010, -.008), (-.007, -.002), (0, 0), (.007, -.002), (.010, -.008), (.010, -dp))])
    return sheet3(rs, 44, .3)
both(rim_(.2215, .075))
w(sheet3([[(p[0], y, p[1]) for p in rrect(-.222, .222, a, b, .02, 3)] for y, a, b in ((YF, -5.33, -4.86), (-.10, -5.38, -4.84), (.03, -5.425, -4.84), (.075, -5.446, -4.84), (.10, -5.444, -4.84))], 44, .35, True, 2)) # box below
w(sheet3([[(p[0], y, p[1]) for p in rrect(-.213, .213, a, b, .015, 3)] for y, a, b in ((.05, -4.98, -4.83), (.30, -4.88, -4.76), (.84, -4.700, -4.60))], 44, .35, True, 2)) # shell of the back
hb = lambda hw, y0, y1, r, rows, mat, cr=.3: sheet3([[(x * k, lerp((y0 + y1) / 2, y, k), z) for x, y in rrect(-hw, hw, y0, y1, r, 6)] for z, k in rows], mat, cr, True, 3)
w(sheet3([[(x, y + .10 * (z + 4.71) * (1 if y > .95 else .4), z) for x, y in rrect(-hw, hw, y0, y1, .014, 3)] for z, hw, y0, y1 in ((-4.722, .150, .812, 1.078), (-4.716, .156, .806, 1.086), (-4.60, .160, .800, 1.092), (-4.44, .154, .790, 1.092), (-4.432, .148, .798, 1.084))], 44, .5, True, 3), # head box: large, square, black
  hb(.112, .862, 1.056, .022, [(-4.70, 1), (-4.726, 1), (-4.740, .985), (-4.750, .95), (-4.7545, .90), (-4.7555, .86), (-4.7520, .835), (-4.7520, .825), (-4.7560, .80), (-4.7580, .75), (-4.7590, .66), (-4.7592, .04)], 52)) # head rest, slightly hollow
both(sheet3([[(x, y, z) for y, z in ((.835, -4.70), (1.05, -4.70), (1.06, -4.62), (1.06, -4.50), (.99, -4.46), (.83, -4.47))] for x in (.158, .170, .173)], 44, .9, True, 2, 4), # side plates, tubes for the drogue and the gas of the catapult
     pipe(curve([(.176, 1.02, -4.60), (.192, 1.03, -4.60), (.204, .99, -4.615), (.206, .88, -4.64), (.206, .74, -4.675), (.202, .60, -4.72), (.205, .46, -4.77)], 5), .0145, 19, 14), *[pipe([(.206, y, -4.64 - (.88 - y) * .25), (.206, y - .012, -4.643 - (.88 - y) * .25)], .0175, 44, 14) for y in (.94, .80, .66)],
     pipe([(.177, .93, -4.52), (.186, .93, -4.52)], .024, 44, 22), pipe([(.183, .93, -4.52), (.189, .93, -4.52)], .015, 47, 18),
     sheet3([[(.130 + a, y, -4.600 + b) for a, b in rrect(-r * .6, r * .6, -r, r, r * .3, 2)] for y, r in ((1.08, .022), (1.106, .020), (1.128, .010))], 46, .5, True, 2, 4)) # canopy breakers
def belt(P, N, hw, mat=51, th=.0016, X=(1, 0, 0)): # webbing along points with normals
    rs = []
    for i, (p, n) in enumerate(zip(P, N)):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; t = norm(sub(b, a)); s = norm(cross(t, n)); h = hw[i] if isinstance(hw, list) else hw; rs.append([add(p, add(mul(s, u * h), mul(n, v * th))) for u, v in ((-1, -1.5), (-1, .5), (-.93, 1), (.93, 1), (1, .5), (1, -1.5))])
    return sheet3(rs, mat, .6, d=4)
NB = (0, .325 * -1, -.946); nb = (0, .30, -.954); up_ = (0, 1, 0)
ts = [.985, .93, .86, .80, .72, .64, .56, .48, .40, .32, .24, .17, .11]; xs_ = [.052, .053, .055, .057, .060, .062, .062, .060, .056, .051, .046, .042, .038]
SP = [(.048, .885, -4.690), (.049, .850, -4.7285)] + [back(x, t, .008) for x, t in zip(xs_, ts)] + [(.034, .185, -5.022), (.030, pan(.030, -5.055, .010), -5.055), (.026, pan(.026, -5.085, .009), -5.085), (.018, .1605, -5.112)]
SN = [NB] * 15 + [norm((0, .5, -.8)), norm((0, .95, -.3)), up_, up_]
LP = [(x, pan(x, z, u), z) for x, z, u in ((.204, -4.985, .020), (.190, -4.995, .008), (.165, -5.015, .004), (.135, -5.040, .004), (.105, -5.062, .004), (.075, -5.085, .005), (.050, -5.103, .007), (.024, -5.120, .010))]
both(belt(SP, SN, [.0215] * 15 + [.020, .018, .015, .012]), belt(LP, [up_] * 8, [.0215] * 6 + [.018, .013]))
CP = [(0, pan(0, z, u), z) for z, u in ((-5.440, .003), (-5.41, .003), (-5.36, .003), (-5.30, .003), (-5.24, .003), (-5.19, .005), (-5.155, .010))]; w(belt(CP, [norm((0, .4, -.9)), norm((0, .8, -.6))] + [up_] * 5, .016))
bc = (0, pan(0, -5.125, .008), -5.125); bn = norm((0, .97, -.18)); at_ = lambda h: add(bc, mul(bn, h)) # box that takes all belts, with its turning handle
w(pipe([at_(h) for h in (0, .002, .012, .016, .018)], [.026, .029, .029, .026, .019], 4, 28), pipe([at_(h) for h in (.018, .022, .024)], [.0165, .0165, .013], 44, 24), 'box 44 0 %s -5.1265 .042 .006 .009' % num(at_(.025)[1], 4))
for x, t in ((.062, .585),): # adjusters of the shoulder belts
    p = back(x, t, .008); both(sheet3([[(x + a, p[1] + b + e * .325 * -1, p[2] - .345 * b * -1 * -1 - e) for a, b in rrect(-.027 * k, .027 * k, -.017 * k, .017 * k, .004, 2)] for e, k in ((-.004, 1), (.004, 1), (.006, .9))], 4, .4, True, 2, 4))
EH = curve([(-.047, .098, -5.452), (-.050, .130, -5.470), (-.052, .165, -5.476), (-.045, .192, -5.477), (-.024, .204, -5.478), (0, .206, -5.478), (.024, .204, -5.478), (.045, .192, -5.477), (.052, .165, -5.476), (.050, .130, -5.470), (.047, .098, -5.452)], 3)
w(pipe(EH, .0085, 3, 12), 'rbox 44 0 .098 -5.450 .13 .030 .024 round=.2') # firing handle; the yellow stripes on it are in [cockpit]
both(pipe(curve([(.075, .125, -5.452), (.095, .100, -5.480), (.135, .090, -5.492), (.175, .100, -5.480), (.195, .125, -5.450)], 4), .0085, 47, 10, 1), pipe(curve([(.135, .088, -5.492), (.140, -.02, -5.47), (.150, -.20, -5.50), (.155, YF + .01, -5.53)], 4), .0035, 51, 6)) # loops and lines that pull the legs in
w(pipe([(.2215, .205, -5.17), (.2215, .235, -5.175)], .006, 4, 10), 'rbox 18 .2215 .243 -5.177 .017 .018 .034 round=.3') # safety lever
# ---------------------------------------------------------------- deck behind the seat: cover, jack of the canopy
dk = lambda z, x=0: surf(z, x)
w(sheet3([[(x * k, dk(z) - .06 + (y + .06) * h, z) for x, y in rrect(-.20, .20, -.06, .075, .03, 3)] for z, k, h in ((-4.235, .93, .80), (-4.225, .98, .95), (-4.205, 1, 1), (-3.86, .92, .85), (-3.72, .80, .62), (-3.66, .72, .45))], 44, .35, True, 3))
w(pipe([(0, .895, -4.255), (0, .925, -4.02)], .021, 19, 18), pipe([(0, .923, -4.03), (0, .945, -3.84)], .012, 36, 14), pipe([(-.034, .945, -3.835), (.034, .945, -3.835)], .013, 44, 14), pipe([(-.034, .893, -4.262), (.034, .893, -4.262)], .013, 44, 14))
for x in (-.030, .030): w(sheet3([[(x + a, y, z + b * k) for a, b in rrect(-.004, .004, -.02, .02, .003, 2)] for y, z, k in ((.70, -4.262, 1.6), (.89, -4.262, 1), (.908, -4.262, .5))], 44, .5, True, 2, 4), sheet3([[(x + a, y, z + b * k) for a, b in rrect(-.004, .004, -.02, .02, .003, 2)] for y, z, k in ((.88, -3.835, 1.5), (.94, -3.835, 1), (.96, -3.835, .5))], 44, .5, True, 2, 4))
both(pipe(curve([(.12, .72, -4.31), (.15, .775, -4.26), (.23, .765, -4.12), (.26, .79, -3.90)], 4), .008, 3, 8))
# ---------------------------------------------------------------- glareshield in one sweep with a rolled edge, housing of the head-up display
HN = [norm((HP[min(i + 1, 22)][1] - HP[max(i - 1, 0)][1], -(HP[min(i + 1, 22)][0] - HP[max(i - 1, 0)][0]) if i else -1, 0)) for i in range(23)] # inwards
def hood(z, k, y, g=0.0): r = [(px_ * k + n[0] * g, py_ + y + n[1] * g, z) for (px_, py_), n in zip(HP, HN)]; return [(p[0], max(p[1], surf(z, p[0]) - .02) if i < 20 else lerp(p[1], surf(z, p[0]) - .015, (i - 19) / 3), p[2]) for i, p in enumerate(r)]
HR = [(-6.86, .42, -.255, .03), (-6.84, .46, -.235), (-6.78, .54, -.184), (-6.70, .63, -.137), (-6.58, .745, -.107), (-6.44, .85, -.074), (-6.28, .925, -.037), (-6.12, .97, -.008), (-5.99, 1, 0), (-5.955, 1, 0), (-5.943, 1, 0, .001), (-5.934, 1, 0, .004), (-5.928, 1, 0, .009), (-5.926, 1, 0, .013), (-5.930, 1, 0, .018), (-5.940, 1, 0, .021), (-5.999, 1, 0, .022)]
HR = [r + (0,) * (4 - len(r)) for r in HR]; HR = HR[:1] + curve(HR[1:9], 2)[:-1] + HR[8:]; both(sheet3([hood(*r) for r in HR], 9, .3))
# Head-up display. The picture (part hud) stands at z -5.86 and reaches from y .7594 to 1.086 and to x .19 on both sides. Seen from the eye its lines may only have sky, land, the nose or the plain black deck behind them:
# the deck above lies in one line with the nose, no housing stands behind the glass, everything solid keeps outside the straight lines from the eye past the edge of the picture
HE = lambda z: .19 / .71 * (-5.15 - z) + .007 # half width at z that is clear of the picture
HG = rrect(-.2005, .2005, .7600, 1.0985, .030, 8) # outline of the glass plate, a little larger than the picture
w(pipe([(x, y, -5.8635) for x, y in HG + HG[:2]], .0021, 46, 8, caps=0)) # ground edge of the plate
RD = curve([(.2045, .985, -5.864), (.2055, .955, -5.866), (.2125, .912, -5.876), (.2180, .865, -5.894), (.2215, .815, -5.915), (.2235, .780, -5.935), (.2245, .745, -5.950)], 5)
both(pipe(RD, .0050, 44, 12), sheet3([[(x, y, z) for x, y in rrect(.1985, .2080, .966, 1.000, .003, 2)] for z in (-5.8700, -5.8690, -5.8580, -5.8570)], 44, .4, True, 3, 4), # bent rods with clamps
     sheet3([[(x, y, z) for x, y in ((HE(z) + .003, .735), (HE(z), .735 + .6 * (t - .735)), (HE(z) + .003, t - .003), (HE(z) + .008, t), (HE(z) + .034 * k, t), (HE(z) + .042 * k, t - .006), (HE(z) + .044 * k, .735))] for z, t, k in ((-5.925, .770, .8), (-5.930, .786, .95), (-5.945, .792, 1), (-6.06, .790, 1), (-6.12, .776, .9), (-6.17, .755, .7))], 3, .5, True, 3, 4)) # cheeks of the projector at both sides of the picture
# ---------------------------------------------------------------- walls: equipment boxes, line with clamps, eyeball air outlets beside the instrument panel
def inward(y, z, h): a, b = wall(y + .01, z), wall(y - .01, z); n = norm((-.02, -(b - a), 0)); return (wall(y, z) + n[0] * h, y + n[1] * h * -1, z)
both(sheet3([[inward(y, z, h * k) for y, h in ((.318, -.004), (.318, .020), (.3205, .0245), (.325, .026), (.397, .026), (.4015, .0245), (.404, .020), (.404, -.004))] for z, k in ((-5.585, .0), (-5.585, .80), (-5.583, .95), (-5.578, 1), (-5.05, 1), (-5.045, .95), (-5.043, .80), (-5.043, 0))], 44, .3, d=4),
     pipe([inward(.440, z, .010) for z in (-5.86, -5.7, -5.5, -5.3, -5.1, -4.9, -4.7, -4.36)], .0055, 9, 10), pipe([inward(.426, z, .009) for z in (-5.86, -5.7, -5.5, -5.3, -5.1, -4.9, -4.7, -4.36)], .004, 44, 8),
     *[sheet3([[inward(y, z + e, h) for y, h in ((.415, 0), (.416, .014), (.419, .0165), (.446, .0185), (.449, .016), (.450, 0))] for e in (-.006, .006)], 19, .6, d=4) for z in (-5.62, -5.32, -5.00, -4.62)])
vc = (.450, .368, pz(.368) - .012); vn = norm((-.10, .22, .97)); va = lambda h: add(vc, mul(vn, h))
both(pipe([va(h) for h in (-.004, .006, .009, .010, .009, .004, -.002)], [.0285, .0285, .027, .0245, .0225, .0215, .0215], 3, 28, caps=0), pipe([va(h) for h in (-.006, .002, .007, .010, .011)], [.0210, .0195, .0150, .0095, .0078], 46, 24, caps=0), pipe([va(.0108), va(.002)], [.0085, .0070], 5, 18))
