#!/usr/bin/env node
// Draws the map of the radar page (../radar/map-*.webp, ../radar/map.json) from the world of the browser version, which is the same world as in the native game.
// Only needed when the world changes. Usage: node make_map.js      Needs Playwright with Chromium, takes about a minute.
'use strict';
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const GAME = path.join(__dirname, '../../Flugsimulator.html'), OUT = path.join(__dirname, '../radar');

// Runs inside the page: colours from height, slope and ground, light from the north west
function draw() {
  const W = G.r.world, N = W.N, H = W.h, M = W.mat, MN = W.MN, cell = W_SIZE / N, mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  const LAND = [[0, [226, 232, 210]], [150, [222, 229, 202]], [500, [224, 222, 194]], [1000, [213, 202, 176]], [1700, [203, 194, 180]], [2300, [226, 224, 222]], [3000, [250, 250, 251]]];
  const px = new Uint8ClampedArray(N * N * 4), mat = (x, y, c) => { const u = Math.max(0, Math.min(MN - 1.001, (x + .5) * MN / N - .5)), v = Math.max(0, Math.min(MN - 1.001, (y + .5) * MN / N - .5)), i = u | 0, j = v | 0, f = u - i, g = v - j, k = (j * MN + i) * 4 + c; return ((M[k] * (1 - f) + M[k + 4] * f) * (1 - g) + (M[k + MN * 4] * (1 - f) + M[k + MN * 4 + 4] * f) * g) / 255; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const k = y * N + x, h = H[k], l = H[x ? k - 1 : k], r = H[x < N - 1 ? k + 1 : k], u = H[y ? k - N : k], d = H[y < N - 1 ? k + N : k]; let c;
    const deep = Math.max(0, Math.min(1, -h / 110)), sea = mix([170, 205, 224], [138, 180, 206], Math.sqrt(deep));
    if (h <= -2) c = sea; else {
      let a = 0; while (a < LAND.length - 2 && h > LAND[a + 1][0]) a++; c = mix(LAND[a][1], LAND[a + 1][1], Math.max(0, Math.min(1, (h - LAND[a][0]) / (LAND[a + 1][0] - LAND[a][0]))));
      c = mix(c, [178, 203, 158], mat(x, y, 0) * .8); c = mix(c, [221, 214, 205], mat(x, y, 2));
      const gx = (r - l) / (2 * cell), gy = (d - u) / (2 * cell), s = (gx * .55 + gy * .55 + .9) / Math.sqrt(gx * gx + gy * gy + 1) / .9, q = 1 + Math.max(-.42, Math.min(.16, (s - 1) * .55)); c = c.map(v => v * q); if (h < 2) c = mix(sea, c, Math.max(0, Math.min(1, (h + 2) / 4)));
    }
    px[k * 4] = c[0]; px[k * 4 + 1] = c[1]; px[k * 4 + 2] = c[2]; px[k * 4 + 3] = 255;
  }
  const full = new OffscreenCanvas(N, N); full.getContext('2d').putImageData(new ImageData(px, N, N), 0, 0); window.FULL = full;

  // Lines and footprints, metres
  const R = v => Math.round(v), thin = (P, tol) => { const o = [P[0]]; let a = 0; for (let i = 2; i < P.length; i++) { let far = 0; const [ax, ay] = P[a], [bx, by] = P[i], L = Math.hypot(bx - ax, by - ay) || 1; for (let j = a + 1; j < i; j++) far = Math.max(far, Math.abs((P[j][0] - ax) * (by - ay) - (P[j][1] - ay) * (bx - ax)) / L); if (far > tol) { a = i - 1; o.push(P[a]); } } o.push(P[P.length - 1]); return o.flatMap(p => [R(p[0]), R(p[1])]); };
  const roads = CHAINS.map((ch, c) => { const P = ch.flatMap((ri, q) => roadLine(ri).slice(q ? 1 : 0)), e = W.entry[c]; return thin(e ? P.slice(e.A.pi, e.B.pi + 1) : P, 2); }), streets = [[], [], []];
  TOWNS.forEach((T, t) => { for (const vx of [true, false]) for (let a = -47; a < 48; a++) { let run = null, cls = 0; const end = () => { if (run) streets[cls - 1].push(thin(run, 1.5)); run = null; }; for (let b = -47; b < 48; b++) { const c = vx ? W.eX(t, a, b) : W.eY(t, b, a); if (c !== cls) end(); cls = c; if (!c) continue; for (let k = run ? 1 : 0; k <= 4; k++) { const q = b + k / 4, p = vx ? townP(t, a * T[5], q * T[6]) : townP(t, q * T[5], a * T[6]); (run = run || []).push(p); } } end(); } });
  const houses = []; for (const g of W.buildings) for (const b of [g.gable, g.flat]) for (let i = 0; i < b.data.length; i += 8) houses.push([b.data[i], b.data[i + 2], b.data[i + 3], b.data[i + 4], b.data[i + 6]]);
  return { json: { size: W_SIZE, airports: AIRPORTS.map(a => ({ id: a.id, name: a.name, x: a.x * 1000, z: a.z * 1000, hdg: a.hdg, hl: a.hl * 1000, hw: a.hw, elev: a.elev, tw: a.tw, to: a.to, ap: a.ap, as: a.as })), towns: TOWNS.map(t => [t[0] * 1000, t[1] * 1000, t[2] * 1000]), roads, streets, bridges: W.traffic.bridges.map(b => thin(b.P.map(p => [p[0], p[2]]), 1)) }, houses };
}
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 320, height: 200 } });
  await p.goto('file://' + GAME); await p.waitForFunction(() => typeof G !== 'undefined' && G.r && G.r.world && G.r.world.traffic, null, { timeout: 120000 });
  const { json, houses } = await p.evaluate(draw);
  const tile = (name, x, y, s, d) => p.evaluate(async ([x, y, s, d]) => { const c = new OffscreenCanvas(d, d), g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(FULL, x, y, s, s, 0, 0, d, d); const a = new Uint8Array(await (await c.convertToBlob({ type: 'image/webp', quality: .86 })).arrayBuffer()); let t = ''; for (let i = 0; i < a.length; i += 8192) t += String.fromCharCode(...a.subarray(i, i + 8192)); return btoa(t); }, [x, y, s, d]).then(t => { const q = Buffer.from(t, 'base64'); fs.writeFileSync(path.join(OUT, name), q); return q.length; });
  let sum = await tile('map.webp', 0, 0, 4096, 1024); for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) sum += await tile(`map-${i}-${j}.webp`, i * 1024, j * 1024, 1024, 1024);
  // houses: 8 bytes each: place x and z over the size of the world, direction over half a turn (16 bits each), length and width in half metres
  const h = Buffer.alloc(houses.length * 8); houses.forEach(([x, z, r, sx, sz], i) => { h.writeUInt16LE(Math.round((x + 40960) / 81920 * 65535), i * 8); h.writeUInt16LE(Math.round((z + 40960) / 81920 * 65535), i * 8 + 2); h.writeUInt16LE(Math.round(((r / Math.PI % 1) + 1) % 1 * 65535), i * 8 + 4); h[i * 8 + 6] = Math.min(255, Math.round(sx * 2)); h[i * 8 + 7] = Math.min(255, Math.round(sz * 2)); });
  fs.writeFileSync(path.join(OUT, 'houses.bin'), h); const j = JSON.stringify(json); fs.writeFileSync(path.join(OUT, 'map.json'), j); console.log('images', sum, 'bytes, houses', houses.length, 'map.json', j.length); await b.close();
})();
