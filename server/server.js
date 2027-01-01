#!/usr/bin/env node
// Multiplayer server of the Flugsimulator: one shared world for everybody who knows the address.
// Usage: node server.js [--port 8747] [--host 0.0.0.0] [--max 64] [--password ...] [--fixed] [--wx 1] [--hour 10] [--wind 6] [--wdir 100] [--turb 0.15] [--ai 2] [--no-radar] [--no-game] [--web-join] [--app-join] [--map germany.karte] [--live] [--live-weather] [--live-time] [--live-place 48.354,11.786] [--live-zone Europe/Berlin]      Node 18 or later, no packages needed.
// Players fly their own planes, the server passes on where they are. It flies the planes of the computer itself (traffic.js), always, also when nobody is connected, and keeps the time of day, the weather and the plane files.
// Messages are binary, the first byte is the kind; texts are fields separated by line breaks. The other side is nativ/core/net.cpp.
'use strict';
if (!process.env.FLUG_WORKER) { let s = null; try { s = require('./supervisor.js'); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; } if (s) { s.run(__filename); return; } } // the server itself is a second process, so that it can replace itself
if (process.send) process.on('disconnect', () => process.exit(0));
const http = require('http'), crypto = require('crypto');
const PROTO = 3, OLDEST = 2 /* games with 2 could fly the traffic themselves, but do not when nobody asks them to */, arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 && process.argv[i + 1] ? process.argv[i + 1] : d; };
const PORT = +(process.env.PORT || arg('port', 8747)), HOST = process.env.HOST || arg('host', '0.0.0.0'), MAX = +arg('max', 64), FIXED = process.argv.includes('--fixed'); // --fixed: players cannot change weather, time and traffic
const PASS = String(process.env.PASSWORD || arg('password', '')).normalize('NFC'); let waiting = 0; // better as an environment variable: other users of the machine can see the options of a program
const on = (opt, env) => process.argv.includes('--' + opt) || /^(1|true|yes|on)$/i.test((process.env[env] || '').trim());
const WEBJOIN = on('web-join', 'WEB_JOIN'); // the game in the browser connects by itself and needs no password. It only says that it is one, so this opens the server to everybody who wants in
const APPJOIN = on('app-join', 'APP_JOIN'); // the same for all other games: the programs for Mac, Windows and Linux need no password
const TEST = process.env.FLUG_TEST === 'radar';
const MAP = process.env.MAP || arg('map', ''); // --map: the real world from this file instead of the invented one, see map.js
const LIVE = on('live', 'LIVE'), LIVEWX = LIVE || on('live-weather', 'LIVE_WEATHER'), LIVETIME = LIVE || on('live-time', 'LIVE_TIME'); // real weather instead of --wx, --wind, --wdir and --turb, see live.js; real time instead of --hour. --live is both. Players can only change the rest
const ZONE = process.env.LIVE_ZONE || arg('live-zone', 'Europe/Berlin'), PLACE = (q => q.length === 2 && q.every(Number.isFinite) ? q : [48.354, 11.786])((process.env.LIVE_PLACE || arg('live-place', '')).split(',').map(Number));
const MAXMSG = 64 * 1024, MAXFILE = 4 * 1024 * 1024, MAXSTORE = 64 * 1024 * 1024, CHUNK = 16 * 1024, TICK = 50;
const t0 = Date.now(), now = () => Date.now() - t0, log = (...a) => console.log(new Date().toISOString().slice(0, 19).replace('T', ' '), ...a);
const world = { wx: +arg('wx', 1), hour: +arg('hour', 10), at: now(), wind: +arg('wind', 6), wdir: +arg('wdir', 100), turb: +arg('turb', .15), ai: +arg('ai', 2) }, hour = () => (world.hour + (now() - world.at) / 3.6e6) % 24;
try { if (process.env.FLUG_WORLD) Object.assign(world, JSON.parse(process.env.FLUG_WORLD), { at: now() }); } catch { } // after an update weather and time go on
// where the clouds are, the same for all players: how far the wind has carried them (1.6 times the wind 300 m up, as the games do it) and their clock in seconds, which says how far each has grown. Message X: time of the server, way to the east and to the south, clock
world.cloud = Array.isArray(world.cloud) && world.cloud.length === 3 && world.cloud.every(Number.isFinite) ? world.cloud : [0, 0, 0]; let cloudAt = now(); function clouds() { const t = now(), d = (t - cloudAt) / 1000, a = (world.wdir + 1.58) * Math.PI / 180, v = world.wind * .514444 * 1.6, c = world.cloud; cloudAt = t; c[0] -= Math.sin(a) * v * d; c[1] += Math.cos(a) * v * d; c[2] += d; const b = Buffer.alloc(33); b[0] = 88; [t, ...c].forEach((q, i) => b.writeDoubleLE(q, 1 + i * 8)); return b; } setInterval(clouds, 1000).unref();
let map = null; if (MAP) try { map = require('./map.js')(MAP, log); } catch (e) { log(`the map ${MAP} cannot be used:`, e.message); process.exit(1); }
let places = null; const PHOTON = process.env.PHOTON || arg('photon', ''); if (PHOTON && map) try { places = require('./place.js')({ url: PHOTON, box: map.info.box, log }); } catch (e) { log('no place search:', e.message); } // --photon: search for towns, see place.js
const PLAN = require('./plan.js'); let aids = ''; if (map) try { // radio beacons for the map: ident, name, kind, kHz and metres on this map
  const { fwd } = require('./place.js'), [x0, z0, x1, z1] = map.info.box, m = 60000; aids = require('fs').readFileSync(require('path').join(__dirname, 'navaids.txt'), 'utf8').split('\n').map(l => l.split('\t')).filter(q => q.length === 6).map(q => [...q.slice(0, 4), ...fwd(+q[4], +q[5]).map(Math.round)]).filter(q => q[4] > x0 - m && q[4] < x1 + m && q[5] > z0 - m && q[5] < z1 + m).map(q => q.join('\t')).join('\n');
} catch (e) { log('no radio beacons:', e.message); }
let realTime = null; if (LIVETIME) try { // the clock of the zone, set again every second. The result of realTime() is the sun of today in the middle of the map, for games without a weather map
  const W = require('./wxgrid.js'), off = W.clock(ZONE), b = map && map.info.box, [lon, lat] = b ? require('./place.js').inv((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) : [PLACE[1], PLACE[0]], set = () => { const t = Date.now(); world.hour = (((t / 3.6e6 + off(t)) % 24) + 24) % 24; world.at = now(); };
  set(); setInterval(set, 1000); realTime = () => { const t = Date.now(), s = W.sun(t, lat, lon, off(t)); return [s.lat, s.dec, s.noon].map(v => v.toFixed(3)); };
} catch (e) { log('no real time:', e.message); }
const clients = new Map(), files = new Map(); let nextId = 1; // files: hash -> { data, used }
const clean = (s, n) => String(s).replace(/[\u0000-\u001f\u007f-\u009f\u2028-\u202e\u2066-\u2069]/g, '').trim().slice(0, n), num = (s, a, b, d) => { const v = parseFloat(s); return v >= a && v <= b ? v : d; }, isHash = s => /^[0-9a-f]{64}$/.test(s);

// ---------------------------------------------------------------- WebSocket (RFC 6455)
function frame(op, data) { const n = data.length, h = n < 126 ? Buffer.from([128 | op, n]) : n < 65536 ? Buffer.from([128 | op, 126, n >> 8, n & 255]) : (() => { const b = Buffer.alloc(10); b[0] = 128 | op; b[1] = 127; b.writeBigUInt64BE(BigInt(n), 2); return b; })(); return Buffer.concat([h, data]); }
class Client {
  constructor(sock) { this.sock = sock; this.id = 0; this.name = ''; this.info = null; this.state = null; this.fresh = false; this.flying = 0; this.buf = Buffer.alloc(0); this.parts = []; this.partLen = 0; this.partOp = 0; this.alive = Date.now(); this.budget = 200; this.bytes = 2e6; this.last = Date.now(); this.want = []; this.up = null; this.plan = null; }
  send(data, drop) { const q = this.sock.writableLength; if (this.sock.destroyed || (drop && q > 256 * 1024)) return; if (q > 16 * 1024 * 1024) return this.end('zu langsam'); this.sock.write(frame(2, data)); }
  text(kind, ...f) { this.send(Buffer.from(kind + f.join('\n'), 'utf8')); }
  end(why) { if (this.sock.destroyed) return; if (why) this.text('E', why); this.sock.write(frame(8, Buffer.from([3, 232]))); this.sock.end(); setTimeout(() => this.sock.destroy(), 2000).unref(); }
  data(d) {
    this.buf = this.buf.length ? Buffer.concat([this.buf, d]) : d;
    for (;;) {
      const b = this.buf; if (b.length < 2) return; const fin = b[0] & 128, op = b[0] & 15; let n = b[1] & 127, o = 2; if (!(b[1] & 128) || (b[0] & 112)) return this.sock.destroy(); // clients have to mask, extensions were not agreed on
      if (n === 126) { if (b.length < 4) return; n = b.readUInt16BE(2); o = 4; } else if (n === 127) { if (b.length < 10) return; const q = b.readBigUInt64BE(2); if (q > BigInt(MAXMSG)) return this.sock.destroy(); n = Number(q); o = 10; } if (n > MAXMSG) return this.sock.destroy(); if (b.length < o + 4 + n) return;
      const m = b.subarray(o, o + 4), p = Buffer.from(b.subarray(o + 4, o + 4 + n)); for (let i = 0; i < n; i++) p[i] ^= m[i & 3]; this.buf = b.subarray(o + 4 + n); this.alive = Date.now();
      if (op === 8) return this.end(); if (op === 9) { this.sock.write(frame(10, p)); continue; } if (op === 10) continue; if (op > 2) return this.sock.destroy(); if (op) { this.parts = []; this.partLen = 0; this.partOp = op; } else if (!this.partOp) return this.sock.destroy(); this.parts.push(p); if ((this.partLen += n) > MAXMSG) return this.sock.destroy(); if (!fin) continue; const all = this.parts.length > 1 ? Buffer.concat(this.parts) : p; this.parts = []; this.partOp = 0;
      const t = Date.now(), dt = (t - this.last) / 1000; this.last = t; this.budget = Math.min(200, this.budget + dt * 120) - 1; this.bytes = Math.min(2e6, this.bytes + dt * 1e6) - all.length; if (this.budget < 0 || this.bytes < 0) return this.end('Zu viele Nachrichten');
      try { message(this, all); } catch (e) { log('message of', this.id, 'failed:', e.message); return this.sock.destroy(); } if (this.sock.destroyed) return;
    }
  }
}
// ---------------------------------------------------------------- the world
const others = c => [...clients.values()].filter(o => o !== c), infoOf = c => ['J', c.id, c.name, ...c.info], worldText = c => live && c ? live.text(c) : [world.wx, hour().toFixed(5), world.wind, world.wdir, world.turb, world.ai];
function giveFile(c, hash) { if (!c.want.some(w => w.hash === hash) && c.want.length < 64) c.want.push({ hash, o: 0 }); }
function join(c, name) {
  let n = clean(name, 20) || 'Pilot', i = 2; c.joined(); const used = new Set([...clients.values()].map(o => o.name)); const base = n; while (used.has(n)) n = base + ' ' + i++; c.name = n; while (clients.has(nextId) || !nextId) nextId = nextId % 65000 + 1; c.id = nextId++; clients.set(c.id, c); log(c.name, 'joined,', clients.size, 'online');
    c.text('I', PROTO, c.id, 0, now(), n, ...worldText(c), ...(map ? [map.info.id, map.info.name, map.info.credits, places ? 1 : 0] : live || realTime ? ['', '', '', ''] : []), ...(realTime ? [1, ...realTime()] : live ? [0] : [])); /* the last ones: can the time be changed, sun */ if (live) live.join(c); if (aids) c.text('N', aids); for (const o of others(c)) if (o.info) { c.text(...infoOf(o)); if (o.state) c.send(states([o])); if (o.plan) c.text('D', o.id, ...PLAN.write(o.plan)); }
}
function message(c, m) {
  const k = String.fromCharCode(m[0]), F = () => m.toString('utf8', 1).split('\n');
  if (!c.id && k === 'P' && c.nonce) { // answer to the question for the password: hash of the random number and the password, one try per connection, a wrong one is told late
    const want = crypto.createHash('sha256').update(c.nonce + '\n' + PASS).digest(), got = Buffer.from(m.toString('latin1', 1, 65), 'hex'); c.nonce = ''; if (got.length === 32 && crypto.timingSafeEqual(want, got)) return clients.size >= MAX ? c.end('Der Server ist voll') : join(c, c.wish); log('wrong password'); setTimeout(() => c.end('Falsches Passwort'), 1000); return;
  }
  if (!c.id) { // the first message has to say which version it is and who
    if (k !== 'H') return c.end('Kein Flugsimulator'); const f = F(); c.knowsWx = f[4] === 'wetter1'; if (!(+f[0] >= OLDEST && +f[0] <= PROTO)) return c.end(!(+f[0] > PROTO) ? 'Dein Spiel ist zu alt für diesen Server. Im Menü ganz unten kannst du es aktualisieren' : 'Der Server ist älter als dein Spiel'); if (map && f[2] !== 'karte1') return c.end('Dieser Server fliegt über der echten Welt, dafür ist dein Spiel zu alt. Im Menü ganz unten kannst du es aktualisieren'); if (clients.size >= MAX) return c.end('Der Server ist voll');
    if (PASS && !(f[3] === 'web' ? WEBJOIN : APPJOIN)) { c.wish = f[1]; c.nonce = crypto.randomBytes(16).toString('hex'); return c.text('C', c.nonce); } return join(c, f[1]);
  }
  switch (k) {
    case 'S': if (m.length < 2 || m.length > 120) return; c.state = Buffer.from(m.subarray(1)); c.fresh = true; c.flying = Date.now(); if (live && c.state.length >= 16) live.moved(c, c.state.readInt32LE(4) / 100, c.state.readInt32LE(12) / 100); if (traffic) traffic.player(c.id, c.info, c.state); break;
    case 'A': if (TEST && radar) radar.traffic(m); break; // only for tools/test_radar.js: made-up traffic for the map
    case 'B': { const f = F(); c.info = [clean(f[0], 40), clean(f[1], 40), isHash(f[2]) ? f[2] : '', f[3] === '1' ? 1 : 0, num(f[4], 2, 200, 10)]; for (const o of others(c)) { o.text(...infoOf(c)); if (c.plan) o.text('D', c.id, ...PLAN.write(c.plan)); } if (c.info[2] && !files.has(c.info[2])) c.text('G', c.info[2]); break; } // which plane; unknown plane files are asked for
    case 'D': { const t = Date.now(); if (m.length > 8192 || t - (c.planned || 0) < 400) return; c.planned = t; c.plan = m.length > 1 ? PLAN.read(m.toString('utf8', 1)) : null; for (const o of others(c)) o.text('D', c.id, ...PLAN.write(c.plan)); break; } // where a player wants to fly; nothing: no plan
    case 'V': { const f = F(); if (live) live.moved(c, parseFloat(f[0]), parseFloat(f[1])); break; } // real weather: where the flight is going to start
    case 'Z': if (m.length < 200 && flights) flights.tower.ask(c, m.toString('utf8', 1)); break; // the tower over the real world: which list is wanted, and a slot, see tower.js
    case 'O': { const q = clean(m.toString('utf8', 1, 300), 60), t = Date.now(); if (!places || t - (c.asked || 0) < 250) return; c.asked = t; places.find(q).then(l => { if (clients.get(c.id) === c) c.text('O', q, l ? 1 : 0, ...(l || []).map(p => p.join('\t'))); }); break; } // where is ...?
    case 'Q': { if (m.length !== 9) return; const b = Buffer.alloc(25); m.copy(b, 0, 0, 9); b[0] = 82; b.writeDoubleLE(now(), 9); b.writeDoubleLE(hour(), 17); c.send(b); c.send(clouds()); break; }
    case 'W': { if (FIXED) return c.text('M', 'Wetter, Uhrzeit und Verkehr sind auf diesem Server fest eingestellt'); const f = F(), h = num(f[1], 0, 24, hour()), is = () => [world.wx, world.wind.toFixed(2), world.wdir.toFixed(1), world.turb.toFixed(2), world.ai].join(), was = is(), turned = !realTime && Math.abs((h - hour() + 36) % 24 - 12) > .005; /* games send the time along with every change, a few seconds old */
      if (!live) { world.wx = Math.round(num(f[0], 0, 6, world.wx)); world.wind = num(f[2], 0, 30, world.wind); world.wdir = num(f[3], 0, 360, world.wdir); world.turb = num(f[4], 0, 1, world.turb); } world.ai = Math.round(num(f[5], 0, 3, world.ai)); if (turned) { world.hour = h; world.at = now(); }
      if ((live || realTime) && !turned && is() === was) return c.text('M', live && realTime ? 'Auf diesem Server gelten das echte Wetter und die echte Uhrzeit' : live ? 'Auf diesem Server gilt das echte Wetter' : 'Auf diesem Server gilt die echte Uhrzeit'); if (traffic) traffic.settings(); for (const o of clients.values()) o.text('W', c.id, c.name, ...worldText(o)); break; }
    case 'K': { if (m.length !== 4) return; const id = m.readUInt16LE(2); if (m[1] === 1) { if (traffic) traffic.hit(id); if (flights) flights.hit(id); return; } const o = clients.get(id); if (!o || o === c) return; const b = Buffer.from(m); b.writeUInt16LE(c.id, 2); o.send(b); break; } // collision: with a plane of the computer or with a player
    case 'G': { const h = m.toString('latin1', 1); if (isHash(h)) giveFile(c, h); break; }
    case 'F': { // a piece of a plane file, only accepted from the one who flies it
      if (m.length < 74) return; const h = m.toString('latin1', 1, 65), o = m.readUInt32LE(65), n = m.readUInt32LE(69), d = m.subarray(73); if (!c.info || c.info[2] !== h || files.has(h) || n > MAXFILE || !n) return; if (!o) c.up = { h, n, p: [], at: 0 }; const u = c.up; if (!u || u.h !== h || u.n !== n || u.at !== o || o + d.length > n) { c.up = null; return; } u.p.push(Buffer.from(d)); u.at += d.length; if (u.at < n) return; c.up = null; const all = Buffer.concat(u.p); if (crypto.createHash('sha256').update(all).digest('hex') !== h) return log('plane file of', c.name, 'is damaged');
      let sum = all.length; for (const f of files.values()) sum += f.data.length; for (const [k2, f] of [...files].sort((a, b) => a[1].used - b[1].used)) { if (sum <= MAXSTORE) break; if ([...clients.values()].some(x => x.info && x.info[2] === k2)) continue; sum -= f.data.length; files.delete(k2); } if (sum > MAXSTORE) return; files.set(h, { data: all, used: Date.now() }); log('plane file', c.info[1], all.length, 'bytes'); break; }
  }
}
function states(l) { const p = [Buffer.from('S')]; for (const c of l) { const h = Buffer.alloc(3); h.writeUInt16LE(c.id, 0); h[2] = c.state.length; p.push(h, c.state); } return Buffer.concat(p); }
setInterval(() => { // twenty times a second: all new positions in one message each, and the next piece of a plane file
  const f = [...clients.values()].filter(c => c.fresh); for (const c of clients.values()) { const l = f.filter(o => o !== c); if (l.length) c.send(states(l), true); if (c.want.length && c.sock.writableLength < 64 * 1024) { const w = c.want[0], q = files.get(w.hash); if (!q) c.want.push(c.want.shift()); else { q.used = Date.now(); const d = q.data.subarray(w.o, w.o + CHUNK), h = Buffer.alloc(73); h.write('F' + w.hash, 'latin1'); h.writeUInt32LE(w.o, 65); h.writeUInt32LE(q.data.length, 69); c.send(Buffer.concat([h, d])); if ((w.o += CHUNK) >= q.data.length) c.want.shift(); } } } for (const c of f) c.fresh = false;
}, TICK);
setInterval(() => { const t = Date.now(); for (const c of clients.values()) if (t - c.alive > 45000) c.sock.destroy(); else if (t - c.alive > 15000) c.sock.write(frame(9, Buffer.alloc(0))); }, 1000);
// ---------------------------------------------------------------- planes of the computer
let traffic = null, radar = null; if (!TEST && !map) try { traffic = require('./traffic.js').start({ world, now, log }); } catch (e) { log('no planes of the computer:', e.message); }
let live = null; if (LIVEWX) try { live = require('./live.js').start({ world, now, log, map, clients, hour, changed: () => { if (traffic) traffic.settings(); }, place: PLACE, zone: ZONE, ...(process.env.FLUG_LIVE_WORKER ? { worker: process.env.FLUG_LIVE_WORKER } : {}) }); setInterval(() => live.step(), 1000); } catch (e) { log('no real weather:', e.message); }
let flights = null; if (map && !TEST) try { flights = require('./flights.js').start({ map, world, now, log, clients, live, readState: require('./radar.js').readState }); setInterval(() => flights.step(), 100); setInterval(() => flights.messages(), 200); } catch (e) { log('no planes of the computer:', e.stack); }
if (traffic) { setInterval(() => traffic.step(), 33); setInterval(() => { const m = traffic.message(); if (!m) return; for (const c of clients.values()) c.send(m, true); if (radar) radar.traffic(m); }, 100); }

// ---------------------------------------------------------------- HTTP
let game = null; if (!process.argv.includes('--no-game')) try { game = require('./game.js')({ log, join: WEBJOIN }); } catch (e) { log('no game for the browser:', e.message); }
if (!process.argv.includes('--no-radar')) try { radar = require('./radar.js')({ clients, now, world, log, live, real: map, flights, game: !!game }); } catch (e) { log('no radar page:', e.message); } // the live map, see radar.js; the game works without it
let admin = null; try { admin = require('./update.js').admin({ log, online: () => clients.size, restart: () => stop(75) }); } catch (e) { log('no updates in the browser:', e.message); }
function stop(code) { if (process.send && code) process.send({ world: { ...world, hour: hour() } }); server.close(); for (const c of clients.values()) c.end(); setTimeout(() => process.exit(code), 400); } // without a reason: the games connect again by themselves
const server = http.createServer((q, r) => { if (map && map.http(q, r)) return; if (admin && admin(q, r)) return; if (game && game(q, r)) return; if (radar && radar.http(q, r)) return; r.writeHead(200, { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' }); r.end(`Flugsimulator: Server läuft, ${clients.size} online\n`); });
server.on('upgrade', (q, sock, head) => {
  const key = q.headers['sec-websocket-key']; if ((q.headers.upgrade || '').toLowerCase() !== 'websocket' || !key || q.headers['sec-websocket-version'] !== '13') return sock.end('HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n'); sock.setNoDelay(true); sock.setTimeout(0); sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + crypto.createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64') + '\r\n\r\n');
  if (waiting >= 50) return sock.destroy(); waiting++; const c = new Client(sock); c.joined = () => { if (!c.in) { c.in = true; waiting--; } }; sock.on('error', () => { }); const late = setTimeout(() => { if (!c.id) sock.destroy(); }, 10000); sock.on('close', () => { clearTimeout(late); c.joined(); if (!c.id || clients.get(c.id) !== c) return; clients.delete(c.id); log(c.name, 'left,', clients.size, 'online'); if (c.info && c.info[2] && !files.has(c.info[2])) for (const o of clients.values()) if (o.info && o.info[2] === c.info[2]) { o.text('G', c.info[2]); break; } /* left in the middle of sending */ for (const o of clients.values()) o.text('L', c.id); if (traffic) traffic.leave(c.id); }); sock.on('data', d => c.data(d)); if (head.length) c.data(head);
});
server.listen(PORT, HOST, () => { log(`listening on ${HOST}:${PORT}${PASS ? ', with password' : ''}${WEBJOIN ? ', the game in the browser joins by itself' + (PASS ? ' and without the password' : '') : ''}${PASS && APPJOIN ? ', the programs need no password' : ''}`); if (process.send) process.send({ ready: true }); }); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => stop(0));
