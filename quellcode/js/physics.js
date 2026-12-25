'use strict';
// ============================================================================
// Flugphysik: 6-Freiheitsgrade-Starrkörper, Cessna-172-Klasse (160 PS, Festpropeller)
//  * Tragfläche als 10 Streifen mit eigener Anströmung -> Strömungsabriss,
//    Rolldämpfung, negatives Wendemoment und Trudeln entstehen von selbst
//  * Höhen-/Seitenleitwerk als eigene Flächen mit Abwind und Propellerstrahl
//  * Propeller über Ct/Cp(J), Motor-Drehmoment, P-Faktor, Kreiselmomente
//  * Fahrwerk als Feder-Dämpfer mit Reifen-Schlupf
// Modellachsen: x rechts, y oben, z hinten. Aerodynamik: x vorn, y rechts, z unten.
// ============================================================================
const AC = {
  S: 16.17, b: 11.0, c: 1.49, AR: 7.48, e: 0.78,
  emptyMass: 767, crew: 165, fuelMax: 114, // kg (rund 159 l)
  Ixx: 1285, Iyy: 1825, Izz: 2667,
  propD: 1.905, propI: 1.9,
  flapStops: [0, 10, 20, 30], flapNames: ['0°', '10°', '20°', '30°'], flapRate: 5,
  id: 'c172', name: 'Cessna 172', hgt: 1.25, rideY: 1.24, penMax: 0.42, penNl: 0.22, fnMax: 60000, vnMax: 5.2, gMax: 7.5, gMin: -4, vmax: 185, wheelR: 0.19, steerMax: 24, steerHi: 0.14, steerV: [4, 24], hullAgl: 12,
};
const isa = h => {
  const T = 288.15 - 0.0065 * h, p = 101325 * Math.pow(T / 288.15, 5.25588);
  return { T, p, rho: p / (287.05 * T) };
};
// Radkontakte und Zellen-Kontaktpunkte in Modellachsen
const WHEELS = [
  { p: [0, -1.30, -1.35], k: 34000, c: 2600, steer: true, brake: false },
  { p: [-1.27, -1.30, 0.32], k: 62000, c: 5200, steer: false, brake: true },
  { p: [1.27, -1.30, 0.32], k: 62000, c: 5200, steer: false, brake: true },
];
AC.wheels = WHEELS;
const HULL = AC.hull = [
  { p: [0, -0.92, -2.25], n: 'Propeller' }, { p: [0, -0.15, 5.2], n: 'Heck' },
  { p: [-5.45, 1.02, 0.1], n: 'linke Tragfläche' }, { p: [5.45, 1.02, 0.1], n: 'rechte Tragfläche' },
  { p: [0, -0.55, 0], n: 'Rumpf' }, { p: [0, 1.0, 0], n: 'Kabine' }, { p: [0, 1.55, 5.1], n: 'Leitwerk' },
];

class Weather {
  constructor(o = {}) { this.dir = 250; this.speed = 0; this.turb = 0; Object.assign(this, o); this.g = [0, 0, 0]; this.rg = 0; this.gust = 0; this.r = rng(7); }
  gauss() { return Math.sqrt(-2 * Math.log(this.r() + 1e-9)) * Math.cos(6.2832 * this.r()); }
  // Mittlerer Wind (weht AUS dir), nimmt mit der Höhe zu und dreht rechts
  mean(agl) {
    const f = 0.55 + 0.45 * smooth(0, 300, agl) + 0.35 * smooth(300, 2500, agl);
    const a = (this.dir + 20 * smooth(50, 1500, agl)) * DEG, s = this.speed * KT * f;
    return [-Math.sin(a) * s, 0, Math.cos(a) * s];
  }
  // Dryden-ähnliche Turbulenz: gefiltertes Rauschen, Längenmaß wächst mit der Höhe
  step(dt, agl, tas, slopeLift) {
    const L = clamp(agl, 20, 500), tau = L / Math.max(tas, 15);
    const sig = (this.turb * 1.9 + this.speed * KT * 0.09) * (0.55 + 0.45 * smooth(1800, 300, agl)) * smooth(0, 8, agl + 2);
    const k = Math.exp(-dt / tau), s = Math.sqrt(1 - k * k);
    for (let i = 0; i < 3; i++) this.g[i] = this.g[i] * k + this.gauss() * s * sig * (i === 1 ? 0.75 : 1);
    const kr = Math.exp(-dt / (tau * 0.25 + 0.05));
    this.rg = this.rg * kr + this.gauss() * Math.sqrt(1 - kr * kr) * sig * 0.035;
    const m = this.mean(agl);
    return [m[0] + this.g[0], m[1] + this.g[1] + slopeLift, m[2] + this.g[2]];
  }
}

