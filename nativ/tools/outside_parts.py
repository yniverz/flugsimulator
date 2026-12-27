"""Helpers for the outside of generated planes (shape_me262.py, shape_ef2000.py, shape_concorde.py): wheels, legs, links, doors with thickness, blades, openings in a hull.
Axes as in the plane files: x right, y up, z back, metres. Every function returns lines of text for [shape]. Round things are written as `tube` or `lathe`, one short line per ring."""
import math
from plane_kit import *

def lathe(rows, mat, cx, cy, seg=48, caps=0, crease=.4):
    """Turned body around an axis along z, rows of z and radius."""
    return ['lathe %d seg=%d%s at=%s,%s,0%s' % (mat, seg, ' caps=%d' % caps if caps else '', f(cx), f(cy), '' if crease == .4 else ' crease=' + f(crease))] + [nums(*p) for p in rows]
def turned(rows, mat, c, axis=0, seg=16, caps=1):
    """Turned body around an axis along x (0) or y (1) through c; the first number of the rows has to grow from row to row."""
    p = [(c[0] + a, c[1], c[2]) if axis == 0 else (c[0], c[1] + a, c[2]) for a, _ in rows]; return tube(p, [r for _, r in rows], mat, seg, caps=caps)
def wheel(c, r, w, seg=48, rim=.60, sides=(-1, 1), dish=.17, tread=.30):
    """Tyre with bulging side walls and flat tread (79), rim with a dish, flange and cap of the axle on each side (78). r radius, w width, tread: half width of the flat part."""
    o = turned([(-.5 * w, .80 * r), (-.488 * w, .875 * r), (-.445 * w, .938 * r), (-.38 * w, .972 * r), (-tread * w, .99 * r), (-.15 * w, .998 * r), (.15 * w, .998 * r), (tread * w, .99 * r), (.38 * w, .972 * r), (.445 * w, .938 * r), (.488 * w, .875 * r), (.5 * w, .80 * r)], 79, c, 0, seg, 0)
    for s in (-1, 1): # side walls down to the flange of the rim
        q = [(.460 * w, (rim + .015) * r), (.476 * w, (rim + .045) * r), (.494 * w, (rim + .12) * r), (.5 * w, .80 * r)]; o += turned(q if s > 0 else [(-a, b) for a, b in reversed(q)], 79, c, 0, seg, 0)
    for s in sides:
        flange = [(dish * w, (rim - .13) * r), (.25 * w, (rim - .10) * r), (.40 * w, (rim - .045) * r), (.445 * w, (rim - .03) * r), (.455 * w, (rim - .012) * r), (.460 * w, (rim + .015) * r)]
        boss = [(dish * w, (rim - .13) * r), ((dish + .004) * w, .28 * r), ((dish + .02) * w, .19 * r), ((dish + .10) * w, .165 * r), ((dish + .125) * w, .145 * r), ((dish + .127) * w, .09 * r), ((dish + .19) * w, .08 * r), ((dish + .20) * w, .065 * r)]
        for q in (flange, boss): o += turned(q if s > 0 else [(-a, b) for a, b in reversed(q)], 78, c, 0, seg, 0)
        o += turned([(-.001, .066 * r), (0, .064 * r)], 78, (c[0] + s * (dish + .20) * w, c[1], c[2]), 0, seg, 1)
    return o
def bar(p, q, a, b, u, mat, k=.28):
    """Bar from p to q with a rounded section: a = (width, thickness) at p, b at q; u: direction of the width."""
    t = norm(sub(q, p)); u = norm(sub(u, mul(t, sum(x * y for x, y in zip(u, t))))); v = cross(t, u); o = []
    for c, (w, h) in ((p, a), (q, b)):
        w, h = w / 2, h / 2; e = min(w, h) * 2 * k; o.append([add(c, add(mul(u, x), mul(v, y))) for x, y in ((w - e, h), (w, h - e), (w, -h + e), (w - e, -h), (-w + e, -h), (-w, -h + e), (-w, h - e), (-w + e, h))])
    return loft(o, mat, caps=3, crease=.8)
