// Flight plans of the players: message D of the game (Game::planText in nativ/core/flightdeck.cpp). Everything in it is checked here, because it goes on to the other players and to the radar page.
'use strict';
const clean = (s, n) => String(s ?? '').replace(/[\u0000-\u001f\u007f-\u009f\u2028-\u202e\u2066-\u2069]/g, '').trim().slice(0, n), num = (s, a, b) => { const v = parseFloat(s); return v >= a && v <= b ? v : NaN; };
// from, to, runway, cruising height, next point, then a line for each point: name, x, z, ft, seconds from the next point, kind (0 start, 1 fix, 2 final, 3 runway, 4 after take-off, 5 way in). Nothing: no plan
function read(text) {
  const f = text.split('\n'); if (f.length < 7 || f.length > 100) return null; const p = []; for (const l of f.slice(5)) { const q = l.split('\t'), [x, z] = [num(q[1], -1e6, 1e6), num(q[2], -1e6, 1e6)], alt = num(q[3], -2000, 1e5), t = num(q[4], 0, 1e6); if (q.length !== 6 || [x, z, alt, t].some(Number.isNaN)) return null; p.push({ n: clean(q[0], 16) || '?', x: Math.round(x), z: Math.round(z), alt: Math.round(alt), t: Math.round(t), k: Math.round(num(q[5], 0, 5)) || 0 }); }
  if (p.length < 2) return null; const leg = Math.max(1, Math.min(p.length - 1, parseInt(f[4], 10) || 1)); return { from: clean(f[0], 12), to: clean(f[1], 12), rwy: clean(f[2], 4), cruise: Math.round(num(f[3], 0, 1e5)) || 0, leg, p };
}
const write = q => q ? [q.from, q.to, q.rwy, q.cruise, q.leg, ...q.p.map(p => [p.n, p.x, p.z, p.alt, p.t, p.k].join('\t'))] : [];
function ahead(q, x, z, gs) { // what is left from this place on: metres along the points and seconds
  const n = q.p[q.leg]; let left = Math.hypot(n.x - x, n.z - z); const near = left; for (let i = q.leg + 1; i < q.p.length; i++) left += Math.hypot(q.p[i].x - q.p[i - 1].x, q.p[i].z - q.p[i - 1].z); return { left, eta: gs > 25 ? near / gs + Math.max(q.p[q.p.length - 1].t - n.t, 0) : -1, first: gs > 25 ? near / gs : -1 };
}
module.exports = { read, write, ahead };
