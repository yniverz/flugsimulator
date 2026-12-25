'use strict';
// ============================================================================ Instrumentenbrett (2048 x 1024, Brett nutzt die oberen 896 px)
class Panel {
  constructor(world, map) { this.world = world; this.init(); if (map) this.map = map; else this.makeMap(); this.drawStatic(); }
  init() {
    const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    this.full = mk(2048, 1024); this.stat = mk(1480, 640); this.dyn = mk(1480, 640); this.cmp = mk(300, 112); this.cmpAt = [4, 906];
    this.g = this.dyn.getContext('2d'); this.vsi = 0; this.gyro = 0; this.zoom = 1; this.range = 12;
  }
  makeMap() { // Karte aus den Höhendaten, 1024 px = 81.92 km
    const n = 1024, c = this.map = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), im = g.createImageData(n, n), w = this.world, st = w.N / n;
    const pal = [[0, [120, 160, 98]], [120, [150, 176, 108]], [400, [196, 192, 128]], [900, [186, 154, 100]], [1500, [150, 118, 88]], [2100, [170, 164, 160]], [2700, [245, 246, 248]]];
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const k = j * st * w.N + i * st, h = w.h[k], hx = w.h[Math.min(k + st, w.h.length - 1)], hz = w.h[Math.min(k + st * w.N, w.h.length - 1)]; let r, G, b;
      if (h < 0) { const d = clamp(-h / 120, 0, 1); r = lerp(92, 38, d); G = lerp(152, 86, d); b = lerp(190, 136, d); }
      else { let a = 0; while (a < pal.length - 2 && h > pal[a + 1][0]) a++; const t = clamp((h - pal[a][0]) / (pal[a + 1][0] - pal[a][0]), 0, 1), s = clamp(1 + ((h - hx) + (h - hz)) / (st * w.cell) * .8, .55, 1.4); [r, G, b] = pal[a][1].map((v, q) => lerp(v, pal[a + 1][1][q], t) * s); const m = w.matAt(i * 80 - W_HALF, j * 80 - W_HALF, 2), f = w.matAt(i * 80 - W_HALF, j * 80 - W_HALF, 0); if (m > .5) { r = 226; G = 200; b = 130; } else if (f > .5) { r *= .74; G *= .86; b *= .72; } }
      const o = (j * n + i) * 4; im.data[o] = r; im.data[o + 1] = G; im.data[o + 2] = b; im.data[o + 3] = 255;
    }
    g.putImageData(im, 0, 0); const P = v => (v * 1000 + W_HALF) / 80; g.strokeStyle = 'rgba(120,60,40,.7)'; g.lineWidth = 1.2; for (const r of ROADS) { g.beginPath(); g.moveTo(P(r[0]), P(r[1])); g.lineTo(P(r[2]), P(r[3])); g.stroke(); }
  }
  // ---- Zeichenhilfen
  ring(g, x, y, r, face = '#0b0c0e') { let q = g.createRadialGradient(x, y - r * .2, r * .9, x, y, r * 1.13); q.addColorStop(0, '#2c2d30'); q.addColorStop(.6, '#0a0a0b'); q.addColorStop(1, '#45464a'); g.fillStyle = q; g.beginPath(); g.arc(x, y, r * 1.10, 0, 7); g.fill(); g.fillStyle = face; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  tick(g, x, y, r, a, len, w, col = '#f1f1ec') { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(x + Math.sin(a) * r, y - Math.cos(a) * r); g.lineTo(x + Math.sin(a) * (r - len), y - Math.cos(a) * (r - len)); g.stroke(); }
  txt(g, s, x, y, sz, col = '#f1f1ec', al = 'center', wt = 600) { g.fillStyle = col; g.font = `${wt} ${sz}px "Helvetica Neue",Arial,sans-serif`; g.textAlign = al; g.textBaseline = 'middle'; g.fillText(s, x, y); }
  arc(g, x, y, r, a0, a1, w, col) { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(x, y, r, a0 - Math.PI / 2, a1 - Math.PI / 2); g.stroke(); }
  needle(g, x, y, a, len, w, col = '#f6f6f0', tail = .22) { g.save(); g.translate(x, y); g.rotate(a); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 4; g.shadowOffsetY = 3; g.fillStyle = col; g.beginPath(); g.moveTo(-w, len * tail); g.lineTo(-w, -len * .75); g.lineTo(0, -len); g.lineTo(w, -len * .75); g.lineTo(w, len * tail); g.fill(); g.restore(); }
  hub(g, x, y, r = 9) { g.fillStyle = '#1a1b1d'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = '#3d3e42'; g.lineWidth = 1.5; g.stroke(); }
  static asi(k) { return table([0, 40, 60, 80, 100, 120, 140, 160, 180, 200], [0, 30, 72, 118, 163, 205, 243, 277, 306, 332], k) * DEG; }
  static tach(r) { return (-125 + clamp(r, 0, 3500) / 3500 * 250) * DEG; }
  drawStatic() {
    const f = this.full.getContext('2d'); let q = f.createLinearGradient(0, 0, 0, 896); q.addColorStop(0, '#3a3c40'); q.addColorStop(1, '#4b4d51'); f.fillStyle = q; f.fillRect(0, 0, 2048, 1024);
    const R = rng(3); for (let i = 0; i < 26000; i++) { f.fillStyle = R() < .5 ? 'rgba(255,255,255,.025)' : 'rgba(0,0,0,.05)'; f.fillRect(R() * 2048, R() * 896, 2, 2); }
    f.fillStyle = 'rgba(0,0,0,.18)'; f.fillRect(1032, 0, 4, 896); f.fillRect(1500, 0, 4, 896);
    const scr = (x, y) => { f.fillStyle = '#1c1d1f'; f.beginPath(); f.arc(x, y, 7, 0, 7); f.fill(); f.strokeStyle = '#77787b'; f.lineWidth = 1.5; f.beginPath(); f.moveTo(x - 4, y - 3); f.lineTo(x + 4, y + 3); f.stroke(); };
    // Handschuhfach, Schilder, Schalter
    f.strokeStyle = 'rgba(0,0,0,.5)'; f.lineWidth = 4; f.strokeRect(1560, 420, 430, 250); f.fillStyle = '#26272a'; f.beginPath(); f.arc(1775, 455, 15, 0, 7); f.fill(); this.txt(f, 'D-ELNS', 1775, 130, 58, '#e9e9e4'); this.txt(f, 'NUR FÜR VFR · KUNSTFLUG VERBOTEN', 1775, 200, 22, '#c9c9c4');
    ['Va 97 kt', 'Vfe 85 kt', 'Vno 127 kt', 'Vne 158 kt'].forEach((s, i) => this.txt(f, s, 1610 + i * 112, 260, 21, '#c9c9c4')); for (const [x, y] of [[1540, 30], [2020, 30], [1540, 860], [2020, 860], [20, 860], [20, 20]]) scr(x, y);
    ['BCN', 'LAND', 'TAXI', 'NAV', 'STRB', 'PITOT'].forEach((s, i) => { const x = 612 + i * 56, y = 755; f.fillStyle = '#17181a'; f.fillRect(x - 17, y - 28, 34, 56); f.fillStyle = '#d9d9d5'; f.fillRect(x - 11, y - 22, 22, 24); this.txt(f, s, x, y + 44, 16); });
    f.fillStyle = '#17181a'; f.beginPath(); f.arc(150, 762, 40, 0, 7); f.fill(); f.fillStyle = '#b9babd'; [['AUS', -52], ['R', -12], ['L', 22], ['BEIDE', 60], ['START', 98]].forEach(([s, a]) => this.txt(f, s, 150 + Math.sin(a * DEG) * 66, 762 - Math.cos(a * DEG) * 58, 14));  this.txt(f, 'HAUPTSCHALTER', 268, 806, 13); this.txt(f, 'ALT   BAT', 250, 722, 12); this.txt(f, 'EINSPRITZ', 60, 700, 12); this.txt(f, 'VERGASER', 857, 822, 13); this.txt(f, 'VORWÄRMUNG', 857, 838, 11); ['BATT', 'ALT', 'LDG', 'NAV', 'BCN', 'TURN', 'FLAP', 'INST', 'RAD 1', 'RAD 2', 'PITOT', 'STRB'].forEach((s, i) => { this.txt(f, s, 1575 + i * 38, 742, 10); this.txt(f, [60, 60, 10, 5, 10, 5, 15, 5, 10, 10, 10, 5][i], 1575 + i * 38, 798, 11); }); this.txt(f, 'HEIZUNG', 1615, 850, 12); this.txt(f, 'LUFT', 1704, 850, 12);
    this.txt(f, 'GAS', 985, 822, 18); this.txt(f, 'GEMISCH', 1125, 812, 18); this.txt(f, 'KLAPPEN', 1290, 690, 16); [['0', 722], ['10', 760], ['20', 798], ['30', 836]].forEach(([s, y]) => this.txt(f, s, 1332, y, 14)); this.txt(f, 'D-ELNS', 400, 640, 26, '#e9e9e4');
    const g = this.stat.getContext('2d'); g.drawImage(this.full, 0, 0);
    // Fahrtmesser
    let x = 305, y = 150, r = 98; this.ring(g, x, y, r); const A = Panel.asi; this.arc(g, x, y, r - 6, A(44), A(127), 8, '#23a047'); this.arc(g, x, y, r - 6, A(127), A(158), 8, '#e8c31c'); this.arc(g, x, y, r - 14, A(33), A(85), 6, '#eee'); this.tick(g, x, y, r - 1, A(158), 20, 5, '#e01818');
    for (let k = 40; k <= 200; k += 5) this.tick(g, x, y, r - 3, A(k), k % 10 ? 9 : 16, k % 20 ? 1.6 : 3); for (let k = 40; k <= 200; k += 20) this.txt(g, k, x + Math.sin(A(k)) * (r - 36), y - Math.cos(A(k)) * (r - 36), 20); this.txt(g, 'AIRSPEED', x, y - 26, 11); this.txt(g, 'KNOTS', x, y + 30, 11);
    // Horizont-Gehäuse, Höhenmesser
    x = 512; this.ring(g, x, y, r); x = 719; this.ring(g, x, y, r); for (let k = 0; k < 50; k++) this.tick(g, x, y, r - 3, k / 50 * 6.28318, k % 5 ? 8 : 16, k % 5 ? 1.4 : 3); for (let k = 0; k < 10; k++) this.txt(g, k, x + Math.sin(k / 10 * 6.28318) * (r - 31), y - Math.cos(k / 10 * 6.28318) * (r - 31), 25); this.txt(g, 'ALT', x - 26, y - 26, 12); this.txt(g, '100 FT', x + 28, y - 26, 10);
    // Wendezeiger
    x = 305; y = 360; this.ring(g, x, y, r); for (const s of [-1, 1]) { this.tick(g, x, y, r - 4, s * 90 * DEG, 16, 4); this.tick(g, x, y, r - 4, s * 110 * DEG, 16, 4); } this.txt(g, 'L', x - 74, y + 46, 17); this.txt(g, 'R', x + 74, y + 46, 17); this.txt(g, '2 MIN', x, y + 80, 12); this.txt(g, 'TURN COORDINATOR', x, y - 56, 10); g.fillStyle = '#e9ead9'; g.beginPath(); g.ellipse(x, y + 47, 54, 14, 0, 0, 7); g.fill();
    // Kursrose, Variometer
    this.ring(g, 512, y, r); x = 719; this.ring(g, x, y, r); for (let k = -20; k <= 20; k++) this.tick(g, x, y, r - 3, -Math.PI / 2 + k / 20 * 172 * DEG, k % 5 ? 8 : 16, k % 5 ? 1.5 : 3); for (const k of [0, 5, 10, 15, 20]) for (const s of k && k < 20 ? [-1, 1] : [1]) { const a = -Math.PI / 2 + s * k / 20 * 172 * DEG; this.txt(g, k, x + Math.sin(a) * (r - 33), y - Math.cos(a) * (r - 33), 19); } this.txt(g, 'VERTICAL SPEED', x + 8, y - 20, 10); this.txt(g, '100 FT/MIN', x + 12, y + 22, 10);
    // CDI, Drehzahl
    x = 926; y = 150; this.ring(g, x, y, r); for (let k = -5; k <= 5; k++) if (k) { g.fillStyle = '#eee'; g.beginPath(); g.arc(x + k * 12, y, 2.6, 0, 7); g.fill(); g.beginPath(); g.arc(x, y + k * 12, 2.6, 0, 7); g.fill(); } g.strokeStyle = '#eee'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 7, 0, 7); g.stroke(); for (let k = 0; k < 36; k++) this.tick(g, x, y, r - 3, k * 10 * DEG, k % 3 ? 7 : 12, 1.6);
    y = 360; this.ring(g, x, y, r); this.arc(g, x, y, r - 7, Panel.tach(2100), Panel.tach(2700), 8, '#23a047'); this.tick(g, x, y, r - 1, Panel.tach(2700), 20, 5, '#e01818'); for (let k = 0; k <= 35; k++) this.tick(g, x, y, r - 3, Panel.tach(k * 100), k % 5 ? 8 : 16, k % 5 ? 1.5 : 3); for (let k = 0; k <= 35; k += 5) this.txt(g, k, x + Math.sin(Panel.tach(k * 100)) * (r - 34), y - Math.cos(Panel.tach(k * 100)) * (r - 34), 19); this.txt(g, 'RPM', x, y - 26, 14); this.txt(g, 'x 100', x, y + 34, 11);
    // Motorinstrumente links
    const two = (y, a, b, la, lb) => { this.ring(g, 100, y, 66); for (const s of [-1, 1]) { this.arc(g, 100, y, 56, s * 35 * DEG, s * 145 * DEG * 1, 6, s < 0 ? '#0000' : '#0000'); for (let k = 0; k <= 4; k++) this.tick(g, 100, y, 62, s * (40 + k * 25) * DEG, k % 2 ? 7 : 12, 2); } this.arc(g, 100, y, 58, 65 * DEG, 125 * DEG, 5, '#23a047'); this.arc(g, 100, y, 58, -125 * DEG, -65 * DEG, 5, '#23a047'); this.txt(g, a, 78, y - 34, 11); this.txt(g, b, 122, y - 34, 11); this.txt(g, la, 72, y + 50, 10); this.txt(g, lb, 128, y + 50, 10); };
    two(95, 'TANK L', 'TANK R', 'F', 'F'); two(247, 'ÖL °C', 'ÖL BAR', '', ''); two(399, 'EGT', 'FLUSS', '', '');
    // Uhr, Klappen, Funk-Rack
    this.ring(g, 305, 560, 72); this.ring(g, 926, 560, 66); for (let k = 0; k < 4; k++) { const a = (-60 + k * 40) * DEG; this.tick(g, 926, 560, 62, a, 13, 3); this.txt(g, k * 10, 926 + Math.sin(a) * 38, 560 - Math.cos(a) * 38, 15); } this.txt(g, 'KLAPPEN', 926, 590, 11);
    g.fillStyle = '#111214'; g.fillRect(1050, 26, 432 - 10, 560); g.strokeStyle = '#5b5c60'; g.lineWidth = 2; for (const [a, b] of [[30, 330], [366, 62], [434, 62], [502, 78]]) g.strokeRect(1055, a, 411, b); this.txt(g, 'GPS', 1080, 352, 13, '#aaa');
    f.drawImage(this.stat, 0, 0);
  }
  draw(ac, S, dt) { // S: {time, navi, ap, lights...}
    const g = this.g, a = S.lag; g.drawImage(this.stat, 0, 0); let x, y; const r = 98, alt = ac.pos[1] / FT, hdg = ac.hdg;
    this.vsi += (ac.vs / FT * 60 - this.vsi) * clamp(dt * 1.6, 0, 1); const kt = ac.ias / KT;
    x = 305; y = 150; this.needle(g, x, y, Panel.asi(kt), 80, 5); this.hub(g, x, y);
    // Künstlicher Horizont
    x = 512; g.save(); g.beginPath(); g.arc(x, y, r - 4, 0, 7); g.clip(); g.translate(x, y); g.rotate(-ac.roll * DEG); const pp = 2.35, po = clamp(ac.pitch, -35, 35) * pp; let q = g.createLinearGradient(0, -100, 0, 0); q.addColorStop(0, '#1d62ad'); q.addColorStop(1, '#5aa6e0'); g.fillStyle = q; g.fillRect(-140, -300, 280, 300 + po); g.fillStyle = '#7a4d25'; g.fillRect(-140, po, 280, 300); g.fillStyle = '#fff'; g.fillRect(-140, po - 1.5, 280, 3);
    g.strokeStyle = '#fff'; g.lineWidth = 2; for (let k = -30; k <= 30; k += 5) if (k) { const w = k % 10 ? 12 : 27, yy = po - k * pp; if (Math.abs(yy) > 70) continue; g.beginPath(); g.moveTo(-w, yy); g.lineTo(w, yy); g.stroke(); if (!(k % 10)) { this.txt(g, Math.abs(k), -w - 11, yy, 12); this.txt(g, Math.abs(k), w + 11, yy, 12); } }
    for (const k of [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]) this.tick(g, 0, 0, r - 5, k * DEG, Math.abs(k) % 30 ? 8 : 14, 2.4); g.restore(); g.fillStyle = '#ff8b1f'; g.beginPath(); g.moveTo(x, y - r + 20); g.lineTo(x - 8, y - r + 34); g.lineTo(x + 8, y - r + 34); g.fill(); g.strokeStyle = '#ff8b1f'; g.lineWidth = 5; g.beginPath(); g.moveTo(x - 48, y); g.lineTo(x - 18, y); g.lineTo(x - 9, y + 9); g.moveTo(x + 48, y); g.lineTo(x + 18, y); g.lineTo(x + 9, y + 9); g.stroke(); g.fillRect(x - 3, y - 3, 6, 6);
    // Höhenmesser
    x = 719; g.fillStyle = '#e8e8e2'; g.fillRect(x + 28, y - 9, 44, 18); this.txt(g, '1013', x + 50, y, 14, '#111'); this.needle(g, x, y, (alt / 100000 % 1) * 6.28318, 84, 1.6); this.needle(g, x, y, (alt / 10000 % 1) * 6.28318, 48, 7); this.needle(g, x, y, (alt / 1000 % 1) * 6.28318, 82, 4); this.hub(g, x, y);
    // Wendezeiger mit Kugel
    x = 305; y = 360; this.tc = lerp(this.tc || 0, ac.om[2] + ac.om[0] * .25, clamp(dt * 3.5, 0, 1)); const turn = clamp(this.tc / DEG / 3 * 20, -45, 45); g.save(); g.translate(x, y); g.rotate(turn * DEG); g.fillStyle = '#f4f4ee'; g.fillRect(-76, -3.5, 152, 7); g.beginPath(); g.arc(0, 0, 11, 0, 7); g.fill(); g.fillRect(-3, -26, 6, 24); g.fillRect(-20, -20, 40, 4); g.restore(); g.fillStyle = '#111'; g.beginPath(); g.arc(x + clamp(-ac.aySm * 260, -44, 44), y + 47, 11, 0, 7); g.fill(); g.strokeStyle = '#222'; g.lineWidth = 2; g.beginPath(); g.moveTo(x - 14, y + 34); g.lineTo(x - 14, y + 60); g.moveTo(x + 14, y + 34); g.lineTo(x + 14, y + 60); g.stroke();
    // Kursrose
    x = 512; g.save(); g.translate(x, y); g.rotate(-hdg * DEG); for (let k = 0; k < 72; k++) this.tick(g, 0, 0, r - 6, k * 5 * DEG, k % 2 ? 8 : 15, k % 6 ? 1.6 : 3); for (let k = 0; k < 12; k++) { g.save(); g.rotate(k * 30 * DEG); this.txt(g, k % 3 ? k * 3 : 'NESW'[k / 3], 0, -r + 35, 22); g.restore(); } g.rotate(S.ap.hdg * DEG); g.fillStyle = '#ff7a1a'; g.fillRect(-11, -r + 5, 8, 14); g.fillRect(3, -r + 5, 8, 14); g.restore(); g.strokeStyle = '#ff8b1f'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y - 40); g.lineTo(x, y + 36); g.moveTo(x - 30, y); g.lineTo(x + 30, y); g.moveTo(x - 12, y + 28); g.lineTo(x + 12, y + 28); g.stroke(); g.fillStyle = '#ff8b1f'; g.beginPath(); g.moveTo(x, y - r + 22); g.lineTo(x - 6, y - r + 4); g.lineTo(x + 6, y - r + 4); g.fill();
    x = 719; this.needle(g, x, y, -Math.PI / 2 + clamp(this.vsi / 2000, -1.02, 1.02) * 172 * DEG, 78, 4); this.hub(g, x, y);
    // CDI
    x = 926; y = 150; const n = S.navi, ok = n && n.d < 45000 && n.along > -1500, ils = ok && n.r.ap.ils; g.lineWidth = 4; g.strokeStyle = '#fafaf4'; if (ok) { const dx = clamp(n.loc / 2.5, -1, 1) * 60; g.beginPath(); g.moveTo(x + dx, y - 62); g.lineTo(x + dx, y + 62); g.stroke(); const dy = clamp((3 - n.gs) / .7, -1, 1) * -60; g.beginPath(); g.moveTo(x - 62, y + dy); g.lineTo(x + 62, y + dy); g.stroke(); } else { g.fillStyle = '#d22'; g.fillRect(x + 20, y + 26, 34, 15); this.txt(g, 'OFF', x + 37, y + 34, 12); } this.txt(g, ok ? String(Math.round(n.r.hdg)).padStart(3, '0') + '°' : '---', x, y - 74, 17, '#ffb03a');
    y = 360; this.needle(g, x, y, Panel.tach(ac.rpm), 78, 4); this.hub(g, x, y);
    // Motorinstrumente
    const pair = (yy, l, rr) => { this.needle(g, 74, yy, -(40 + clamp(1 - l, 0, 1) * 100) * DEG, 38, 2.6); this.needle(g, 126, yy, (40 + clamp(1 - rr, 0, 1) * 100) * DEG, 38, 2.6); }; const fu = ac.fuel / AC.fuelMax; pair(95, fu, fu * .98); const run = ac.power > 0 ? 1 : 0; this.oil = lerp(this.oil || .5, .25 + run * .3, clamp(dt * .05, 0, 1)); pair(247, this.oil, clamp(ac.rpm / 2600, 0, 1) * .62); pair(399, .1 + ac.power / 119e3 * .55, ac.power / 119e3 * .8);
    this.needle(g, 926, 560, (-60 + ac.flapPos * 4) * DEG, 46, 3); this.hub(g, 926, 560, 6);
    // Uhr
    const h = Math.floor(S.time) % 24, mi = Math.floor(S.time % 1 * 60); this.txt(g, `${String(h).padStart(2, '0')}:${String(mi).padStart(2, '0')}`, 305, 550, 34, '#ffb74a'); const ft = ac.t | 0; this.txt(g, `FLT ${String(ft / 60 | 0).padStart(2, '0')}:${String(ft % 60).padStart(2, '0')}`, 305, 584, 18, '#ffb74a');
    this.gps(g, 1058, 33, 405, 303, ac, n, this.range); const amb = '#ffa53c';
    this.txt(g, 'COM', 1078, 397, 13, '#bbb'); this.txt(g, '118.300', 1160, 397, 30, amb); this.txt(g, 'NAV', 1262, 397, 13, '#bbb'); this.txt(g, ils ? '110.30' : '---.--', 1350, 397, 30, amb); this.txt(g, ok ? `${(n.d / 1852).toFixed(1)}` : '', 1435, 397, 20, amb);
    const ap = S.ap; this.txt(g, ap.on ? 'AP' : 'AP AUS', 1100, 465, 24, ap.on ? '#7dff8a' : '#777'); if (ap.on) { this.txt(g, `HDG ${String(Math.round(ap.hdg)).padStart(3, '0')}`, 1215, 465, 24, amb); this.txt(g, `ALT ${ap.alt}`, 1370, 465, 24, amb); }
    const ann = [['STALL', S.stallWarn, '#ff4030'], ['FUEL', ac.fuel < 14, '#ffb030'], ['OIL', ac.rpm < 400, '#ff4030'], ['BRK', ac.ctl.park || ac.ctl.brake > .5, '#ffb030'], ['LDG', S.ll, '#7dff8a']]; ann.forEach(([s, on, c], i) => { g.fillStyle = on ? c : '#1d1e20'; g.fillRect(1064 + i * 80, 517, 72, 46); this.txt(g, s, 1100 + i * 80, 541, 18, on ? '#120a00' : '#4a4b4e'); });
    // Magnetkompass
    const c = this.cmp.getContext('2d'); c.fillStyle = '#0b0b0c'; c.fillRect(0, 0, 300, 112); const mh = wrap360(hdg - ac.aySm * 30); for (let d = Math.ceil((mh - 45) / 5) * 5; d <= mh + 45; d += 5) { const X = 150 + (d - mh) * 3.4 * -1 * -1, dd = wrap360(d); c.fillStyle = '#eee'; c.fillRect(X - 1.5, dd % 10 ? 76 : 66, 3, dd % 10 ? 18 : 28); if (dd % 30 === 0) this.txt(c, dd % 90 ? dd / 10 : 'NESW'[dd / 90], X, 40, 36); } c.fillStyle = '#ff8b1f'; c.fillRect(148, 8, 4, 92);
  }
  gps(g, x, y, w, h, ac, n, km) {
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); const sc = w / (km * 1000), cx = x + w / 2, cy = y + h * .60; g.fillStyle = '#26568a'; g.fillRect(x, y, w, h); g.translate(cx, cy); g.rotate(-ac.trk0 * DEG); const s = 80 * sc; g.imageSmoothingEnabled = true; g.drawImage(this.map, -(ac.pos[0] + W_HALF) * sc, -(ac.pos[2] + W_HALF) * sc, 1024 * s, 1024 * s);
    for (const a of AIRPORTS) { const X = (a.x * 1000 - ac.pos[0]) * sc, Y = (a.z * 1000 - ac.pos[2]) * sc; if (Math.hypot(X, Y) > w) continue; g.save(); g.translate(X, Y); g.rotate(a.hdg * DEG); g.fillStyle = '#fff'; g.strokeStyle = '#7a1fa0'; g.lineWidth = 2; const l = Math.max(a.hl * 1000 * sc, 9); g.fillRect(-3, -l, 6, l * 2); g.strokeRect(-3, -l, 6, l * 2); g.restore(); g.save(); g.translate(X, Y); g.rotate(ac.trk0 * DEG); g.lineWidth = 4; g.strokeStyle = 'rgba(0,0,0,.7)'; g.font = '600 15px Arial'; g.textAlign = 'center'; g.strokeText(a.id, 0, 24); this.txt(g, a.id, 0, 24 - 4, 15, '#fff'); g.restore(); }
    if (n && n.r.ap) { const X = (n.r.x - ac.pos[0]) * sc, Y = (n.r.z - ac.pos[2]) * sc, H = n.r.hdg * DEG; g.strokeStyle = '#ff3df0'; g.lineWidth = 3; g.beginPath(); g.moveTo(X, Y); g.lineTo(X - Math.sin(H) * 9000 * sc, Y + Math.cos(H) * 9000 * sc); g.stroke(); }
    g.restore(); g.save(); g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 2; g.translate(cx, cy); g.beginPath(); g.moveTo(0, -14); g.lineTo(10, 11); g.lineTo(0, 5); g.lineTo(-10, 11); g.closePath(); g.fill(); g.stroke(); g.restore();
    g.fillStyle = 'rgba(6,10,16,.82)'; g.fillRect(x, y, w, 25); g.fillRect(x, y + h - 25, w, 25); this.txt(g, `GS ${Math.round(ac.gs / KT)} kt`, x + 8, y + 13, 17, '#8df', 'left'); this.txt(g, `TRK ${String(Math.round(ac.trk0)).padStart(3, '0')}°`, x + w - 8, y + 13, 17, '#8df', 'right'); if (n) this.txt(g, `${n.r.ap.id} ${n.r.ap.name} · RWY ${n.r.name} · ${(n.d / 1852).toFixed(1)} NM`, x + w / 2, y + h - 12, 16, '#fff');
  }
}
