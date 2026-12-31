// The weather map: what it holds, how it is packed for the games (message V, read in nativ/core/wxmap.cpp) and where the sun stands. Used by live.js and live-worker.js.
// A grid has nx x nz cells of `cell` metres in the coordinates of the game and 11 values of one byte for each: cover, base, top of the low clouds, the same of the clouds above them, cirrus, rain, thunderstorm, haze, wet ground;
// besides that for every block of 8 x 8 cells the wind at some heights (1/20 m/s, blowing to the east and to the south) and the gusts (1/4 m/s).
'use strict';
const zlib = require('zlib'), N = 128, NC = 11, B = 8, NW = N / B, CELL = 2000, KT = .514444, D = Math.PI / 180;
const LEVELS = [10, 540, 1457, 3012, 5574, 9164]; // 10 m above the ground, then 950, 850, 700, 500 and 300 hPa in the standard atmosphere
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, byte = v => Math.round(clamp(v, 0, 1) * 255);
const put = { h: m => byte(Math.sqrt(Math.max(m, 0) / 13000)), haze: b => byte(Math.log(Math.max(b, 1e-6) / 1e-6) / Math.log(3e4)), part: byte }, get = { h: q => (q / 255) ** 2 * 13000, haze: q => 1e-6 * Math.exp(q / 255 * Math.log(3e4)), part: q => q / 255 };
const KIND = ['part', 'h', 'h', 'part', 'h', 'h', 'part', 'part', 'part', 'haze', 'part'], KEYS = ['cover', 'base', 'top', 'cover2', 'base2', 'top2', 'cirrus', 'rain', 'storm', 'haze', 'wet'];
function grid(x0, z0, nx, nz) { nx = Math.max(N, Math.ceil(nx / B) * B); nz = Math.max(N, Math.ceil(nz / B) * B); return { x0, z0, nx, nz, cell: CELL, v: new Uint8Array(nx * nz * NC), wind: new Int16Array(nx * nz / B / B * LEVELS.length * 2), gust: new Uint8Array(nx * nz / B / B), info: '' }; }
function set(g, i, c) { const n = g.nx * g.nz; for (let k = 0; k < NC; k++) g.v[k * n + i] = put[KIND[k]](c[KEYS[k]]); }
function at(g, x, z) { // the cell at this place, nearest; wind on the ground in knots
  const i = clamp(Math.floor((x - g.x0) / g.cell), 0, g.nx - 1), j = clamp(Math.floor((z - g.z0) / g.cell), 0, g.nz - 1), n = g.nx * g.nz, o = {}; KEYS.forEach((k, q) => { o[k] = get[KIND[q]](g.v[q * n + j * g.nx + i]); });
  const wn = g.nx / B * g.nz / B, w = Math.floor(j / B) * g.nx / B + Math.floor(i / B), u = g.wind[w] / 20, v = g.wind[wn + w] / 20; o.u = u; o.v = v; o.wind = Math.hypot(u, v) / KT; o.wdir = (Math.atan2(-u, v) / D + 360) % 360; o.gust = g.gust[w] / 4 / KT; return o;
}
function corner(g, x, z) { const f = (p, o, n) => clamp(Math.round(((p - o) / g.cell - N / 2) / B) * B, 0, n - N); return [f(x, g.x0, g.nx), f(z, g.z0, g.nz)]; } // of the piece around a player, on whole blocks
function pack(g, ci, cj, sun, drift) { // without the first two bytes: kind, flags
  const inf = Buffer.from(g.info, 'utf8'), L = LEVELS.length, h = Buffer.alloc(12 + 32 + L * 4); [1, N, NC, L, inf.length, 0].forEach((v, i) => h.writeUInt16LE(v, i * 2)); [g.x0 + ci * g.cell, g.z0 + cj * g.cell, g.cell, sun.lat, sun.dec, sun.noon, drift.speed, drift.dir, ...LEVELS].forEach((v, i) => h.writeFloatLE(v, 12 + i * 4));
  const v = Buffer.alloc(N * N * NC), n = g.nx * g.nz; for (let k = 0, o = 0; k < NC; k++) for (let j = 0; j < N; j++, o += N) v.set(g.v.subarray(k * n + (cj + j) * g.nx + ci, k * n + (cj + j) * g.nx + ci + N), o);
  const bw = g.nx / B, wn = bw * g.nz / B, w = Buffer.alloc(NW * NW * (L * 4 + 1)); let o = 0; for (let k = 0; k < L * 2; k++) for (let j = 0; j < NW; j++) for (let i = 0; i < NW; i++, o += 2) w.writeInt16LE(g.wind[k * wn + (cj / B + j) * bw + ci / B + i], o); for (let j = 0; j < NW; j++) for (let i = 0; i < NW; i++) w[o++] = g.gust[(cj / B + j) * bw + ci / B + i];
  return zlib.deflateSync(Buffer.concat([h, inf, v, w]), { level: 6 });
}
// declination and the hour at which the sun stands highest, by the clock of the zone (NOAA, good to about a minute); off: hours between that clock and UTC
function sun(t, lat, lon, off) {
  const d = new Date(t), g = 2 * Math.PI / 365.2425 * ((t - Date.UTC(d.getUTCFullYear(), 0, 1)) / 864e5 - .5), c = Math.cos, s = Math.sin, eq = 229.18 * (.000075 + .001868 * c(g) - .032077 * s(g) - .014615 * c(2 * g) - .040849 * s(2 * g));
  return { lat, dec: (.006918 - .399912 * c(g) + .070257 * s(g) - .006758 * c(2 * g) + .000907 * s(2 * g) - .002697 * c(3 * g) + .00148 * s(3 * g)) / D, noon: 12 + off - lon / 15 - eq / 60 };
}
function clock(zone) { const f = new Intl.DateTimeFormat('en-GB', { timeZone: zone, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' }); return t => { const m = Math.floor(t / 6e4) * 6e4, p = {}; for (const q of f.formatToParts(m)) p[q.type] = +q.value; return (Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute) - m) / 3.6e6; }; } // hours ahead of UTC, with summer time
const preset = c => c.storm > .4 ? 6 : c.rain > .15 ? 5 : c.haze > 2.5e-4 ? 4 : c.cover > .8 || c.cover2 > .9 ? 3 : c.cover > .35 ? 2 : c.cover > .05 || c.cover2 > .3 ? 1 : 0; // the closest of the seven kinds in the menu, for older games and the radar page
module.exports = { N, NC, B, CELL, KT, D, LEVELS, grid, set, at, corner, pack, sun, clock, preset, clamp };
