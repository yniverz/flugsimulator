// Real weather and real time: --live. A second thread (live-worker.js) fetches the data of the German weather service (DWD) and turns them into a weather map; this file gives every player the piece around the place where they fly,
// tells the planes of the computer the wind and keeps the clock. Games that do not know the map get the closest of the seven kinds of weather in the menu.
'use strict';
const path = require('path'), { Worker } = require('worker_threads'), W = require('./wxgrid.js'), { KT, D, clamp } = W;
module.exports.start = function live({ world, now, log, map, clients, changed, place = [48.354, 11.786], zone = 'Europe/Berlin', worker = path.join(__dirname, 'live-worker.js') }) {
  const box = map ? map.info.box : [-41000, -41000, 41000, 41000], m = map ? 40000 : 90000, off = W.clock(zone), geo = map ? require('./place.js').inv : (x, z) => [place[1] + x / (111320 * Math.cos(place[0] * D)), place[0] - z / 111132];
  let grid = plain(), n = 0, have = false; const packs = new Map(), mid = map ? [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2] : [-14000, 8000]; // the invented world: Nordhaven
  function plain() { // until the first data are here, and when there are none for a long time: the same weather everywhere, from the options of the server
    const P = [[0, 1400, 2400, .35, 5e-6], [.1, 1350, 2500, .5, 8e-6], [.45, 1150, 2700, .6, 1e-5], [.95, 800, 2300, .5, 4e-5], [.02, 1300, 2000, .4, 4e-4], [1, 520, 2600, .7, 2.6e-4, .65], [1, 620, 5200, .9, 1.3e-4, 1, 1]][clamp(Math.round(world.wx), 0, 6)], g = W.grid(box[0] - m, box[1] - m, (box[2] - box[0] + 2 * m) / W.CELL, (box[3] - box[1] + 2 * m) / W.CELL), wn = g.gust.length;
    const c = { cover: P[0], base: P[1], top: P[2], cover2: 0, base2: 5000, top2: 5500, cirrus: P[3], haze: P[4], rain: P[5] || 0, storm: P[6] || 0, wet: P[5] ? 1 : 0 }; for (let i = 0; i < g.nx * g.nz; i++) W.set(g, i, c);
    W.LEVELS.forEach((h, l) => { const s = world.wind * KT * (l ? 1 + .1 * l : .55); g.wind.fill(Math.round(-Math.sin(world.wdir * D) * s * 20), l * 2 * wn, (l * 2 + 1) * wn); g.wind.fill(Math.round(Math.cos(world.wdir * D) * s * 20), (l * 2 + 1) * wn, (l * 2 + 2) * wn); }); g.gust.fill(clamp(Math.round((world.wind * KT * .55 * 1.35 + world.turb * 12) * 4), 0, 255)); g.info = 'Wetterdaten fehlen gerade'; return g;
  }
  const hour = () => { const t = Date.now(); return (((t / 3.6e6 + off(t)) % 24) + 24) % 24; }, clock = () => { world.hour = hour(); world.at = now(); }, first = { ...world }; // options: what a server without data shows
  function overall() { // the weather in the middle: drift of the clouds, wind for the planes of the computer in the invented world
    const c = W.at(grid, ...mid); let u = c.u, v = c.v; if (map) { u = v = 0; const wn = grid.gust.length; for (let i = 0; i < wn; i++) { u += grid.wind[i] / 20 / wn; v += grid.wind[wn + i] / 20 / wn; } }
    world.wx = W.preset(c); world.wind = +(Math.hypot(u, v) / KT / .55).toFixed(1); /* the number means the wind 300 m up, on the ground it is 55 % of it */ world.wdir = Math.round((Math.atan2(-u, v) / D + 360) % 360); world.turb = +clamp((c.gust * KT - Math.hypot(u, v) * 1.35) / 12, .03, 1).toFixed(2); changed();
  }
  function take(g) { grid = g; n++; packs.clear(); overall(); }
  let w = null, tries = 0, sec = 0; const start = () => {
    w = new Worker(worker, { workerData: { box, margin: m, map: !!map, place } }); w.unref(); w.on('message', q => { if (q.log) log('weather:', q.log); if (q.grid) { have = true; tries = 0; take(q.grid); } if (q.none && have) { have = false; Object.assign(world, { wx: first.wx, wind: first.wind, wdir: first.wdir, turb: first.turb }); take(plain()); } });
    w.on('error', e => log('weather:', e.stack || e.message)); w.on('exit', () => { w = null; setTimeout(start, Math.min(600, 30 * 2 ** tries++) * 1000).unref(); });
  };
  const where = c => c.place || mid;
  function send(c) {
    const [x, z] = where(c), k = W.corner(grid, x, z), key = k.join(); let p = packs.get(key); if (!p) { const g = geo(grid.x0 + (k[0] + W.N / 2) * grid.cell, grid.z0 + (k[1] + W.N / 2) * grid.cell), t = Date.now(); packs.set(key, p = W.pack(grid, ...k, W.sun(t, g[1], g[0], off(t)), { speed: world.wind, dir: world.wdir })); if (packs.size > 200) packs.delete(packs.keys().next().value); }
    const jump = !c.wx || Math.hypot(c.wx.x - x, c.wx.z - z) > 60000; c.wx = { x, z, n, key }; c.send(Buffer.concat([Buffer.from([86, jump ? 1 : 0]), p]));
  }
  const text = c => { const q = W.at(grid, ...where(c)); return [W.preset(q), hour().toFixed(5), clamp(q.wind / .55, 0, 30).toFixed(1), Math.round(q.wdir), clamp((q.gust - q.wind * 1.35) * KT / 12, .03, 1).toFixed(2), world.ai]; }; // fields of message W
  clock(); overall(); start();
  return {
    hour, text, info: () => grid.info, at: (x, z) => W.at(grid, x, z), wind: (x, z) => { const q = W.at(grid, x, z); return [q.u, q.v]; },
    join(c) { if (c.knowsWx) send(c); else c.wxText = text(c).filter((v, i) => i !== 1).join(); },
    moved(c, x, z) { if (Number.isFinite(x) && Number.isFinite(z) && Math.abs(x) < 2e6 && Math.abs(z) < 2e6) { c.place = [x, z]; if (c.wx && Math.hypot(c.wx.x - x, c.wx.z - z) > 60000 && now() - (c.wxAt || -1e9) > 1000) { c.wxAt = now(); send(c); } } },
    step() { // once a second
      clock(); if (w && ++sec % 20 === 0) w.postMessage({ online: clients.size }); let k = 0; for (const c of clients.values()) { if (k >= 6) break; if (c.knowsWx) { const [x, z] = where(c), o = c.wx; if (!o || o.n !== n || Math.hypot(o.x - x, o.z - z) > 30000) { send(c); k++; } } else if (now() - (c.wxAt || 0) > 60000) { const t = text(c), s = t.filter((v, i) => i !== 1).join(); if (s !== c.wxText) { c.wxText = s; c.wxAt = now(); c.text('W', 0, 'Das echte Wetter', ...t); } } }
    },
    stop() { if (w) { w.removeAllListeners('exit'); w.terminate(); } },
  };
};
