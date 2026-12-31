#!/usr/bin/env python3
# Panels of the Boeing 747-8 flight deck: instrument board, mode control panel, flight computers, aisle stand, overhead panel, with their knobs, levers and click zones. Usage: python3 tools/panels_b748.py flugzeuge/b748.flugzeug
# Replaces the lines between "# panels begin" and "# panels end" in [cockpit]. Positions measured on photographs of the 747-8 (scale: a display with its frame is 209 mm wide). Own coordinates like flightdeck_b748.py: floor y = 0, eye (-.55, 1.24, -14.02).
# A panel is given in millimetres from its upper left corner. Lamps, screens and click zones have the names the game knows; everything without a function in the game is drawn and modelled, but dead.
import sys
from math import *
import numpy as np
import flightdeck_b748 as F
from flightdeck_b748 import add, sub, mul, dot, cross, norm, lerp, emit, mesh, OFF, EYE, X, f4, f5
BR, WH, DK, GL, FACE, RIM = '#7f6e5b', '#efece2', '#2b2a28', '#050607', '#1b1b1c', '#141311'  # Boeing brown, lettering, dark lettering, glass, push-buttons
LINE = '#efece2cc'; CREAM, BROWN, METAL, BLACK, ART = 45, 40, 4, 3, 42
R_ = lambda a: a * pi / 180
def g3(v): s = '%.3f' % v; s = s.rstrip('0').rstrip('.'); s = '0' if s in ('-0', '') else s; return s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s
def N(*a): return ' '.join(g3(v) if isinstance(v, (int, float)) else str(v) for v in a)
# ---------------------------------------------------------------- places in the 4096 art picture
OCC = np.zeros((512, 512), bool)
def reserve(x, y, w, h): OCC[y // 8:(y + h + 15) // 8, x // 8:(x + w + 15) // 8] = True
for r in ((1230, 3110, 990, 955), (3700, 3110, 384, 290), (2248, 3704, 1840, 376)): reserve(*r)  # panels of flightdeck_b748.py
def place(w, h):
    a, b = int(w + 15) // 8, int(h + 15) // 8; I = np.pad(OCC.cumsum(0).cumsum(1), ((1, 0), (1, 0))); S = I[b:, a:] - I[:-b, a:] - I[b:, :-a] + I[:-b, :-a]; q = np.argwhere(S == 0); assert len(q), ('art picture is full', w, h)
    y, x = q[0]; OCC[y:y + b, x:x + a] = True; return int(x) * 8, int(y) * 8
NID = [0]
BIG = {n: place(w, h) for n, w, h in (('mcp', 4058, 412), ('oh', 2064, 1680), ('aisle', 1442, 1430), ('cdu', 584, 916), ('gear', 392, 1057), ('isfd', 399, 1042), ('quad', 1080, 878), ('brk', 731, 765))}  # large ones first
class Panel:
    def __init__(s, o, d, w, h, k, u=X, at=None):
        s.o, s.u, s.d, s.w, s.h, s.k = o, norm(u), norm(d), w, h, k; n = norm(cross(s.u, s.d)); s.n = n if dot(n, sub(EYE, o)) > 0 else mul(n, -1); s.art = at or place(w * k, h * k); s.id = NID[0]; NID[0] += 1; s.sel()
        emit('plate %d %s %s %s %s' % (s.id, F.P(o), ' '.join(f5(v) for v in s.u), ' '.join(f5(v) for v in s.d), N(w, h, *s.art, k, 0)))
    def sel(s): global CUR; CUR = s
    def on(s): emit('plate %d' % s.id); return s
    def at(s, x, y, z=0.): return add(add(add(s.o, s.u, x / 1000), s.d, y / 1000), s.n, z / 1000)
    def e(s, op, *a): emit(op + ' ' + N(*a)); return s
    # drawn
    def paint(s, c=BR, edge=0): return s.e('paint', s.h, c, edge)
    def face(s, x=0, y=0, w=None, h=None, z=0): return s.e('face', x, y, w or s.w, h or s.h, z, ART)
    def fill(s, x, y, w, h, c): return s.e('fill', x, y, w, h, c)
    def box(s, x, y, w, h, c=LINE, lw=.45): return s.e('frame', x, y, w, h, c, lw)
    def ln(s, *p, c=LINE, w=.45): return s.e('line', c, w, len(p) // 2, *p)
    def t(s, a, x, y, h=2.5, c=WH, al=0, w=.145): emit('text "%s" %s' % (a, N(x, y, h, c, al, w))); return s
    def arc(s, x, y, r, a, b, c=LINE, w=.4): return s.e('arc', x, y, r, R_(a), R_(b), c, w)
    def circ(s, x, y, r, f='-', st='-', lw=.4): return s.e('circle', x, y, r, f, st, lw)
    def screw(s, x, y, r=2.2): return s.e('screw', x, y, r)
    def shade(s, x, y, w, h, b=2): return s.e('shade', x, y, w, h, b)
    # modelled
    def block(s, x, y, w, h, z0, z1, m, top=None): return s.e('block', x, y, w, h, z0, z1, m, m if top is None else top)
    def cyl(s, x, y, r0, r1, z0, z1, m, seg=24, cap=1, x1=None, y1=None): return s.e('cylinder', x, y, r0, r1, z0, z1, m, seg, cap, x if x1 is None else x1, y if y1 is None else y1)
    def plate(s, x, y, w, h, z=2.2, scr=1, r=2.0):  # a panel of its own on the board: raised, its face carries the drawing
        s.shade(x, y, w, h, 1.6); s.fill(x, y, w, h, BR); s.box(x + .6, y + .6, w - 1.2, h - 1.2, '#2a241db0', .6); s.block(x, y, w, h, -.5, z, BROWN, ART)
        if scr: [s.screw(a, b, r) for a in (x + 4.5, x + w - 4.5) for b in (y + 4.5, y + h - 4.5)]
        return s
    def dzus(s, x, y): s.circ(x, y, 3.4, '#1a1713a0'); s.screw(x, y, 2.6); return s
    def rack(s, x, y, w, h, n=2):  # avionics unit in the aisle stand with its quick fasteners at the sides
        s.box(x + .5, y + .5, w - 1, h - 1, '#1d1812', .9); s.ln(x + 1.3, y + h - 1.4, x + 1.3, y + 1.3, x + w - 1.4, y + 1.3, c='#fff2dc38', w=.35); ys = [y + 6.5, y + h - 6.5] if n == 2 else [y + h / 2] if n == 1 else [y + 6.5, y + h / 2, y + h - 6.5]
        [s.dzus(a, b) for a in (x + 5, x + w - 5) for b in ys]; return s
    def pb(s, x, y, a='', b='', w=11.5, h=12.5, l='', lamp='', hot=None, ts=2.2, ls=2.2, z=3.2, ac=WH, bc=WH, face=FACE, hr=None):
        split = lamp and (a or b); bar = split and lamp[0] in 'me'  # a key with a name keeps it: the lamp covers only the green bar below the name, or the amber lower half
        emit('button %s "%s" "%s" "%s" "%s" %s' % (N(x, y, w, h, z), a, ' ' if bar else b, l, '' if split else lamp, N(ts, ls, ac, bc, RIM, face, 0)))
        if bar: s.lampcut(lamp, x - w * .32, y + h * .20, w * .64, h * .17, z + .15, 13, 24, 51, 30.5)
        elif split: s.lampcut(lamp, x - w / 2 + .5, y + h * .02, w - 1, h * .48 - .5, z + .15, 2, 15, 62, 31)
        if hot: s.hot(hot, x, y, hr or max(w, h) * .62, z)
        return s
    def lampcut(s, id_, x, y, w, h, z, u0, v0, u1, v1):  # a piece of a lamp cell (64 x 32) on the panel
        cx, cy = CELL[id_]; uv = lambda u, v: '%s %s' % (f5((cx + u) / 2048), f5((cy + v) / 1024)); emit('quaduv %s %s %s %s 43 %s %s %s %s' % (F.P(s.at(x, y, z)), F.P(s.at(x + w, y, z)), F.P(s.at(x + w, y + h, z)), F.P(s.at(x, y + h, z)), uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)))
    def notice(s, lines, x, y, w, h, ts):  # printed notice on the panel, middle x, top y: its picture lies in the lowest strip, which is not lit from behind
        q = Panel(s.at(x - w / 2, y, 2.35), s.d, w, h, 4.5, s.u, at=(2600, 3860)); q.fill(0, 0, w, h, BR); [q.t(l, w / 2, h * (i + .5) / len(lines), ts) for i, l in enumerate(lines)]; q.face(); s.sel(); return s.on()
    def key(s, x, y, a, w=11, h=8.6, ts=2.3, z=3.4, hot=None, b='', hr=None, sq=1):  # key of a keyboard: grey-brown with a light letter
        return s.pb(x, y, a, b, w, h, ts=ts, z=z, hot=hot, face='#39342e', hr=hr)
    def rkey(s, x, y, a, r=5.0, ts=3.6, z=3.4): s.circ(x, y, r + .8, '#100e0c'); s.cyl(x, y, r, r * .94, 0, z, BLACK, 18); s.fill(x - r * .72, y - r * .72, r * 1.44, r * 1.44, '#39342e'); s.t(a, x, y, ts); return s.face(x - r * .66, y - r * .66, r * 1.32, r * 1.32, z + .1)
    def knob(s, x, y, r=7.5, z=12, a=0., m=CREAM, grip=1, W=None, L=None, mark=BLACK, flut=0): return s.e('knob', x, y, r, z, a, m, (4 if grip else 0) | 2 | (1 if flut else 0), W or r * .30, L or r * (1.02 if grip else .9), mark)
    def sel_(s, x, y, l='', marks=(), a=0., r=7.5, z=12, ls=2.3, ty=None, ring=1.38, R=None): # cream selector with its scale
        if l: s.t(l, x, y - r * 2.75 if ty is None else ty, ls)
        if marks:
            for q, d in marks: s.ln(x + sin(R_(d)) * r * 1.22, y - cos(R_(d)) * r * 1.22, x + sin(R_(d)) * r * 1.55, y - cos(R_(d)) * r * 1.55); k = R or 2.0; s.t(q, x + sin(R_(d)) * (r * k + len(q) * .55), y - cos(R_(d)) * r * k, 1.9)
        return s.knob(x, y, r, z, a)
    def rot(s, x, y, r=4.4, z=9, a=0., m=CREAM): return s.knob(x, y, r, z, a, m, grip=0, flut=1, mark=BLACK)
    def tog(s, x, y, pos=.8, L=12, r=4.2, wide=0): s.circ(x, y, r * 1.5, '-', '#efece299', .35); return s.e('toggle', 'cabin', x, y, pos, L, r, wide, 0)
    def screen(s, x, y, w, h, u0, v0, u1, v1, z=.5): return s.e('screen', x, y, w, h, u0, v0, u1, v1, z)
    def win(s, x, y, w, h, uv=None, z=.4):
        s.shade(x - w / 2 - 1, y - h / 2 - 1, w + 2, h + 2, 1.5); s.fill(x - w / 2 - 1, y - h / 2 - 1, w + 2, h + 2, GL)
        return s.screen(x - w / 2, y - h / 2, w, h, *uv, z) if uv else s
    def guard(s, x, y, w, h, c=18, z=8, o=0):  # hinged switch cover
        s.shade(x - w / 2 - .8, y - h / 2 - .8, w + 1.6, h + 1.6); return s.block(x - w / 2, y - h / 2, w, h, 0, z, c)
    def hot(s, n, x, y, r, z=3.): p = s.at(x, y, z); emit('hot %s %s %s' % (n, F.P(p), f5(r / 1000))); return s
    def part(s, name, x, y, z=0., ax=None):  # what follows belongs to a moving part that turns around the panel's normal (or ax)
        emit('pivot %s %s %s' % (name, F.P(s.at(x, y, z)), F.D(ax or s.n))); mesh(name); return s
    def end(s): mesh('cabin'); return s
def deg(*a): return [(l, d) for l, d in a]
# ---------------------------------------------------------------- instrument board
T = .21; MD = (0, -cos(T), sin(T)); MN = (0, sin(T), cos(T)); YB = .392  # lower end of the board plane before it was cut back
zAt = lambda y: -14.90 + (1 - y) * .213
main = lambda x, y: (x, y, zAt(y))
CY = .725; SY = 1 / cos(T); ND, PFD = .322, .538; XE = .862
def up(mm): return CY + mm / 1000 * cos(T)  # height of a place given in millimetres above the middle of the displays
def sub_(x0, y1, w, h, k=3.6, at=None): return Panel(add(main(x0 / 1000, up(y1)), MN, .0006), MD, w, h, k, at=at)
def bezel(cx, cy, w=.2085, h=.2085, u0=0, plane=None, sw=.190, uv=(0, 512, 0, 512), tab=True):
    n0, dn = (MN, MD) if plane is None else plane[1:]; c = main(cx, cy) if plane is None else plane[0]; ot = lambda k: mul(k, 1)
    P = lambda x, y, z: add(add(add(c, X, x), dn, -y), n0, z); O = lambda k, z: [P(a * w * k / 2, b * h * k / 2, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def fr(w_, h_, r, z): return [P(a, b, z) for a, b in F.rrect(w_, h_, r, 3, .001)]
    si = sw; F.loft([fr(w, h, .006, .000), fr(w, h, .006, .0125), fr(w - .0015, h - .0015, .006, .0140), fr(w - .004, h - .004, .005, .0148), fr(si + .010, si + .010, .005, .0148), fr(si + .008, si + .008, .005, .0140), fr(si + .003, si + .003, .004, .0085)], BROWN, crease=.55)
    F.loft([fr(si + .0032, si + .0032, .004, .0087), fr(si - .004, si - .004, .006, .0076)], BLACK, crease=.4)
    a, b, v0, v1 = uv; q = [P(-si / 2, -si / 2, .0074), P(si / 2, -si / 2, .0074), P(si / 2, si / 2, .0074), P(-si / 2, si / 2, .0074)]
    emit('quaduv %s 22 %s' % (' '.join(F.P(p) for p in q), ' '.join(f5(v) for v in ((u0 + a) / 2048, v1 / 1024, (u0 + b) / 2048, v1 / 1024, (u0 + b) / 2048, v0 / 1024, (u0 + a) / 2048, v0 / 1024))))
    F.disc(P(w / 2 - .0068, -h / 2 + .0068, .0147), n0, .0022, .0010, 45, 14)
    if tab:
        for e in (-1, 1): F.tube([P(e * w * .20 - .022, h / 2 - .0045, .0158), P(e * w * .20 + .022, h / 2 - .0045, .0158)], .0016, 44, 10)  # catches on the upper edge
        for e in (-1, 1): F.screw(P(e * (w / 2 - .0055), h / 2 - .0055, .0147), n0, .0018)
def board():
    # the board itself: its upper corners follow the cover, the middle ends above the forward stand
    top = lambda x: .918 if x < .44 else lerp(.905, .762, (x - .44) / (XE - .44)); xs = [0, .2, .275, .44, .55, .70, XE]
    F.quad(main(-.275, .62), main(.275, .62), add(main(.275, .60), MN, -.024), add(main(-.275, .60), MN, -.024), BLACK)  # closes the gap to the forward stand. The board ends here so that the pilot sees the top of the screens there
    for e in (-1, 1):
        for a, b in zip(xs, xs[1:]):
            lo = .620 if b <= .276 else .540; F.quad(main(e * a, lo), main(e * b, lo), main(e * b, top(b)), main(e * a, top(a)), BROWN)
        F.quad(main(e * .262, .585), main(e * .275, .585), main(e * .275, .62), main(e * .262, .62), BROWN)  # beside the forward stand
        F.quad(main(e * XE, .54), add(main(e * XE, .54), MN, -.09), add(main(e * XE, top(XE)), MN, -.09), main(e * XE, top(XE)), BROWN)
        # joints between the sheets
        for p in ([(.440, .905), (.440, .858)], [(.440, .858), (.655, .858)], [(.665, .82), (.665, .62)]): F.sweep([add(main(e * x, y), MN, .0002) for x, y in p], F.flat4(.0016, .0009), 44, up=MN, crease=.8)
        for x, y in ((.462, .885), (.690, .800), (.715, .800), (.845, .735), (.845, .56), (.62, .605), (.455, .605)): F.disc(main(e * x, y), MN, .0052, .0022, 44, 20); F.screw(add(main(e * x, y), MN, .0022), MN, .0030)
    for cx, u in ((-PFD, 0), (-ND, 512), (ND, 512), (PFD, 0), (0, 1024)): bezel(cx, CY, u0=u)
    # INBOARD DSPL selector with the plate of the call sign, source selectors
    for q in (-1, 1):
        cx = q * 388; p = sub_(cx - 32, 162, 64, 50, 4.2); p.fill(0, 0, 64, 50, BR); p.plate(0, 0, 64, 50); p.t('INBOARD DSPL', 32, 7.5, 2.4); m = [('EICAS', -72), ('PFD', -36), ('NORM', 0), ('NAV', 36), ('MAP', 72)]; p.sel_(32, 32, '', m if q < 0 else [(a, -d) for a, d in m], 0, 8)
        p = sub_(cx + q * 69 - 31, 157, 62, 42, 4.2); p.fill(0, 0, 62, 42, '#3b3a38'); p.block(1, 1, 60, 40, 0, 2.4, 44, ART); p.t('D-ABNH', 31, 15, 6.2, WH, 0, .13).t('BR-FK', 31, 28, 6.2, WH, 0, .13)
        cx = q * 779; p = sub_(cx - 31, 66, 62, 236, 3.4); p.fill(0, 0, 62, 236, BR); p.plate(0, 0, 62, 236, 2.2)
        for i, (l, m) in enumerate((('FLT DIR', 'LCR'), ('NAV', ('FMC L', 'FMC R', 'CDU L', 'CDU C')), ('EIU', ('AUTO', 'L', 'C', 'R')), ('IRS', 'LCR'), ('AIR DATA', 'LCR'))):
            y = 28 + i * 46.5; A = [-70, 0, 70] if len(m) == 3 else [-100, -35, 35, 100]; p.sel_(31, y + 2, l, [(a, d * (1 if q < 0 else -1)) for a, d in zip(m, A)], A[0] * (1 if q < 0 else -1) if i > 1 else 0, 7.6, 13, ty=y - 17)
    # left strip: brake source, brake pressure. Right strip: ground proximity
    p = sub_(-512, -112, 240, 78, 3.4); p.fill(0, 0, 240, 78, BR); p.plate(0, 0, 240, 78, 2.2)
    p.shade(51, 25, 23, 13).pb(62, 31, '', '', 22, 11.5, z=2.6, lamp='xBRAKE_SOURCE'); p.circ(117, 31, 20.5, '#0b0b0c', '#4d463c', 1.2); p.t('X1000', 117, 22, 2.3).t('PSI', 117, 26, 2.3).t('BRAKE PRESS', 117, 43, 1.9)
    for i in range(9): a = -130 + i * 32.5; p.ln(117 + sin(R_(a)) * 15.5, 31 - cos(R_(a)) * 15.5, 117 + sin(R_(a)) * 19, 31 - cos(R_(a)) * 19, c=WH, w=.6)
    p.arc(117, 31, 18.6, -130, -98, '#d8231c', 1.5); p.arc(117, 31, 18.6, 65, 130, '#58b35a', 1.3); p.ln(117 - 8, 31 + 2.5, 117 + 14, 31 - 4.4, c=WH, w=1.3); p.circ(117, 31, 3, '#1a1a1a', '#5a5a58', .4); p.e('cylinder', 117, 31, 22, 21, 0, 3.6, 44, 40, 0, 117, 31)
    p.t('NORMAL BRAKE', 182, 13, 2.3).t('ACCUMULATOR', 182, 17, 2.3).t('PRECHARGE 750 PSI', 182, 21, 2.0)
    p = sub_(272, -112, 240, 78, 3.4); p.fill(0, 0, 240, 78, BR); p.plate(0, 0, 240, 78, 2.2); p.ln(66, 13, 66, 10, 106, 10); p.ln(140, 10, 180, 10, 180, 13); p.t('GND PROX', 123, 10, 2.6)
    for x, a, b, lm in ((82, 'G/S', 'INHB', 'gpws'), (124, 'FLAP', 'OVRD', ''), (150, 'GEAR', 'OVRD', ''), (190, 'TERR', 'OVRD', ''), (218, 'RWY', 'OVRD', '')):
        p.t(a, x, 18, 2.3).t(b, x, 21.8, 2.3)
        if a == 'G/S': p.pb(x, 33, '', '', 15, 16, lamp=lm, z=3.4)
        else: p.shade(x - 10.4, 24, 20.8, 19); p.block(x - 9.5, 24.5, 19, 18, 0, 5.2, 44); p.block(x - 7.4, 26.5, 14.8, 10, 5.2, 6.0, 52)
    # below the strips the board ends in a rounded rail
    for e in (-1, 1): F.sweep([add(main(e * x, .5385), MN, -.004) for x in (.205, .52, XE - .002)], F.rrect(.024, .016, .006, 4), BROWN); F.tube([add(main(e * (.30 + i * .045), .5385), MN, .0125) for i in range(6)], .0016, 41, 10)
    # middle: standby instrument, engine display controls, landing gear
    L = sub_(-213, 134, 105, 240, 3.8, BIG['isfd']); L.fill(0, 0, 105, 240, BR); L.plate(0, 0, 105, 240); [L.screw(x, y, 2) for x in (4.5, 100.5) for y in (92, 182)]; L.notice(('ISFD HEADING FROM', 'LEFT IRS ONLY'), 52, 65, 60, 12, 3.5)
    L.shade(9.5, 97, 86, 88); L.block(10, 98, 85, 86, 2.2, 14, 44, 44); L.block(13, 101, 79, 80, 14, 15.2, 52, 44); L.screen(22, 109, 62, 62, 4, 772, 252, 1020, 15.5)
    for x, y, l in ((38, 104, 'APP'), (68, 104, 'HP/IN'), (16.6, 124, '+'), (16.6, 143, '-'), (34, 177, 'ATT RST')): L.block(x - 5, y - 1.7, 10, 3.4, 15.2, 16.4, 41) if y in (104, 177) else L.block(x - 1.8, y - 5, 3.6, 10, 15.2, 16.4, 41)
    L.rot(83, 175, 5.2, 21)
    E = sub_(-105, 164, 210, 56, 4.4); E.fill(0, 0, 210, 56, BR); E.plate(0, 0, 210, 56); E.ln(14, 13, 14, 10, 22, 10); E.ln(47, 10, 55, 10, 55, 13); E.t('BRT', 34.5, 10, 2.5).t('EICAS', 64, 6, 2.5); E.rot(20.5, 28, 5.4, 11, 20).t('UPR', 20.5, 18, 2.3).rot(49.5, 28, 5.4, 11, 20).t('LWR', 49.5, 18, 2.3)
    E.circ(72, 43, 4.2, '#0b0b0b', LINE, .5).t('EVENT', 58, 50, 2.3).t('RCD', 82, 50, 2.3); E.cyl(72, 43, 3, 2.6, 0, 3, BLACK, 16); E.sel_(101, 32, 'EIU SEL', deg(('AUTO', 0), ('L', -55), ('C', 55), ('R', 100)), 0, 8, ty=8); E.ln(126, 5, 126, 51, w=.7)
    E.t('HDG REF', 144, 8, 2.4).t('TRUE', 144, 20, 2.3).tog(144, 35, -.8, 12, 5).t('NORM', 144, 51, 2.3); E.sel_(184, 32, 'FMC', deg(('L', -45), ('R', 45)), -45, 8, ty=8)
    R = sub_(108, 171, 103, 278, 3.8, BIG['gear']); R.fill(0, 0, 103, 278, BR); R.plate(0, 0, 103, 278, 2.2, 0); [R.cyl(x, y, 5, 4.4, 2.2, 5.5, BLACK, 18) for x, y in ((6, 9), (96, 9), (6, 270), (96, 270))]
    R.box(4, 24, 36, 48); R.t('FLAP LIMIT', 22, 29, 2.4); [R.t(a, 22, 35.5 + i * 5.6, 2.3) for i, a in enumerate(('1 - 285K', '5 - 265K', '10 - 245K', '20 - 235K', '25 - 210K', '30 - 185K'))]; R.t('RETRACT', 22, 79, 2.3).t('270K-.82M', 22, 83.5, 2.3).t('UP', 22, 93, 2.6)
    R.sel_(74, 54, 'ALTN FLAPS', deg(('RET', -50), ('OFF', 0), ('EXT', 50)), 0, 8.4, ty=32); R.ln(76, 63, 81, 76, 81, 86); R.t('ARM', 81, 89, 2.4).pb(81, 99, '', '', 14, 15)
    R.t('LOCK', 47, 92, 2.3).t('OVRD', 47, 96, 2.3).circ(47, 107, 4.6, '#111', LINE, .5).cyl(47, 107, 3.4, 3, 0, 4, BLACK, 18)
    R.t('ALTN GEAR', 80, 124, 2.4).t('EXTEND', 80, 128.5, 2.4).t('NOSE/BODY', 80, 133, 2.4).t('WING', 80, 179, 2.4)
    for y in (149, 193): R.shade(71, y - 10, 20, 20); R.block(71.5, y - 9.5, 19, 19, 0, 5, 41); R.block(74, y - 7, 14, 14, 5, 5.6, 44)
    R.shade(14, 100, 16, 104); R.fill(14, 100, 16, 104, '#050505'); R.box(13, 99, 18, 106, '#2a241d', 1.2); R.t('EXTEND', 22, 211, 2.3).t('270K-.82M', 22, 215.5, 2.3).t('EXTENDED', 22, 220, 2.3).t('320K-.82M', 22, 224.5, 2.3); R.hot('gear', 22, 152, 34, 40)
    q = R.at(22, 152); emit('pivot v_gear 0 %s %s' % (f5(MD[1]), f5(MD[2]))); mesh('grLev')  # lever: flat bar out of the slot, grey tapered handle; the game moves it 56 mm up and down
    lv = lambda x, y, z: R.at(22 + x, 152 + y, z); F.loft([[lv(a, b, z) for a, b in F.rrect(w, h, r, 3, .5)] for z, w, h, r in ((-20, 5, 9, 1), (44, 5, 9, 1))], METAL, 3)
    F.loft([[lv(a, b + c, z) for a, b in F.rrect(w, h, min(w, h) * .42, 5, .4)] for z, w, h, c in ((32, 11, 14, 0), (34, 14, 19, 0), (42, 16, 27, 0), (52, 17, 31, 1), (58, 16, 30, 1), (62, 13, 25, 1), (63.5, 7, 16, 1))], 41, 3, crease=.3); mesh('cabin')
    A = deg(('DISARM', -52), ('OFF', -95), ('RTO', -145), ('1', -26), ('2', 0), ('3', 26), ('4', 52), ('MAX', 88)); R.t('AUTOBRAKES', 39, 229, 2.5)
    for l, d in A: R.ln(39 + sin(R_(d)) * 10.5, 250 - cos(R_(d)) * 10.5, 39 + sin(R_(d)) * 13.2, 250 - cos(R_(d)) * 13.2); R.t(l, 39 + sin(R_(d)) * (16.5 + len(l) * .75), 250 - cos(R_(d)) * 16.2, 2.3)
    R.part('kAb', 39, 250).knob(39, 250, 8.6, 14, 0).end(); R.hot('ab', 39, 250, 15, 12)
# ---------------------------------------------------------------- mode control panel with both display control panels
def kflut(p, name, x, y, r, z, inner=None, hot=None, hr=None):  # fluted cream knob that turns; inner: dark cap with a label
    p.circ(x, y, r * 1.35, '#0a0908b0'); p.part(name, x, y); p.knob(x, y, r, z, 0, CREAM, 0, flut=1)
    if inner: p.e('knob', x, y, r * .62, z + 3, 0, BLACK, 2, .5, r * .5, CREAM)
    p.end()
    if hot: p.hot(hot, x, y, hr or r * 1.5, z)
def mcp():
    W, Hh = 828, 84; p = Panel((-W / 2000, 1.030, -14.7330), (0, -1, .06), W, Hh, 4.9, at=BIG['mcp']); p.paint(); p.face(); p.block(0, 0, W, Hh, -10, -.05, BROWN); wh = '#0f0d0bb0'
    for a, b in ((0, 139), (140, 477), (618, 74), (693, 135)): p.box(a + .6, .8, b - 1.2, Hh - 1.6, '#15110d', 1.0); p.ln(a + 1.6, Hh - 2, a + 1.6, 1.8, a + b - 1.8, 1.8, c='#fff2dc30', w=.4); [p.screw(x, y, 1.5) for x in (a + 4.5, a + b - 4.5) for y in ((33, 52) if b > 400 else (34,))]
    # display control panels
    for q, X0, s in ((-1, 0, 'L'), (1, 693, 'R')):
        f = lambda v: X0 + v
        for x, l, a, b, c in ((22, 'MINS', 'RADIO', 'BARO', 'RST'), (107, 'BARO', 'IN', 'HPA', 'STD')):
            p.t(l, f(x), 5, 2.4).t(a, f(x - 11), 9, 2).t(b, f(x + 11), 9, 2); p.rot(f(x), 20, 8.2, 8).rot(f(x), 20, 5.8, 13).cyl(f(x), 20, 2.9, 2.7, 13, 14.2, BLACK, 20); p.t(c, f(x), 32, 1.9)
        for x, l in ((49, 'FPV'), (85, 'MTRS')): p.t(l, f(x), 7, 2.3).circ(f(x), 14.5, 4.8, '#0c0b0a', '#3b342b', .5).cyl(f(x), 14.5, 3.9, 3.5, 0, 3, BLACK, 18)
        for name, x, hot, L, a0, da in (('kMode', 46, 'ndmode', ('APP', 'VOR', 'MAP', 'PLN'), -58, 39), ('kRng', 83, 'ndrange', ('10', '20', '40', '80', '160', '320', '640'), -85, 34)):
            for i, l in enumerate(L): d = a0 + i * da; p.ln(f(x) + sin(R_(d)) * 9.4, 44 - cos(R_(d)) * 9.4, f(x) + sin(R_(d)) * 11.4, 44 - cos(R_(d)) * 11.4); p.t(l, f(x) + sin(R_(d)) * (14 + len(l) * .5), 44 - cos(R_(d)) * 13.6, 2.0)
            p.part(name + s, f(x), 44).knob(f(x), 44, 8, 10, 0, CREAM, 0).knob(f(x), 44, 5.2, 14, 0, CREAM, 0, flut=1).end(); p.cyl(f(x), 44, 3.0, 2.8, 13, 14.6, BLACK, 18); p.hot(hot, f(x), 44, 12, 11)
        for x, l in ((18, 'L'), (122, 'R')): p.t('VOR ' + l, f(x), 35, 2.0).t('OFF', f(x + (-7 if l == 'L' else 7)), 45, 1.8).tog(f(x), 45, 0, 9, 3).t('ADF ' + l, f(x), 55, 2.0)
        for i, (l, h) in enumerate((('WXR', None), ('STA', 'ndSTA'), ('WPT', 'ndWPT'), ('ARPT', 'ndARPT'), ('DATA', None), ('POS', None), ('TERR', 'terr'))): x = f(11.5 + i * 19); p.t(l, x, 61, 2.3).pb(x, 69.5, '', '', 14.5, 10.5, lamp=h or '', hot=h, hr=8, z=3)
    # autopilot
    M = lambda a: a; p.t('A/T ARM', 177, 5, 2.3).tog(177, 16, .8, 11, 4.2).hot('athr', 177, 16, 9, 8).t('OFF', 177, 26.5, 2.0); p.t('F/D', 154, 27, 2.2).t('ON', 154, 31, 2.0).tog(154, 41, .8, 11, 4.2).hot('fd', 154, 41, 10, 8).t('OFF', 154, 52, 2.0)
    bt = lambda x, y, l, lamp, hot: p.pb(x, y, l, '', 13.5, 14.5, lamp=lamp, hot=hot, ts=2.9, hr=8.6)
    bt(177, 39, 'THR', 'mTHR', 'athr'); bt(177, 65, 'SPD', 'mSPD', 'athr')
    for x, l in ((224, 'IAS/MACH'), (318, 'HDG'), (387, 'VERT SPD'), (456, 'ALT')): p.t(l, x, 4, 2.4)
    p.win(224, 15.5, 58, 14, (4, 515, 188, 573)); p.win(318, 15.5, 58, 14, (180, 515, 364, 573)); p.win(387, 15.5, 58, 14, (356, 515, 540, 573)); p.win(456, 15.5, 58, 14, (564, 515, 748, 573))
    p.t('SEL', 203, 29.5, 2.1).circ(203, 38, 4.6, '#0b0b0b', LINE, .5).cyl(203, 38, 3.4, 3, 0, 3, BLACK, 18); kflut(p, 'kSpd', 224, 58, 10, 15, None, 'kSpd', 16)
    for d in (-125, -90, -45, 45, 90, 125): p.ln(224 + sin(R_(d)) * 14, 58 - cos(R_(d)) * 14, 224 + sin(R_(d)) * 21, 58 - cos(R_(d)) * 21, w=.5)
    for y, l, k in ((19, 'LNAV', 'lnav'), (39.5, 'VNAV', 'vnav'), (65, 'FLCH', 'flch')): bt(271, y, l, 'm' + l, k)
    for i, l in enumerate(('AUTO', '5', '10', '15', '20', '25')): d = -90 + i * 36; p.ln(318 + sin(R_(d)) * 11.5, 40 - cos(R_(d)) * 11.5, 318 + sin(R_(d)) * 14, 40 - cos(R_(d)) * 14); (i in (0, 5)) and p.t(l, 318 + sin(R_(d)) * 19, 40 - cos(R_(d)) * 17, 2.0)
    p.t('BANK', 340, 50, 2.0).t('LIMIT', 340, 54, 2.0); kflut(p, 'kHdg', 318, 40, 9.4, 14, 1, 'hdgsel', 14); bt(318, 65, 'HOLD', 'mHDGH', 'hdghold')
    p.t('DN', 371, 38, 2.1).t('UP', 371, 73, 2.1).ln(371, 42, 371, 69).ln(369.5, 44.5, 371, 42, 372.5, 44.5).ln(369.5, 66.5, 371, 69, 372.5, 66.5); p.shade(380, 33, 14, 42).fill(380, 33, 14, 42, '#0b0a09')
    C = p.at(387, 54, -8); prof = [(-6, 19.4), (-5.8, 20.6), (-4.6, 21.4), (4.6, 21.4), (5.8, 20.6), (6, 19.4)]; emit('pivot kVs %s 1 0 0' % F.P(C)); mesh('kVs'); F.loft([[add(add(add(C, p.u, a / 1000), p.d, cos(t) * r / 1000), p.n, sin(t) * r / 1000) for a, r in prof] for t in [2 * pi * i / 60 for i in range(61)]], CREAM, open_=True, crease=.4)
    for i in range(30): t = 2 * pi * i / 30; c = add(add(C, p.d, cos(t) * .0215), p.n, sin(t) * .0215); F.tube([add(c, X, -.0046), add(c, X, .0046)], .0006, 44, 6)
    p.end(); p.hot('kVs', 387, 54, 19, 14); p.cyl(416, 35, 4.6, 4.3, 0, 2.6, 41, 20).cyl(416, 35, 3.4, 3.2, 2.6, 3.0, BLACK, 18); p.pb(421, 65, 'V/S', '', 13.5, 14.5, lamp='mVS', hot='kVs', ts=2.9, hr=8.6)
    kflut(p, 'kAlt', 456, 40, 10.4, 15, None, 'kAlt', 16); p.pb(456, 65, 'HOLD', '', 13.5, 14.5, lamp='mALTH', hot='kVs', ts=2.9, hr=8.6); bt(501, 45, 'LOC', 'mLOC', 'loc'); bt(501, 65, 'APP', 'mAPP', 'appr')
    p.ln(520, 8.5, 520, 5, 534, 5).ln(570, 5, 586, 5, 586, 8.5).t('A/P ENGAGE', 552, 5, 2.4)
    for x, l, m in ((527, 'L', 'mCMDL'), (552, 'C', 'mCMDC'), (578, 'R', 'mCMDR')): p.t(l, x, 10, 2.3); p.pb(x, 22, 'CMD', '', 15, 16, lamp=m, hot='ap', ts=2.8, hr=9.5)
    p.t('F/D', 598, 27, 2.2).t('ON', 598, 31, 2.0).tog(598, 41, .8, 11, 4.2).hot('fd', 598, 41, 10, 8).t('OFF', 598, 52, 2.0); p.t('DISENGAGE', 553, 62, 2.4); p.shade(532, 65, 42, 14); mesh('dis'); p.block(533, 66, 40, 12, 0, 9, CREAM).end(); p.hot('ap', 553, 72, 20, 9)
    # display select panel
    for x, a, b in ((630, 'L', 'INBD'), (655, 'LWR', 'CTR'), (680, 'R', 'INBD')): p.t(a, x, 9, 2.0).t(b, x, 12.6, 2.0).pb(x, 18.6, '', '', 11, 5.2, z=2.4)
    k = lambda x, y, l, h=None, lm='', w=13: p.pb(x, y, l, '', w, 8.2, lamp=lm, hot=h, ts=2.4, hr=8, z=2.8, face='#39342e')
    k(635, 32, 'ENG', 'sdENG', 'eENG', 15); k(675, 32, 'STAT', 'sdSTS', 'eSTAT', 15)
    for i, (l, h, m) in enumerate((('ELEC', None, ''), ('FUEL', 'sdFUEL', 'eFUEL'), ('ECS', None, ''), ('FCTL', None, ''))): k(630 + i * 17, 45, l, h, m)
    for i, (l, h, m) in enumerate((('HYD', None, ''), ('DRS', None, ''), ('GEAR', 'sdWHEEL', 'eGEAR'), ('INFO', None, ''))): k(630 + i * 17, 57, l, h, m)
    p.box(623, 64.5, 64, 14); k(632, 71.5, 'CHKL'); k(652, 71.5, 'CANC', 'clr'); k(672, 71.5, 'RCL', 'rcl')
# ---------------------------------------------------------------- light panels at the ends of the glareshield, buttons on its shoulders
def ends():
    for q in (-1, 1):
        # corners (inner lower, outer lower, outer middle, outer upper, inner upper) in mm on the panel; it looks to the pilot
        u = norm((1, 0, .42 * q)); o = (q * .845 - u[0] * .070, .908, F.glip(.845) + .020 - u[2] * .070); d = norm((0, -1, .16)); p = Panel(o, d, 140, 165, 3.6, u); p.paint(); Xm = lambda v: v if q < 0 else 140 - v
        O = [(134, 4), (100, 4), (8, 100), (8, 158), (92, 158), (134, 36)]; O = [(Xm(a), b) for a, b in O]; bevel = lambda k, z: [p.at(70 + (a - 70) * k, 80 + (b - 80) * k, z) for a, b in O]
        F.loft([bevel(1.03, -26), bevel(1.03, -1), bevel(1.0, 1)], 44, crease=.8); c = (70, 80)  # face as a fan of drawn pieces
        for (a, b), (e, f) in zip(O, O[1:] + O[:1]): uv = lambda x, y: '%s %s' % (f5((p.art[0] + x * p.k) / 4096), f5((p.art[1] + y * p.k) / 4096)); emit('quaduv %s %s %s %s 42 %s %s %s %s' % (F.P(p.at(*c, 1.02)), F.P(p.at(a, b, 1.02)), F.P(p.at((a + e) / 2, (b + f) / 2, 1.02)), F.P(p.at(e, f, 1.02)), uv(*c), uv(a, b), uv((a + e) / 2, (b + f) / 2), uv(e, f)))
        x = lambda v: Xm(v); p.t('CLOCK', x(112), 14, 3.0).circ(x(112), 24, 7, '#0b0b0b', LINE, .6).cyl(x(112), 24, 6.4, 6.0, 1, 4, 41, 24).cyl(x(112), 24, 4.6, 4.2, 4, 6.5, BLACK, 20).hot('chrono', x(112), 24, 10, 6)
        p.t('PANEL', x(76), 33, 3.0).t('FLOOD', x(98), 50, 2.6).rot(x(80), 47, 10, 9); p.circ(x(80), 47, 13, '-', LINE, .4); p.part('kinteg' if q < 0 else 'kintegR', x(80), 47).knob(x(80), 47, 6.6, 18, 0, CREAM, 0, flut=1).end().hot('integ', x(80), 47, 13, 12)
        p.t('MAP', x(52), 73, 3.0).rot(x(54), 85, 8, 13, 40); p.t('PTT', x(88), 98, 2.8).circ(x(88), 109, 6.6, '#0b0b0b', LINE, .6).cyl(x(88), 109, 4.6, 4.2, 1, 5, BLACK, 20); p.t('OUTBD', x(28), 118, 2.6).t('DSPL', x(47), 118, 2.6).t('INBD', x(66), 118, 2.6).ln(x(20), 122, x(74), 122); p.rot(x(28), 134, 7.4, 13, -30).rot(x(64), 134, 7.4, 13, 25)
        [p.screw(x(a), b, 2.6) for a, b in ((125, 12), (18, 104), (18, 151), (84, 151), (98, 74))]
        # master warning on the shoulder, three light buttons on the slope
        p = Panel((q * .455 - .021, 1.025, -14.7215), (0, -1, .06), 42, 40, 4); p.fill(0, 0, 42, 40, '#242322'); p.block(0, 0, 42, 40, -6, 1, 44, ART); p.pb(21, 19, '', '', 27, 27, lamp='bwarn', hot='mwarn', hr=18, z=3.4)
# ---------------------------------------------------------------- flight computers and lower display on the forward stand
A0, B0 = (0, .606, -14.838), (0, .500, -14.640)  # upper and lower edge of the sloping top
SD = norm(sub(B0, A0)); SL = F.ln(sub(B0, A0)) * 1000
def cdu(o, d):
    p = Panel(o, d, 146, 229, 4.0, at=BIG['cdu']); p.paint(); p.face(3, 3, 140, 223, 6.1); r = [[p.at(a + 73, b + 114.5, z) for a, b in F.rrect(w, h, 6, 3, .6)] for z, w, h in ((-1, 145, 228), (4.5, 145, 228), (6, 142.5, 225.5), (6.05, 139, 222))]; F.loft(r, BROWN, crease=.6)
    p.shade(28, 11, 90, 82); p.fill(28, 11, 90, 82, '#040506'); q = [[p.at(a + 73, b + 52, z) for a, b in F.rrect(w, h, 5, 3, .6)] for z, w, h in ((6, 104, 96), (8.6, 103, 95), (9, 101, 93), (9, 93, 85), (7, 91, 83))]; F.loft(q, BROWN, crease=.6); p.screen(27.5, 10.5, 91, 83, 772, 578, 1148, 894, 7.2)
    key = p.key; Y0 = 22
    for i in range(6):
        for s, a in (('L', 14), ('R', 132)): p.pb(a, Y0 + i * 12.6, '-', '', 9.5, 6, ts=2.6, z=9, face='#39342e', hot='mc%s%d' % (s, i), hr=5.6)
        p.ln(20, Y0 + i * 12.6, 22, Y0 + i * 12.6); p.ln(124, Y0 + i * 12.6, 126, Y0 + i * 12.6)
    T3 = lambda x, y, a, b='', h=None: key(x, y, a, 15.6, 9.6, 2.5, 9, h, b, 7)
    for i, (a, b, h) in enumerate((('INIT', 'REF', 'mcINIT'), ('RTE', '', 'mcFPLN'), ('DEP', 'ARR', 'mcARR'), ('ATC', '', None), ('VNAV', '', 'mcPERF'))): T3(30 + i * 18.4, 108, a, b, h)
    for i, (a, b, h) in enumerate((('FIX', '', None), ('LEGS', '', 'mcFPLN'), ('HOLD', '', None), ('FMC', 'COMM', None), ('PROG', '', 'mcPROG'))): T3(30 + i * 18.4, 120.4, a, b, h)
    key(124, 107, '-BRT+', 16, 6.6, 2.2, 9); key(124, 121.5, 'EXEC', 15, 6.6, 2.4, 9, 'mcEXEC', hr=6); p.block(118.5, 113, 11, 2, 6, 7.4, 44)
    for i, (a, b, h) in enumerate((('MENU', '', None), ('NAV', 'RAD', None), ('PREV', 'PAGE', 'mcUP'), ('NEXT', 'PAGE', 'mcDN'))): T3(30 + (i % 2) * 18.4, 133 + (i // 2) * 12.4, a, b, h)
    for i, l in enumerate(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') + ['SP', 'DEL', '/', 'CLR']): x, y = 69 + (i % 5) * 15, 134 + (i // 5) * 14.6; key(x, y, l, 11, 11, 2.6 if len(l) > 1 else 4.2, 9); (l in 'NSWE') and p.box(x - 3.6, y - 3.6, 7.2, 7.2, WH, .4)
    for i, l in enumerate(('1', '2', '3', '4', '5', '6', '7', '8', '9', '.', '0', '+/-')): p.rkey(24 + (i % 3) * 14.6, 163 + (i // 3) * 14.6, l, 5.4, 2.6 if len(l) > 1 else 4.2, 9)
    for a in (9, 137): p.fill(a - 1.8, 150, 3.6, 34, '#30353a'); p.block(a - 1.8, 150, 3.6, 34, 6, 6.7, 44, ART)
    [p.screw(a, b, 2.1) for a in (8, 138) for b in (8, 100, 143, 221)]
def forward():
    for q in (-1, 1): cdu(add(add(A0, X, q * .189 - .073), SD, .0), SD)
    n = norm(cross(SD, X)); n = n if n[1] > 0 else mul(n, -1); c = add(add(A0, SD, .1075), n, .003); bezel(0, 0, .222, .215, 1536, (c, n, SD), .192)
# ---------------------------------------------------------------- thrust levers
C0 = (0, .345, -14.462); RQ = .190  # axis of the levers, radius of the cover
QA, QB = -46., 52.  # cover from, to, in degrees from the vertical (rear is positive)
def cyl_(x, a, r): a = R_(a); return (x, C0[1] + r * cos(a), C0[2] + r * sin(a))
def quadrant():
    L = RQ * R_(QB - QA) * 1000; W = 400; k = 2.7; ax, ay = BIG['quad']; id_ = NID[0]; NID[0] += 1
    emit('plate %d %s 1 0 0 0 0 1 %s' % (id_, F.P((-W / 2000, C0[1] + RQ, C0[2] - .1)), N(W, L, ax, ay, k, 0))); p = Panel.__new__(Panel); p.w, p.h, p.id = W, L, id_; p.paint(); Y = lambda a: (a - QA) / (QB - QA) * L; n = 40
    for i in range(n):  # the drawing lies on a cylinder
        a, b = lerp(QA, QB, i / n), lerp(QA, QB, (i + 1) / n); uv = lambda x, y: '%s %s' % (f5((ax + x * k) / 4096), f5((ay + y * k) / 4096)); na, nb = [(0, cos(R_(v)), sin(R_(v))) for v in (a, b)]
        emit('sq %s %s %s %s 42 %s %s %s %s %s %s' % (F.P(cyl_(-.2, a, RQ)), F.P(cyl_(.2, a, RQ)), F.P(cyl_(.2, b, RQ)), F.P(cyl_(-.2, b, RQ)), uv(0, Y(a)), uv(W, Y(a)), uv(W, Y(b)), uv(0, Y(b)), F.D(na), F.D(nb)))
    for e in (-1, 1): F.loft([[(e * .2, C0[1] + .0, C0[2])] * 2, [cyl_(e * .2, a, RQ) for a in (QA, QB)]], BROWN) if 0 else [F.quad(cyl_(e * .2, lerp(QA, QB, i / 20), RQ), cyl_(e * .2, lerp(QA, QB, (i + 1) / 20), RQ), cyl_(e * .2, lerp(QA, QB, (i + 1) / 20), .06), cyl_(e * .2, lerp(QA, QB, i / 20), .06), BROWN) for i in range(20)]
    xm = lambda x: x * 1000 + W / 2; sl = [-.0705, -.0235, .0235, .0705]
    def slot(x, a, b, w, steel=1):
        p.fill(xm(x) - w / 2, Y(a), w, Y(b) - Y(a), '#060606'); A = [lerp(a, b, i / 24) for i in range(25)]
        if steel:
            for s in (-1, 1): F.sweep([cyl_(x + s * (w / 2000 + .0008), v, RQ - .001) for v in A], [(.0022, 0), (.0022, .0030), (.0012, .0040), (-.0012, .0040), (-.0022, .0030), (-.0022, 0)], METAL, up=[(0, cos(R_(v)), sin(R_(v))) for v in A], crease=.6)
    slot(-.157, -36, 44, 7, 0); [slot(x, -34, 34, 9, 0) for x in sl]; slot(.166, -38, 40, 12)
    for x, a, b, w in [(-.157, -35.5, 43.5, 7)] + [(x, -33.5, 33.5, 9) for x in sl]:  # light strips of cloth that close the slots, they meet in the middle under the lever
        A = [lerp(a, b, i / 24) for i in range(25)]; [F.loft([[cyl_(x + s * t * w / 2000, v, RQ + h) for t, h in ((1.08, .0004), (.95, .0022), (.50, .0018), (-.02, .0009))] for v in A], 45, open_=True, crease=.3) for s in (-1, 1)]
    for a, l in ((-34, 'DN'), (-29, 'ARM')): p.t(l, 19, Y(a), 3.2).box(26, Y(a) - 1, 9, 2)
    p.t('FLIGHT', 20, Y(9), 3.2).box(8, Y(12) - 1, 26, 2).t('DETENT', 20, Y(15), 3.2).t('UP', 20, Y(38), 3.2).box(12, Y(42) - 1, 20, 2)
    for i, l in enumerate(('UP', '1', '5', '10', '20', '25', '30')): y = Y(-33.5 + i * 11.2); p.t(l, 392, y, 3.6, al=2).box(376, y - .8, 6, 1.6)
    for x in (xm(-.047), xm(.047)):  # scales beside the lever slots
        for i in range(26): y = Y(-30 + i * 2.4); p.ln(x - 5, y, x - (5 - (7 if i % 5 == 0 else 4)), y); (i % 5 == 0) and p.t(str(5 - i // 5), x + 5.5, y, 2.6)
    [p.screw(x, Y(a), 2.4) for x in (56, 100, 300, 344) for a in (-42, 0, 46)]
    # the levers: black housings bent to the middle, cream grips side by side; reversers on their front. They turn about C0
    def M(x, t, r): return (x, C0[1] + r * cos(R_(t)), C0[2] + r * sin(R_(t)))  # t: angle to the rear, r: distance from the axis
    for i in range(4):
        x0 = sl[i]; x1 = (-.057, -.019, .019, .057)[i]; emit('pivot lev%d %s 1 0 0' % (i + 1, F.P(C0))); mesh('lev%d' % (i + 1)); w = .0125
        sec = lambda x, r, w, h, t: [add(M(x + a, t, r), (0, -sin(R_(t)), cos(R_(t))) if 0 else (0, -sin(R_(t)) * b, cos(R_(t)) * b)) for a, b in F.rrect(w * 2, h, .006, 3, .001)]
        F.loft([sec(x0, .150, .0055, .034, 0), sec(x0, .186, .0055, .036, 0)], METAL, 3); F.loft([sec(lerp(x0, x1, f), r, w_, h, t) for r, w_, h, t, f in ((.196, .0080, .030, 0, 0), (.200, .0145, .050, 0, 0), (.215, .0155, .060, 1, .1), (.240, .0158, .058, 1, .35), (.256, .0150, .046, 0, .7), (.264, .0120, .030, 0, .9))], BLACK, 3, crease=.3)
        F.loft([sec(lerp(x0, x1, f), r, .0032, h, t) for r, h, t, f in ((.255, .020, -1, .8), (.274, .016, 0, 1.))], BLACK, 3)  # arm of the grip
        g = [(-.0185, .0142), (-.0182, .0158), (-.0170, .0166), (-.0150, .0166), (-.0110, .0153), (-.0055, .0140), (0, .0135), (.0055, .0140), (.0110, .0153), (.0150, .0166), (.0170, .0166), (.0182, .0158), (.0185, .0142)]
        gc = M(x1, 1.5, .287); F.loft([[add(gc, (a, r * cos(v), r * 1.05 * sin(v))) for v in [2 * pi * j / 32 for j in range(32)]] for a, r in g], CREAM, 3, crease=.3)
        nn = norm((0, .60, .80)); pc = add(gc, nn, .0139); D7 = {0: (((0, 1), (0, -1)),), 1: (((-1, 1), (1, 1), (1, 0), (-1, 0), (-1, -1), (1, -1)),), 2: (((-1, 1), (1, 1), (1, 0), (-.4, 0)), ((1, 0), (1, -1), (-1, -1))), 3: (((1, -1), (1, 1)), ((-1, 1), (-1, 0), (1, 0)))}[i]; ey = norm(cross(nn, X)); ey = ey if ey[1] > 0 else mul(ey, -1)
        for l in D7:
            for a, b in zip(l, l[1:]): F.tube([add(add(pc, X, a[0] * .0026), ey, a[1] * .0046), add(add(pc, X, b[0] * .0026), ey, b[1] * .0046)], .0006, BLACK, 6)
        rv = [M(x1, t, r) for t, r in ((-7, .236), (-12, .262), (-12.6, .284))]; F.loft([[add(q, (a, b * .0, b)) for a, b in F.rrect(.007, .009, .002, 2, .0005)] for q in rv], BLACK, 3); F.loft([[add(M(x1, -12.8, .292), (a, r * .82 * cos(v), r * .74 * sin(v))) for v in [2 * pi * j / 28 for j in range(28)]] for a, r in g], CREAM, 3, crease=.3)
        if i in (1, 2):  # take-off and go-around: two ribbed keys side by side on the inner levers
            e = -1 if i == 1 else 1; kc = M(e * .0100, -5.5, .2640); nk = (0, cos(R_(-14)), sin(R_(-14))); tk = (0, -nk[2], nk[1]); FR_ = (X, nk, tk); F.cbox(add(kc, nk, -.006), (.012, .018, .010), BLACK, .002, FR_); F.cbox(add(kc, nk, .004), (.0170, .0060, .0170), 3, .0022, FR_)
            for k in range(6): F.cbox(add(add(kc, nk, .0072), tk, (k - 2.5) * .0025), (.0150, .0012, .0012), 3, .0004, FR_, n=1)
        if i in (0, 3): e = -1 if i == 0 else 1; F.disc(M(x0 + e * .0155, 2, .232), (e, 0, 0), .0085, .0035, 44, 24)  # autothrottle disconnect
        mesh('cabin')
        emit('hot thr %s .017' % F.P(M(x1, 1.5, .287)))
    def lab(a, b, t, off, w, text, up):  # black lettering on the side of a grip that looks to the pilots; a, b: lower and upper end on the middle line of the lever
        tn = (0, -sin(R_(t)), cos(R_(t))); a, b = add(a, tn, off), add(b, tn, off); d = norm(sub(a, b)); h = F.ln(sub(a, b)) * 1000; q = Panel(add(b, X, -w / 2), d, w * 1000, h, 3.6 if up else 6, at=LAB[text]); q.fill(0, 0, w * 1000, h, '#d3c7ae')
        if up: [q.t(l, w * 500, h * (i + .75) / len(text), 3.6, '#16130f', w=.15) for i, l in enumerate(text)]
        else: q.t(text, w * 500, h / 2, 6.2, '#16130f', w=.15)
        q.face()
    LAB = {'SPEED BRAKE': (2320, 3860), 'FLAP': (2420, 3860)}
    # speed brake: long cream handle on a steel bar, drawn at DOWN. Flaps: cream T-handle, drawn at UP
    emit('pivot sbLev %s 1 0 0' % F.P(C0)); mesh('sbLev'); t0 = -33; x = -.157; bar = lambda t, r, w, h: [add(M(x + a, t, r), (0, -sin(R_(t)) * b, cos(R_(t)) * b)) for a, b in F.rrect(w, h, min(w, h) * .35, 3, .0006)]
    F.loft([bar(t0, r, .0048, .012) for r in (.12, .20, .235)], METAL, 3); F.loft([bar(t, r, w, h) for t, r, w, h in ((t0, .230, .010, .012), (t0, .234, .013, .016), (t0 + .3, .275, .0145, .018), (t0 + .6, .325, .017, .020), (t0 + .6, .336, .0165, .019), (t0 + .6, .340, .012, .013))], CREAM, 3, crease=.3); lab(M(x, t0 + .3, .268), M(x, t0 + .6, .333), t0, .0110, .013, 'SPEED BRAKE', 1); mesh('cabin'); emit('hot sbrk %s .042' % F.P(M(x, t0, .285)))
    emit('pivot flLev %s 1 0 0' % F.P(C0)); mesh('flLev'); t0 = -33.5; x = .166; F.loft([bar(t0, r, .0046, .011) for r in (.12, .20, .236)], METAL, 3); F.loft([bar(t0, r, w, h) for r, w, h in ((.232, .034, .013), (.235, .038, .017), (.249, .038, .018), (.253, .035, .014))], CREAM, 3, crease=.3); lab(M(x, t0, .2365), M(x, t0, .2478), t0, .0093, .030, 'FLAP', 0); mesh('cabin'); emit('hot flaps %s .036' % F.P(M(x, t0, .240)))
    A = [lerp(-36, 38, i / 30) for i in range(31)]; upA = [(0, cos(R_(v)), sin(R_(v))) for v in A]; F.sweep([cyl_(.1560, v, RQ + .0002) for v in A], [(.0045, 0), (.0045, .0042), (.0035, .0050), (-.0035, .0050), (-.0045, .0042), (-.0045, 0)], 41, up=upA, crease=.8); F.sweep([cyl_(.1755, v, RQ + .0002) for v in A], [(.0045, 0), (.0045, .0050), (.0035, .0060), (-.0035, .0060), (-.0045, .0050), (-.0045, 0)], 41, up=upA, crease=.8)  # sector of the flap lever: two metal rails
    for i in range(6): v0, v1 = -33.5 + i * 11.2 + 1.6, -33.5 + (i + 1) * 11.2 - 1.6; F.sweep([cyl_(.1692, lerp(v0, v1, j / 5), RQ + .0002) for j in range(6)], [(.0022, 0), (.0022, .0050), (-.0022 + (.0012 if i % 2 else 0), .0050), (-.0022 + (.0012 if i % 2 else 0), 0)], 41, up=[(0, cos(R_(lerp(v0, v1, j / 5))), sin(R_(lerp(v0, v1, j / 5)))) for j in range(6)], crease=.8)  # between the detents: gates that the lever has to be lifted over
    for i in range(7): v = -33.5 + i * 11.2; F.cbox(cyl_(.1755, v, RQ + .0068), (.0050, .0030, .0035), 45, .0008, ((1, 0, 0), (0, cos(R_(v)), sin(R_(v))), (0, -sin(R_(v)), cos(R_(v)))), n=1)
    # cursor controls beside the flight computers
    for e in (-1, 1):
        zt = -14.632; q = Panel((e * .2325 - .0225, .4965 + .0012, zt), norm((0, -.0965, 1)), 45, 118, 3.4); q.paint(); q.block(0, 0, 45, 118, -3, 1.4, BROWN, ART); q.box(2, 2, 41, 114, '#15110d', .7); [q.screw(a, b, 2) for a in (6, 39) for b in (6, 112)]; q.circ(22.5, 26, 15.5, '-', LINE, .7).t('CURSOR', 22.5, 48, 3.0).t('CONTROL', 22.5, 53, 3.0); mesh('cabin')
        c = add(q.at(22.5, 26, 1.4), (0, 0, 0)); F.tube([add(c, (0, y, y * -.15)) for y in (0, .003, .004, .012, .020, .030, .032)], [.0125, .0125, .0095, .0088, .0088, .0098, .0085], CREAM, 28); F.disc(add(c, (0, .032, -.0048)), (0, 1, -.15), .0066, .0010, BLACK, 24); k_ = Panel(add(c, (-.006, .0332, -.0108)), norm((0, .15, 1)), 12, 12, 5, at=(2600, 3920)); k_.fill(0, 0, 12, 12, '#141210').t('SEL', 6, 6, 3.4).face()
# ---------------------------------------------------------------- fuel control panel
FA, FB = cyl_(0, QB, RQ), (0, .424, -14.244)
def fuel():
    d = norm(sub(FB, FA)); Hh = F.ln(sub(FB, FA)) * 1000; p = Panel(add(FA, X, -.2325), d, 465, Hh, 3.4); p.paint(); p.face(); y = Hh * .52; [p.screw(x, b, 2.4) for x in (52, 232, 300, 410) for b in (8, Hh - 7)]
    p.t('FUEL CONTROL', 180, 9, 3.4); xs = [133, 180, 227, 274]
    for i, x in enumerate(xs):
        p.circ(x, y - 19, 3, WH).t(str(i + 1), x, y - 19, 3.6, DK); p.circ(x, y, 12, '#15130f', LINE, .7); p.cyl(x, y, 9.5, 9, 0, 3, METAL, 28); p.part('mst%d' % i, x, y, 0, X); h = [(2, 5), (20, 5.2), (21, 8.4), (24, 9.4), (40, 10.6), (47, 10.2), (51, 7.5), (52, 4)]; F.loft([[add(p.at(x, y - 3 * z / 52, z), add(mul(p.u, r * cos(v) / 1000), p.d, r * sin(v) / 1000)) for v in [2 * pi * j / 28 for j in range(28)]] for z, r in h], BLACK, 3, crease=.35); p.end(); p.hot('eng', x, y, 15, 26)
    for x in ((xs[0] + xs[1]) / 2, (xs[2] + xs[3]) / 2): p.t('RUN', x, y - 13, 3).t('CUTOFF', x, y + 13, 3)
    p.box(312, 5, 128, Hh - 9, LINE, .8); p.fill(334, 3, 36, 4, BR).t('STAB TRIM', 352, 5, 3.2).fill(338, Hh - 6, 30, 4, BR).t('CUTOUT', 352, Hh - 4, 3); p.t('ON', 350, 13, 2.6).t('AUTO', 321, y, 2.6)
    for x in (338, 364): p.shade(x - 9, y - 21, 18, 40); p.block(x - 8.5, y - 20, 17, 38, 0, 6, 44); p.block(x - 7.5, y - 19, 15, 31, 6, 13, 18); p.block(x - 7.5, y + 4, 15, 8, 13, 16, 18)
    p.t('APL NOSE DN', 412, 12, 2.6).t('APL NOSE UP', 412, Hh - 10, 2.6); p.shade(396, y - 14, 32, 28); p.block(397, y - 13, 30, 26, 0, 4, BLACK); [p.block(x, y - 9, 11, 18, 4, 9, 44) for x in (400, 413)]
    # parking brake: a grey lever at the left side of the stand
    c = (-.2395, .462, -14.262); emit('pivot prk %s 1 0 0' % F.P(add(c, (0, -.030, 0)))); mesh('prk'); F.loft([[add(add(c, (0, y, z)), (a, 0, b)) for a, b in F.rrect(w, h, min(w, h) * .4, 4, .0005)] for y, z, w, h in ((-.045, 0, .005, .012), (0, .002, .006, .014), (.016, .005, .012, .020), (.032, .010, .015, .026), (.044, .014, .013, .024), (.050, .016, .007, .014))], 41, 3, crease=.3); mesh('cabin'); emit('hot park %s .026' % F.P(add(c, (0, .02, .006)))); p.t('PARKING BRAKE', 34, Hh - 12, 2.5).t('PULL', 34, Hh - 7.5, 2.8)
# ---------------------------------------------------------------- aft aisle stand
SA, SB = (0, .420, -14.236), (0, .3675, -13.778); AW = 465
def comm(p, x, y, led):
    p.rack(x, y, 146, 67, 2); p.t('ACT', x + 16, y + 11, 2.2).pb(x + 16, y + 20, '↕' if 0 else '←→', '', 9, 9, ts=2.6).t('STBY', x + 16, y + 28.5, 2.2); p.win(x + 56, y + 19, 58, 25, led)
    for i, l in enumerate(('VHF', 'DATA', 'HF')): p.pb(x + 34 + i * 15, y + 51, l, '', 12, 7, ts=2.3, face='#39342e'); [p.circ(x + 31 + i * 15 + j * 3, y + 42, .9, '#1c1a16') for j in range(3)]
    p.t('HF SENS', x + 82, y + 41, 1.9).rot(x + 82, y + 51, 5.6, 11); p.t('AM', x + 82, y + 60, 1.8)
    for i, l in enumerate(('1', '2', '3', '4', '5', '6', '7', '8', '9', 'RCL', '0', 'CLR')): p.rkey(x + 99 + (i % 3) * 13.4, y + 11.5 + (i // 3) * 14.2, l, 5.2, 2.2 if len(l) > 1 else 4.2)
    for i, l in enumerate('COMM'): p.t(l, x + 137.5, y + 16 + i * 5, 3)
def audio(p, x, y):
    p.rack(x, y, 146, 95, 3); T6 = ('L VHF', 'C VHF', 'R VHF', 'FLT', 'CAB', 'PA')
    for i in range(6): X_ = x + 26 + i * 19; p.pb(X_, y + 10, '', '', 14.5, 9.5, z=4.6); p.t(T6[i], X_, y + 19.2, 2.1); vol(p, X_, y + 27, -40 + (i * 37 % 90))
    for i in range(4): X_ = x + 45 + i * 19; p.pb(X_, y + 41, '', '', 14.5, 9.5, z=4.6); p.t(('L HF', 'R HF', 'L SAT', 'R SAT')[i], X_, y + 50.2, 2.1); vol(p, X_, y + 58, -30 + (i * 53 % 80))
    p.t('SPKR', x + 123, y + 50.2, 2.1); vol(p, x + 123, y + 58, 30); p.t('R/T', x + 22, y + 41, 2.3).tog(x + 22, y + 52, 0, 11, 3.6).t('INT', x + 22, y + 63, 2.3)
    p.sel_(x + 24, y + 80, '', deg(('L', -60), ('VOR', -20), ('R', 20), ('ADF', 65)), 20, 7.4, 12, R=1.9); vol(p, x + 48, y + 80, 0); p.sel_(x + 71, y + 80, '', deg(('V', -40), ('B', 0), ('R', 40)), 40, 7.4, 12, R=1.9); vol(p, x + 95, y + 80, 0); p.t('APP', x + 95, y + 71, 2.1); p.sel_(x + 119, y + 80, '', deg(('L', -60), ('C', -20), ('R', 20), ('MKR', 65)), 20, 7.4, 12, R=1.9)
def vol(p, x, y, a): p.circ(x, y, 5.6, '#1b1916'); p.cyl(x, y, 4.7, 4.2, 0, 9, 41, 22); s, c = sin(R_(a)), -cos(R_(a)); p.e('knob', x, y, 3.4, 9.6, a, 41, 2, .7, 3.6, BLACK)
def aisle():
    d = norm(sub(SB, SA)); Hh = F.ln(sub(SB, SA)) * 1000; p = Panel(add(SA, X, -AW / 2000), d, AW, Hh, 3.1, at=BIG['aisle']); p.paint(); p.face(); x0, x1, x2 = 9, 159.5, 310
    comm(p, x0, 2, (1156, 580, 1276, 632)); audio(p, x0, 70); comm(p, x0, 166, (1284, 580, 1404, 632)); comm(p, x2, 2, (1156, 580, 1276, 632)); audio(p, x2, 70)
    # signs, door, chime
    y = 234; p.rack(x0, y, 146, 57, 2); p.t('CABIN', x0 + 24, y + 9, 2.4).t('CHIME', x0 + 24, y + 13, 2.4).circ(x0 + 24, y + 29, 11, '#0c0c0c', LINE, .6).cyl(x0 + 24, y + 29, 8.6, 8, 0, 3.4, BLACK, 28).cyl(x0 + 24, y + 29, 5, 4.4, 3.4, 4.4, 44, 22)
    p.t('FLT DK DOOR', x0 + 62, y + 20, 2.2).pb(x0 + 62, y + 9.5, 'LOCK', 'FAIL', 15, 12, ts=2.4, ac='#54422a', bc='#54422a'); p.ln(x0 + 45, y + 50, x0 + 45, y + 22, x0 + 50, y + 18).ln(x0 + 79, y + 50, x0 + 79, y + 22, x0 + 74, y + 18); p.sel_(x0 + 62, y + 40, '', deg(('UNLKD', -55), ('AUTO', 0), ('DENY', 55)), 0, 8.4, 14, R=1.75)
    for nm, l, x, h in (('s_belts', 'SEATBELTS', 125, 'l_belts'), ('s_smoke', 'NO SMOKING', 97, 'l_smoke')): p.t(l, x0 + x, y + 9, 2.1).t('OFF', x0 + x - 9, y + 17, 1.9).t('ON', x0 + x + 9, y + 17, 1.9); p.ln(x0 + x - 5, y + 21, x0 + x - 6.5, y + 18.5).ln(x0 + x + 5, y + 21, x0 + x + 6.5, y + 18.5); p.part(nm, x0 + x, y + 32).knob(x0 + x, y + 32, 8.4, 14, 0).end().hot(h, x0 + x, y + 32, 14, 12)
    audio(p, x0, 292); p.rack(x0, 388, 146, Hh - 390, 2)
    # weather radar, third flight computer, trims
    p.rack(x1, 2, 146, 54, 2); p.t('LEFT', x1 + 22, 7, 2.1).t('RIGHT', x1 + 124, 51, 2.1)
    for a in (22, 124): p.circ(x1 + a, 29, 13, '-', LINE, .4); p.rot(x1 + a, 29, 8.4, 9, 20).rot(x1 + a, 29, 5.6, 17, -30); p.t('TILT', x1 + a, 45 if a < 50 else 12, 2.0).t('GAIN', x1 + a + 13, 14 if a < 50 else 44, 2.0)
    for r, L in enumerate((('TFR', 'WX', 'WX+T', 'MAP', 'GC'), ('', 'AUTO', 'L/R', 'TEST', ''), ('TFR', 'WX', 'WX+T', 'MAP', 'GC'))): [l and p.key(x1 + 43 + i * 15, 12 + r * 16, l, 11, 7.6, 2.2) for i, l in enumerate(L)]
    p.ln(x1 + 36, 20, x1 + 110, 20, x1 + 110, 36, x1 + 36, 36)
    y = 57; cdu(add(p.at(x1, y), p.n, .0005), d); p.on(); y = 287; p.rack(x1, y, 146, 101, 3)
    p.shade(x1 + 25, y + 6, 96, 18); p.block(x1 + 22, y + 4, 102, 22, 0, 2.4, BROWN); p.fill(x1 + 26, y + 7, 94, 16, '#15181a'); p.face(x1 + 26, y + 7, 94, 16, 2.6); p.t('RUDDER TRIM', x1 + 73, y + 9.6, 2.4); [p.ln(x1 + 73 + i * 3.6, y + 16.5, x1 + 73 + i * 3.6, y + (13 if i % 5 == 0 else 14.6), c=WH, w=.35) for i in range(-10, 11)]; [p.t(l, x1 + 73 + a * 3.6, y + 11.8, 2) for l, a in (('10', -10), ('5', -5), ('5', 5), ('10', 10))]; p.ln(x1 + 73, y + 17, x1 + 71.6, y + 19.4, x1 + 74.4, y + 19.4, x1 + 73, y + 17, c=WH, w=.6); p.t('NOSE LEFT', x1 + 40, y + 20.6, 2).t('NOSE RIGHT', x1 + 105, y + 20.6, 2)
    p.t('AILERON', x1 + 36, y + 34, 2.6).ln(x1 + 68, y + 32, x1 + 68, y + 90); p.t('LEFT', x1 + 14, y + 55, 2.2).t('WING', x1 + 14, y + 59, 2.2).t('DOWN', x1 + 14, y + 63, 2.2).t('RIGHT', x1 + 58, y + 55, 2.2).t('WING', x1 + 58, y + 59, 2.2).t('DOWN', x1 + 58, y + 63, 2.2)
    for a in (50, 68): p.circ(x1 + 36, y + a, 7.6, '-', LINE, .5); p.e('toggle', 'cabin', x1 + 36, y + a, 0, 14, 5, 0, 0)
    for e in (-1, 1): F.loft([[p.at(x1 + 36 + a * k, y + 59 + e * (20 + b * k), z) for a, b in ((-17, -1.2), (17, -1.2), (17, 1.2), (-17, 1.2))] for z, k in ((0, 1), (9, .95), (11, .85))], BROWN, 3, crease=.6)  # guards
    p.t('NOSE', x1 + 80, y + 40, 2.3).t('LEFT', x1 + 80, y + 44, 2.3).t('NOSE', x1 + 135, y + 40, 2.3).t('RIGHT', x1 + 135, y + 44, 2.3); K = (x1 + 107, y + 53); F.loft([[p.at(K[0] + r * f(v) * cos(v), K[1] + r * f(v) * sin(v), z) for v in [2 * pi * j / 72 for j in range(72)]] for z, r, f in ((0, 21, lambda v: 1), (4, 21, lambda v: 1), (6, 19.6, lambda v: 1), (8, 19.4, lambda v: 1 - .035 * (1 + cos(12 * v))), (21, 18.8, lambda v: 1 - .035 * (1 + cos(12 * v))), (24, 17.6, lambda v: 1), (25.4, 15, lambda v: 1))], CREAM, 3, crease=.45); p.block(K[0] - 1.6, K[1] - 14, 3.2, 28, 25.3, 25.7, BLACK)
    p.pb(x1 + 68, y + 87, 'CENTER' if 0 else '', '', 17, 17, z=6).t('CENTER', x1 + 88, y + 90, 2.6); p.rack(x1, 389, 146, Hh - 391, 2)
    # transponder, printer
    y = 166; p.rack(x2, y, 146, 57, 2); [p.rkey(x2 + 38 + (i % 3) * 13.4, y + 12 + (i // 3) * 13.6, l, 4.8, 2.2 if len(l) > 1 else 3.8) for i, l in enumerate(('1', '2', '3', '4', '5', '6', '7', '0', 'CLR'))]; p.win(x2 + 104, y + 13, 34, 13, (1690, 580, 1766, 620)); p.sel_(x2 + 100, y + 40, '', deg(('STBY', -90), ('XPNDR', -45), ('TA', 0), ('TA/RA', 45)), 45, 7, 12, R=1.9); p.t('XPNDR', x2 + 126, y + 30, 2.0).knob(x2 + 126, y + 40, 5.4, 10, -30).knob(x2 + 20, y + 40, 5, 10, 90); p.t('ABV', x2 + 20, y + 29, 2.0).t('BLW', x2 + 20, y + 51, 2.0); [p.t(l, x2 + 139, y + 14 + i * 4.6, 2.4) for i, l in enumerate('TCAS')]
    y = 224; hh = Hh - 226; p.rack(x2, y, 146, hh, 3); p.shade(x2 + 32, y + 6, 104, hh - 14); p.block(x2 + 33, y + 7, 102, hh - 16, 0, 5, BROWN); [p.block(x2 + a, y + b, 28, 12, 5, 8, BLACK) or p.block(x2 + a + 5, y + b + 7, 18, 5, 8, 10, BLACK) for a, b in ((94, 5), (102, hh - 24))]
    p.block(x2 + 12, y + 20, 19, 96, 0, 1.4, BROWN, ART); [p.pb(x2 + 21.5, y + 28 + i * 15.8, l, '', 14, 10, ts=2.6, z=4) for i, l in enumerate(('PWR', '', 'RESET', 'TEST', '', 'SLEW'))]; p.t('PRINTER', x2 + 21, y + 126, 2.4)
    return p
# ---------------------------------------------------------------- overhead panel
def overhead():
    oD = norm((0, -F.SL, -1)); oA = add(F.OHC, oD, -.70); p = Panel(oA, oD, 860, 700, 2.4, at=BIG['oh']); p.paint(); p.face(); p.block(0, 0, 860, 700, -60, -.1, BROWN); bp(p, 6, 4, 415, 236); bp(p, 439, 4, 415, 236); XL, XM, XR = 8, 286, 576; WL, WM, WR = 272, 284, 276; Y0 = 246
    for x, w in ((XL, WL), (XM, WM), (XR, WR)): p.box(x, Y0, w, 448, '#15110d', 1.2); [p.dzus(a, b) for a in (x + 6, x + w - 6) for b in (Y0 + 10, 302, 412, 514, 617, 686)]; p.box(x, Y0, w, 62, '#15110d', .9)
    # rearmost row: emergency transmitter, tests, emergency lights, audio of the observer, fuel transfer, light of the cabin; plain covers
    x = XL; p.box(x + 14, 256, 120, 42, '#15110d', .8); [p.screw(a, b, 2) for a in (x + 19, x + 129) for b in (261, 293)]; p.t('ELT', x + 44, 266, 2.8).circ(x + 44, 280, 3, '#0b0a09', '#8a857a', .5); p.shade(x + 66, 264, 42, 26); p.fill(x + 66, 264, 42, 26, '#0d0c0b'); p.tog(x + 87, 277, -.7, 11, 3.6); p.t('ON', x + 116, 268, 2).t('ARMED', x + 118, 277, 2).t('TEST', x + 117, 286, 2); p.box(x + 142, 256, 116, 42, '#15110d', .8); [p.screw(a, b, 2) for a in (x + 147, x + 253) for b in (261, 293)]
    x = XM; [(p.t(a, x + 34, b - 8.5, 2.1), p.circ(x + 34, b, 5.4, '#0b0a09', '#8a857a', .5), p.cyl(x + 34, b, 4.2, 3.9, 0, 4, BLACK, 18)) for a, b in (('FIRE/OVHT TEST', 268), ('SQUIB TEST', 290))]
    [p.ln(x + a, 256, x + a, 300, c='#efece2aa', w=.6) for a in (62, 116, 176, 222)]; p.t('EMER LIGHTS', x + 89, 257, 2.3).t('OFF', x + 71, 268, 2).t('ARMED', x + 71, 279, 2).t('ON', x + 71, 290, 2); p.tog(x + 91, 279, 0, 12, 4); p.block(x + 83, 263, 16, 5, 0, 22, 3).block(x + 83, 268, 2.4, 24, 0, 20, 3).block(x + 96.6, 268, 2.4, 24, 0, 20, 3)
    p.t('OBS AUDIO SYSTEM', x + 146, 257, 2.2).t('NORM', x + 146, 265, 2).t('CAPT', x + 128, 279, 2).t('F/O', x + 163, 279, 2).tog(x + 146, 279, 0, 15, 4.4); p.t('SERV INTPH', x + 199, 257, 2.2).t('ON', x + 199, 266, 2).t('OFF', x + 199, 293, 2).tog(x + 199, 279, -.7, 12, 4); p.t('FUEL XFER', x + 251, 257, 2.2).t('MAIN 1 & 4', x + 251, 261.5, 2.2); p.pb(x + 251, 279, 'ON', '', 21, 15, ts=2.6, z=5, ac=WH)
    x = XR; p.box(x + 14, 256, 128, 42, '#15110d', .8); [p.screw(a, b, 2) for a in (x + 19, x + 137) for b in (261, 293)]; p.t('CABIN/FLOOD LIGHTING', x + 206, 258, 2.4).t('MASTER PWR', x + 180, 266, 2.1).pb(x + 180, 279, 'ON', '', 15, 13.5, ts=2.3, z=4.6, ac=WH).t('FLOOD', x + 230, 266, 2.1).tog(x + 230, 279, -.7, 12, 4).t('OFF', x + 230, 293, 2)
    p = Panel(add(oA, oD, .062), oD, 860, 638, 2.4, at=(BIG['oh'][0], BIG['oh'][1] + 148.8))  # everything else lies 62 mm further forward, up to the front edge, on the same picture
    al = lambda x, y, l, a='', b='', w=15, h=13.5, lm='': p.t(l, x, y - h / 2 - 3, 2.3) and p.pb(x, y, a, b, w, h, ts=2.4, z=4.6, ac=WH, bc='#6a5228', lamp=lm or ('x' + b if 'x' + b in CELL else ''))  # lm: amber light while the engines stand still; the others light up only with IND LTS on TEST
    grp = lambda x, y, w, t: (p.ln(x, y + 4, x, y, x + w, y, x + w, y + 4), p.fill(x + w / 2 - len(t) * 1.6 - 2, y - 2.4, len(t) * 3.2 + 4, 4.8, BR), p.t(t, x + w / 2, y, 2.9))
    sel = lambda x, y, l, m, a=0, r=8.6: p.sel_(x, y, l, m, a, r, 16, 2.5, ty=y - r * 2.6)
    OAO = deg(('OFF', -50), ('AUTO', 0), ('ON', 50))
    # left: engine control, inertial, electrical, hydraulic, cockpit lights
    x = XL; grp(x + 20, 256, 120, 'ELEC ENG CONTROL'); [al(x + 32 + i * 32, 274, str(i + 1), 'NORM', 'ALTN') for i in range(4)]; grp(x + 158, 256, 100, 'IRS'); [sel(x + 172 + i * 36, 292, 'LCR'[i], deg(('OFF', -60), ('ALN', -20), ('NAV', 20), ('ATT', 60)), 20, 8) for i in range(3)]
    grp(x + 14, 320, 244, 'ELECTRICAL'); sel(x + 34, 348, 'STBY PWR', OAO, 0, 8); al(x + 72, 344, 'UTILITY L', 'ON', 'OFF'); al(x + 104, 344, 'UTILITY R', 'ON', 'OFF'); al(x + 138, 344, 'BATTERY', 'ON', 'OFF'); [al(x + 172 + i * 26, 344, l, 'AVAIL', 'ON') for i, l in enumerate(('EXT 1', 'EXT 2', 'APU 1', 'APU 2'))]
    for i in range(4): X_ = x + 40 + i * 62; p.ln(X_, 366, X_, 420, c='#efece2aa', w=.8); al(X_, 378, 'BUS TIE', 'AUTO', 'ISLN'); al(X_, 404, 'GEN CONT %d' % (i + 1), 'ON', 'OFF', lm='oOFF'); p.t('DRIVE DISC', X_, 420, 2.2).guard(X_, 430, 15, 12, 52, 8)
    p.ln(x + 40, 366, x + 226, 366, c='#efece2aa', w=.8); grp(x + 14, 450, 244, 'HYDRAULIC')
    for i in range(4): X_ = x + 40 + i * 62; p.pb(X_, 463, '', '', 18, 8, z=1.2, lamp='oSYS_FAULT'); al(X_, 483, 'ENG PUMP %d' % (i + 1), 'ON', 'PRESS', lm='oPRESS'); p.fill(X_ - 8, 494, 16, 5, '#1c1a17'); sel(X_, 530, 'DEMAND %d' % (i + 1), deg(('OFF', -70), ('AUTO', -20), ('ON', 25), ('AUX', 70)), -20, 10)
    p.ln(x + 14, 552, x + 258, 552)
    p.t('STORM', x + 24, 572, 2.6).t('ON', x + 24, 578, 2.2).tog(x + 24, 590, -.8, 14, 4.8).t('OFF', x + 24, 603, 2.2); p.t('DOME', x + 178, 572, 2.6).t('OFF', x + 164, 584, 2.2).t('BRT', x + 192, 584, 2.2).arc(x + 178, 592, 14, -70, 70); p.part('s_dome', x + 178, 592).knob(x + 178, 592, 9.4, 16, 0).end().hot('l_dome', x + 178, 592, 15, 14)
    for X_, l1, l2 in ((72, 'CKT BREAKER', 'OVHD PNL'), (231, 'AISLE STAND', 'PNL')): p.t(l1, x + X_, 572, 2.4).t(l2, x + X_, 577, 2.4).arc(x + X_, 592, 13.5, -130, 130).rot(x + X_, 592, 9, 15, 30)
    p.t('GLARESHIELD', x + 125, 572, 2.4).t('FLOOD', x + 125, 577, 2.4).arc(x + 125, 592, 13.5, -130, 130); p.part('kflood', x + 125, 592).rot(x + 125, 592, 9, 15, 0).end().hot('flood', x + 125, 592, 15, 12)
    # middle: fire, start, fuel, ice, wipers, landing lights
    x = XM; p.shade(x + 10, 262, WM - 20, 44); p.fill(x + 10, 262, WM - 20, 44, '#4a3f33')
    for X_, l in ((40, '1'), (104, '2'), (180, '3'), (244, '4')): p.t(l, x + X_, 257, 4); p.block(x + X_ - 4, 270, 8, 12, 0, 20, METAL); p.shade(x + X_ - 13, 278, 26, 24); p.block(x + X_ - 12, 279, 24, 22, 0, 24, 41); p.block(x + X_ - 10.5, 281, 21, 18, 24, 25.5, 44)
    p.t('ENG FIRE', x + 142, 257, 3); p.t('APU', x + 142, 268, 2.6).block(x + 133, 272, 18, 26, 0, 18, 44); p.t('BTL A DISCH', x + 72, 311, 2.1).t('BTL B DISCH', x + 212, 311, 2.1)
    grp(x + 16, 320, 116, 'ENGINE START'); [(p.t(str(i + 1), x + 30 + i * 29, 327, 3), p.circ(x + 30 + i * 29, 342, 9.5, '#15130f', LINE, .5), p.cyl(x + 30 + i * 29, 342, 5, 5, 0, 12, METAL, 20), p.cyl(x + 30 + i * 29, 342, 7.4, 8.4, 12, 24, BLACK, 28)) for i in range(4)]; al(x + 160, 342, 'AUTOSTART', 'ON'); grp(x + 184, 320, 84, 'FUEL JETTISON'); p.rot(x + 200, 342, 7.6, 14, 20); p.t('REMAIN', x + 200, 329, 2.1); [p.guard(x + 226 + i * 24, 342, 15, 18, 18 if i else 52, 9).t('NOZZLE ' + 'LR'[i], x + 226 + i * 24, 329, 2.1) for i in range(2)]
    grp(x + 16, 368, 252, 'FUEL'); p.ln(x + 46, 384, x + 238, 384, c='#efece2aa', w=1)
    for X_, i in ((46, 1), (110, 2), (174, 3), (238, 4)): p.t('X FEED %d' % i, x + X_, 375, 2.2).pb(x + X_, 385, 'ON', 'VALVE', 15, 12, ts=2.3, z=4.6, ac=WH, bc='#6a5228', lamp='xVALVE'); p.ln(x + X_, 392, x + X_, 402, c='#efece2aa', w=1)
    for X_, i in ((46, 1), (110, 2), (174, 3), (238, 4)): p.box(x + X_ - 20, 402, 40, 46); p.fill(x + X_ - 11, 400, 22, 4, BR).t('MAIN %d' % i, x + X_, 402, 2.6); [p.pb(x + X_, 415 + k * 20, 'ON', 'PRESS', 15, 12, ts=2.3, z=4.6, ac=WH, bc='#6a5228', lamp='xPRESS') for k in range(2)]; p.t('FWD', x + X_ - 14.5, 415, 2).t('AFT', x + X_ - 14.5, 435, 2)
    for X_, l in ((78, 'OVRD 2'), (142, 'CTR L  R'), (206, 'OVRD 3')): p.t(l, x + X_, 453, 2.3); [p.pb(x + X_ + e * 8.5, 463, 'ON', '', 14, 12, ts=2.3, z=4.6, ac=WH) for e in (-1, 1)]
    grp(x + 16, 480, 252, 'ANTI-ICE'); [al(x + 32 + i * 27, 500, 'NAC %d' % (i + 1), 'AUTO', 'ON') for i in range(4)]; al(x + 146, 500, 'WING', 'AUTO', 'ON'); [al(x + 186 + i * 27, 500, l, 'ON', 'INOP') for i, l in enumerate(('W HEAT L', 'W HEAT R'))]; p.t('WSHLD AIR', x + 250, 487, 2.1).tog(x + 250, 500, -.8, 12, 4)
    for X_, l in ((36, 'WIPER L'), (248, 'WIPER R')): sel(x + X_, 542, l, deg(('OFF', -50), ('LOW', 0), ('HI', 50)), -50, 9)
    p.t('WASHER', x + 142, 524, 2.4); [p.pb(x + 142 + e * 14, 535, 'LR'[e > 0], '', 13, 12, ts=2.6, z=4.6) for e in (-1, 1)]
    def lever(p, id_, x, y, l, hot, on='ON', off='OFF', w=0): p.t(l, x, y - 21, 2.5).t(on, x, y - 15, 2.2).t(off, x, y + 14, 2.2).circ(x, y, 7.6, '#0a0a0a', LINE, .5); emit('pivot s_%s %s 1 0 0' % (id_, F.P(p.at(x, y)))); mesh('s_' + id_); p.cyl(x, y, 2.4, 2.4, 0, 14, METAL, 18); F.loft([[p.at(x + a, y + b, z) for a, b in F.rrect(q, h, min(q, h) * .45, 4, .3)] for z, q, h in ((12, 5, 4.6), (13, 6.4 + w, 5.6), (24, 8 + w, 6.6), (27, 7.4 + w, 6), (28, 5 + w, 4))], CREAM, 3, crease=.35); p.end(); p.hot(hot, x, y, 11, 16)
    p.ln(x + 12, 566, x + 134, 566).fill(x + 58, 563, 30, 6, BR).t('LANDING', x + 73, 566, 3); p.t('OUTBD', x + 38, 573, 2.4).t('INBD', x + 107, 573, 2.4); [lever(p, i, x + X_, 602, l, h) for i, X_, l, h in (('land', 24, 'L', 'l_land'), ('land2', 52, 'R', 'l_land2'), ('land3', 94, 'L', 'l_land'), ('land4', 122, 'R', 'l_land'))]
    p.t('RWY', x + 174, 571, 2.5).t('TURNOFF', x + 174, 575.5, 2.5); lever(p, 'rto', x + 162, 602, 'L', 'l_rto'); lever(p, 'rto2', x + 186, 602, 'R', 'l_rto'); lever(p, 'nose', x + 240, 602, 'TAXI', 'l_nose', 'T.O')
    # right: oxygen, yaw damper, cabin altitude, temperature, bleed air, outside lights
    x = XR; al(x + 26, 274, 'PASS OXY', 'NORM', 'ON'); p.guard(x + 26, 274, 17, 16, 18, 8); grp(x + 52, 256, 60, 'YAW DAMPER'); al(x + 68, 274, 'UPPER', 'ON', 'INOP'); al(x + 96, 274, 'LOWER', 'ON', 'INOP'); grp(x + 124, 256, 136, 'CARGO FIRE'); [al(x + 140 + i * 26, 274, l, 'ARM') for i, l in enumerate(('FWD', 'AFT', 'MAIN'))]; p.guard(x + 226, 274, 16, 17, 18, 9).t('DISCH', x + 226, 262, 2.2)
    grp(x + 16, 296, 244, 'CABIN ALTITUDE CONTROL'); p.t('OUTFLOW L', x + 40, 306, 2.2).tog(x + 40, 322, 0, 12, 4.2).t('OUTFLOW R', x + 74, 306, 2.2).tog(x + 74, 322, 0, 12, 4.2); al(x + 112, 322, 'MAN L', 'ON'); al(x + 140, 322, 'MAN R', 'ON'); p.t('LDG ALT', x + 182, 307, 2.3).rot(x + 182, 322, 9, 14, 0); sel(x + 230, 326, 'AUTO SEL', deg(('A', -45), ('NORM', 0), ('B', 45)), 0, 8.4)
    grp(x + 16, 348, 244, 'TEMPERATURE'); [sel(x + 46 + i * 62, 380, l, deg(('C', -80), ('AUTO', 0), ('W', 80)), a, 9) for i, (l, a) in enumerate((('FLT DECK', 0), ('PASS TEMP', 0), ('UPR DECK', 10), ('LWR LOBE', -10)))]; [al(x + 46 + i * 62, 410, l, 'ON', b) for i, (l, b) in enumerate((('ZONE RST', 'FAULT'), ('TRIM AIR', 'OFF'), ('RECIRC', 'OFF'), ('GASPER', 'OFF')))]
    grp(x + 16, 432, 244, 'BLEED AIR'); [sel(x + 46 + i * 62, 464, 'PACK %d' % (i + 1), deg(('OFF', -60), ('NORM', -15), ('A', 25), ('B', 60)), -15, 9.6) for i in range(3)]; al(x + 236, 462, 'PACK RST', 'FAULT'); p.ln(x + 40, 496, x + 240, 496, c='#efece2aa', w=1); [al(x + X_, 496, l, 'OPEN', 'VALVE') for X_, l in ((88, 'L ISLN'), (140, 'APU'), (192, 'R ISLN'))]
    for i in range(4): X_ = x + 40 + i * 66.6; p.ln(X_, 496, X_, 516, c='#efece2aa', w=1); al(X_, 524, 'ENG %d' % (i + 1), 'ON', 'OFF', lm='oOFF'); p.t('HI STAGE', X_, 536, 2)
    p.ln(x + 14, 552, x + 262, 552)
    for i, (id_, l, h, on) in enumerate((('beacon', 'BEACON', 'l_beacon', 'BOTH'), ('nav', 'NAV', 'l_nav', 'ON'), ('strobe', 'STROBE', 'l_strobe', 'ON'), ('wing', 'WING', 'l_wing', 'ON'), ('logo', 'LOGO', 'l_nav', 'ON'), ('ann', 'IND LTS', 'l_ann', 'TEST'))): lever(p, id_, x + 26 + i * 44, 602, l, h, on)
def breakers():  # the long breaker panels behind the switches: two columns, between them a sunk strip with the handle of the smoke outlet
    oD = norm((0, -F.SL, -1)); L = round((F.OHL - .70) * 1000); p = Panel(add(F.OHC, oD, -F.OHL), oD, 860, L, .85, at=BIG['brk']); p.paint('#5b4f42'); p.face(0, 0, 388, L).face(472, 0, 388, L); p.block(0, 0, 860, L, -60, -22, BROWN); [p.block(a, 0, 3, L, -22, 0, BROWN) for a in (385, 472)]
    for i in range(3): [bp(p, x, 62 + i * 268, 378, 246) for x in (6, 476)]
    [p.screw(a, 56 + i * 268, 3) for a in (14, 200, 380, 480, 660, 846) for i in range(4)]; Y = L - 150; p.block(398, Y, 64, 92, -22, 2, BROWN); p.block(410, Y + 12, 40, 34, 2, 5, 44); p.block(418, Y + 20, 24, 18, 5, 6.5, 12 if 0 else 41); p.cyl(430, Y + 72, 9, 9, 2, 16, BLACK, 24); p.t('SMOKE EVAC', 430, Y + 100, 5); [p.block(404, 30 + i * 150, 52, 120, -22, -17, 44) for i in range(5)]
def bp(p, x, y, w, h):  # circuit breakers: rows of black buttons with a ring, bars with the names of the systems above them
    p.box(x, y, w, h, '#15110d', 1.2); p.fill(x + 1, y + 1, w - 2, h - 2, '#4e4438'); names = ('FLT CONT', 'HYDRAULIC', 'STAB TRIM', 'WSHLD', 'VHF', 'NAV RADIO', 'LANDING GEAR', 'OXYGEN', 'ELEC', 'AILERON', 'FUEL', 'FIRE', 'EIU', 'ADC', 'COMM', 'IRS')
    for r in range(8):
        Y = y + 20 + r * 28; n = round((w - 16) / 26.6); p.fill(x + 6, Y - 15, w - 12, 8, '#3a3229'); k = 0; i = 0
        while k < n: m = 2 + (r * 5 + k * 3 + int(x)) % 4; m = min(m, n - k); X0, X1 = x + 20 + k * 26.6, x + 20 + (k + m - 1) * 26.6; p.ln(X0, Y - 7, X0, Y - 11, X1, Y - 11, X1, Y - 7, c='#8a857a', w=.5); t = names[(r * 3 + i * 5 + int(x)) % len(names)]; m > 2 and p.fill((X0 + X1) / 2 - len(t) * 1.25, Y - 13, len(t) * 2.5, 4, '#3a3229').t(t, (X0 + X1) / 2, Y - 11, 2.4, c='#8c877c'); k += m; i += 1
        for i in range(n):
            if (i * 7 + r * 3 + int(x)) % 17 in (4, 9) or (i * 5 + r * 11 + int(y)) % 23 == 3: continue
            col = {2: '#c9781e', 9: '#c9781e', 14: '#a82a1c'}.get((i * 13 + r * 7 + int(x) + int(y)) % 29)  # collars on breakers that are not to be touched
            if col: p.cyl(X_ if 0 else x + 20 + i * 26.6, Y, 6.2, 6.0, 0, 2.6, 18 if col == '#a82a1c' else 63, 14)
            X_ = x + 20 + i * 26.6; p.circ(X_, Y, 6.8, '#0c0b0a', '#8a857a', .5); p.cyl(X_, Y, 4.6, 4.3, 0, 7.5, BLACK, 12); p.t('%d' % (3, 5, 7, 10, 15)[(i * 3 + r) % 5], X_ + 9.5, Y + 5, 2.2, c='#8c877c')  # lettering below the limit of letterglow: no lamps behind these panels
# ----------------------------------------------------------------
HEAD = '''eye -.55 3.93 -30.16
art 4096 %s
screwcolour #b9b3a4 #5a5348''' % BR
CELLS = 'mLNAV 1920 896,mVNAV 1984 896,mFLCH 768 928,ndWPT 832 928,ndSTA 896 928,gpws 768 896,eENG 832 896,eSTAT 896 896,eFUEL 960 896,eGEAR 1024 896,ndARPT 1088 896,terr 1152 896,mTHR 1216 896,mSPD 1280 896,mHDGH 1344 896,mVS 1408 896,mALTH 1472 896,mLOC 1536 896,mAPP 1600 896,mCMDL 1664 896,mCMDC 1728 896,mCMDR 1792 896,bwarn 1856 896,oOFF 960 928,oPRESS 1024 928,oSYS_FAULT 1088 928,xOFF 1152 928,xALTN 1216 928,xISLN 1280 928,xVALVE 1344 928,xPRESS 1408 928,xINOP 1472 928,xFAULT 1536 928,xBRAKE_SOURCE 1600 928'
CELL = {c.split()[0]: (int(c.split()[1]), int(c.split()[2])) for c in CELLS.split(',')}
def write(path):
    F.OUT.clear(); [emit(l) for l in HEAD.split('\n')]; [emit('lampcell ' + c) for c in CELLS.split(',')]; F.MESH[0] = 'cabin'; emit('mesh cabin'); board(); mcp(); ends(); forward(); quadrant(); fuel(); aisle(); overhead(); breakers(); mesh('cabin')
    L = open(path, encoding='utf8').read().split('\n'); a, b = (next(i for i, l in enumerate(L) if l.startswith(m)) for m in ('# panels begin', '# panels end')); L[a + 1:b] = F.OUT; open(path, 'w', encoding='utf8').write('\n'.join(L)); print(len(F.OUT), 'lines', sum(map(len, F.OUT)), 'characters, art picture %.0f %% used' % (OCC.mean() * 100))
if __name__ == '__main__': write(sys.argv[1])
