'use strict';
// ============================================================================ Prozedurales Flugzeugmodell (x rechts, y oben, z hinten)
class MB {
  constructor() { this.v = []; }
  tri(a, b, c, m, n, uv) { const N = n || V.norm(V.cross(V.sub(b, a), V.sub(c, a))); [a, b, c].forEach((p, i) => { const nn = Array.isArray(N[0]) ? N[i] : N, u = uv ? uv[i] : [0, 0]; this.v.push(p[0], p[1], p[2], nn[0], nn[1], nn[2], u[0], u[1], m); }); return this; }
  quad(a, b, c, d, m, uv) { const n = V.norm(V.cross(V.sub(b, a), V.sub(d, a))); this.tri(a, b, c, m, n, uv && [uv[0], uv[1], uv[2]]); this.tri(a, c, d, m, n, uv && [uv[0], uv[2], uv[3]]); return this; }
  // Ringe (geschlossene Punktlisten) zu glatter Haut verbinden
  loft(rings, m, { cap0 = false, cap1 = false, closed = true, crease = 0.45 } = {}) {
    const R = rings.length, K = rings[0].length, P = (i, j) => rings[i][closed ? (j + K) % K : clamp(j, 0, K - 1)], J = closed ? K : K - 1;
    const fn = (i, j) => { const a = P(i, j), b = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1); const n = V.cross(V.sub(c, a), V.sub(d, b)); return V.len(n) > 1e-10 ? V.norm(n) : [0, 0, 0]; };
    const F = []; for (let i = 0; i < R - 1; i++) { F.push([]); for (let j = 0; j < J; j++) F[i].push(fn(i, j)); }
    const N = (i, j, ref) => { let s = [0, 0, 0]; for (const a of [i - 1, i]) for (const b of [j - 1, j]) { if (a < 0 || a >= R - 1) continue; let bb = b; if (closed) bb = (b + K) % K; else if (b < 0 || b >= J) continue; const f = F[a][bb]; if (V.dot(f, ref) > crease) s = V.add(s, f); } return V.len(s) > 1e-6 ? V.norm(s) : ref; };
    for (let i = 0; i < R - 1; i++) for (let j = 0; j < J; j++) { const f = F[i][j]; if (!V.len(f)) continue; const a = P(i, j), b = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1), na = N(i, j, f), nb = N(i + 1, j, f), nc = N(i + 1, j + 1, f), nd = N(i, j + 1, f); this.tri(a, b, c, m, [na, nb, nc]); this.tri(a, c, d, m, [na, nc, nd]); }
    for (const [on, r] of [[cap0, rings[0]], [cap1, rings[R - 1]]]) if (on) { const c = V.mul(r.reduce((s, p) => V.add(s, p), [0, 0, 0]), 1 / r.length); for (let j = 0; j < K; j++) this.tri(c, r[j], r[(j + 1) % K], m); }
    return this;
  }
  tube(pts, rad, m, seg = 8, asp = 1, caps = true) { // Röhre entlang Punkten, asp streckt entlang z
    const rings = pts.map((p, i) => { const d = V.norm(V.sub(pts[Math.min(i + 1, pts.length - 1)], pts[Math.max(i - 1, 0)])); let u = Math.abs(d[2]) > .8 ? [1, 0, 0] : [0, 0, 1]; const s = V.norm(V.cross(d, u)); u = V.cross(s, d); const r = Array.isArray(rad) ? rad[i] : rad; const o = []; for (let k = 0; k < seg; k++) { const a = k / seg * 6.28318; o.push(V.add(p, V.add(V.mul(s, Math.cos(a) * r), V.mul(u, Math.sin(a) * r * asp)))); } return o; });
    return this.loft(rings, m, { cap0: caps, cap1: caps });
  }
  box(c, s, m, rot) { const h = V.mul(s, .5), q = rot ? Q.mat(rot) : null, P = (x, y, z) => { const p = [x * h[0], y * h[1], z * h[2]]; return V.add(c, q ? R3.mul(q, p) : p); };
    for (const [a, b, d, e] of [[[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]], [[1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1]], [[-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1]], [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1]], [[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1]]]) this.quad(P(...a), P(...b), P(...d), P(...e), m); return this; }
  wheel(c, r, w, m = 5) { const pr = [[-.5, .55], [-.5, .82], [-.38, .96], [0, 1], [.38, .96], [.5, .82], [.5, .55]], rings = []; for (let i = 0; i <= 20; i++) { const a = i / 20 * 6.28318; rings.push(pr.map(p => [c[0] + p[0] * w, c[1] + Math.cos(a) * p[1] * r, c[2] + Math.sin(a) * p[1] * r])); } this.loft(rings, m, { closed: false }); this.tube([[c[0] - w * .42, c[1], c[2]], [c[0] + w * .42, c[1], c[2]]], r * .56, 4, 14); return this; }
  add(o, f) { for (let i = 0; i < o.v.length; i += 9) { const p = f([o.v[i], o.v[i + 1], o.v[i + 2]]), q = f([o.v[i] + o.v[i + 3] * .01, o.v[i + 1] + o.v[i + 4] * .01, o.v[i + 2] + o.v[i + 5] * .01]), n = V.norm(V.sub(q, p)); this.v.push(...p, ...n, o.v[i + 6], o.v[i + 7], o.v[i + 8]); } return this; }
}
const naca = (t, x) => 5 * t * (.2969 * Math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4);
const camber = (m, x) => m ? (x < .4 ? m / .16 * (.8 * x - x * x) : m / .36 * (.2 + .8 * x - x * x)) : 0;
function foilRing(sec, c0, c1, vertical, nose) { // sec: {p:[x,y,zLE], c, t, m, tw}
  const n = 14, pts = [], X = i => { const k = i / n; return c0 + (c1 - c0) * (c0 === 0 ? k * k * (1.6 - .6 * k) : k); };
  const at = (x, s) => { let y = camber(sec.m || 0, x) + s * Math.max(naca(sec.t, x), .0012), z = x; if (nose && x < c0 + nose) { const k = 1 - (x - c0) / nose; y = camber(sec.m || 0, x) + s * naca(sec.t, x) * Math.sqrt(Math.max(1 - k * k, .02)); } const tw = sec.tw || 0, yy = y - (z - .25) * tw; return vertical ? [sec.p[0] + yy * sec.c, sec.p[1], sec.p[2] + z * sec.c] : [sec.p[0], sec.p[1] + yy * sec.c, sec.p[2] + z * sec.c]; };
  for (let i = 0; i <= n; i++) pts.push(at(X(i), 1)); for (let i = n; i >= (c0 === 0 ? 1 : 0); i--) pts.push(at(X(i), -1)); return pts;
}
const surf = (mb, secs, c0, c1, m, vert, nose) => mb.loft(secs.map(s => foilRing(s, c0, c1, vert, nose)), m, { cap0: true, cap1: true, crease: .6 });

