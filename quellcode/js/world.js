'use strict';
// ============================================================================ Weltlayout (km, x = Ost, z = Süd)
const W_SIZE = 81920, W_HALF = 40960;
const AIRPORTS = [
  { id: 'EDNH', name: 'Nordhaven', x: -14, z: 8, hdg: 70, hl: 1.2, elev: 14, hw: 22.5, flat: [0.40, 28, 1.6], tw: 9, to: 95, ap: 0, as: [230, 70], ils: true },
  { id: 'EDST', name: 'Steinalm', x: 12, z: 1.5, hdg: 140, hl: 0.45, elev: 560, hw: 10, flat: [0.13, 170, 0.5], tw: 5, to: 42, ap: 60, as: [55, 18], ils: false },
  { id: 'EDIN', name: 'Inselfeld', x: -31, z: -21, hdg: 100, hl: 0.55, elev: 9, hw: 12, flat: [0.14, 60, 0.6], tw: 5, to: 45, ap: -40, as: [60, 20], ils: false },
];
const TOWNS = [ // x,z,r,elev, winkel,bx,by,stadt
  [-8.5, 13.5, 2.3, 16, 0.35, 110, 78, 1.0], [-17.5, 3.5, 0.62, 30, 1.1, 120, 70, .25], [2, 12, 0.75, 58, 0.2, 120, 72, .3], [-5, -1, 0.65, 95, 0.8, 115, 70, .25],
  [13.9, 2.1, 0.42, 592, 0.9, 100, 66, .2], [-30.4, -19.4, 0.42, 16, 0.3, 100, 66, .2], [16, 16, 0.85, 72, 0.6, 120, 74, .35], [-2, 22, 0.6, 24, 1.3, 115, 70, .25]];
const ROADS = [[-13.6, 9.4, -8.6, 12.5], [-17.5, 3.5, -16.4, 9.0], [-7.9, 12.6, 2, 12], [2, 12, 16, 16], [-8.1, 14.6, -2, 22], [-17.5, 3.5, -5, -1], [2, 12, -5, -1], [16, 16, 13.9, 2.1], [-16.4, 9.0, -13.6, 9.4]];
const RIVER = [[-31, 21], [-24, 17.8], [-18, 16.4], [-12, 15], [-7, 13.4], [-1, 13.6], [4.5, 9.5], [8, 7]];
const ISLES = [[-31, -21, 5.8], [-36, 6, 3], [-24, 31, 3.8], [31, 29, 5]];
const FJORD = [[-3, -34], [1, -20], [4.5, -11]];
const _f = x => { const s = (+x).toFixed(5); return s; };
const _v = (n, a) => `vec${n}(${a.map(_f).join(',')})`;
const _arr = (t, n, name, l) => `const vec${n} ${name}[${l.length}]=vec${n}[${l.length}](${l.map(a => _v(n, a)).join(',')});\n`;
// Sanfte Biegung der Landstraßen, gleich in JS und GLSL
const roadWarp = (x, z) => [Math.sin(z / 830 + 1.3) * 95 + Math.sin(z / 310 + 4) * 26 + Math.sin(x / 540) * 30, Math.sin(x / 910 + 2.1) * 95 + Math.sin(x / 290) * 26 + Math.sin(z / 620 + .7) * 30];
const roadDist = (x, z) => { let m = 1e9; for (const r of ROADS) { const [ax, az, bx, bz] = r.map(v => v * 1000), f = smooth(0, 1800, Math.min(Math.hypot(x - ax, z - az), Math.hypot(x - bx, z - bz))), [u, v] = roadWarp(x, z), qx = x + u * f - ax, qz = z + v * f - az, dx = bx - ax, dz = bz - az, t = clamp((qx * dx + qz * dz) / (dx * dx + dz * dz), 0, 1); m = Math.min(m, Math.hypot(qx - dx * t, qz - dz * t)); } return m; };
// Stadtraster: Welt <-> Rasterkoordinaten (gedreht und geschwungen), Ortsrand aus ganzen Häuserblöcken
// Die Altstadt der Großstadt liegt in Ringen, Linienabstände und Richtungen schwanken
const STW = [0, 3.7, 5.2, 7.6], LSP = [0, 50, 38, 30]; // halbe Straßenbreite und Laternenabstand je Klasse (1 Wohn-, 2 Sammel-, 3 Hauptstraße)
const townW = (x, y, t) => { const big = TOWNS[t][7] > .5, a = big ? 1 : .55, r = Math.hypot(x, y), m = big ? 1 + (r / Math.max(Math.abs(x), Math.abs(y), 1) - 1) * smooth(1300, 350, r) : 1, u = x * m, v = y * m, S = Math.sin; return [u + S(v / 230 + t) * 24 + S(v / 97) * 7 + a * 70 * S(v / 720 + t * 3) + 14 * S(u / 71 + t) + 21 * S(u / 163 + t * 2), v + S(u / 260 + t * 2) * 24 + S(u / 110) * 7 + a * 80 * S(u / 810 + t) + 9 * S(v / 53 + t * 2) + 17 * S(v / 131 + t)]; };
const townQ = (t, x, z) => { const T = TOWNS[t], dx = x - T[0] * 1000, dz = z - T[1] * 1000, c = Math.cos(T[4]), s = Math.sin(T[4]); return townW(c * dx + s * dz, -s * dx + c * dz, t); };
const townP = (t, X, Y) => { const T = TOWNS[t], c = Math.cos(T[4]), s = Math.sin(T[4]); let x = X * .85, y = Y * .85; for (let k = 0; k < 14; k++) { const f = townW(x, y, t), ex = X - f[0], ey = Y - f[1]; if (Math.abs(ex) + Math.abs(ey) < .002) break; const a = townW(x + .5, y, t), b = townW(x, y + .5, t), A = (a[0] - f[0]) * 2, C = (a[1] - f[1]) * 2, B = (b[0] - f[0]) * 2, D = (b[1] - f[1]) * 2, d = A * D - B * C, g = k < 7 ? 1 : .6; x += (ex * D - ey * B) / d * g; y += (ey * A - ex * C) / d * g; } return [T[0] * 1000 + c * x - s * y, T[1] * 1000 + s * x + c * y]; };
const townF = (t, X, Y) => { const a = Math.atan2(Y, X); return Math.hypot(X, Y) / (TOWNS[t][2] * 1000) + .10 * Math.sin(a * 3 + t * 1.7) + .07 * Math.sin(a * 5 + t * 2.9) + .05 * Math.sin(a * 9 + t) + .11 * Math.sin(X / 310 + t) * Math.sin(Y / 270 + t * 2) + .07 * Math.sin(X / 140 + t * 3) * Math.sin(Y / 165); };
const LAYOUT_GLSL = `#define NA ${AIRPORTS.length}\n#define NT ${TOWNS.length}\n#define NR ${ROADS.length}\n#define RN ${RIVER.length}\n`
  + _arr('', 4, 'AP', AIRPORTS.map(a => [a.x, a.z, a.hdg * DEG, a.elev])) + _arr('', 4, 'AQ', AIRPORTS.map(a => [a.hl, a.flat[0], a.flat[1], a.flat[2]]))
  + _arr('', 4, 'RW', AIRPORTS.map(a => [a.hw, a.tw, a.to, a.ap])) + _arr('', 2, 'AS', AIRPORTS.map(a => a.as))
  + _arr('', 4, 'TW', TOWNS.map(t => t.slice(0, 4))) + _arr('', 4, 'TX', TOWNS.map(t => t.slice(4))) + _arr('', 4, 'RD', ROADS)
  + _arr('', 2, 'RIV', RIVER) + _arr('', 3, 'ISL', ISLES) + _arr('', 2, 'FJ', FJORD)
  + `vec2 rwarp(vec2 w){ return vec2(sin(w.y/830.+1.3)*95.+sin(w.y/310.+4.)*26.+sin(w.x/540.)*30.,sin(w.x/910.+2.1)*95.+sin(w.x/290.)*26.+sin(w.y/620.+.7)*30.); }
vec2 townQ(vec2 w,int i){ vec2 d=w-TW[i].xy*1000.; float a=TX[i].x,t=float(i); vec2 p=vec2(cos(a)*d.x+sin(a)*d.y,-sin(a)*d.x+cos(a)*d.y); float s=.55; if(TX[i].w>.5){ s=1.; float r=length(p); p*=1.+(r/max(max(abs(p.x),abs(p.y)),1.)-1.)*(1.-smoothstep(350.,1300.,r)); } return vec2(p.x+sin(p.y/230.+t)*24.+sin(p.y/97.)*7.+s*70.*sin(p.y/720.+t*3.)+14.*sin(p.x/71.+t)+21.*sin(p.x/163.+t*2.),p.y+sin(p.x/260.+t*2.)*24.+sin(p.x/110.)*7.+s*80.*sin(p.x/810.+t)+9.*sin(p.y/53.+t*2.)+17.*sin(p.y/131.+t)); }
float townF(vec2 c,int i){ float a=atan(c.y,c.x),f=float(i); return length(c)/(TW[i].z*1000.)+.10*sin(a*3.+f*1.7)+.07*sin(a*5.+f*2.9)+.05*sin(a*9.+f)+.11*sin(c.x/310.+f)*sin(c.y/270.+f*2.)+.07*sin(c.x/140.+f*3.)*sin(c.y/165.); }
float roadD(vec2 w,vec2 wp,int i,out float s){ vec2 a=RD[i].xy*1000.,b=RD[i].zw*1000.; vec2 q=w+wp*smoothstep(0.,1800.,min(length(w-a),length(w-b)))-a,dd=b-a; float t=clamp(dot(q,dd)/dot(dd,dd),0.,1.); s=t*length(dd); return length(q-dd*t); }
`;