class Aircraft {
  constructor(env) {
    this.env = env; // height(x,z), slope(x,z), obstacle(x,y,z), weather
    this.ctl = { pitch: 0, roll: 0, yaw: 0, throttle: 0, trim: 0, flaps: 0, brake: 0, park: false };
    this.engineOn = true; this.fuel = this.K.fuel0 || 90; this.gearPos = 1;
    this.reset({});
  }
  reset({ pos = [0, 100, 0], hdg = 0, speed = 0, pitch = 0, throttle = 0, flaps = 0, trim = 0, rpm, park = false, vs = 0 }) {
    this.pos = pos.slice(); this.prevPos = pos.slice();
    this.q = Q.euler(hdg, pitch, 0); this.prevQ = this.q.slice();
    this.vel = [Math.sin(hdg) * speed, vs, -Math.cos(hdg) * speed];
    this.om = [0, 0, 0]; // p,q,r (Roll-, Nick-, Gierrate)
    Object.assign(this.ctl, { pitch: 0, roll: 0, yaw: 0, throttle, trim, flaps, brake: 0, park });
    this.flapPos = this.K.flapStops[flaps]; this.gearPos = 1; this.gearDown = true; this.engineOn = true; this.starter = 0;
    this.Om = (rpm || (speed > 10 ? 2300 : 700)) * Math.PI / 30;
    this.eps = 0; this.crashed = null; this.comp = [0, 0, 0]; this.wheelW = [0, 0, 0]; this.wheelA = [0, 0, 0];
    this.airTime = speed > 10 ? 10 : 0; this.landing = null; this.landEvt = null; this.bounce = 0;
    this.stall = 0; this.G = 1; this.ay = 0; this.gSm = 1; this.aySm = 0; this.propAng = 0; this.power = 0; this.thrust = 0; this.scrape = 0;
    this.tas = speed; this.ias = speed; this.alpha = 0; this.beta = 0; this.onGround = speed < 10; this.skid = 0; this.maxG = 1;
    this.surf = { ail: 0, ele: 0, rud: 0 }; this.accB = [0, 9.81, 0]; this.t = 0; this.agl = Math.max(0, pos[1] - Math.max(this.env.height(pos[0], pos[2]), 0) - this.K.hgt);
    this.derive();
  }
  get K() { return AC; }
  get mass() { return this.K.emptyMass + this.K.crew + this.fuel; }
  get rpm() { return this.Om * 30 / Math.PI; }
  static liftCurve(al, dCL, dStall) { // al relativ zur Nullauftriebslinie, Rückgabe [CL, Abrissgrad]
    const a = 4.95, as = 18.3 * DEG - dStall, an = -13 * DEG;
    const s = 1 / (1 + Math.exp(-(al - as) / (1.35 * DEG))) + 1 / (1 + Math.exp((al - an) / (1.35 * DEG)));
    const st = clamp(s, 0, 1);
    return [(1 - st) * (a * al + dCL) + st * (1.05 * Math.sin(2 * al) + dCL * 0.45 * Math.cos(al)), st];
  }
  step(dt) {
    if (this.crashed) return;
    this.t += dt;
    const c = this.ctl, K = this.K, env = this.env, m = this.mass;
    this.prevPos = this.pos; this.prevQ = this.q;
    const R = Q.mat(this.q);
    const gh = env.height(this.pos[0], this.pos[2]), agl = this.agl = this.pos[1] - Math.max(gh, 0) - this.K.hgt;
    // --- Atmosphäre und Wind (inkl. Hangaufwind)
    const atm = isa(this.pos[1]), rho = atm.rho;
    const sl = gh > 0 ? env.slope(this.pos[0], this.pos[2]) : [0, 0], mw = env.weather.mean(Math.max(agl, 0));
    const lift = clamp((mw[0] * sl[0] + mw[2] * sl[1]) * Math.exp(-Math.max(agl, 0) / 350), -6, 6) * smooth(5, 60, agl);
    const wind = this.wind = env.weather.step(dt, Math.max(agl, 0), this.tas, lift);
    const va = R3.tmul(R, V.sub(this.vel, wind));
    const u = -va[2], v = va[0], w = -va[1];
    let [p, q, r] = this.om; p += env.weather.rg * (agl > 3 ? 1 : 0);
    const Vt = Math.hypot(u, v, w), qb = 0.5 * rho * Vt * Vt;
    this.tas = Vt; this.ias = Math.sqrt(Math.max(0, 2 * 0.5 * rho * Math.max(u, 0) ** 2 / 1.225));
    this.alpha = Vt > 3 ? Math.atan2(w, Math.max(u, 0.1)) : 0; this.beta = Vt > 3 ? Math.asin(clamp(v / Vt, -1, 1)) : 0;
    const [X, Y, Z, L, M, N] = this.forces(dt, { u, v, w, p, q, r, rho, Vt, qb, agl });
    // --- in Weltachsen
    let F = R3.mul(R, [Y, -Z, -X]);
    let Mo = [M, -N, -L]; // Modellachsen (x rechts, y oben, z hinten)
    const Faero = F.slice();
    F[1] -= m * 9.80665;
    // --- Fahrwerk
    let gnd = 0; this.skid = 0; const omM = [q, -r, -p];
    const omReal = [this.om[1], -this.om[2], -this.om[0]];
    const fwdW = R3.mul(R, [0, 0, -1]);
    for (let i = 0; i < 3; i++) {
      const wh = K.wheels[i], rp = R3.mul(R, wh.p), P = V.add(this.pos, rp), g = env.height(P[0], P[2]);
      const pen = g - P[1]; this.comp[i] = clamp(pen, 0, K.penMax);
      if (pen <= 0 || this.gearPos < 0.95) { this.wheelW[i] *= 1 - dt * 0.4; this.wheelA[i] += this.wheelW[i] * dt; continue; }
      if (g < -0.3) return this.crash('Das Flugzeug ist ins Wasser gestürzt.');
      const s = env.slope(P[0], P[2]), nrm = V.norm([-s[0], 1, -s[1]]);
      const vp = V.add(this.vel, R3.mul(R, V.cross(omReal, wh.p))), vn = V.dot(vp, nrm);
      if (vn < -K.vnMax || pen > K.penMax) return this.crash(`Zu harter Aufprall (${Math.round(-vn / FT * 60)} ft/min): Fahrwerk gebrochen.`);
      const fn = clamp(wh.k * pen * (1 + (pen / K.penNl) ** 2) - wh.c * vn, 0, K.fnMax); gnd++;
      if (i > 0 || this.airTime > 1.5) this.touch(-vn, P);
      // Radrichtung
      let f = fwdW;
      if (wh.steer) { const a = -clamp(c.yaw * 1.0 + (c.steer || 0), -1, 1) * K.steerMax * DEG * lerp(1, K.steerHi, smooth(K.steerV[0], K.steerV[1], Vt)); f = R3.mul(R, [-Math.sin(a), 0, -Math.cos(a)]); }
      f = V.norm(V.mad(f, nrm, -V.dot(f, nrm))); const sd = V.cross(f, nrm);
      const vf = V.dot(vp, f), vs = V.dot(vp, sd);
      const rough = env.onPavement(P[0], P[2]) ? 0 : 1;
      const br = wh.brake ? Math.max(c.brake, c.abr || 0, c.park ? 1 : 0) : 0;
      const muR = 0.016 + rough * 0.045, muB = br * (rough ? 0.32 : 0.55), muS = rough ? 0.55 : 0.85;
      let ff = -(muR * clamp(vf / 0.3, -1, 1) + muB * clamp(vf / 0.25, -1, 1));
      const slip = Math.atan2(vs, Math.abs(vf) + 0.8);
      let fs = -muS * Math.tanh(slip * 11);
      const tot = Math.hypot(ff, fs); if (tot > muS) { ff *= muS / tot; fs *= muS / tot; }
      this.skid = Math.max(this.skid, smooth(0.12, 0.35, Math.abs(slip)) * smooth(4, 12, Math.abs(vf)) * (1 - rough), br > .8 && !rough ? smooth(8, 20, vf) * .35 : 0);
      if (Math.abs(this.wheelW[i] * K.wheelR - vf) > 8 && vf > 10 && !rough) this.squeal = 1;
      this.wheelW[i] += (vf / K.wheelR - this.wheelW[i]) * Math.min(1, dt * 25); this.wheelA[i] = (this.wheelA[i] + this.wheelW[i] * dt) % 6.28318;
      const bump = rough ? fn * 0.10 * smooth(1, 15, Math.abs(vf)) * Math.sin(P[0] * 2.1 + i) * Math.sin(P[2] * 1.7 + i * 2) : 0;
      const fw = V.add(V.add(V.mul(nrm, fn + bump), V.mul(f, ff * fn)), V.mul(sd, fs * fn));
      F = V.add(F, fw); const mm = V.cross(wh.p, R3.tmul(R, fw)); Mo = V.add(Mo, mm);
    }
    this.onGround = gnd > 0; this.gnd = gnd;
    if (gnd) this.airTime = 0; else this.airTime += dt;
    // --- Zellenkontakt
    if (agl < K.hullAgl || env.nearObstacle(this.pos[0], this.pos[2])) for (const h of K.hull) {
      const P = V.add(this.pos, R3.mul(R, h.p)), g = env.height(P[0], P[2]);
      if (P[1] < 0 && g < 0) return this.crash('Das Flugzeug ist ins Wasser gestürzt.');
      if (P[1] > g && env.canopy && P[1] < g + env.canopy(P[0], P[2])) return this.crash('Kollision mit Bäumen.');
      if (env.obstacle(P[0], P[1], P[2])) return this.crash('Kollision mit einem Hindernis.');
      if (P[1] < g) {
        const vp = V.add(this.vel, R3.mul(R, V.cross(omReal, h.p)));
        if (vp[1] < -2.8 || (V.len(vp) > 14 && h.n !== 'Heck') || h.n === 'Propeller' || h.n === 'Kabine') return this.crash(`Bodenberührung: ${h.n}.`);
        this.scrape = 1; const fk = h.n === 'Heck' ? 40 : 900;
        const fw = [-vp[0] * fk, clamp((g - P[1]) * m * 55 - vp[1] * m * 2.7, 0, m * 27), -vp[2] * fk];
        F = V.add(F, fw); Mo = V.add(Mo, V.cross(h.p, R3.tmul(R, fw)));
      }
    }
    // --- Integration
    const acc = V.mul(F, 1 / m); this.accB = R3.tmul(R, [acc[0], acc[1] + 9.80665, acc[2]]);
    this.G = this.accB[1] / 9.80665; this.ay = this.accB[0] / 9.80665;
    this.gSm += (this.G - this.gSm) * dt * 6; this.aySm += (this.ay - this.aySm) * dt * 3;
    if (this.airTime > 1) this.maxG = Math.max(this.maxG, Math.abs(this.gSm));
    this.vel = V.mad(this.vel, acc, dt); this.pos = V.mad(this.pos, this.vel, dt);
    const Lm = -Mo[2], Mm = Mo[0], Nm = -Mo[1]; let [p0, q0, r0] = this.om;
    p0 += (Lm + (K.Iyy - K.Izz) * q0 * r0) / K.Ixx * dt;
    q0 += (Mm + (K.Izz - K.Ixx) * p0 * r0) / K.Iyy * dt;
    r0 += (Nm + (K.Ixx - K.Iyy) * p0 * q0) / K.Izz * dt;
    this.om = [p0, q0, r0];
    const o = [q0, -r0, -p0], ol = V.len(o);
    if (ol > 1e-9) this.q = Q.norm(Q.mul(this.q, Q.axis(V.mul(o, 1 / ol), ol * dt)));
    if (this.gSm > K.gMax || this.gSm < K.gMin) return this.crash('Strukturversagen durch zu hohe Lastvielfache.');
    if (this.ias > K.vmax * KT) return this.crash('Strukturversagen: Höchstgeschwindigkeit weit überschritten.');
    this.derive();
  }
  // Luft- und Triebwerkskräfte (vorn, rechts, unten) und Momente (Roll, Nick, Gier)
  forces(dt, { u, v, w, p, q, r, rho, Vt, qb, agl }) {
    const c = this.ctl, sf = this.surf;
    // --- Ruder (Stellgeschwindigkeit begrenzt)
    const mv = (cur, tgt, rate) => cur + clamp(tgt - cur, -rate * dt, rate * dt);
    sf.ail = mv(sf.ail, clamp(c.roll, -1, 1), 5); // -> +-17.5 Grad
    const eleT = -clamp(c.pitch, -1, 1) * (c.pitch > 0 ? 28 : 23) - c.trim * 14;
    sf.ele = mv(sf.ele, clamp(eleT, -28, 23) * DEG, 130 * DEG);
    sf.rud = mv(sf.rud, clamp(c.yaw, -1, 1) * 17.7 * DEG, 90 * DEG);
    this.flapPos = mv(this.flapPos, AC.flapStops[c.flaps], 5);

    // --- Motor und Propeller
    const n = this.Om / (2 * Math.PI), D = AC.propD;
    const J = clamp(u / Math.max(n * D, 0.5), -0.2, 2);
    const Jt = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1, 1.1, 1.3, 2];
    const Ct = table(Jt, [.098, .096, .093, .089, .083, .075, .0655, .0535, .0405, .027, .0125, -.002, -.030, -.09], J);
    const Cp = table(Jt, [.052, .053, .054, .0545, .0545, .053, .050, .0452, .038, .0285, .018, .006, -.010, -.03], J);
    let T = Ct * rho * n * n * D ** 4; const Qp = Cp * rho * n * n * D ** 5 / (2 * Math.PI);
    const dens = Math.max(0, 1.132 * rho / 1.225 - 0.132);
    const running = this.engineOn && this.fuel > 0;
    const thr = clamp(c.throttle, 0, 1), map = 0.152 + 0.848 * Math.pow(thr, 0.9);
    let Qe = running && this.Om > 25 ? 482 * dens * map * (1 - 0.1 * smooth(270, 320, this.Om)) * smooth(15, 60, this.Om) : 0;
    if (this.starter > 0) { this.starter -= dt; if (this.Om < 45) Qe += 130; }
    const Qf = this.Om > 0.5 ? 30 + 0.1 * this.Om + (running ? 0 : 25) : 0;
    this.Om = Math.max(0, this.Om + (Qe - Qf - Qp) / AC.propI * dt);
    this.power = Qe > 0 ? Math.max(0, Qe - Qf) * this.Om : 0;
    if (running) this.fuel = Math.max(0, this.fuel - (this.power * 0.3 / 3.6e9 + 0.0003 * 1) * dt);
    this.propAng = (this.propAng + this.Om * dt) % (2 * Math.PI);
    this.thrust = T;
    const Ap = Math.PI * D * D / 4, wi = 0.5 * (-Math.max(u, 0) + Math.sqrt(Math.max(0, u * u + 2 * Math.max(T, 0) / (rho * Ap)))); // induzierte Geschw.
    const uS = u + 1.6 * wi; // Strahl am Leitwerk

