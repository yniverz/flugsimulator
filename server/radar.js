// The radar page of the multiplayer server: a live map of everybody who is flying, for any browser.
// It only listens: positions of the players come through server.js anyway, the planes of the computer from traffic.js. This file unpacks them, remembers the way every plane has flown and sends all of it to the open pages once a second (server-sent events).
// The binary formats are NState::put and message A in nativ/core/net.cpp; the lists of planes and phases follow nativ/core/airtraffic.*.
'use strict';
const PRESET = require('./wxgrid.js').preset, PLAN = require('./plan.js'), fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const DIR = path.join(__dirname, 'radar'), MAXVIEW = 200, MAXTRACK = 3000, DEG = Math.PI / 180;
const TYPES = { c172: { name: 'Cessna 172', code: 'C172', size: 8.3, jet: 0 }, a320: { name: 'Airbus A320', code: 'A320', size: 37.6, jet: 1 }, b748: { name: 'Boeing 747-8', code: 'B748', size: 76.3, jet: 1 }, bu131: { name: 'Bücker Bü 131', code: 'BU31', size: 7.4, jet: 0 }, me262: { name: 'Messerschmitt Me 262', code: 'ME262', size: 12.5, jet: 1 }, ef2000: { name: 'Eurofighter Typhoon', code: 'EUFI', size: 16, jet: 1 }, concorde: { name: 'Concorde', code: 'CONC', size: 61.7, jet: 1 } };
const BOTS = 'a320 c172 a320 b748 c172 a320 c172 b748 b748 c172 c172 a320 c172'.split(' '); // plane of the computer with the number 1, 2, ...: list RL in airtraffic.cpp
const CALL = ['Fjordair 214', 'D-ENHB', 'Rubinair 88', 'Weltflug 701', 'D-EFIN', 'Waldair 52', 'D-ESTE', 'Weltflug 930', 'Rubinair 610', 'D-EKAP', 'D-EIGR', 'Nachtfalter 17', 'D-EVIO']; // callsigns: Bot::call in airtraffic.cpp
const callOf = (n, v) => { const s = CALL[n - 1]; if (!s || !v) return s; if (/^D-/.test(s)) return s.slice(0, -2) + [7, 11].map((k, i) => String.fromCharCode(65 + (s.charCodeAt(s.length - 2 + i) - 65 + v * k) % 26)).join(''); const k = s.lastIndexOf(' ') + 1; return s.slice(0, k) + ((+s.slice(k) - 1 + v * 137) % 949 + 1); }; // another one for each visit, the same as in Bot::call
const PHASES = ['park', 'push', 'taxiout', 'hold', 'lineup', 'takeoff', 'climb', 'route', 'final', 'rollout', 'taxiin', 'cruise', 'lost', 'away'];

function readState(b, o) { // NState, 56 bytes
  const q = [0, 1, 2, 3].map(i => b.readInt16LE(o + 16 + i * 2) / 32767), l = Math.hypot(...q); if (l < .7) return null; const [x, y, z, w] = q.map(v => v / l), f = b.readUInt16LE(o + 54), s = b[o + 53];
  const fx = -2 * (x * z + w * y), fy = -2 * (y * z - w * x), fz = -(1 - 2 * (x * x + y * y)), ry = 2 * (x * y + w * z), uy = 1 - 2 * (x * x + z * z); // nose and wing in the world: x east, y up, z south
  return { t: b.readUInt32LE(o), x: b.readInt32LE(o + 4) / 100, y: b.readInt32LE(o + 8) / 100, z: b.readInt32LE(o + 12) / 100, vx: b.readInt16LE(o + 24) / 50, vy: b.readInt16LE(o + 26) / 50, vz: b.readInt16LE(o + 28) / 50, hdg: (Math.atan2(fx, -fz) / DEG + 360) % 360, pitch: Math.asin(Math.max(-1, Math.min(1, fy))) / DEG, roll: Math.atan2(-ry, uy) / DEG,
    flap: b[o + 42] / 5, gear: b[o + 43] / 255, n1: b[o + 44] / 2, rpm: b[o + 45] * 12, sb: Math.max(b[o + 46], b[o + 47]) / 255, rev: b[o + 48] / 255, smoke: s >> 4, ground: !!(f & 1), engine: !!(f & 2), gone: !!(f & 4), ll: !!(f & 16), smk: !!(f & 256), crashed: !!(f & 512) };
}