const pcg2 = (x, y) => {
  x = (Math.imul(x, 1664525) + 1013904223) >>> 0; y = (Math.imul(y, 1664525) + 1013904223) >>> 0;
  x = (x + Math.imul(y, 1664525)) >>> 0; y = (y + Math.imul(x, 1664525)) >>> 0; x ^= x >>> 16; y ^= y >>> 16; x >>>= 0; y >>>= 0;
  x = (x + Math.imul(y, 1664525)) >>> 0; y = (y + Math.imul(x, 1664525)) >>> 0; x ^= x >>> 16; y ^= y >>> 16; return [(x >>> 0) / 4294967295, (y >>> 0) / 4294967295];
};

const CHAINS = [[1, 8, 0], [2], [3], [4], [5], [6], [7]]; // durchgehende Straßenzüge
// Landstraßen ins Gelände legen: höchstens 9 % Steigung, Einschnitte und Dämme mit weichen Böschungen
const roadLine = ri => { const [ax, az, bx, bz] = ROADS[ri].map(v => v * 1000), L = Math.hypot(bx - ax, bz - az), S = Math.round(L / 4), P = []; for (let k = 0; k <= S; k++) { const X = lerp(ax, bx, k / S), Z = lerp(az, bz, k / S); let x = X, z = Z; for (let i = 0; i < 16; i++) { const f = smooth(0, 1800, Math.min(Math.hypot(x - ax, z - az), Math.hypot(x - bx, z - bz))), [u, v] = roadWarp(x, z); x = X - u * f; z = Z - v * f; } P.push([x, z, ri, k / S * L]); } return P; };
function gradeRoads(H, N) {
  const c = W_SIZE / N, at = (x, z) => { const u = (x + W_HALF) / c, v = (z + W_HALF) / c, i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * N + i; return lerp(lerp(H[k], H[k + 1], f), lerp(H[k + N], H[k + N + 1], f), g); }, best = new Map();
  CHAINS.forEach(ch => { const P = ch.flatMap((ri, q) => roadLine(ri).slice(q ? 1 : 0)), n = P.length, h = P.map(p => Math.max(at(p[0], p[1]), 3.6)), up = [...h], lo = [...h], g = .42, pin = P.map(p => TOWNS.some(t => Math.hypot(p[0] - t[0] * 1000, p[1] - t[1] * 1000) < t[2] * 980)), mx = h.map((v, i) => pin[i] ? v : 1e9), mn = h.map((v, i) => pin[i] ? v : -1e9); for (let i = 1; i < n; i++) { up[i] = Math.min(up[i], up[i - 1] + g); lo[i] = Math.max(lo[i], lo[i - 1] - g); } for (let i = n - 2; i >= 0; i--) { up[i] = Math.min(up[i], up[i + 1] + g); lo[i] = Math.max(lo[i], lo[i + 1] - g); } for (let i = 1; i < n; i++) { mx[i] = Math.min(mx[i], mx[i - 1] + g); mn[i] = Math.max(mn[i], mn[i - 1] - g); } for (let i = n - 2; i >= 0; i--) { mx[i] = Math.min(mx[i], mx[i + 1] + g); mn[i] = Math.max(mn[i], mn[i + 1] - g); } let y = up.map((v, i) => Math.max(Math.min((v + lo[i]) / 2, mx[i]), mn[i])); // Orte behalten ihre Höhe
    for (let k = 0; k < 40; k++) y = y.map((v, i) => i && i < n - 1 ? (y[i - 1] + 2 * v + y[i + 1]) / 4 : v);
    for (let i = 0; i < n; i += 2) { const [x, z] = P[i], u = Math.round((x + W_HALF) / c), v = Math.round((z + W_HALF) / c), R = Math.ceil(170 / c); for (let b = -R; b <= R; b++) for (let a = -R; a <= R; a++) { const d = Math.hypot((u + a) * c - W_HALF - x, (v + b) * c - W_HALF - z); if (d > 170) continue; const k = (v + b) * N + u + a, o = best.get(k); if (!o || d < o[0]) best.set(k, [d, y[i]]); } } });
  for (const [k, [d, y]] of best) { if (H[k] < 1.5) continue; const w = 1 - smooth(27, Math.min(48 + Math.abs(H[k] - y) * 2.6, 168), d); H[k] = lerp(H[k], y, w); }
}
class World {
  constructor(heights, N, mat, MN) {
    this.h = heights; this.N = N; this.cell = W_SIZE / N; this.mat = mat; this.MN = MN;
    this.obs = new Map(); this.buildings = []; this.lights = []; this.papi = []; this.props = [];
    this.weather = new Weather();
    this.lamps = []; this.minmax(); this.treeTiles(); this.initBlocks(); this.buildTowns(); this.buildAirports(); this.buildFarms();
  }
  height(x, z) {
    const N = this.N, tx = (x + W_HALF) / this.cell, tz = (z + W_HALF) / this.cell;
    if (tx < 0 || tz < 0 || tx >= N - 1 || tz >= N - 1) return -160;
    const i = tx | 0, j = tz | 0, fx = tx - i, fz = tz - j, h = this.h, k = j * N + i;
    return lerp(lerp(h[k], h[k + 1], fx), lerp(h[k + N], h[k + N + 1], fx), fz);
  }
  slope(x, z) { const e = 6; return [(this.height(x + e, z) - this.height(x - e, z)) / (2 * e), (this.height(x, z + e) - this.height(x, z - e)) / (2 * e)]; }
  matAt(x, z, c) { const M = this.MN, i = clamp(((x + W_HALF) / W_SIZE * M) | 0, 0, M - 1), j = clamp(((z + W_HALF) / W_SIZE * M) | 0, 0, M - 1); return this.mat[(j * M + i) * 4 + c] / 255; }
  minmax() { // Höhengrenzen je 1280-m-Kachel, dann Pyramide
    const n = 64, st = this.N / n; this.pyr = [];
    let mi = new Float32Array(n * n), ma = new Float32Array(n * n); this.maxH = 0;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      let a = 1e9, b = -1e9; for (let y = 0; y <= st; y += 2) for (let x = 0; x <= st; x += 2) { const v = this.h[Math.min(j * st + y, this.N - 1) * this.N + Math.min(i * st + x, this.N - 1)]; if (v < a) a = v; if (v > b) b = v; }
      mi[j * n + i] = Math.max(a - 4, 0); ma[j * n + i] = Math.max(b + 12, 0); this.maxH = Math.max(this.maxH, b);
    }
    this.pyr.push([n, mi, ma]);
    for (let m = n / 2; m >= 1; m /= 2) { const [p, a, b] = this.pyr[this.pyr.length - 1]; const c = new Float32Array(m * m), d = new Float32Array(m * m); for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const k = j * 2 * p + i * 2; c[j * m + i] = Math.min(a[k], a[k + 1], a[k + p], a[k + p + 1]); d[j * m + i] = Math.max(b[k], b[k + 1], b[k + p], b[k + p + 1]); } this.pyr.push([m, c, d]); }
  }
  bounds(lvl, x, z) { // Level 0 = 1280 m
    const L = Math.min(lvl, 6), s = 1280 * 2 ** L; if (lvl > 6) { return [0, this.maxH + 20]; }
    const n = this.pyr[L][0], i = Math.round((x + W_HALF) / s), j = Math.round((z + W_HALF) / s);
    if (i < 0 || j < 0 || i >= n || j >= n) return [0, 1]; return [this.pyr[L][1][j * n + i], this.pyr[L][2][j * n + i]];
  }
  treeTiles() {
    const n = 256, st = this.MN / n; this.tt = new Uint8Array(n * n);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let f = 0, l = 0; for (let y = 0; y < st; y++) for (let x = 0; x < st; x++) { const k = ((j * st + y) * this.MN + i * st + x) * 4; if (this.mat[k] > 45) f = 1; if (this.mat[k + 1] > 100 || this.mat[k + 2] > 100) l = 1; } this.tt[j * n + i] = f ? 2 : l; }
  }
  addObs(x, z, rot, hx, hz, y0, y1) {
    const r = Math.hypot(hx, hz), o = { x, z, c: Math.cos(rot), s: Math.sin(rot), hx, hz, y0, y1 };
    for (let i = Math.floor((x - r) / 100); i <= Math.floor((x + r) / 100); i++) for (let j = Math.floor((z - r) / 100); j <= Math.floor((z + r) / 100); j++) { const k = i * 4096 + j; (this.obs.get(k) || this.obs.set(k, []).get(k)).push(o); }
  }
  nearObstacle(x, z) { return this.obs.has(Math.floor(x / 100) * 4096 + Math.floor(z / 100)); }
  obstacle(x, y, z) {
    const l = this.obs.get(Math.floor(x / 100) * 4096 + Math.floor(z / 100)); if (!l) return false;
    for (const o of l) { if (y > o.y1 || y < o.y0) continue; const dx = x - o.x, dz = z - o.z; if (Math.abs(o.c * dx + o.s * dz) < o.hx && Math.abs(-o.s * dx + o.c * dz) < o.hz) return true; } return false;
  }
  // Hindernis mit Abstoßrichtung für die Trümmerphysik
  obstacleAt(x, y, z) { const l = this.obs.get(Math.floor(x / 100) * 4096 + Math.floor(z / 100)); if (!l) return null; for (const o of l) { if (y > o.y1 || y < o.y0) continue; const dx = x - o.x, dz = z - o.z, u = o.c * dx + o.s * dz, v = -o.s * dx + o.c * dz, pu = o.hx - Math.abs(u), pv = o.hz - Math.abs(v); if (pu < 0 || pv < 0) continue; const pt = o.y1 - y; if (pt < Math.min(pu, pv) && pt < 2.5) return { n: [0, 1, 0] }; if (pu < pv) { const s = Math.sign(u) || 1; return { n: [o.c * s, 0, o.s * s] }; } const s = Math.sign(v) || 1; return { n: [-o.s * s, 0, o.c * s] }; } return null; }
  // Kronenhöhe des Waldes, gleiche Maske wie im Baum-Shader
  canopy(x, z) { const m = this.matAt(x, z, 0); if (m < .25 || !this.nz) return 0; return m + (this.nz(x / 190, z / 190) - .5) * .55 > .54 ? 8.5 : 0; }
  addB(grp, x, z, rot, sx, sy, sz, type, seed) {
    const e = Math.max(sx, sz) * .4; const y = Math.min(this.height(x, z), this.height(x + e, z), this.height(x - e, z), this.height(x, z + e), this.height(x, z - e)); if (y < 1.5) return;
    grp.data.push(x, y, z, rot, sx, sy, sz, type + clamp(seed, .001, .998)); grp.n++; this.addObs(x, z, rot, sx / 2, sz / 2, y - 3, y + sy + (type === 0 ? 2 : 0));
    return y;
  }
  // Stadtplan: welche Häuserblöcke gehören zum Ort, welche Nutzung haben sie, welche Straßen gibt es zwischen ihnen
  // Nutzung: 1 Einfamilienhäuser, 2 Blockrand, 3 Hochhäuser, 4 Park, 5 Sportplatz, 6 Gewerbe, 7 Markt mit Parkplatz, 8 Altstadt, 9 Wohnzeilen, 10 Platz
  initBlocks() {
    const NN = 96 * 96 * TOWNS.length; this.blk = new Uint8Array(NN); this.exA = new Uint8Array(NN); this.eyA = new Uint8Array(NN); this.city = new Uint8Array(NN * 4);
    TOWNS.forEach((T, t) => {
      const [, , r, , , bx, by, city] = T, big = city > .5, R = rng(t * 131 + 17), K = (i, j) => (t * 96 + j + 48) * 96 + i + 48, L = []; for (let j = -47; j < 47; j++) for (let i = -47; i < 47; i++) { if (townF(t, (i + .5) * bx, (j + .5) * by) >= .93) continue; if ([[.5, .5], [0, 0], [1, 0], [0, 1], [1, 1]].every(([u, v], k) => { const [x, z] = townP(t, (i + u) * bx, (j + v) * by); return this.height(x, z) >= 3 && Math.hypot(...this.slope(x, z)) < .30 && (k || this.matAt(x, z, 3) < .05); })) { this.blk[K(i, j)] = 1; L.push([i, j, Math.hypot((i + .5) * bx, (j + .5) * by) / (r * 1000)]); } }
      if (!L.length) return; const B = this.blk, near = L.reduce((a, b) => b[2] < a[2] ? b : a), pick = f => { for (let k = 0; k < 60; k++) { const q = L[Math.floor(R() * L.length)]; if (f(q)) return q; } return null; };
      for (const [i, j, d] of L) { const a = Math.atan2((j + .5) * by, (i + .5) * bx), k = K(i, j), n = Math.sin(i * .52 + 1) * Math.sin(j * .61 + 2); B[k] = big ? d < .17 ? 8 : Math.hypot(i - 6, j + 6) < 4.3 ? 3 : a > 1.75 && a < 2.75 && d > .40 ? 6 : d < .50 + .10 * n ? 2 : n > .60 ? 9 : R() < .035 ? 7 : 1 : d < .30 ? R() < .7 ? 8 : 1 : 1; }
      const rect = (q, w, h, c) => { if (q) for (let v = 0; v < h; v++) for (let u = 0; u < w; u++) { const k = K(q[0] + u, q[1] + v); if (B[k] && B[k] !== 10) B[k] = c; } };
      if (big) { rect(pick(q => q[2] > .20 && q[2] < .42), 4, 5, 4); for (let k = 0; k < 11; k++) rect(pick(q => q[2] > .16), 1 + Math.floor(R() * 3), 1 + Math.floor(R() * 3), 4); for (let k = 0; k < 9; k++) rect(pick(q => q[2] > .45 && B[K(q[0], q[1])] !== 6), 1, 1, 5); for (let k = 0; k < 3; k++) rect(pick(q => q[2] < .5), 1, 1, 10); } else { rect(pick(q => q[2] > .4), 1, 1, 5); rect(pick(q => q[2] > .2), 1 + (R() < .5), 1, 4); for (let k = 0; k < 2; k++) rect(pick(q => q[2] > .6), 1 + (R() < .4), 1, k ? 7 : 6); } B[K(near[0], near[1])] = 10;
      // Straßenklassen: unregelmäßig verteilte Haupt- und Sammelstraßen
      const line = () => { const m = new Map([[0, big ? 3 : 2]]); if (big) for (const s of [-1, 1]) for (let k = 0, c = 3; k < 47;) { k += 2 + Math.floor(R() * 4); c = c === 3 ? 2 : R() < .6 ? 3 : 2; m.set(k * s, c); } return m; }, cx = line(), cy = line(), X = this.exA, Y = this.eyA, dens = [0, .36, .16, .10, 1, .4, .62, .45, .20, .50, 0];
      for (let j = -47; j < 48; j++) for (let i = -47; i < 48; i++) { const c = B[K(i, j)], l = B[K(i - 1, j)], d = B[K(i, j - 1)], k = K(i, j); if (c || l) X[k] = c === 4 && l === 4 && (cx.get(i) || 1) < 3 ? 0 : cx.get(i) || 1; if (c || d) Y[k] = c === 4 && d === 4 && (cy.get(j) || 1) < 3 ? 0 : cy.get(j) || 1; }
      const deg = (i, j) => (X[K(i, j)] > 0) + (X[K(i, j - 1)] > 0) + (Y[K(i, j)] > 0) + (Y[K(i - 1, j)] > 0), E = []; for (const [i, j] of L) for (const [a, u, v] of [[X, i, j], [X, i + 1, j], [Y, i, j], [Y, i, j + 1]]) E.push([a, u, v, R()]); E.sort((p, q) => p[3] - q[3]);
      // Sackgassen vermeiden: eine Straße entfällt nur, wenn an beiden Enden mindestens zwei andere bleiben
      for (const [a, i, j] of E) { const k = K(i, j); if (a[k] !== 1) continue; const x = a === X, p = B[k], q = B[x ? K(i - 1, j) : K(i, j - 1)]; if (R() < (p && q ? Math.max(dens[p], dens[q]) : .55) && deg(i, j) >= 3 && deg(x ? i : i + 1, x ? j + 1 : j) >= 3) a[k] = 0; }
      for (const [i, j] of L) for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const ni = i + u, nj = j + v; if (deg(ni, nj) !== 2 || R() > .75) continue; const kx = K(ni, v ? nj - 1 : nj), ky = K(u ? ni - 1 : ni, nj); if (X[kx] !== 1 || Y[ky] !== 1) continue; if (B[K(u ? ni : ni - 1, j)] || B[K(i, v ? nj : nj - 1)]) continue; if (deg(ni, v ? nj - 1 : nj + 1) >= 3 && deg(u ? ni - 1 : ni + 1, nj) >= 3) X[kx] = Y[ky] = 0; }
      for (let j = -47; j < 48; j++) for (let i = -47; i < 48; i++) { const k = K(i, j); this.city.set([B[k] * 20, X[k] * 80, Y[k] * 80, Math.sin(i * .35 + t) * Math.sin(j * .41 + t * 2) > .1 ? 255 : 0], k * 4); }
    });
    // Wo die Landstraßen auf die erste Ortsstraße treffen
    this.range = ROADS.map(() => [0, 1e9]); this.entry = CHAINS.map(ch => { const P = ch.flatMap((ri, q) => roadLine(ri).slice(q ? 1 : 0)), n = P.length, IN = i => !!this.blockAt(P[i][0], P[i][1]); let m = -1; for (let k = 0; k < n / 2 && m < 0; k++) for (const i of [(n >> 1) + k, (n >> 1) - k]) if (i >= 0 && i < n && !IN(i) && this.meshH(P[i][0], P[i][1]) > 2) { m = i; break; } if (m < 0) return null; const go = s => { for (let i = m; i + s >= 0 && i + s < n; i += s) { const h = this.crossStreet(P[i], P[i + s]); if (h) return { ...h, pi: i, sr: P[i][2], s: P[i][3] }; } return null; }, A = go(-1), B = go(1); if (!A || !B) return null; this.range[ch[0]][0] = A.s - 5; this.range[ch[ch.length - 1]][1] = B.s + 5; return { P, A, B }; });
  }
  eX(t, i, j) { return Math.abs(i) < 48 && Math.abs(j) < 48 ? this.exA[(t * 96 + j + 48) * 96 + i + 48] : 0; }
  eY(t, i, j) { return Math.abs(i) < 48 && Math.abs(j) < 48 ? this.eyA[(t * 96 + j + 48) * 96 + i + 48] : 0; }
  crossStreet(a, b) { for (let t = 0; t < TOWNS.length; t++) { const T = TOWNS[t]; if (Math.hypot(a[0] - T[0] * 1000, a[1] - T[1] * 1000) > T[2] * 1500) continue; const p = townQ(t, a[0], a[1]), q = townQ(t, b[0], b[1]); for (const vx of [true, false]) { const w = vx ? T[5] : T[6], k = vx ? 0 : 1, u0 = p[k] / w, u1 = q[k] / w; if (Math.floor(u0) === Math.floor(u1)) continue; const l = Math.max(Math.floor(u0), Math.floor(u1)), f = (l - u0) / (u1 - u0), o = lerp(p[1 - k], q[1 - k], f) / (vx ? T[6] : T[5]), m = Math.floor(o); if (vx ? this.eX(t, l, m) : this.eY(t, m, l)) return { t, vx, i: vx ? l : m, j: vx ? m : l, u: o - m, p: [lerp(a[0], b[0], f), lerp(a[1], b[1], f)] }; } } return null; }
  // Abstand zu den tatsächlich gebauten Landstraßen
  roadNear(x, z) { let m = 1e9; ROADS.forEach((r, k) => { const [ax, az, bx, bz] = r.map(v => v * 1000), f = smooth(0, 1800, Math.min(Math.hypot(x - ax, z - az), Math.hypot(x - bx, z - bz))), [u, v] = roadWarp(x, z), qx = x + u * f - ax, qz = z + v * f - az, dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), t = clamp((qx * dx + qz * dz) / (L * L), this.range[k][0] / L, Math.min(this.range[k][1] / L, 1)); m = Math.min(m, Math.hypot(qx - dx * t, qz - dz * t)); }); return m; }
  inBlk(t, i, j) { return i > -48 && i < 48 && j > -48 && j < 48 && this.blk[(t * 96 + j + 48) * 96 + i + 48] > 0; }
  blockAt(x, z) { for (let t = 0; t < TOWNS.length; t++) { const T = TOWNS[t]; if (Math.hypot(x - T[0] * 1000, z - T[1] * 1000) > T[2] * 1400) continue; const q = townQ(t, x, z); if (this.inBlk(t, Math.floor(q[0] / T[5]), Math.floor(q[1] / T[6]))) return { t, q }; } return null; }
  buildTowns() {
    TOWNS.forEach((T, t) => {
      const [cx, cz, r, , , bx, by, city] = T, R = rng(t * 97 + 5), g = { x: cx * 1000, z: cz * 1000, r: r * 1350, gable: { data: [], n: 0 }, flat: { data: [], n: 0 } }, ln = (a, b) => lerp(a, b, R()), HP = Math.PI / 2;
      for (let j = -47; j < 47; j++) for (let i = -47; i < 47; i++) {
        const c = this.blk[(t * 96 + j + 48) * 96 + i + 48]; if (!c || c === 4) continue; const o = townP(t, (i + .5) * bx, (j + .5) * by), px = townP(t, (i + .5) * bx + 8, (j + .5) * by), py = townP(t, (i + .5) * bx, (j + .5) * by + 8), gx = Math.hypot(px[0] - o[0], px[1] - o[1]) / 8, gy = Math.hypot(py[0] - o[0], py[1] - o[1]) / 8, W = bx * gx, H = by * gy, L = this.eX(t, i, j), Q = this.eX(t, i + 1, j), D = this.eY(t, i, j), U = this.eY(t, i, j + 1), mg = k => k ? STW[k] + 2.7 : 1.2, l = mg(L), q = mg(Q), d = mg(D), u = mg(U);
        // Lage im Block in Metern: a quer, b längs; Größe sx, sy, sz
        const put = (flat, a, b, rot, sx, sy, sz, ty) => { const X = i * bx + a / gx, Y = j * by + b / gy, [x, z] = townP(t, X, Y), e = townP(t, X + 1, Y), f = Math.hypot(sx, sz) / 2; if (this.roadNear(x, z) < f + 7) return; const s = this.slope(x, z); if (Math.hypot(s[0], s[1]) > .35) return; const y = this.addB(flat ? g.flat : g.gable, x, z, rot + Math.atan2(e[1] - z, e[0] - x), sx, sy, sz, ty, R()); if (y && sy > 45) for (const [v, w] of [[-.35, -.35], [.35, .35]]) this.lights.push([x + v * sx, y + sy + 1.5, z + w * sz, 0, 1, .05, .03, 2.5]); };
        // Reihe entlang einer Blockseite: 0 unten, 1 oben, 2 links, 3 rechts
        const row = (sd, w0, w1, dep, back, gap, f, in0 = 0) => { const hor = sd < 2, A = (hor ? l : d) + in0, B = (hor ? W - q : H - u) - in0; let p = A + (gap[1] > 2 ? ln(0, 4) : 0); while (p < B - w0 * .8) { let w = ln(w0, w1); if (p + w > B) { w = B - p; if (w < w0 * .7) break; } const dp = dep * ln(.92, 1.08), off = back + dp / 2, m = p + w / 2, a = hor ? m : sd === 2 ? l + off : W - q - off, b = hor ? sd === 0 ? d + off : H - u - off : m; f(a, b, hor ? 0 : HP, w, dp); p += w + ln(gap[0], gap[1]); } };
        if (c === 1) { const V = [D, U, L, Q].map((e, k) => e ? k : -1).filter(k => k >= 0), hor = V.filter(k => k < 2), use = hor.length === 2 || (hor.length && R() < .6) ? hor : V.slice(0, 3), bk = ln(3, 8), wd = ln(9, 12), tall = R() < .16; for (const k of use) row(k, wd, wd + 3.5, ln(8.5, 10.5), bk + ln(0, 2), tall ? [3, 6] : [5, 15], (a, b, ro, w, dp) => { if (R() < .07) return; put(false, a, b, ro + (R() < .28 ? HP : ln(-.05, .05)), w, tall ? ln(6, 8.2) : ln(3.6, 6.2), dp, 0); if (R() < .3) put(true, a + (ro ? 0 : w / 2 + 2.6), b + (ro ? w / 2 + 2.6 : 0), ro, 3.2, 2.6, 5.8, 2); }, k > 1 && hor.length ? 20 : 0); }
        else if (c === 2) { const h0 = ln(10, 19), fl = R() < .4, dp = ln(11, 13), f = (a, b, ro, w, z) => put(fl ? R() < .85 : R() < .12, a, b, ro, w + .2, h0 * ln(.86, 1.14), z, 0); for (const k of [0, 1]) if ((k ? U : D) || R() < .5) row(k, 13, 25, dp, .3, R() < .3 ? [0, 9] : [0, .1], f); for (const k of [2, 3]) if ((k > 2 ? Q : L) || R() < .35) row(k, 12, 22, dp, .3, [0, .1], f, dp + 1); if (R() < .4) put(true, W / 2 + ln(-8, 8), H / 2, 0, ln(12, 26), ln(4, 8), ln(8, 13), 2); }
        else if (c === 8) { const f = (a, b, ro, w, z) => { if (R() < .05) return; put(false, a, b, ro + ln(-.05, .05) + (R() < .35 ? HP : 0), w, ln(7, 13), z, 0); }; for (const k of [0, 1]) row(k, 7, 11.5, 10, .2, [0, .9], f); for (const k of [2, 3]) row(k, 7, 11, 9.5, .2, [0, .9], f, 11); if (H > 58) for (let k = 0; k < 3; k++) put(false, ln(l + 22, W - q - 22), H / 2 + ln(-5, 5), ln(0, 3), ln(6, 10), ln(4, 7), ln(6, 9), 0); }
        else if (c === 3) { const n = R() < .5 ? 1 : 2, iw = W - l - q; for (let k = 0; k < n; k++) { const w = iw / n, h = R() < .55 ? ln(45, 105) : ln(18, 36), sx = Math.min(w * .8, h > 45 ? ln(24, 36) : 60), sz = Math.min((H - d - u) * .8, h > 45 ? ln(24, 34) : 48); if (h > 45) put(true, l + w * (k + .5), H / 2, 0, Math.min(w * .92, sx + 14), ln(7, 12), Math.min(H - d - u - 3, sz + 14), 1); put(true, l + w * (k + .5), H / 2, 0, sx, h, sz, 1); } }
        else if (c === 9) { const n = H > 84 ? 3 : 2, h = ln(14, 32); for (let k = 0; k < n; k++) put(true, W / 2 + ln(-9, 9), d + 10 + (H - d - u - 20) * (n > 1 ? k / (n - 1) : .5), 0, Math.min(W - l - q - 12, ln(46, 68)), h * ln(.9, 1.1), 12, 0); }
        else if (c === 6) { let p = l + 5; while (p < W - q - 24) { const w = Math.min(ln(28, 66), W - q - 5 - p), z = Math.min(ln(22, 42), H - d - u - 14), up = R() < .5; put(R() < .45, p + w / 2, up ? d + 6 + z / 2 : H - u - 6 - z / 2, 0, w, ln(6.5, 12.5), z, 2); if (R() < .5) put(true, p + ln(6, w - 6), up ? H - u - 9 : d + 9, 0, ln(10, 18), ln(6, 11), 10, 1); p += w + ln(8, 18); } }
        else if (c === 7) { const w = Math.min(W - l - q - 14, 58); put(true, l + 7 + w / 2, d + 24, 0, w, ln(6, 8), 32, 2); if (R() < .6) put(true, W - q - 10, H - u - 9, 0, 13, 4.5, 9, 1); }
        else if (c === 5) put(false, l + 13, H - u - 6, 0, 15, 3.4, 7, 0);
        else if (c === 10) { const a = W / 2 + ln(-6, 6), b = H / 2; put(false, a, b, 0, 30, 11, 13, 0); put(false, a - 19, b, 0, 8.5, 27, 8.5, 0); for (const k of [0, 1]) row(k, 8, 13, 10, .2, [0, 1], (x, y, ro, w, z) => { if (R() < .75) put(false, x, y, ro, w, ln(8, 14), z, 0); }); }
      }
      this.buildings.push(g);
      // Laternen je Straßenklasse: Hauptstraßen beidseitig hell, Wohnstraßen sparsam
      const lamp = (X, Y, k, sod) => { const [x, z] = townP(t, X, Y), y = this.height(x, z), c = k === 3 ? [1, .86, .64, 1.45] : k === 2 ? [1, .74, .44, 1.1] : sod ? [1, .53, .19, .85] : [1, .80, .55, .60]; if (y > 1.5) this.lamps.push(x, y + (k > 2 ? 9 : 6.5), z, -30, ...c, 0, 0, 0, 0); };
      for (let j = -47; j < 48; j++) for (let i = -47; i < 48; i++) { const a = this.eX(t, i, j), b = this.eY(t, i, j), sod = this.city[((t * 96 + j + 48) * 96 + i + 48) * 4 + 3] > 0; for (const [c, w, f] of [[a, by, (v, o) => lamp(i * bx + o, v, a, sod)], [b, bx, (v, o) => lamp(v, j * by + o, b, sod)]]) { if (!c) continue; const S = LSP[c], z = (c === a && w === by ? j : i) * w; for (let k = Math.ceil(z / S - .5); (k + .5) * S < z + w; k++) if (c === 3) { f((k + .5) * S, STW[3]); f((k + .5) * S, -STW[3]); } else f((k + .5) * S, (k & 1 ? 1 : -1) * STW[c]); } }
    });
  }
  // Einzelhöfe in der Feldflur
  buildFarms() {
    const cells = new Map(); for (let i = -46; i < 46; i++) for (let j = -46; j < 46; j++) { const [a, b] = pcg2(i + 4000, j + 7000); if (a > .42) continue; const x = (i + .2 + .6 * b) * 720, z = (j + .2 + .6 * (a * 9 % 1)) * 720; if (this.matAt(x, z, 1) < .8 || this.matAt(x, z, 2) > .05 || this.matAt(x, z, 3) > .02 || this.matAt(x, z, 0) > .2) continue; if (roadDist(x, z) < 75) continue; const h = this.height(x, z), sl = this.slope(x, z); if (h < 6 || Math.hypot(...sl) > .11) continue; if (AIRPORTS.some(p => { const dx = x - p.x * 1000, dz = z - p.z * 1000, t = p.hdg * DEG; return Math.abs(dx * Math.sin(t) - dz * Math.cos(t)) < 5500 && Math.abs(dx * Math.cos(t) + dz * Math.sin(t)) < 420; })) continue;
      const key = Math.floor(x / 9000) * 100 + Math.floor(z / 9000); let g = cells.get(key); if (!g) cells.set(key, g = { x: (Math.floor(x / 9000) + .5) * 9000, z: (Math.floor(z / 9000) + .5) * 9000, r: 6400, gable: { data: [], n: 0 }, flat: { data: [], n: 0 } }); const R = rng(i * 131 + j + 9999), t = b * 3.14, c = Math.cos(t), s = Math.sin(t), P = (u, v, r, sx, sy, sz, ty) => this.addB(g.gable, x + c * u - s * v, z + s * u + c * v, t + r, sx, sy, sz, ty, R());
      P(0, 0, 0, lerp(11, 16, R()), lerp(4.2, 6, R()), lerp(9, 11, R()), 0); P(26, 12, Math.PI / 2, lerp(22, 38, R()), lerp(5, 7.5, R()), lerp(11, 15, R()), 3); if (R() < .7) P(-4, 27, 0, lerp(16, 26, R()), lerp(3.6, 5.5, R()), lerp(8, 12, R()), R() < .5 ? 3 : 2); if (R() < .35) P(-24, 10, Math.PI / 2, 12, 3.4, 7, 3); this.lamps.push(x + c * 13 - s * 10, h + 5, z + s * 13 + c * 10, -30, 1, .72, .42, .9, 0, 0, 0, 0); }
    for (const g of cells.values()) this.buildings.push(g);
  }
  apPos(a, u, v) { const h = a.hdg * DEG; return [a.x * 1000 + Math.sin(h) * u + Math.cos(h) * v, a.z * 1000 - Math.cos(h) * u + Math.sin(h) * v]; }
  buildAirports() {
    AIRPORTS.forEach((a, ai) => {
      const hl = a.hl * 1000, rot = (a.hdg - 90) * DEG, g = { x: a.x * 1000, z: a.z * 1000, r: 900, gable: { data: [], n: 0 }, flat: { data: [], n: 0 } }, R = rng(ai + 40);
      const b = (kind, u, v, sx, sy, sz, type, r = 0) => { const [x, z] = this.apPos(a, u, v); this.addB(g[kind], x, z, rot + r, sx, sy, sz, type, R()); };
      const ty = a.hw + a.to + a.tw, back = ty + a.as[1] * 2 + 4, big = a.hw > 20;
      if (big) {
        b('flat', -50, back + 24, 150, 13, 34, 1); b('flat', 60, back + 20, 60, 8, 24, 1); b('gable', 135, back + 22, 34, 8, 32, 2); b('gable', 178, back + 22, 34, 8, 32, 2); b('gable', 221, back + 22, 34, 8, 32, 2); b('flat', -190, back + 40, 40, 7, 20, 1); b('gable', 280, back + 14, 26, 6, 18, 2);
        const [x, z] = this.apPos(a, -152, back + 22); this.props.push({ kind: 'tower', x, z, y: a.elev, rot: -rot }); this.addObs(x, z, rot, 4.5, 4.5, a.elev - 3, a.elev + 37); this.lights.push([x, a.elev + 40, z, 0, 1, .05, .03, 4]);
      } else { b('gable', a.ap - 28, back + 12, 20, 5, 18, 2); b('gable', a.ap + 2, back + 12, 20, 5, 18, 2); b('gable', a.ap + 32, back + 11, 14, 3.6, 9, 0); }
      if (big) for (const [u, c] of [[-30, [.012, .045, .14]], [-75, [.30, .02, .03]]]) { const [x, z] = this.apPos(a, u, 243), h = a.hdg * DEG; this.props.push({ kind: 'jet', x, z, y: a.elev, rot: Math.atan2(-Math.cos(h), -Math.sin(h)), col: c }); this.addObs(x, z, rot, 2.3, 19, a.elev - 2, a.elev + 6); this.addObs(x, z, rot, 17, 4, a.elev - 2, a.elev + 5); }
      const np = big ? 7 : 3; for (let i = 0; i < np; i++) { if (R() < .2) continue; const u = big ? 40 + i * 26 : a.ap - 32 + i * 26, v = back - (big ? 28 : 13); const [x, z] = this.apPos(a, u, v); this.props.push({ kind: 'plane', x, z, y: a.elev, rot: -rot + Math.PI, col: [[.5, .04, .04], [.04, .12, .42], [.03, .28, .12], [.6, .33, .02]][i % 4] }); this.addObs(x, z, rot, 4.5, 4, a.elev - 2, a.elev + 2.4); }
      { const [x, z] = this.apPos(a, -hl + 260, -(a.hw + 32)); this.props.push({ kind: 'sock', x, z, y: a.elev, rot: 0 }); this.addObs(x, z, 0, .3, .3, a.elev - 1, a.elev + 6); }
      this.buildings.push(g);
      // Befeuerung
      const L = (u, v, c, I, y = .5, w = 0) => { const [x, z] = this.apPos(a, u, v); return [x, Math.max(this.height(x, z), a.elev - 4) + y, z, w, c[0], c[1], c[2], I]; };
      const wh = [1, .9, .72], gr = [.1, 1, .35], rd = [1, .05, .03], bl = [.12, .25, 1];
      for (let u = -hl; u <= hl + 1; u += 60) for (const s of [-1, 1]) this.lights.push(L(u, s * (a.hw + 1.5), wh, 3));
      for (let k = -5; k <= 5; k++) for (const s of [-1, 1]) this.lights.push(L(s * (hl + 3), k / 5 * a.hw, gr, 3.2), L(s * (hl + 1), k / 5 * a.hw + .8, rd, 1.2));
      const tyC = a.hw + a.to; for (let u = -hl; u <= hl; u += big ? 40 : 30) this.lights.push(L(u, tyC - a.tw - 1, bl, 1), L(u, tyC + a.tw + 1, bl, 1));
      if (big) for (const s of [-1, 1]) for (let d = 30; d <= 720; d += 30) { for (const v of d === 300 ? [-14, -11, -8, -5, -2, 0, 2, 5, 8, 11, 14] : [-1.8, 0, 1.8]) this.lights.push(L(s * (hl + d), v, wh, 5, 1.2)); this.lights.push(L(s * (hl + d), 0, [1, 1, 1], d > 300 ? 9 : 0, 1.4, -1 - d / 90)); }
      for (const s of [-1, 1]) { const o = []; [2.5, 2.83, 3.17, 3.5].forEach((an, i) => o.push(L(s * (hl - 290), s * (a.hw + 15 + (3 - i) * 8), wh, 14, .8, an))); const h = (a.hdg + (s > 0 ? 180 : 0)) * DEG, p = this.apPos(a, s * hl, 0); this.papi.push({ l: o, x: p[0], z: p[1], dir: [Math.sin(h), -Math.cos(h)] }); }
    });
    // Landebahnen für Navigation
    this.runways = []; AIRPORTS.forEach((a, i) => { for (const s of [-1, 1]) { const hdg = wrap360(a.hdg + (s > 0 ? 180 : 0)), [x, z] = this.apPos(a, s * a.hl * 1000, 0); this.runways.push({ ap: a, i, hdg, x, z, elev: a.elev, len: a.hl * 2000, name: String(Math.round(hdg / 10) || 36).padStart(2, '0') }); } });
  }
  onPavement(x, z) {
    for (const a of AIRPORTS) {
      const dx = x - a.x * 1000, dz = z - a.z * 1000; if (Math.abs(dx) + Math.abs(dz) > 2200) continue; const h = a.hdg * DEG, u = dx * Math.sin(h) - dz * Math.cos(h), v = dx * Math.cos(h) + dz * Math.sin(h), hl = a.hl * 1000, ty = a.hw + a.to;
      if (Math.abs(u) < hl + 2 && Math.abs(v) < a.hw + 1) return true; if (Math.abs(u) < hl + 2 && Math.abs(v - ty) < a.tw + 1) return true;
      if (Math.abs(u - a.ap) < a.as[0] + 2 && Math.abs(v - (ty + a.tw + a.as[1] - 2)) < a.as[1] + 2) return true;
      if (v > 0 && v < ty) for (const c of [-hl + 9, hl - 9, -hl * .33, hl * .33]) if (Math.abs(u - c) < a.tw + 1) return true;
    } return false;
  }
  // ILS-/Landehilfe: beste Bahn vor der Nase
  nav(ac, ils) {
    let best = null; for (const r of this.runways) { if (ils && !r.ap.ils) continue; const dx = r.x - ac.pos[0], dz = r.z - ac.pos[2], d = Math.hypot(dx, dz), h = r.hdg * DEG, along = dx * Math.sin(h) - dz * Math.cos(h), cross = dx * Math.cos(h) + dz * Math.sin(h);
      const dh = Math.abs(wrapPi((r.hdg - ac.hdg) * DEG)), sc = d + (along < -r.len ? 60000 : 0) + dh * 6000; if (!best || sc < best.sc) best = { sc, r, d, along, loc: Math.atan2(cross, Math.max(Math.abs(along) + 900, 900)) / DEG * Math.sign(along + 900 || 1), gs: Math.atan2(ac.pos[1] - ac.K.hgt - r.elev, Math.max(along + 290, 1)) / DEG }; }
    return best;
  }
}
