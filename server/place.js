// Search for places through a Photon server (https://github.com/komoot/photon, a search over OpenStreetMap): --photon <address>. The games ask over their connection, never Photon itself, so the password of this server protects that one as well.
'use strict';
const http = require('http'), https = require('https'), { E, A, S1, S2, LAT0, LON0 } = { E: Math.sqrt((1 / 298.257222101) * (2 - 1 / 298.257222101)), A: 6378137, S1: 48 + 2 / 3, S2: 53 + 2 / 3, LAT0: 51, LON0: 10.5 }, D = Math.PI / 180;
// the flat map, the same as in map/geo.py
const tt = p => Math.tan(Math.PI / 4 - p / 2) / ((1 - E * Math.sin(p)) / (1 + E * Math.sin(p))) ** (E / 2), mm = p => Math.cos(p) / Math.sqrt(1 - (E * Math.sin(p)) ** 2), N = (Math.log(mm(S1 * D)) - Math.log(mm(S2 * D))) / (Math.log(tt(S1 * D)) - Math.log(tt(S2 * D))), G = mm(S1 * D) / (N * tt(S1 * D) ** N), R0 = A * G * tt(LAT0 * D) ** N;
const fwd = (lon, lat) => { const r = A * G * tt(lat * D) ** N, h = N * (lon - LON0) * D; return [r * Math.sin(h), r * Math.cos(h) - R0]; };
const inv = (x, z) => { const y = z + R0, t = (Math.hypot(x, y) / (A * G)) ** (1 / N); let p = Math.PI / 2 - 2 * Math.atan(t); for (let i = 0; i < 6; i++) p = Math.PI / 2 - 2 * Math.atan(t * ((1 - E * Math.sin(p)) / (1 + E * Math.sin(p))) ** (E / 2)); return [Math.atan2(x, y) / N / D + LON0, p / D]; };
const KIND = { city: 'Stadt', town: 'Stadt', village: 'Dorf', hamlet: 'Weiler', isolated_dwelling: 'Einzelhof', suburb: 'Stadtteil', quarter: 'Stadtteil', neighbourhood: 'Stadtteil', borough: 'Stadtbezirk', municipality: 'Gemeinde', county: 'Landkreis', state: 'Bundesland', island: 'Insel', peak: 'Berg', volcano: 'Berg', saddle: 'Pass', water: 'Gewässer', river: 'Fluss', stream: 'Bach', castle: 'Burg oder Schloss', stadium: 'Stadion', aerodrome: 'Flugplatz', attraction: 'Sehenswürdigkeit', museum: 'Museum', station: 'Bahnhof', tower: 'Turm', nature_reserve: 'Naturschutzgebiet', forest: 'Wald', wood: 'Wald', glacier: 'Gletscher', valley: 'Tal', dam: 'Staudamm' };
const clean = (s, n) => String(s ?? '').replace(/[\u0000-\u001f\u007f-\u009f\u2028-\u202e\u2066-\u2069]/g, ' ').trim().slice(0, n);
function get(url) { // at most 1 MB and 6 s; no redirects, so that the search reaches only the address that was given
  return new Promise((ok, no) => { const q = (url.protocol === 'https:' ? https : http).get(url, { headers: { accept: 'application/json', 'user-agent': 'flugsimulator-server' } }, r => { const b = []; let n = 0; r.on('data', d => { if ((n += d.length) > 1e6) q.destroy(new Error('answer too long')); else b.push(d); }); r.on('end', () => ok({ status: r.statusCode, text: Buffer.concat(b).toString('utf8') })); r.on('error', no); }); q.on('error', no); const t = setTimeout(() => q.destroy(new Error('no answer')), 6000); q.on('close', () => clearTimeout(t)); });
}
module.exports = function place({ url, box, log }) {
  const base = new URL(url.replace(/\/+$/, '').replace(/\/api$/, '') + '/api'); if (!/^https?:$/.test(base.protocol)) throw new Error('the address has to begin with http:// or https://');
  const lon = [], lat = []; for (let i = 0; i <= 8; i++) for (const [x, z] of [[box[0] + (box[2] - box[0]) * i / 8, box[1]], [box[0] + (box[2] - box[0]) * i / 8, box[3]], [box[0], box[1] + (box[3] - box[1]) * i / 8], [box[2], box[1] + (box[3] - box[1]) * i / 8]]) { const p = inv(x, z); lon.push(p[0]); lat.push(p[1]); }
  const area = [Math.min(...lon), Math.min(...lat), Math.max(...lon), Math.max(...lat)].map(v => v.toFixed(4)).join(','), kept = new Map(); let busy = 0, lang = true, quiet = 0;
  async function ask(text) {
    const u = new URL(base); u.searchParams.set('q', text); u.searchParams.set('limit', '12'); u.searchParams.set('bbox', area); if (lang) u.searchParams.set('lang', 'de'); let r = await get(u);
    if (r.status === 400 && lang) { u.searchParams.delete('lang'); r = await get(u); if (r.status === 200) lang = false; } if (r.status !== 200) throw new Error('answer ' + r.status); // some Photon servers know no German names
    const o = [], F = JSON.parse(r.text).features; for (const f of Array.isArray(F) ? F : []) {
      const c = f && f.geometry && f.geometry.coordinates, p = f && f.properties; if (!p || !Array.isArray(c) || !Number.isFinite(c[0]) || !Number.isFinite(c[1]) || Math.abs(c[1]) > 85) continue; const [x, z] = fwd(c[0], c[1]); if (!(x > box[0] && x < box[2] && z > box[1] && z < box[3])) continue;
      const street = [p.street, p.housenumber].filter(Boolean).join(' '), name = clean(p.name || street, 60); if (!name) continue; const more = [KIND[p.osm_value], p.name && street, p.city || p.county, p.state].map(v => clean(v, 40)).filter((v, i, l) => v && v !== name && l.indexOf(v) === i).slice(0, 3).join(', ');
      if (o.some(q => q[0] === name && Math.hypot(q[2] - x, q[3] - z) < 3000)) continue; o.push([name, more, Math.round(x), Math.round(z)]); if (o.length === 6) break; } return o;
  }
  async function find(text) { // [[name, what and where, x, z], ...] or null: no answer
    const q = clean(text, 60).replace(/\s+/g, ' ').toLowerCase(); if (q.length < 2) return []; const k = kept.get(q); if (k && Date.now() - k.t < 3.6e6) return k.l; if (busy >= 6) return null; busy++;
    try { const l = await ask(q); kept.delete(q); kept.set(q, { t: Date.now(), l }); if (kept.size > 500) kept.delete(kept.keys().next().value); return l; } catch (e) { if (Date.now() > quiet) { quiet = Date.now() + 60000; log('place search:', e.message); } return null; } finally { busy--; }
  }
  return { find };
}; Object.assign(module.exports, { fwd, inv });