module.exports = function radar({ clients, now, world, log, real, flights: fleet, game, live }) { // real, fleet: map.js and flights.js when the server flies over the real world
  let map; if (real) { const F = fleet ? fleet.fields : require('./flights.js').readFields(real); map = { real: real.info.id, name: real.info.name, credits: real.info.credits, box: real.info.box, airports: F.map(a => { const r = a.runs[0]; return { id: a.id, name: a.name, x: (r.p[0][0] + r.p[1][0]) / 2, z: (r.p[0][1] + r.p[1][1]) / 2, hdg: (r.h / DEG + 360) % 360, hl: r.len / 2, hw: r.w / 2, elev: a.elev, size: a.size, runs: a.runs.map(q => [...q.p[0], ...q.p[1], q.w, q.surf, ...q.n].map(v => typeof v === 'number' ? Math.round(v * 10) / 10 : v)) }; }) }; } else try { map = JSON.parse(fs.readFileSync(path.join(DIR, 'map.json'), 'utf8')); } catch (e) { log('radar page switched off, folder "radar" is missing or incomplete:', e.message); return null; }
  const AP = map.airports, flights = new Map(), bots = new Map(), viewers = new Set(), tower = new Map(); let botsAt = -1e9, towerAt = -1e9;
  // ---------------------------------------------------------------- what is known about a flight
  const uv = (a, x, z) => { const h = a.hdg * DEG, dx = x - a.x, dz = z - a.z; return [dx * Math.sin(h) - dz * Math.cos(h), dx * Math.cos(h) + dz * Math.sin(h)]; };
  const airportAt = (x, z) => real ? AP.reduce((b, a, i) => { const d = Math.hypot(a.x - x, a.z - z); return d < Math.max(900, a.hl * 1.7 + (a.size === 2 ? 1500 : 0)) && d < b[1] ? [i, d] : b; }, [-1, 1e9])[0] : AP.findIndex(a => { const [u, v] = uv(a, x, z); return Math.abs(u) < a.hl + 400 && Math.abs(v) < 500; });
  const ids = new Map(AP.map((a, i) => [a.id, i])), idx = id => ids.has(id) ? ids.get(id) : -1;
  const threshold = i => { const a = AP[i], s = i === 1 ? 1 : -1, h = a.hdg * DEG; return [a.x + s * Math.sin(h) * a.hl, a.z - s * Math.cos(h) * a.hl]; }; // where the computer lands: AirTraffic::land
  // The way still to go, as AirTraffic::plan lays it: over the last way points to a gate in front of the runway, from there straight in. Newer games send the real way, this is the estimate without it
  const ahead = (f, b, jet) => {
    const a = AP[b.to], [ex, ez] = threshold(b.to), h = (a.hdg + (b.to === 1 ? 180 : 0)) * DEG, at = (al, v) => [ex - Math.sin(h) * al + Math.cos(h) * v, ez + Math.cos(h) * al + Math.sin(h) * v].map(Math.round), end = [ex, ez].map(Math.round), al = (ex - f.x) * Math.sin(h) - (ez - f.z) * Math.cos(h); if (b.ph === 8) return al > 0 ? [end] : [];
    const gate = jet ? at(18000, 0) : at(4300, b.to === 1 ? -700 : 700), l = [gate, end]; if (jet) { if (b.wi === 0) l.unshift([-37000, 14500]); } else { const p = at(6500, b.to === 1 ? -2600 : 2600); if (Math.hypot(f.x - gate[0], f.z - gate[1]) > Math.hypot(p[0] - gate[0], p[1] - gate[1])) l.unshift(p); } return l;
  };
  const rest = (f, l) => { // the part of a known way that still lies ahead: from the end of the nearest piece
    let best = 1e12, k = 0; for (let i = 1; i < l.length; i++) { const [ax, az] = l[i - 1], dx = l[i][0] - ax, dz = l[i][1] - az, u = Math.max(0, Math.min(1, ((f.x - ax) * dx + (f.z - az) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(ax + dx * u - f.x, az + dz * u - f.z); if (d < best - 1) { best = d; k = u === 0 && i === 1 ? 0 : i; } } return l.slice(k); };
  const length = (f, l) => { let x = f.x, z = f.z, s = 0; for (const p of l) { s += Math.hypot(p[0] - x, p[1] - z); [x, z] = p; } return s; };
  function traffic(m) { // message A, as the players get it
    if (m.length < 11) return; const n = m[10], t = now(); if (m.length < 11 + n * 65) return; bots.clear(); botsAt = t;
    for (let i = 0; i < n; i++) { const o = 11 + i * 65, s = readState(m, o + 1), e = o + 57; if (s) bots.set(m[o], { s, ph: Math.min(m[e], 13), ap: m[e + 1] % AP.length, to: m[e + 2] % AP.length, stand: m.readInt8(e + 3), wi: m[e + 4], slot: !!(m[e + 5] & 1), orbit: !!(m[e + 5] & 4), out: !!(m[e + 5] & 8), visit: m[e + 5] >> 4 }); }
    // what newer games add, each part with a number in front, as in case 'A' of Game::netMessage: 1 the way ahead of one plane in turn, 2 the list of the tower. Nothing is taken over before the whole rest has been read
    const from = 11 + n * 65, todo = []; let i = from, odd = false;
    const way = (id, q, k) => { const f = flights.get('b' + id), l = []; for (let j = 0; j < k; j++) l.push([m.readInt32LE(q + j * 10) / 50, m.readInt32LE(q + 4 + j * 10) / 50].map(Math.round)); if (f && l.every(p => Math.abs(p[0]) < 3e5 && Math.abs(p[1]) < 3e5)) { f.route = l; f.routeT = t; } };
    while (i + 3 <= m.length && !odd) {
      const tag = m[i], a = m[i + 1], b = m[i + 2], q = i + 3, e = q + (tag === 1 ? b * 10 : tag === 2 ? a * 6 + b * 7 : 1e9); if (e > m.length) { odd = true; break; } i = e;
      todo.push(tag === 1 ? () => way(a, q, b) : () => {
        tower.clear(); towerAt = t; const take = (id, f, o, st) => { if ((f & 3) < AP.length) tower.set(id, { ap: f & 3, land: !!(f & 4), st, at: t + m.readInt16LE(o) * 250 }); };
        for (let o = q + a * 6; o < e; o += 7) { const id = m.readUInt32LE(o) & 0xffffff; if (id < 1000) take('b' + id, m[o + 4], o + 5, m[o + 4] >> 3 & 3); }
        for (let o = q; o < q + a * 6; o += 6) { const st = m[o + 2] >> 3 & 3; if (st < 2) take('p' + m.readUInt16LE(o), m[o + 2], o + 4, st); } // players: only slots that are still to come, 1 is cleared
      });
    }
    if (i !== m.length && m.length === from + 2 + m[from + 1] * 10) way(m[from], from + 2, m[from + 1]); else for (const f of todo) f(); // one version sent the way without a number
  }
  function update(id, s, t, bot) {
    let f = flights.get(id); const T = Math.max(-.3, Math.min(2, ((t - s.t) | 0) / 1000)), x = s.x + s.vx * T, y = s.y + s.vy * T, z = s.z + s.vz * T, v = Math.hypot(s.vx, s.vz);
    if (![x, y, z].every(q => Math.abs(q) < 1e6)) return null;
    if (f && Math.hypot(x - f.x, y - f.y, z - f.z) > 150 + (Math.hypot(v, s.vy) + 60) * (t - f.seen) / 1000 * 1.6) f = null; // set to another place: a new flight
    if (!f) { f = { id, leg: ((flights.get(id) || { leg: 0 }).leg + 1), track: [], base: 0, x, y, z, seen: t, from: -1, dep: 0, arr: 0, dist: 0, air: !s.ground, first: true, route: null, routeT: 0, way: null, origin: s.ground ? 'ground' : 'air' }; flights.set(id, f); }
    const moved = Math.hypot(x - f.x, z - f.z); if (!s.ground) f.dist += moved; f.x = x; f.y = y; f.z = z; f.seen = t; f.s = s; f.v = v; f.trk = v > 1.5 ? (Math.atan2(s.vx, -s.vz) / DEG + 360) % 360 : s.hdg;
    if (s.ground) { const a = airportAt(x, z); if (f.air && !f.first) { f.arr = t; f.air = false; } if (a >= 0) f.at = a; else f.at = -1; } else { if (!f.air) { f.air = true; f.from = f.at === undefined ? -1 : f.at; f.origin = 'ground'; f.dep = t; f.arr = 0; f.dist = 0; } f.at = -1; } if (f.first && f.air && !bot) f.dep = t; f.first = false; // players may begin in the air
    // the way flown: a point when the plane has left the straight line from the last one, at the latest after 15 seconds
    const p = f.track[f.track.length - 1], q = p && (t - p[0] * 1000) / 1000, pt = [Math.round(t / 100) / 10, Math.round(x), Math.round(z), Math.round(y), Math.round(v * 10) / 10];
    if (!p || (moved > 0 || v > .5) && (Math.hypot(p[1] + f.pvx * q - x, p[2] + f.pvz * q - z) > (s.ground ? 4 : 15) || Math.abs(p[3] + f.pvy * q - y) > 12 || q > 15)) { f.track.push(pt); f.pvx = s.vx; f.pvy = s.vy; f.pvz = s.vz; if (f.track.length > MAXTRACK) { f.track.splice(0, 500); f.base += 500; } }
    if (bot) f.bot = bot; return f;
  }
  const r0 = v => Math.round(v), r1 = v => Math.round(v * 10) / 10;
  function row(f, more) { const s = f.s; return { id: f.id, leg: f.leg, x: r1(f.x), z: r1(f.z), alt: r1(f.y), gs: r1(f.v), vs: r1(s.vy), hdg: r1(s.hdg), trk: r1(f.trk), pitch: r0(s.pitch), roll: r0(s.roll), ground: s.ground, crashed: s.crashed, engine: s.engine, n1: r0(s.n1), rpm: s.rpm, flap: r0(s.flap), gear: r1(s.gear), sb: r1(s.sb), rev: s.rev > .5, ll: s.ll, smk: s.smk, at: s.ground ? f.at : -1, dep: f.dep ? r0((now() - f.dep) / 1000) : -1, arr: f.arr ? r0((now() - f.arr) / 1000) : -1, dist: r0(f.dist), n: f.base + f.track.length, ...more }; }
  function snapshot() {
    const t = now(), keep = new Set(), out = [], slot = id => t - towerAt < 6000 && tower.get(id) || null, till = q => Math.max(0, r0((q.at - t) / 1000));
    for (const c of clients.values()) if (c.state && c.state.length >= 56 && c.info && Date.now() - c.flying < 5000) {
      const s = readState(c.state, 0); if (!s || (s.gone && !s.crashed)) continue; if (s.crashed) { s.vx = s.vy = s.vz = 0; s.gone = false; } const f = update('p' + c.id, s, t); if (!f) continue; keep.add(f.id); const sl = !s.crashed && slot(f.id), land = sl && sl.land && !s.ground; f.way = land ? [threshold(sl.ap).map(Math.round)] : null; /* a wreck stays for five seconds */ const fp = !s.crashed && c.plan || null; let go = null; f.plan = fp; if (fp) { go = PLAN.ahead(fp, f.x, f.z, f.v); if (s.ground && f.v < 25) go.eta = go.first = -1; if (!land || idx(fp.to) === sl.ap) f.way = fp.p.slice(fp.leg).map(p => [p.x, p.z]); } const own = !c.info[2] && TYPES[c.info[0]];
      out.push(row(f, { kind: 'player', name: c.name, model: own ? own.name : c.info[1], code: own ? own.code : '', size: own ? own.size : c.info[4], jet: c.info[3], from: f.from >= 0 ? f.from : fp ? idx(fp.from) : -1, to: land ? sl.ap : fp ? idx(fp.to) : -1, origin: f.origin, slot: !!sl && sl.st === 1, tower: !!land, plan: fp ? { cruise: fp.cruise, rwy: fp.rwy, next: fp.p[fp.leg].n, dest: fp.to } : 0, left: land || fp ? r0(length(f, f.way)) : -1, eta: land ? till(sl) : go ? r0(go.eta) : -1, start: sl && !sl.land && s.ground ? till(sl) : -1 }));
    }
    const crew = real && fleet ? new Map(fleet.list(t).map(b => [b.id, b])) : null; if (crew) { botsAt = t; bots.clear(); for (const b of crew.values()) bots.set(b.id, b); }
    if (t - botsAt < 6000) for (const [n, b] of bots) if (!b.s.gone && b.ph !== 13) {
      const f = update('b' + n, b.s, t, b); if (!f) continue; if (crew) { f.route = b.way; f.routeT = t; } keep.add(f.id); const T = TYPES[crew ? b.code : BOTS[n - 1]] || { name: 'Flugzeug', code: '', size: 30, jet: 1 }, over = b.ph === 11, going = b.to >= 0 && !b.out && (b.ph === 6 || b.ph === 7 || b.ph === 8);
      let left = -1, eta = -1; const known = f.route && t - f.routeT < 20000 && f.route.length > 1; f.way = known ? rest(f, f.route) : going && !crew ? ahead(f, b, T.jet) : null;
      if (going) { left = Math.max(0, length(f, f.way || []) - (known ? AP[b.to].hl * 2 - 40 : 0)); const last = Math.min(left, T.jet ? 18000 : 4300); eta = (left - last) / Math.max(f.v, 30) + last / (T.jet ? 72 : 35); } // to the threshold, the real way ends at the other end of the runway; the final approach is flown slower
      const sl = slot(f.id); if (sl && sl.land && going && sl.ap === b.to && !sl.st) eta = Math.max(eta, till(sl)); // the tower knows who has to wait; as soon as a plane has its time, the own estimate is closer (compared with recorded landings)
      // from: where it was seen taking off; b.ap is only the field of its stand when it came from the edge of the world
      out.push(row(f, { kind: 'ai', nr: n, name: (crew ? b.call : callOf(n, b.visit)) || T.name, model: T.name, code: T.code, size: T.size, jet: T.jet, phase: PHASES[b.ph], from: crew ? over ? -1 : b.from : f.from, to: going ? b.to : -1, origin: f.origin, stand: b.stand, slot: b.slot, orbit: b.orbit, left: r0(left), eta: r0(eta), start: sl && !sl.land && b.s.ground ? till(sl) : -1 }));
    }
    for (const [id, f] of flights) if (!keep.has(id) && t - f.seen > 8000) flights.delete(id);
    return { t: r0(t), online: clients.size, wx: world.wx, hour: +((world.hour + (t - world.at) / 3.6e6) % 24).toFixed(4), wind: r1(world.wind), wdir: r0(world.wdir), turb: +world.turb.toFixed(2), ai: world.ai, game: !!game, live: live ? live.info() : '', flights: out };
  }
  const every = () => { // tracks go on while nobody looks
    const s = snapshot(); if (!viewers.size) return; const d = 'data: ' + JSON.stringify(s) + '\n\n'; for (const r of viewers) if (r.writableLength > 512 * 1024) r.destroy(); else r.write(d);
  };
  // ---------------------------------------------------------------- pages
  const TYPE = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.webp': 'image/webp', '.bin': 'application/octet-stream', '.svg': 'image/svg+xml' }, files = new Map();
  for (const n of fs.readdirSync(DIR)) { const type = TYPE[path.extname(n)]; if (!type) continue; const d = fs.readFileSync(path.join(DIR, n)); files.set(n, { type, d, z: n.endsWith('.webp') ? null : zlib.gzipSync(d, { level: 9 }), tag: '"' + crypto.createHash('sha1').update(d).digest('hex').slice(0, 16) + '"' }); }
  const SAFE = { 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer', 'content-security-policy': "default-src 'self'; img-src 'self' data:; frame-ancestors 'self'" };
  function http(q, r) { // true: answered
    if (q.method !== 'GET' && q.method !== 'HEAD') return false; let u; try { u = new URL(q.url, 'http://x'); } catch { return false; } const n = u.pathname.split('/').pop() || 'index.html';
    if (n === 'events' && q.method === 'GET') {
      if (viewers.size >= MAXVIEW) { r.writeHead(503, { 'content-type': 'text/plain; charset=utf-8', 'retry-after': '30' }); r.end('Zu viele Zuschauer\n'); return true; }
      r.writeHead(200, { ...SAFE, 'content-type': 'text/event-stream', 'cache-control': 'no-store', 'x-accel-buffering': 'no' }); viewers.add(r); r.on('close', () => viewers.delete(r)); r.on('error', () => { }); r.write('retry: 3000\n\ndata: ' + JSON.stringify(snapshot()) + '\n\n'); return true;
    }
    if (n === 'wetter' && live) { // the real weather at a place: ?x=&z= in metres
      const x = +u.searchParams.get('x'), z = +u.searchParams.get('z'); if (!Number.isFinite(x) || !Number.isFinite(z)) { r.writeHead(400, SAFE); r.end(); return true; } const c = live.at(x, z); r.writeHead(200, { ...SAFE, 'content-type': 'application/json', 'cache-control': 'no-store' });
      r.end(JSON.stringify({ wx: PRESET(c), wind: r1(c.wind), wdir: r0(c.wdir), gust: r1(c.gust), vis: r0(Math.min(3 / c.haze, 99999)), cover: +c.cover.toFixed(2), base: r0(c.base), cover2: +c.cover2.toFixed(2), rain: +c.rain.toFixed(2), storm: +c.storm.toFixed(2) })); return true;
    }
    if (n === 'track') { // the way of one plane: ?id=p1&leg=1&from=<number of points already known>
      const f = flights.get(u.searchParams.get('id')), from = f && +u.searchParams.get('leg') === f.leg ? Math.max(0, (+u.searchParams.get('from') || 0) - f.base) : 0; r.writeHead(f ? 200 : 404, { ...SAFE, 'content-type': 'application/json', 'cache-control': 'no-store' }); r.end(f ? JSON.stringify({ id: f.id, leg: f.leg, from: f.base + from, points: f.track.slice(from), way: f.way || null, plan: f.plan ? { leg: f.plan.leg, cruise: f.plan.cruise, rwy: f.plan.rwy, p: f.plan.p } : null }) : '{}'); return true;
    }
    const f = files.get(n); if (!f) return false; const h = { ...SAFE, 'content-type': f.type, etag: f.tag, 'cache-control': 'no-cache', vary: 'accept-encoding' }; if (q.headers['if-none-match'] === f.tag) { r.writeHead(304, h); r.end(); return true; }
    const z = f.z && /\bgzip\b/.test(q.headers['accept-encoding'] || ''); if (z) h['content-encoding'] = 'gzip'; const d = z ? f.z : f.d; h['content-length'] = d.length; r.writeHead(200, h); r.end(q.method === 'HEAD' ? undefined : d); return true;
  }
  if (real) { const d = Buffer.from(JSON.stringify(map)); files.set('map.json', { type: TYPE['.json'], d, z: zlib.gzipSync(d, { level: 9 }), tag: '"' + real.info.id + '"' }); }
  // a mistake in here must never stop the game server: it is written down once and the map goes without that message
  let told = 0; const safe = (f, or) => (...a) => { try { return f(...a); } catch (e) { if (Date.now() - told > 60000) { told = Date.now(); log('radar page failed:', e.stack); } return or; } };
  setInterval(safe(every), 1000); return { traffic: safe(traffic), http: safe((q, r) => { try { return http(q, r); } catch (e) { if (r.headersSent) { r.destroy(); return true; } throw e; } }, false), snapshot };
};
module.exports.readState = readState;