function buildAircraft() {
  const P = {};
  // ---------------- Rumpf
  const K = [ // z, cy, halbe Breite, oben, unten, Exponent
    [-2.20, -.02, .30, .22, .26, 2.6], [-2.12, -.02, .39, .29, .33, 2.8], [-1.90, -.02, .47, .355, .40, 3], [-1.50, -.02, .525, .40, .47, 3.1], [-1.06, -.02, .55, .435, .52, 3.2], [-.98, -.02, .555, .50, .53, 3.2],
    [-.40, -.02, .57, .935, .54, 3.6], [-.25, -.02, .57, .96, .54, 3.8], [.40, -.02, .57, .96, .54, 3.8], [1.15, 0, .53, .93, .50, 3.6], [1.35, .02, .50, .86, .47, 3.2], [2.15, .06, .37, .52, .37, 2.6], [2.6, .08, .315, .42, .31, 2.4], [3.6, .13, .20, .27, .22, 2.2], [4.6, .17, .105, .15, .13, 2.1], [5.15, .18, .055, .10, .09, 2], [5.3, .18, .02, .05, .04, 2]];
  const zs = []; for (let i = 0; i < K.length - 1; i++) { const n = Math.max(1, Math.round((K[i + 1][0] - K[i][0]) / .09)); for (let k = 0; k < n; k++) zs.push(lerp(K[i][0], K[i + 1][0], k / n)); } zs.push(5.3);
  const at = z => { let i = 0; while (i < K.length - 2 && z > K[i + 1][0]) i++; const t = clamp((z - K[i][0]) / (K[i + 1][0] - K[i][0]), 0, 1); return K[i].map((v, k) => lerp(v, K[i + 1][k], t)); };
  const ring = z => { const s = [0, 0, 0, 0, 0, 0]; let w = 0; for (const [o, g] of z > -1.3 && z < 5 ? [[-.05, .25], [0, .5], [.05, .25]] : [[0, 1]]) { at(z + o).forEach((v, k) => s[k] += v * g); w += g; } const o = []; for (let j = 0; j < 48; j++) { const a = j / 48 * 6.28318, c = Math.cos(a), n = Math.sin(a), e = 2 / s[5]; o.push([Math.sign(c) * Math.abs(c) ** e * s[2], s[1] + Math.sign(n) * Math.abs(n) ** e * (n > 0 ? s[3] : s[4]), z]); } return o; };
  const f = new MB(); f.loft(zs.map(ring), 0, { cap0: true, crease: .3 });
  // Spinner, Auspuff, Lufteinlässe kommen aus dem Shader
  const spin = []; for (let i = 0; i <= 8; i++) { const k = i / 8, r = .155 * Math.sqrt(1 - k * k * .995), o = []; for (let j = 0; j < 20; j++) o.push([Math.cos(j / 20 * 6.28318) * r, Math.sin(j / 20 * 6.28318) * r, -2.22 - k * .30]); spin.push(o); }
  f.tube([[.22, -.45, -1.55], [.24, -.60, -1.45]], .03, 4, 8);
  // ---------------- Tragfläche
  const dih = 1.73 * DEG, wy = x => .985 + Math.abs(x) * Math.tan(dih), chord = x => Math.abs(x) < 2.55 ? 1.63 : lerp(1.63, 1.12, (Math.abs(x) - 2.55) / 2.95), zle = x => -.47 + (1.63 - chord(x)) * .27, tw = x => (1.5 - 3 * Math.abs(x) / 5.5) * DEG;
  const S = x => ({ p: [x, wy(x), zle(x)], c: chord(x), t: .12, m: .02, tw: tw(x) }), rngX = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => S(lerp(a, b, i / n)));
  surf(f, rngX(-.57, .57, 2), 0, 1, 1); 
  for (const s of [-1, 1]) {
    surf(f, rngX(.57 * s, 2.55 * s, 4), 0, .70, 1); surf(f, rngX(2.55 * s, 5.18 * s, 6), 0, .74, 1);
    const tip = [S(5.18 * s), S(5.36 * s), S(5.46 * s), S(5.5 * s)]; tip[1].t = .105; tip[2].t = .07; tip[3].t = .02; tip.forEach((q, i) => { const k = [0, .04, .14, .32][i]; q.p[2] += k * q.c * .5; q.c *= 1 - k; }); surf(f, tip, 0, 1, 1);
    // Strebe
    const a = [.55 * s, -.42, -.05], b = [2.62 * s, 1.03, .12]; f.tube([a, V.lerp(a, b, .5), b], .032, 1, 10, 2.3);
    // Hauptfahrwerk
    f.tube([[.42 * s, -.50, .30], [.80 * s, -.72, .31], [1.18 * s, -1.06, .32]], [.042, .036, .03], 1, 8, 1.6);
    // Positionslichter
    f.tube([[5.47 * s, wy(5.5) + .0, .06], [5.55 * s, wy(5.5) + .0, .07]], .03, s < 0 ? 12 : 13, 8);
  }
  f.box([-1.95, 1.0, -.485], [.24, .09, .03], 14); f.tube([[-3.6, wy(3.6) - .16, .05], [-3.6, wy(3.6) - .16, -.28]], .012, 4, 6); f.tube([[-3.6, wy(3.6) - .16, .05], [-3.6, wy(3.6) - .03, .1]], .012, 4, 6);
  f.tube([[0, 1.05, .9], [.0, 1.34, 1.15]], .008, 3, 5); f.tube([[.2, 1.05, .9], [.2, 1.3, 1.1]], .008, 3, 5);
  // ---------------- Leitwerke
  const hs = x => ({ p: [x, .30, lerp(4.30, 4.55, Math.abs(x) / 1.7)], c: lerp(1.18, .80, Math.abs(x) / 1.7), t: .09, m: 0 }), hr = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => hs(lerp(a, b, i / n)));
  surf(f, hr(-1.70, 1.70, 6), 0, .62, 1);
  const vs = y => { const k = (y - .22) / 1.42; return { p: [0, y, lerp(3.98, 4.86, k)], c: lerp(1.32, .72, k), t: .085, m: 0 }; }, vr = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => vs(lerp(a, b, i / n)));
  surf(f, vr(.22, 1.64, 5), 0, .64, 2, true); surf(f, [{ p: [0, .22, 2.9], c: 1.6, t: .03 }, { p: [0, .52, 4.0], c: .5, t: .05 }], 0, 1, 2, true);
  f.tube([[0, 1.63, 5.2], [0, 1.72, 5.2]], .035, 12, 8);
  P.body = f;
  // ---------------- Bewegliche Ruder
  for (const [n, s] of [['L', -1], ['R', 1]]) {
    P['flap' + n] = surf(new MB(), rngX(.60 * s, 2.52 * s, 3), .705, 1, 1, false, .05); P['ail' + n] = surf(new MB(), rngX(2.58 * s, 5.14 * s, 4), .745, 1, 1, false, .05);
  }
  P.elev = surf(surf(new MB(), hr(-1.70, -.10, 3), .63, 1, 1, false, .06), hr(.10, 1.70, 3), .63, 1, 1, false, .06);
  P.rud = surf(new MB(), vr(.20, 1.64, 4), .65, 1, 2, true, .06);
  // ---------------- Propeller
  const pr = new MB(); pr.loft(spin, 2, { cap0: true });
  for (const s of [-1, 1]) { const rs = []; for (let i = 0; i <= 9; i++) { const r = lerp(.10, .952, i / 9), c = (i === 9 ? .05 : .11 + .05 * Math.sin(Math.min(i / 6, 1) * 2.4)), a = Math.atan2(1.35, 6.28318 * r) + .05, t = lerp(.030, .008, i / 9); const o = []; for (let k = 0; k < 10; k++) { const q = k / 10 * 6.28318, x = Math.cos(q) * c * .5, y = Math.sin(q) * t * .5; o.push([(x * Math.cos(a) - y * Math.sin(a)) * s, r * s, -2.32 - (x * Math.sin(a) + y * Math.cos(a))]); } rs.push(o); } const b = new MB(); b.loft(rs, 11, { cap1: true }); for (let i = 0; i < b.v.length; i += 9) b.v[i + 6] = Math.abs(b.v[i + 1]); pr.v.push(...b.v); }
  P.prop = pr;
  P.disc = new MB(); { const r = .96, z = -2.33; P.disc.quad([-r, -r, z], [r, -r, z], [r, r, z], [-r, r, z], 20, [[-1, -1], [1, -1], [1, 1], [-1, 1]]); }
  // ---------------- Räder
  const fair = (c, w) => { const rs = []; for (let i = 0; i <= 12; i++) { const k = i / 12, r = Math.pow(Math.sin(Math.min(k * 1.9, 1.57)), .7) * (k > .5 ? Math.cos((k - .5) * 2.9) : 1), o = []; for (let j = 0; j < 16; j++) { const a = j / 16 * 6.28318; o.push([c[0] + Math.cos(a) * w * Math.max(r, .03), c[1] + .05 + Math.max(Math.sin(a), -.55) * .19 * Math.max(r, .03), c[2] - .30 + k * .78]); } rs.push(o); } return rs; };
  P.noseG = new MB().wheel([0, -1.12, -1.35], .18, .13); P.noseG.loft(fair([0, -1.08, -1.35], .11), 1).tube([[0, -.45, -1.30], [0, -.92, -1.34]], .035, 4, 10);
  P.noseW = new MB().wheel([0, -1.12, -1.35], .18, .13);
  for (const [n, s] of [['L', -1], ['R', 1]]) P['gear' + n] = new MB().wheel([1.27 * s, -1.105, .32], .195, .15).loft(fair([1.27 * s, -1.06, .32], .125), 1);
  const ck = buildCockpit172(); Object.assign(P, ck.parts); AC.H = ck.H;
  return { parts: P, eye: ck.eye, hot: ck.hot, skip: Object.keys(ck.parts) };
}
function buildProps(ac) {
  const t = new MB(), ring = (r, y, n = 8) => Array.from({ length: n }, (_, j) => [Math.cos((j + .5) / n * 6.28318) * r, y, Math.sin((j + .5) / n * 6.28318) * r]);
  t.loft([ring(3.6, -3), ring(3.0, 14), ring(3.0, 27)], 15, { crease: .8 }).loft([ring(3.0, 27), ring(5.2, 29.5), ring(5.2, 30.6)], 15, { crease: .8 }).loft([ring(5.0, 30.6), ring(5.6, 33.8)], 17, { crease: .8 }).loft([ring(6.0, 33.8), ring(6.0, 34.5), ring(1.2, 35.3)], 15, { crease: .8, cap1: true }).tube([[0, 35, 0], [0, 40, 0]], .1, 4, 6); for (let i = 0; i < 8; i++) { const a = (i + .5) / 8 * 6.28318; t.tube([[Math.cos(a) * 5, 30.6, Math.sin(a) * 5], [Math.cos(a) * 5.6, 33.8, Math.sin(a) * 5.6]], .08, 3, 5); }
  const p = new MB().tube([[0, -1, 0], [0, 6, 0]], .07, 15, 8), s = new MB(), rs = []; // Windsack entlang +z
  for (let i = 0; i <= 10; i++) { const k = i / 10; rs.push(Array.from({ length: 12 }, (_, j) => [Math.cos(j / 12 * 6.28318) * lerp(.45, .22, k), Math.sin(j / 12 * 6.28318) * lerp(.45, .22, k), k * 3.4 + .1])); } s.loft(rs, 16); for (let i = 0; i < s.v.length; i += 9) s.v[i + 6] = s.v[i + 2] / 3.4;
  const pl = new MB(); for (const k of ['body', 'flapL', 'flapR', 'ailL', 'ailR', 'elev', 'rud', 'prop', 'noseG', 'gearL', 'gearR']) for (const x of ac.parts[k].v) pl.v.push(x);
  return { tower: t, pole: p, sock: s, plane: pl };
}