    // --- Kräfte (vorn, rechts, unten) und Momente (Roll, Nick, Gier)
    let X = T, Y = 0, Z = 0, L = 0, M = 0, N = 0;
    const add = (fx, fy, fz, x, y, z) => { X += fx; Y += fy; Z += fz; L += y * fz - z * fy; M += z * fx - x * fz; N += x * fy - y * fx; };
    // Bodeneffekt
    const hb = 16 * Math.max(agl + 2.2, 0.5) / AC.b, ge = hb * hb / (1 + hb * hb);
    // Tragfläche in Streifen
    let CLs = 0, stallSum = 0; const NS = 10;
    const fl = this.flapPos, dF = table([0, 10, 20, 30], [0, .34, .64, .84], fl), cdF = table([0, 10, 20, 30], [0, .010, .030, .062], fl), dSt = fl / 30 * 3 * DEG;
    for (let i = 0; i < NS; i++) {
      const eta = (i + 0.5) / NS * 2 - 1, ae = Math.abs(eta), y = eta * AC.b / 2;
      const Si = AC.S / NS * Math.sqrt(1 - eta * eta) / 0.7886;
      const x = 0.05, z = -0.75;
      const ui = u + q * z - r * y, wi2 = w + p * y - q * x;
      const V2 = ui * ui + wi2 * wi2; if (V2 < 0.5) continue;
      const af = Math.atan2(wi2, ui);
      const flap = ae < 0.52, ail = ae > 0.52 && ae < 0.96;
      const dA = ail ? sf.ail * (eta < 0 ? 1 : -1) * 17.5 * DEG * 0.40 : 0;
      const inc = (3.7 - 3 * ae) * DEG; // Einstellwinkel + Nullauftrieb, Schränkung 3 Grad
      const [cl0, st] = Aircraft.liftCurve(af + inc + dA, flap ? dF : 0, flap ? dSt : 0);
      const cl = cl0 * (1 + 0.07 * (1 - ge));
      const cd = 0.0095 + cl * cl / (Math.PI * AC.e * AC.AR) * ge + (flap ? cdF * 1.6 : 0) + st * 1.7 * Math.sin(af) ** 2 + Math.abs(dA) * 0.045;
      const qs = 0.5 * rho * V2 * Si, ca = Math.cos(af), sa = Math.sin(af);
      add(qs * (cl * sa - cd * ca), 0, qs * (-cl * ca - cd * sa), x, y, z * 0.35);
      M += qs * AC.c * (-0.045 - (flap ? dF * 0.10 : 0));
      CLs += cl * Si / AC.S; stallSum += st * Si / AC.S;
    }
    this.CL = CLs; this.stall = stallSum;
    // Rumpf, Fahrwerk, Streben
    const CDp = 0.0245 + 0.35 * Math.sin(this.beta) ** 2;
    X -= qb * AC.S * CDp * (Vt > 0.1 ? u / Vt : 0) * 1; Z -= 0.5 * rho * w * Math.abs(w) * 3.2;
    Y -= qb * AC.S * 0.17 * this.beta + 0.5 * rho * v * Math.abs(v) * 1.2;
    M += qb * AC.S * AC.c * 0.17 * clamp(this.alpha, -.4, .4);
    N -= qb * AC.S * AC.b * 0.045 * clamp(this.beta, -.5, .5);
    L -= qb * AC.S * AC.b * 0.068 * clamp(this.beta, -.5, .5); // Schulterdecker + V-Form
    N -= 0.5 * rho * r * Math.abs(r) * 60; M -= 0.5 * rho * q * Math.abs(q) * 60;
    // Höhenleitwerk mit verzögertem Abwind
    const epsT = 0.080 * CLs * (0.4 + 0.6 * ge);
    this.eps += (epsT - this.eps) * clamp(dt * Math.max(Vt, 2) / 4.4, 0, 1);
    {
      const x = -4.4, uu = uS * 0.6 + u * 0.4, ww = w - q * x, V2 = uu * uu + ww * ww;
      const at = Math.atan2(ww, Math.max(uu, 0.3)) - this.eps - 1.9 * DEG, ef = at + 0.5 * sf.ele;
      const cl = 1.05 * Math.tanh(4.0 * ef / 1.05), cd = 0.01 + 0.08 * cl * cl, qs = 0.5 * rho * V2 * 3.35 * 0.95;
      add(-qs * cd, 0, -qs * cl, x, 0, -0.1);
    }
    // Seitenleitwerk mit Strahldrall
    {
      const x = -4.6, z = -0.65, uu = uS * 0.6 + u * 0.4, vv = v + r * x - p * z, V2 = uu * uu + vv * vv;
      const swirl = 0.085 * wi / (Math.max(u, 0) + wi + 1.5);
      const bt = Math.atan2(vv, Math.max(uu, 0.3)) - swirl + 0.55 * sf.rud + 0.012;
      const cl = 1.0 * Math.tanh(2.9 * bt), qs = 0.5 * rho * V2 * 1.62;
      add(-qs * 0.05 * cl * cl, -qs * cl, 0, x, 0, z);
    }
    // Motorreaktion, P-Faktor, Kreisel
    L += qb * AC.S * AC.b * 0.00022 - Qp * 0.45; /* Drall-Rückgewinnung am Flügel, Zelle für Reiseflug getrimmt */ N -= T * 0.35 * Math.sin(clamp(this.alpha, -.35, .35)); M += T * 0.35 * Math.sin(clamp(this.beta, -.3, .3));
    const H = AC.propI * this.Om; M -= r * H; N += q * H;