def scissors(a, b, out, w, mat=82, th=.012, spread=None):
    """Torque links between the points a (on the cylinder) and b (on the piston) with the knee pushed out by the vector out; w: width at the leg, spread: width at the knee."""
    m = add(mix(a, b, .5), out); s = w * .30 if spread is None else spread; x = norm(cross(sub(b, a), out)); o = []
    for p in (a, b):
        for k in (-1, 1): o += bar(add(p, mul(x, k * w * .42)), add(m, mul(x, k * s * .42)), (th * 1.9, th), (th * 1.6, th * .9), x, mat)
        o += tube([add(p, mul(x, -w * .62)), add(p, mul(x, w * .62))], th * .95, mat, 10)
    return o + tube([add(m, mul(x, -s)), add(m, mul(x, s))], th * .9, mat, 10)
def door(grid, th, inward, mat=60, inner=81, ribs=0):
    """Door from a grid of points of its outer surface (rows along one edge): outer skin, inner sheet that wraps round the edges, th apart; inward(p): direction to the inside, ribs: number of stiffeners on the inside."""
    back = [[add(p, mul(norm(inward(p)), th)) for p in r] for r in grid]; ring = lambda a, b: [a[0]] + b + [a[-1]]
    o = loft(grid, mat, closed=False, crease=.5) + loft([ring(grid[0], grid[0])] + [ring(a, b) for a, b in zip(grid, back)] + [ring(grid[-1], grid[-1])], inner, closed=False, crease=.7)
    n = len(back[0]) - 1
    for i in range(ribs): # hat sections across
        k = (i + .5) / ribs * (len(back) - 1); j = min(int(k), len(back) - 2); line = [mix(p, q, k - j) for p, q in zip(back[j], back[j + 1])]; line = [mix(line[0], line[1], .35)] + line[1:-1] + [mix(line[-1], line[-2], .35)]; d = norm(sub(back[-1][n // 2], back[0][n // 2])); w = th * .9
        o += loft([[add(p, add(mul(d, a * w), mul(norm(inward(p)), b * th * .8))) for a, b in ((-1.5, -.05), (-.7, 1), (.7, 1), (1.5, -.05))] for p in line], inner, closed=False, crease=.8)
    return o
def blade(rows, mat, own=1):
    """One blade with real thickness: rows of radius, angle where it stands, pitch (0 along the axis), chord, thickness, z of its middle, camber. own: not mirrored on the other side."""
    o = []
    for r, an, p, c, t, z, k in rows:
        q = []
        for a, b in ((-.5, 0), (-.22, .5), (.12, .5), (.5, .06), (.12, -.5), (-.22, -.5)): u = a * c; v = b * t + k * c * (1 - 4 * a * a); q.append((u * math.cos(p) + v * math.sin(p), u * math.sin(p) - v * math.cos(p))) # along the axis, around it
        o.append([(math.cos(an + s / r) * r, math.sin(an + s / r) * r, z + x) for x, s in q])
    return ['loft %d caps=2%s crease=.5' % (mat, ' at=0,0,0' if own else '')] + [' '.join(nums(*p) for p in r) for r in o]
def shift(lines, x, y):
    """Lofts of blade() moved sideways, for rows that stand still."""
    o = []
    for l in lines:
        w = l.split()
        if w[0][0].isalpha(): o.append(l.replace(' at=0,0,0', '')); continue
        v = [float(q) for q in w]; o.append(nums(*[a + (x, y, 0)[i % 3] for i, a in enumerate(v)]))
    return o
def vane(cx, cy, an, r0, r1, z0, z1, t, mat, sweep=0.0):
    """Streamlined strut across a duct, from the radius r0 to r1 at the angle an; z0, z1 front and rear edge, t thickness."""
    e, u = (math.cos(an), math.sin(an)), (-math.sin(an), math.cos(an)); o = []
    for r, d in ((r0, 0), (r1, sweep)):
        o.append([(cx + e[0] * r + u[0] * b * t, cy + e[1] * r + u[1] * b * t, lerp(z0, z1, a) + d) for a, b in ((0, 0), (.06, .30), (.28, .5), (.65, .36), (1, .04), (1, -.04), (.65, -.36), (.28, -.5), (.06, -.30))])
    return loft(o, mat, crease=.45)
def bottom(hull, z, x):
    """Angle (0 on top) at which the lower side of a hull is x away from the middle."""
    lo, hi = math.pi / 2, math.pi
    for _ in range(40):
        m = (lo + hi) / 2
        if hull.point(z, m)[0] > x: lo = m
        else: hi = m
    return lo
def holed(hull, mat, step, z0, z1, x, k=2, crease=.35, fade=.5):
    """hull.skin with a hole below from z0 to z1, x to both sides: returns the lines and rings(z), the points of the skin where the hole is. k: how many points of a ring lie in the hole on each side of the middle."""
    n = hull.seg; c = n // 2
    def ring(z):
        a = hull.edge(z); an = [lerp(a, 2 * math.pi - a, i / n) for i in range(n + 1)]; d = max(z0 - z, z - z1, 0) / fade
        if d < 1:
            w = 1 - d * d * (3 - 2 * d); b = bottom(hull, clamp(z, z0, z1), x)
            for i in range(n + 1):
                j = i - c; t = math.pi + j / k * (math.pi - b) if abs(j) <= k else math.pi + math.copysign((math.pi - b) + (abs(j) - k) / (c - k - 4) * (math.pi * (c - 4) / c - (math.pi - b)), j) if abs(j) < c - 4 else an[i]
                if abs(j) < c - 4: an[i] = lerp(an[i], t, w)
        return [hull.point(z, q) for q in an]
    zs = sorted(set(hull.stations(step)) | {z0, z1}); zs = [q for i, q in enumerate(zs) if q in (z0, z1) or min(abs(q - z0), abs(q - z1)) > .02]
    A, B, C = [q for q in zs if q <= z0], [q for q in zs if z0 <= q <= z1], [q for q in zs if q >= z1]
    o = loft([ring(q) for q in A], mat, closed=False, crease=crease)
    for s in (0, 1): o += loft([ring(q)[c + k:] if s else ring(q)[:c - k + 1] for q in B], mat, closed=False, crease=crease)
    return o + loft([ring(q) for q in C], mat, closed=False, crease=crease), lambda z: ring(z)[c - k:c + k + 1], B
def turnback(p, o, ang):
    """Point of a part in its place when folded -> where it has to be drawn: undoes a turn by ang degrees around an axis along z through o."""
    a = -ang * math.pi / 180; x, y = p[0] - o[0], p[1] - o[1]; return (o[0] + x * math.cos(a) - y * math.sin(a), o[1] + x * math.sin(a) + y * math.cos(a), p[2])
def rim(outline, cx, cy, r, z, n=60, side=None):
    """Ring of n points around (cx, cy), r away or as far as the closed outline (x, y) lets it; side: x where it is cut off as well. Two of them make a rear wall with a round hole."""
    o = []
    for i in range(n):
        a = i / n * 2 * math.pi; c, s = math.cos(a), math.sin(a); d = 99
        for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]):
            dx, dy = x1 - x0, y1 - y0; q = c * dy - s * dx
            if abs(q) < 1e-9: continue
            t = ((x0 - cx) * dy - (y0 - cy) * dx) / q; u = ((x0 - cx) * s - (y0 - cy) * c) / q
            if t > 0 and -1e-6 <= u <= 1 + 1e-6: d = min(d, t)
        if side is not None and c * (side - cx) > 0: d = min(d, (side - cx) / c)
        o.append((cx + c * min(r, d), cy + s * min(r, d), z))
    return o
