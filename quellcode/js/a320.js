'use strict';
// ============================================================================
// A320-Klasse: Flugmechanik, Fly-by-Wire (Normal Law), CFM56-Triebwerke, Autoflug
// Modellachsen: x rechts, y oben, z hinten; Ursprung im Schwerpunkt
// ============================================================================
const A3 = {
  id: 'a320', name: 'Airbus A320', S: 122.6, b: 34.1, c: 4.19, AR: 9.5, e: 0.80,
  emptyMass: 55000, crew: 0, fuelMax: 18700, fuel0: 6200,
  Ixx: 1.22e6, Iyy: 3.0e6, Izz: 4.1e6,
  flapStops: [0, 10, 15, 20, 35], flapNames: ['0', '1+F', '2', '3', 'FULL'], flapRate: 2.6, vfe: [350, 215, 200, 185, 177],
  hgt: 3.4, rideY: 3.38, penMax: 0.85, penNl: 0.50, fnMax: 2.4e6, vnMax: 5.0, gMax: 4.2, gMin: -2, vmax: 385, vmo: 350,
  wheelR: 0.58, steerMax: 62, steerHi: 0.07, steerV: [4, 32], hullAgl: 22, T0: 118000,
  wheels: [
    { p: [0, -3.62, -11.64], k: 2.3e5, c: 4.0e4, steer: true, brake: false },
    { p: [-3.80, -3.66, 1.0], k: 9.4e5, c: 1.7e5, steer: false, brake: true },
    { p: [3.80, -3.66, 1.0], k: 9.4e5, c: 1.7e5, steer: false, brake: true }],
  hull: [{ p: [0, -.3, -16.6], n: 'Bug' }, { p: [0, -0.92, 13], n: 'Heck' }, { p: [-17.4, 0.6, 5.2], n: 'linke Tragfläche' }, { p: [17.4, 0.6, 5.2], n: 'rechte Tragfläche' },
    { p: [-5.75, -2.78, -4], n: 'linkes Triebwerk' }, { p: [5.75, -2.78, -4], n: 'rechtes Triebwerk' }, { p: [0, -1.70, -9], n: 'Rumpf' }, { p: [0, -1.70, 6], n: 'Rumpf' }, { p: [0, 2.5, 0], n: 'Kabine' }, { p: [0, 8.2, 19], n: 'Leitwerk' }],
};
class A320 extends Aircraft {
  get K() { return A3; }
  reset(o) {
    this.n1 = [20, 20]; this.rev = 0; this.revT = 0; this.sb = 0; this.sbPos = 0; this.gsp = 0; this.abrk = 1; this.abrkOn = false; this.trimI = 0; this.fbI = 0; this.gRef = null; this.phRef = null; this.thRef = null; this.apc = null; this.floor = false; this.protA = false; this.dIas = 0; this._ip = undefined; this.CL = 0; this.ff = 0; this.egt = 400; this.abP = 0; this.rI = 0; this.relT = 0;
    super.reset(o); if (o.n1) this.n1 = [o.n1, o.n1]; else if ((o.speed || 0) > 20) this.n1 = [55, 55]; this.Om = 0; this.rpm320 = this.n1[0]; if (o.gear === false) { this.gearPos = 0; this.gearDown = false; } this.air = (o.speed || 0) > 20 ? 1 : 0;
  }
  get rpm() { return (this.n1[0] + this.n1[1]) / 2; }
  // Anstellwinkelgrenzen je Konfiguration
  aMax() { return table([0, 10, 15, 20, 35], [13.4, 16.8, 17.0, 16.6, 15.6], this.flapPos) * DEG; }
  // Betriebsgeschwindigkeiten in kt für die aktuelle Masse
  speeds() { const k = Math.sqrt(this.mass / 61000), cl = table([0, 10, 15, 20, 35], [1.45, 2.0, 2.2, 2.36, 2.62], this.flapPos), vs = Math.sqrt(2 * this.mass * 9.81 / (1.225 * A3.S * cl)) / KT; return { vls: vs * (this.airTime < 60 && !this.landing && this.flapPos > 0 && this.flapPos < 30 ? 1.13 : 1.23), vs, aprot: vs * 1.08, amax: vs * 1.0, gdot: 207 * k, vfe: A3.vfe[this.ctl.flaps], man: [250, 185, 160, 146, 138][this.ctl.flaps] * (this.ctl.flaps ? k : 1) }; }
  fbw(dt, V, qb, p, q, r, nzB) {
    // Seitlicher Knüppel fordert Lastvielfaches und Rollrate, die Rechner stellen die Ruder
    const c = this.ctl, sf = this.surf, R = this.R || Q.mat(this.q), g = 9.80665, st = clamp(c.pitch, -1, 1), sr = clamp(c.roll, -1, 1), Vr = Math.max(V, 40), Qb = Math.max(qb, 600), th = this.pitch * DEG, ph = this.roll * DEG, gam = Math.asin(clamp(this.vel[1] / Math.max(V, 20), -1, 1)), cph = Math.cos(ph);
    this.air = clamp(this.air + (this.onGround ? -dt * 2 : dt * 2.5), 0, 1); const air = this.air > .5, ap = this.apc, al = this.alpha; let qc, pc;
    const nzMax = this.flapPos > 1 ? 2.0 : 2.5, nzMin = this.flapPos > 1 ? 0 : -1, base = Math.cos(gam) / Math.max(Math.cos(Math.min(Math.abs(ph), 33 * DEG)), .5), qOf = nz => g / Vr * (nz - Math.cos(th) * cph);
    this.flareLaw = false;
    if (!air) { // Boden: Rotationsgesetz, begrenzt vor Heckaufsetzer
      qc = V > 42 && this.gsp < .3 ? clamp(st, -1, 1) * 3.6 * DEG : st * 1.5 * DEG; if (ap && ap.qc !== undefined) qc = ap.qc; if (Math.abs(st) < .03 && !(ap && ap.qc !== undefined)) qc = clamp(-(th + (this.landing ? 0 : 0)) * .35, -2.2 * DEG, 1 * DEG); if (this.onGround) qc = Math.min(qc, (10.6 * DEG - th) * 1.2); this.gRef = null; this.thRef = null;
    } else {
      if (ap) { qc = qOf(base + clamp(Vr / g * (ap.gam - gam) * (ap.k || .55), -.45, .45)); this.gRef = null; this.thRef = null; }
      else if (this.agl < 15 && this.gearPos > .9 && this.airTime > 8 && this.vs < 1.5) { // Abfanggesetz unter 50 ft
        this.flareLaw = true; if (this.thRef === null) this.thRef = th; this.thRef += (st * 4.2 - .28) * DEG * dt; this.thRef = Math.min(clamp(this.thRef, th - 3 * DEG, th + 3 * DEG), 9 * DEG); qc = (this.thRef - th) * 1.8 + st * 2.4 * DEG; this.gRef = null;
      } else {
        this.thRef = null; let nz = base; if (Math.abs(st) > .02) { nz += st > 0 ? st * (nzMax - 1) : st * (1 - nzMin); this.gRef = null; this.relT = .5; } else { this.relT = Math.max(0, (this.relT || 0) - dt); if (this.gRef === null && this.relT <= 0 && Math.abs(q - qOf(base)) < 1.2 * DEG) this.gRef = gam; if (this.gRef !== null) nz += clamp(Vr / g * (this.gRef - gam) * .4, -.3, .3); } qc = qOf(nz);
      }
      // Schutzfunktionen
      const am = this.aMax(), apr = am - 3.2 * DEG, lim = apr + Math.max(st, 0) * (am - apr), path = qOf(clamp(nzB, 0, 2.5)); this.protA = al > apr - .3 * DEG; const qa = path + (lim - al) * .9; if (qa < qc) { qc = qa; if (!ap) this.gRef = null; }
      qc = clamp(qc, (-15 * DEG - th) * .8, ((this.flapPos > 30 ? 25 : 30) * DEG - th) * .8); if (this.ias > (A3.vmo + 5) * KT) qc = Math.max(qc, (this.ias - (A3.vmo + 5) * KT) * .0022);
    }
    // Nicken: Drehbeschleunigung vorgeben, Trimmung läuft von selbst nach
    const Md = Qb * 0.95 * 31 * 3.9 * .58 * 16.2, eq = qc - q; this.fbI = clamp(this.fbI + eq * dt * 1.7, -.35, .35); if (this.onGround && V < 35) this.fbI *= 1 - dt * 2;
    const need = -(A3.Iyy * (2.6 * eq + 1.6 * this.fbI)) / Md; const mv = (a, b, m) => a + clamp(b - a, -m * dt, m * dt); sf.ele = mv(sf.ele, clamp(need, -30 * DEG, 17 * DEG), 34 * DEG); if (air && !this.flareLaw) this.trimI = clamp(this.trimI + sf.ele * dt * .22, -.16, .10); else if (this.onGround && V < 30) this.trimI += (-.035 - this.trimI) * dt * .3;
    // Rollen
    if (!air) pc = ap && ap.phi !== undefined ? (ap.phi - ph) * .8 : sr * 9 * DEG - ph * .5; else if (ap) pc = clamp((ap.phi - ph) * 1.0, -6 * DEG, 6 * DEG); else if (Math.abs(sr) > .02) { pc = sr * 15 * DEG; this.phRef = null; } else { if (this.phRef === null) { if (Math.abs(p) < 3 * DEG) this.phRef = Math.abs(ph) < 1.2 * DEG ? 0 : ph; pc = 0; } if (this.phRef !== null) { if (Math.abs(this.phRef) > 33 * DEG) this.phRef = 33 * DEG * Math.sign(this.phRef); pc = clamp((this.phRef - ph) * 1.0, -7 * DEG, 7 * DEG); } }
    if (air) pc = clamp(pc, (-67 * DEG - ph) * 1.2, (67 * DEG - ph) * 1.2); this.rI = clamp((this.rI || 0) + (pc - p) * dt * .8, -.3, .3);
    const da = (A3.Ixx * (2.2 * (pc - p) + .8 * this.rI) / (Qb * A3.S * A3.b) + .46 * pc * A3.b / (2 * Vr)) / .050; sf.ail = mv(sf.ail, clamp(da, -1, 1), 3.2);
    // Gieren: Dämpfer, Kurvenkoordination, begrenzter Pedalausschlag
    const lim = clamp(25 * (150 / Math.max(this.ias / KT, 150)) ** 2, 3.5, 25) * DEG; let dr = clamp(c.yaw, -1, 1) * lim; if (air) dr += this.beta * (Math.abs(c.yaw) > .05 ? .3 : 1.1) - (r - g / Vr * Math.sin(ph) * Math.cos(th)) * .9; else dr -= r * .5; sf.rud = mv(sf.rud, clamp(dr, -lim, lim), 40 * DEG);
  }
  forces(dt, { u, v, w, p, q, r, rho, Vt, qb, agl }) {
    const c = this.ctl, sf = this.surf, K = A3, mv = (a, b, m) => a + clamp(b - a, -m * dt, m * dt); this.fbw(dt, Vt, qb, p, q, r, this.G);
    this.flapPos = mv(this.flapPos, K.flapStops[c.flaps], K.flapRate); if (this.onGround) this.gearDown = true; this.gearPos = clamp(this.gearPos + (this.gearDown ? dt : -dt) / 9, 0, 1);
    const kt = this.ias / KT; this.dIas += ((this.ias - (this._ip ?? this.ias)) / dt - this.dIas) * dt * 1.2; this._ip = this.ias;
    // Bodenspoiler, Autobrake
    const td = this.onGround && this.gnd >= 2 && this.gs > 10, spool = c.throttle < .06 || this.rev > 0; if (td && spool && this.landing && this.t - this.landing.t < 60) this.gspArm = true; if (c.throttle > .2 || (!this.onGround && this.airTime > 4) || this.gs < 8) this.gspArm = false; this.gsp = mv(this.gsp, this.gspArm ? 1 : 0, 1.6); this.sbPos = mv(this.sbPos, this.onGround ? 0 : c.flaps === 4 ? 0 : clamp(this.sb, 0, 1), .8);
    this.abrkOn = this.gspArm && this.abrk > 0 && c.brake < .3 && this.gs > 3; if (this.abrkOn) { const dec = -this.accB[2] * -1, want = [0, 1.7, 3.0][this.abrk]; this.abP = clamp((this.abP || 0) + (want - dec) * dt * .35, 0, .8); c.abr = this.abP; } else { this.abP = 0; c.abr = 0; }
    // Triebwerke
    const run = this.engineOn && this.fuel > 0; const revOn = this.onGround && c.rev > .05 && c.throttle < .05; this.rev = mv(this.rev, revOn ? 1 : 0, .6); const M = Vt / 340, idle = this.onGround ? 20 : 27 + 5 * smooth(5, 20, this.flapPos);
    let Tsum = 0; for (let i = 0; i < 2; i++) { const n = this.n1[i], tgt = !run ? 0 : this.rev > .6 && revOn ? lerp(22, 71, c.rev) : idle + (98 - idle) * Math.pow(clamp(c.throttle, 0, 1), .82); const up = lerp(3.6, 19, smooth(20, 58, n)) * (i ? 1 : 1.03); this.n1[i] = clamp(n + clamp((tgt - n) * 1.3, n < 18 && run ? -2 : -13, n < 18 ? 2.2 : up) * dt, 0, 102);
      const f = Math.pow(clamp((this.n1[i] - 11) / 87, 0, 1.05), 2.25), lapse = Math.pow(rho / 1.225, .72) * (1 - 1.05 * M + .75 * M * M), T = K.T0 * f * lapse; const ram = K.T0 * .035 * (n < 15 ? M * 1.5 : 0); Tsum += this.rev > .5 ? -T * .42 * smooth(12, 40, this.gs) * (this.rev - .5) * 2 : T - ram; const ff = run ? (270 + 4300 * Math.pow(clamp((this.n1[i] - 18) / 80, 0, 1), 1.7) * Math.pow(rho / 1.225, .6)) / 3600 : 0; this.fuel = Math.max(0, this.fuel - ff * dt); if (!i) this.ff = ff * 3600; }
    this.thrust = Tsum; this.power = Math.abs(Tsum) * 60; this.egt = run ? 380 + 470 * Math.pow(clamp((this.n1[0] - 18) / 82, 0, 1), 1.2) : Math.max(30, (this.egt || 30) - dt * 15); this.propAng = (this.propAng + this.n1[0] * .52 * dt * 1.7) % 6.28318;
    let X = Tsum, Y = 0, Z = 0, L = 0, Mo = Tsum * 1.2, N = 0; const add = (fx, fy, fz, x, y, z) => { X += fx; Y += fy; Z += fz; L += y * fz - z * fy; Mo += z * fx - x * fz; N += x * fy - y * fx; };
    // Tragfläche in Streifen, Vorflügel verschieben den Abriss
    const hb = 16 * Math.max(agl + 2.6, 1) / K.b, ge = hb * hb / (1 + hb * hb), fl = this.flapPos, T5 = [0, 10, 15, 20, 35], dF = table(T5, [0, .52, .72, .92, 1.30], fl), cdF = table(T5, [0, .012, .022, .033, .058], fl), aS = (table(T5, [16.6, 20.2, 20.6, 20.2, 19.4], fl)) * DEG, spl = Math.max(this.sbPos * .5, this.gsp), NS = 12; let CLs = 0, st0 = 0;
    for (let i = 0; i < NS; i++) {
      const eta = (i + .5) / NS * 2 - 1, ae = Math.abs(eta), y = eta * K.b / 2, Si = K.S / NS * Math.sqrt(1 - eta * eta) / .7868, z = .7, ui = u + q * z - r * y, wi = w + p * y; const V2 = ui * ui + wi * wi; if (V2 < 1) continue; const af = Math.atan2(wi, ui), al = af + (2.4 - 2.6 * ae) * DEG, flp = ae < .74, dc = flp ? dF : 0, a = 5.35 * (1 + .25 * M * M);
      const s = clamp(1 / (1 + Math.exp(-(al - aS) / (1.3 * DEG))) + 1 / (1 + Math.exp((al + 12 * DEG) / (1.3 * DEG))), 0, 1); let cl = (1 - s) * (a * al + dc) + s * (1.0 * Math.sin(2 * al) + dc * .4 * Math.cos(al)); if (flp) cl = cl * (1 - .62 * this.gsp) - .42 * this.sbPos; cl *= 1 + .06 * (1 - ge);
      const cd = .0085 + cl * cl / (Math.PI * K.e * K.AR) * ge + (flp ? cdF * 1.25 : 0) + s * 1.7 * Math.sin(af) ** 2 + (flp ? .055 * this.sbPos + .13 * this.gsp : 0), qs = .5 * rho * V2 * Si, ca = Math.cos(af), sa = Math.sin(af); add(qs * (cl * sa - cd * ca), 0, qs * (-cl * ca - cd * sa), .10, y, z * .5); Mo -= qs * K.c * (.06 + (flp ? dF * .13 : 0)); CLs += cl * Si / K.S; st0 += s * Si / K.S;
    }
    this.CL = CLs; this.stall = st0; const B = clamp(this.beta, -.5, .5);
    const CDp = .0118 + .019 * this.gearPos + .5 * Math.sin(this.beta) ** 2 + (M > .74 ? 14 * (M - .74) ** 3 : 0) + (run ? 0 : .003); X -= qb * K.S * CDp * (Vt > .1 ? u / Vt : 0); Z -= .5 * rho * w * Math.abs(w) * 60; Y -= qb * K.S * .30 * B + .5 * rho * v * Math.abs(v) * 25;
    Mo += qb * K.S * K.c * .75 * clamp(this.alpha, -.35, .35); N -= qb * K.S * K.b * .10 * B; L -= qb * K.S * K.b * (.05 + .07 * CLs) * B; L += qb * K.S * K.b * .050 * sf.ail; N -= qb * K.S * K.b * .003 * sf.ail; N -= .5 * rho * r * Math.abs(r) * 6e4; Mo -= .5 * rho * q * Math.abs(q) * 6e4;
    this.eps += (.056 * CLs * (.45 + .55 * ge) - this.eps) * clamp(dt * Math.max(Vt, 5) / 16, 0, 1);
    { const x = -16.2, ww = w - q * x, V2 = u * u + ww * ww, at = Math.atan2(ww, Math.max(u, 1)) - this.eps - 1.0 * DEG + this.trimI + .58 * sf.ele, cl = 1.2 * Math.tanh(3.9 * at / 1.2), qs = .5 * rho * V2 * 31 * .95; add(-qs * (.009 + .06 * cl * cl), 0, -qs * cl, x, 0, -.5); }
    { const x = -15.5, z = -4.2, vv = v + r * x - p * z, V2 = u * u + vv * vv, bt = Math.atan2(vv, Math.max(u, 1)) + .5 * sf.rud, cl = 1.1 * Math.tanh(2.9 * bt / 1.1), qs = .5 * rho * V2 * 21.5; add(-qs * .05 * cl * cl, -qs * cl, 0, x, 0, z); }
    return [X, Y, Z, L, Mo, N];
  }
}
// ---------------------------------------------------------------- Autopilot mit Autoschub, ILS-Anflug und Autoland
class AutoflightA {
  constructor() { this.on = false; this.hdg = 0; this.alt = 3000; this.ath = false; this.sel = null; this.appr = ''; this.lat = ''; this.ver = ''; this.phi = 0; this.gam = 0; }
  engage(ac) { this.on = true; this.hdg = Math.round(ac.hdg); this.alt = Math.max(500, Math.round((ac.pos[1] + clamp(ac.vs * 12, -200, 300)) / FT / 100) * 100); this.phi = ac.roll * DEG; this.gam = Math.atan2(ac.vs, Math.max(ac.gs, 20)); this.appr = ''; this.lat = 'HDG'; this.ver = 'ALT'; if (!this.ath) this.setAth(ac, true); }
  setAth(ac, on) { this.ath = on; this.sel = null; if (on) ac.dIas = 0; }
  target(ac) { if (this.sel !== null) return this.sel; const s = ac.speeds(); return this.appr && !ac.ctl.flaps ? Math.min(s.gdot, 208) : s.man; } // Anflugphase: Green Dot
  arm(ac, env) { if (this.appr) { this.appr = ''; this.lat = 'HDG'; this.ver = 'ALT'; return 'ILS-Anflug aus'; } const n = env.nav(ac, true); if (!n) return 'Kein ILS in Reichweite'; this.appr = 'ARM'; this.rw = n.r; return `ILS ${n.r.ap.name} Piste ${n.r.name} vorgewählt`; }
  geo(ac) { const r = this.rw, h = r.hdg * DEG, dx = r.x - ac.pos[0], dz = r.z - ac.pos[2], al = dx * Math.sin(h) - dz * Math.cos(h), cr = dx * Math.cos(h) + dz * Math.sin(h); return { al, cr, he: ac.pos[1] - A3.hgt - r.elev - Math.max(al + 290, 0) * Math.tan(3 * DEG), te: wrapPi((r.hdg - ac.trk) * DEG) }; }
  tick(ac, dt) {
    // Autoschub
    if (ac.protA && !ac.onGround && ac.agl > 30 && ac.alpha > ac.aMax() - 1.6 * DEG) ac.floor = true; if (ac.floor) { ac.ctl.throttle = Math.min(1, ac.ctl.throttle + dt * .8); this.ath = true; if (ac.ias > (ac.speeds().vls + 8) * KT) ac.floor = false; }
    else if (this.ath && ac.engineOn) { const land = this.on && this.ver === 'FLARE', rt = land && ac.agl < 9; if (rt || ac.onGround) { if (ac.landing || rt) { ac.ctl.throttle = Math.max(0, ac.ctl.throttle - dt * .45); if (ac.onGround && ac.ctl.throttle <= 0) this.ath = false; } } else { const e = this.target(ac) * KT - ac.ias, want = clamp(e * .13, -1.0, 1.1), k = lerp(.10, .045, smooth(0, 6, Math.abs(e))); ac.ctl.throttle = clamp(ac.ctl.throttle + clamp((want - ac.dIas) * k, -.09, .11) * dt, 0, 1); } }
    if (!this.on) { ac.apc = null; return; } this.step(ac, dt);
  }
  step(ac, dt) {
    const mv = (a, b, m) => a + clamp(b - a, -m * dt, m * dt), Vg = Math.max(ac.gs, 40), c = ac.ctl; let ph, vsT = null, k = .55, g = this.rw ? this.geo(ac) : null;
    if (this.appr && g) { // Leitstrahl einfangen
      if (this.appr === 'ARM' && Math.abs(g.cr) < Math.max(140, Math.abs(Math.sin(g.te)) * 2600) && g.al > 1500 && Math.abs(g.te) < 100 * DEG) this.appr = 'LOC'; if (this.appr === 'LOC' && Math.abs(g.cr) < 400 && g.he > -12) this.appr = 'GS'; }
    const trk = this.appr === 'LOC' || this.appr === 'GS';
    if (ac.onGround && ac.landing) { // Ausrollen auf der Mittellinie
      this.lat = 'ROLL OUT'; this.ver = ''; const e = clamp(g ? g.cr * .012 + 0 : 0, -.08, .08) + (g ? wrapPi((this.rw.hdg - ac.hdg) * DEG) : 0); c.yaw = clamp(e * 7 - ac.om[2] * 5, -1, 1); ac.apc = { phi: 0, gam: 0, qc: clamp(-ac.pitch * DEG * .32, -1.7 * DEG, 1 * DEG) }; if (ac.gs < 16) { this.on = false; ac.apc = null; c.yaw = 0; } return; }
    if (ac.onGround) { this.on = false; ac.apc = null; return; }
    if (trk) { const off = clamp(g.cr * .00065 * clamp(9000 / Math.max(g.al + 2500, 2500), .5, 2.6), -35 * DEG, 35 * DEG); ph = clamp((g.te + off) * 1.7 * Vg / 72, -25 * DEG, 25 * DEG); this.lat = 'LOC'; c.yaw = 0; if (ac.agl < 60) ph = clamp(ph, -6 * DEG, 6 * DEG); }
    else { c.yaw = 0; const e = wrapPi((this.hdg - ac.hdg) * DEG); ph = clamp(e * 1.15, -25 * DEG, 25 * DEG); this.lat = 'HDG'; }
    if (this.appr === 'GS') { vsT = -Math.tan(3 * DEG) * ac.gs - clamp(g.he * .13, -4, 3.5); k = .8; this.ver = 'G/S'; if (ac.agl < 17) { this.ver = 'FLARE'; vsT = -(.55 + Math.max(ac.agl, 0) * .185); k = 1.25; const dc = wrapPi((this.rw.hdg - ac.hdg) * DEG); if (ac.agl < 7) { c.yaw = clamp(dc * 3.2, -.8, .8); ph = clamp(ac.beta * -.2, -3 * DEG, 3 * DEG); } } }
    else { const e = this.alt * FT - ac.pos[1]; vsT = clamp(e * .09, -11, 12.5); const lo = ac.ias / KT - Math.max(ac.speeds().vls, this.target(ac) - 12); if (vsT > 0) vsT = Math.min(vsT, clamp(3 + lo * .7, -1, 12.5)); this.ver = Math.abs(e) < 12 ? 'ALT' : e > 0 ? 'CLB' : 'DES'; }
    this.phi = mv(this.phi, ph, 5 * DEG); this.gam = mv(this.gam, Math.atan2(vsT, Math.max(ac.tas, 40)), this.ver === 'FLARE' ? 3 * DEG : 1.1 * DEG); ac.apc = { phi: this.phi, gam: this.gam, k };
  }
}