    return [X, Y, Z, L, M, N];
  }
  derive() {
    const R = this.R = Q.mat(this.q), f = [-R[2], -R[5], -R[8]];
    this.hdg = wrap360(Math.atan2(f[0], -f[2]) / DEG); this.pitch = Math.asin(clamp(f[1], -1, 1)) / DEG;
    this.roll = Math.atan2(-R[3], R[4]) / DEG; this.vs = this.vel[1];
    this.gs = Math.hypot(this.vel[0], this.vel[2]); this.trk = wrap360(Math.atan2(this.vel[0], -this.vel[2]) / DEG);
  }
  touch(sink, P) {
    if (this.airTime > 1.5) {
      this.landEvt = { sink, x: this.pos[0], z: this.pos[2], ias: this.ias / KT, pitch: this.pitch, roll: this.roll, t: this.t, bounces: this.landing && this.t - this.landing.t < 12 ? this.landing.bounces + 1 : 0 };
      this.landing = this.landEvt;
    }
  }
  crash(msg) { this.impact = { msg, pos: this.pos.slice(), q: this.q.slice(), vel: this.vel.slice(), om: this.om.slice() }; this.crashed = msg; this.vel = [0, 0, 0]; this.om = [0, 0, 0]; }
}

// ---------------------------------------------------------------- Autopilot (Kurs/Höhe) und Koordinationshilfe
class Autopilot {
  tick(ac, dt) { if (this.on) { if (ac.onGround) this.on = false; else this.step(ac, dt); } }
  constructor() { this.on = false; this.hdg = 0; this.alt = 1000; this.i = 0; this.nav = false; }
  engage(ac) { this.on = true; this.sky = null; this.hdg = Math.round(ac.hdg); this.alt = Math.round(ac.pos[1] / FT / 100) * 100; this.i = ac.ctl.pitch; }
  step(ac, dt) {
    if (this.sky) { if (!this.sky.step(ac, dt)) { this.sky = null; this.engage(ac); } return; }
    const c = ac.ctl;
    const e = wrapPi((this.hdg - ac.hdg) * DEG) / DEG, rc = clamp(e * 1.1, -20, 20);
    c.roll = clamp((rc - ac.roll) * 0.022 - ac.om[0] * 0.28, -.6, .6);
    const vsT = clamp((this.alt * FT - ac.pos[1]) * 0.07, -3.0, lerp(-2.6, 3.2, clamp((ac.ias / KT - 56 + ac.flapPos * .2) / 14, 0, 1)));
    const pc = clamp((vsT - ac.vs) * 1.5, -7, 7) * DEG, err = pc - ac.om[1] * 0.9;
    this.i = clamp(this.i + clamp(vsT - ac.vs, -2, 2) * 0.016 * dt, -.5, .5);
    c.pitch = clamp(this.i + err * 0.9 * clamp(50 / Math.max(ac.tas, 20), .5, 1.6), -.6, .6);
    // Last langsam in die Trimmung übernehmen
    const d = clamp(this.i, -1, 1) * dt * 0.25; c.trim = clamp(c.trim + d, -1, 1); this.i -= d * 2;
  }
}
const autoRudder = ac => clamp(ac.beta * 3.2 + ac.surf.ail * 0.12, -1, 1);
