'use strict';
// ============================================================================ Himmelsschreiber: Die Cessna zeichnet einen Smiley aus Rauch
// Geplant wird im Bild des Zuschauers am Boden (dort soll er rund aussehen) und auf die Flughöhe projiziert.
// Geflogen wird relativ zur Luft, denn der Rauch treibt mit dem Wind.
const Dub = { // kürzeste Verbindung zweier Kurse mit festem Kurvenradius (Dubins); Koordinaten X, Y, Winkel im Gegenuhrzeigersinn
  path(a, b, r) {
    const M = x => ((x % 6.283185307) + 6.283185307) % 6.283185307, dx = (b[0] - a[0]) / r, dy = (b[1] - a[1]) / r, D = Math.hypot(dx, dy), th = Math.atan2(dy, dx), al = M(a[2] - th), be = M(b[2] - th), sa = Math.sin(al), sb = Math.sin(be), ca = Math.cos(al), cb = Math.cos(be), cab = Math.cos(al - be), out = [];
    { const p2 = 2 + D * D - 2 * cab + 2 * D * (sa - sb); if (p2 >= 0) { const t = Math.atan2(cb - ca, D + sa - sb); out.push([M(t - al), Math.sqrt(p2), M(be - t), 1, 0, 1]); } }
    { const p2 = 2 + D * D - 2 * cab + 2 * D * (sb - sa); if (p2 >= 0) { const t = Math.atan2(ca - cb, D - sa + sb); out.push([M(al - t), Math.sqrt(p2), M(t - be), -1, 0, -1]); } }
    { const p2 = -2 + D * D + 2 * cab + 2 * D * (sa + sb); if (p2 >= 0) { const p = Math.sqrt(p2), t = Math.atan2(-ca - cb, D + sa + sb) - Math.atan2(-2, p); out.push([M(t - al), p, M(t - be), 1, 0, -1]); } }
    { const p2 = -2 + D * D + 2 * cab - 2 * D * (sa + sb); if (p2 >= 0) { const p = Math.sqrt(p2), t = Math.atan2(ca + cb, D - sa - sb) - Math.atan2(2, p); out.push([M(al - t), p, M(be - t), -1, 0, 1]); } }
    let best = null; for (const o of out) { o.len = (o[0] + o[1] + o[2]) * r; if (!best || o.len < best.len) best = o; } return best;
  },
  pts(a, o, r, ds) { const P = []; let [x, y, h] = a; for (const [l, k] of [[o[0], o[3]], [o[1], o[4]], [o[2], o[5]]]) { const n = Math.max(1, Math.round(l * r / ds)), e = l * r / n; if (l * r < .5) continue; for (let i = 0; i < n; i++) { const m = h + k * e / r / 2; x += Math.cos(m) * e; y += Math.sin(m) * e; h += k * e / r; P.push([x, y]); } } return P; },
};
class Skywriter {
  // spot(M, H): Standort des Zuschauers für die Mitte M in der Höhe H suchen
  constructor(ac, W, env, sun) {
    const V0 = this.V0 = 80 * KT, g = 9.81; this.t = 0; this.drift = [0, 0]; this.i = 0; this.smoke = false; this.done = false; this.int = ac.ctl.pitch; this.thr = ac.ctl.throttle;
    let top = 0; for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) top = Math.max(top, W.height(ac.pos[0] + i * 700, ac.pos[2] + j * 700)); let alt = Math.max(ac.pos[1], Math.max(top, 0) + 650); if (env.cover > .05 && alt > env.base - 90) alt = Math.max(env.base - 90, top + 350); this.alt = alt;
    const wind = W.weather.mean(alt - Math.max(W.height(ac.pos[0], ac.pos[2]), 0)), h = Math.atan2(ac.vel[0], -ac.vel[2]), Te = 170, M = [ac.pos[0] + Math.sin(h) * 700, alt, ac.pos[2] - Math.cos(h) * 700], ME = [M[0] + wind[0] * Te, alt, M[2] + wind[2] * Te]; this.M = M;
    // Zuschauer: Blick rund 50° nach oben, Sonne möglichst im Rücken, an Land und mit freier Sicht
    let best = null, bs = -1e9; const sa = Math.atan2(sun[0], sun[2]); for (let i = 0; i < 160; i++) { const f = i / 160 * 6.2832 * 7, el = (50 + 8 * Math.sin(i * 1.7)) * DEG * (1 - .25 * (i / 160)), D0 = (alt - 40) / Math.tan(el), x = ME[0] + Math.sin(f) * D0, z = ME[2] + Math.cos(f) * D0, G = W.height(x, z), land = G > 1.2, y = Math.max(G, 0) + (land ? 1.75 : 2.6), p = [x, y, z]; let q = (land ? 0 : -3) + 1.1 * Math.cos(f - sa) * clamp(1.3 - sun[1], 0, 1); if (land) { if (W.canopy(x, z) || W.matAt(x, z, 0) > .42 || W.onPavement(x, z) || W.obstacle(x, y, z) || W.obstacle(x, y + 2, z)) continue; } for (const [a, b] of [[0, 0], [700, 0], [-700, 0], [0, 700], [0, -700]]) q += sightClear(p, [ME[0] + a, alt, ME[2] + b]) ? .8 : -1; if (q > bs) { bs = q; best = p; } }
    const C = this.C = best || [ME[0], Math.max(W.height(ME[0], ME[2] + 900), 0) + 2, ME[2] + 900], F = V.norm(V.sub(ME, C)), rt = V.norm(V.cross(F, [0, 1, 0])), up = V.cross(rt, F), sl = V.len(V.sub(ME, C)), pr = (u, v) => { const d = V.add(F, V.add(V.mul(rt, u), V.mul(up, v))), s = (alt - C[1]) / Math.max(d[1], .05); return [C[0] + d[0] * s - wind[0] * Te, -(C[2] + d[2] * s - wind[2] * Te)]; };
    // Größe so wählen, dass die engste Kurve mit höchstens 47° Schräglage geht
    const Va = V0 * Math.sqrt(1.225 / isa(alt).rho), rMin = Va * Va / (g * Math.tan(47 * DEG)); let R = 380; const curv = P => { let m = 0; for (let i = 6; i < P.length - 6; i++) { const a = P[i - 6], b = P[i], c = P[i + 6], A = Math.hypot(b[0] - a[0], b[1] - a[1]), B = Math.hypot(c[0] - b[0], c[1] - b[1]), E = Math.hypot(c[0] - a[0], c[1] - a[1]), S = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2; m = Math.max(m, 4 * S / (A * B * E)); } return m; };
    const arc = (r, a, b, n, k) => Array.from({ length: n + 1 }, (_, i) => { const t = lerp(a, b, i / n); return pr(Math.cos(t) * r * k, Math.sin(t) * r * k); }); let k; for (let j = 0; j < 14; j++) { k = R / sl; if (Math.max(curv(arc(1, 0, 6.2832, 240, k)), curv(arc(.60, 3.5, 5.92, 100, k))) < 1 / rMin) break; R *= 1.06; } this.R = R; this.k = k;
    // Striche: Punkte mit Vor- und Nachlauf; Rauch nur im Strich selbst
    const res = P => { const o = [P[0]]; let c = 0; for (let i = 1; i < P.length; i++) { let a = P[i - 1], l = Math.hypot(P[i][0] - a[0], P[i][1] - a[1]), s = 4 - c; while (s <= l) { o.push([lerp(a[0], P[i][0], s / l), lerp(a[1], P[i][1], s / l)]); s += 4; } c = l - (s - 4); } return o; }, stroke = (f, a, b, la) => { const P = res(f(a - (b > a ? la : -la), a)), Q = res(f(a, b)), X = res(f(b, b + (b > a ? 1 : -1) * la * .25)); return { P: [...P, ...Q, ...X], on: [P.length, P.length + Q.length] }; };
    const ring = (r) => (a, b) => arc(r, a, b, 160, k), eye = x => (a, b) => Array.from({ length: 41 }, (_, i) => pr(x * k, lerp(a, b, i / 40) * k)), face = []; for (let i = 0; i < 24; i++) for (const s of [1, -1]) { const a = i / 24 * 6.2832; face.push(() => stroke(ring(1), a, a + s * 6.36, .36)); } const mo = [() => stroke(ring(.60), 3.56, 5.86, .5), () => stroke(ring(.60), 5.86, 3.56, .5)], ey = x => [() => stroke(eye(x), .12, .47, .42), () => stroke(eye(x), .47, .12, .42)];
    const rT = rMin * 1.06, st = P => [P[0][0], P[0][1], Math.atan2(P[3][1] - P[0][1], P[3][0] - P[0][0])], en = P => { const n = P.length - 1; return [P[n][0], P[n][1], Math.atan2(P[n][1] - P[n - 3][1], P[n][0] - P[n - 3][0])]; };
    let cur = [ac.pos[0], -ac.pos[2], Math.atan2(-(ac.vel[2] - wind[2]), ac.vel[0] - wind[0])]; const path = [], on = [], add = (P, f) => { for (let i = 0; i < P.length; i++) { path.push(P[i]); on.push(f ? f(i) : false); } }; add(Dub.pts(cur, [120 / rT, 0, 0, 0, 0, 0], rT, 4)); cur = en(path);
    const go = opts => { let b = null, bl = 1e12, bd = null, bi = -1; opts.forEach((o, i) => { const s = o(), d = Dub.path(cur, st(s.P), rT); if (d && d.len < bl) { bl = d.len; b = s; bd = d; bi = i; } }); add(Dub.pts(cur, bd, rT, 4)); add(b.P, i => i >= b.on[0] && i < b.on[1]); cur = en(b.P); return bi; };
    go(face); const rest = [ey(-.33), ey(.33)]; go(go([...rest[0], ...rest[1]]) < 2 ? rest[1] : rest[0]); go(mo); this.end = path.length;
    { const c = [M[0], -M[2]], rr = Math.max(R * 1.9, rT * 1.3), O = []; for (let i = 0; i < 16; i++) for (const s of [1, -1]) { const a = i / 16 * 6.2832; O.push(() => ({ P: res(Array.from({ length: 2401 }, (_, j) => { const t = a + s * j / 2400 * 6.2832 * 12; return [c[0] + Math.cos(t) * rr, c[1] + Math.sin(t) * rr]; })), on: [0, 0] })); } go(O); } // danach Warterunden um das Werk
    const n = path.length, H = path.map((p, i) => { const a = path[Math.max(i - 2, 0)], b = path[Math.min(i + 2, n - 1)]; return Math.atan2(b[1] - a[1], b[0] - a[0]); }), K = H.map((_, i) => { const a = Math.max(i - 6, 0), b = Math.min(i + 6, n - 1); return clamp(wrapPi(H[b] - H[a]) / ((b - a) * 4), -.012, .012); }); this.P = path; this.H = H; this.K = K; this.on = on; this.len = this.end * 4; this.dur = this.len / Va;
  }
  center() { return [this.M[0] + this.drift[0], this.alt, this.M[2] + this.drift[1]]; }
  // Ecken der Figur im Weltsystem, für den Bildausschnitt des Zuschauers
  rim() { if (!this.rm) { let a = 1e9, b = -1e9, c = 1e9, d = -1e9; this.P.forEach((p, i) => { if (!this.on[i]) return; a = Math.min(a, p[0]); b = Math.max(b, p[0]); c = Math.min(c, p[1]); d = Math.max(d, p[1]); }); const s = this.P.filter((_, i) => this.on[i] && i % 12 === 0); this.rm = s.map(p => [p[0], this.alt, -p[1]]); this.M = [(a + b) / 2, this.alt, -(c + d) / 2]; } return this.rm.map(p => [p[0] + this.drift[0], p[1], p[2] + this.drift[1]]); }
  get prog() { return clamp(this.i / this.end, 0, 1); }
  step(ac, dt) {
    const c = ac.ctl, P = this.P, W = ac.env, wd = W.weather.mean(Math.max(ac.agl, 0)); this.t += dt; this.drift[0] += wd[0] * dt; this.drift[1] += wd[2] * dt;
    const x = ac.pos[0] - this.drift[0], y = -(ac.pos[2] - this.drift[1]), vx = ac.vel[0] - wd[0], vy = -(ac.vel[2] - wd[2]), Vt = Math.max(Math.hypot(vx, vy), 25); let i = this.i, bd = 1e12; for (let j = i; j < Math.min(i + 40, P.length); j++) { const d = (P[j][0] - x) ** 2 + (P[j][1] - y) ** 2; if (d < bd) { bd = d; i = j; } } this.i = i; if (i >= P.length - 30) { ac.apSky = null; return false; }
    const h = this.H[i], e = -(x - P[i][0]) * Math.sin(h) + (y - P[i][1]) * Math.cos(h), pe = wrapPi(Math.atan2(vy, vx) - h), kf = this.K[Math.min(i + Math.round(Vt * .85 / 4), P.length - 1)], w = .34 / Vt; this.e = e;
    // e > 0: links vom Weg. Krümmung > 0 heißt Linkskurve, also negative Querlage
    const kc = kf - 1.9 * w * Math.sin(pe) - w * w * clamp(e, -120, 120), ph = -clamp(Math.atan(Vt * Vt * kc / 9.81) / DEG, -53, 53);
    c.roll = clamp((ph - ac.roll) * .034 - ac.om[0] * .34, -1, 1);
    const rl = ac.roll * DEG, qf = 9.81 / Vt * Math.sin(rl) * Math.tan(clamp(rl, -1, 1)), n1 = 1 / Math.max(Math.cos(rl), .5) - 1, vT = clamp((this.alt - ac.pos[1]) * .12, -3.5, 3.2), ev = vT - ac.vs, er = clamp(ev * 2.2, -9, 9) * DEG - (ac.om[1] - qf) * .9; this.int = clamp(this.int + clamp(ev, -3, 3) * .030 * dt, -.6, .6); c.pitch = clamp(this.int + n1 * .30 + er * .9 * clamp(50 / Vt, .5, 1.6), -.9, .9); { const d = clamp(this.int, -1, 1) * dt * .25; c.trim = clamp(c.trim + d, -1, 1); this.int -= d * 2; }
    const ve = this.V0 - ac.ias; this.thr = clamp(this.thr + (ve * .03 - (ac.accB ? 0 : 0)) * dt, .25, 1); c.throttle = clamp(this.thr + ve * .07 + n1 * .25, 0, 1);
    const wasD = this.done; this.done = i >= this.end; this.smoke = !!this.on[i]; this.justDone = this.done && !wasD; return true;
  }
}
// ============================================================================ Luft zwischen Teleobjektiv und Flugzeug
// Streulicht aus Dunst und Unschärfe durch Turbulenz (Brechungsindex-Schwankungen Cn², Modell nach Hufnagel und Valley mit sonnengeheizter Bodenschicht)
const airPath = (S, env, lt, sea) => {
  const d = V.sub(S.pos, S.cam), L = Math.max(V.len(d), 1), sn = d[1] / L, heat = Math.max(lt.sun[1], 0) * (1 - .85 * env.cover) * (1 - .8 * (env.rain || 0)), A0 = (6.5e-13 * heat + 2.5e-14) * (sea ? .25 : 1), agT = Math.max(S.ac.agl || 0, 1.5) + 1.5; let mu = 0, p = 0; const B = [[0, 0], [0, 0], [0, 0]];
  for (let i = 1; i <= 48; i++) { const s = L * (i / 48) ** 3, m = (s + p) / 2, h = Math.max(1.75 + (sn > .02 ? m * sn : (agT - 1.75) * m / L), 1.2), cn = A0 * Math.pow(h, -4 / 3) * Math.exp(-h / 900) + 2.7e-16 * Math.exp(-h / 1500) + 3.59e-53 * Math.pow(h, 10) * Math.exp(-h / 1000); const c = cn * Math.pow(1 - m / L, 5 / 3) * (s - p), b = B[m < 60 ? 0 : m < 2500 ? 1 : 2]; mu += c; b[0] += c; b[1] += c * m; p = s; } // drei Abschnitte: vor dem Objektiv, bodennahe Schicht, Höhe
  const k = 2 * Math.PI / 5.5e-7, r0 = Math.pow(.423 * k * k * mu, -.6), aod = .12 + .15 * env.cover + (env.haze > 1e-4 ? env.haze * 2000 : env.haze * 1500) + .2 * (env.rain || 0);
  return { bands: B.map(([m, z]) => ({ tilt: Math.sqrt(2.91 * 2.15 * m), z: m > 0 ? z / m : 1 })), tilt: Math.sqrt(2.91 * 2.15 * mu), blur: Math.hypot(.98 * 5.5e-7 / r0, 3.2e-6), beta: aod / 1800, disp: 4.8e-6 * Math.min(Math.sqrt(1 - sn * sn) / Math.max(sn, .06), 12), L, sn }; // Winkel in rad: Versatz, Halbwertsbreite, Farbaufspaltung
};
// Wie das Flimmern durch das Bild zieht: Wer ein Flugzeug verfolgt, schwenkt durch ruhende Luft. Eine Schicht in der Entfernung z
// wandert deshalb mit (Wind / z - Schwenkrate) durch das Bild, bei Reiseflug tausende Pixel je Sekunde entgegen der Flugrichtung.
// Die Belichtungszeit verwischt und schwächt das Muster in dieser Richtung. Luft dicht vor dem Objektiv bewegt nur das ganze Bild.
const airMotion = (air, st, S, pa, wind, dt) => {
  const R = S.R, d = V.sub(S.pos, S.cam), v = S.wreck ? [0, 0, 0] : S.ac.vel, X = a => a[0] * R[0] + a[1] * R[3] + a[2] * R[6], Y = a => a[0] * R[1] + a[1] * R[4] + a[2] * R[7], out = [];
  for (const i of [1, 2]) { const b = air.bands[i], pt = clamp(.07 / Math.max(b.z, 30) / pa, 6, 160), vx = (X(wind) / Math.max(b.z, 30) - X(v) / air.L) / pa, vy = (Y(wind) / Math.max(b.z, 30) - Y(v) / air.L) / pa, sp = Math.hypot(vx, vy), smear = sp / 180 / pt, str = 1 + smear, o = st[i] || (st[i] = { off: i * 37.3, a: 0 }); if (sp > .5) o.a = Math.atan2(vy, vx); o.off += sp * dt / (pt * str); if (o.off > 5000) o.off -= 5000; out.push({ amp: Math.min(3.2 * b.tilt / pa / Math.sqrt(1 + 1.6 * smear * smear + .8 * smear), 9), patch: pt, str, off: o.off, c: Math.cos(o.a), s: Math.sin(o.a), speed: sp }); }
  const t = st.t = (st.t || 0) + dt, g = air.bands[0].tilt / pa * .5; out.shake = [g * (Math.sin(t * 46) + .7 * Math.sin(t * 71 + 1)), g * (Math.sin(t * 53 + 2) + .7 * Math.sin(t * 83))]; return out;
};
const FS_SEE = GL_HEAD + GL_FRAME + `in vec2 vUV; out vec4 o; uniform sampler2D uT,uDepth; uniform sampler3D uN3; uniform vec4 uA,uL1,uL2,uM1,uM2; // uA: Unschärfe px, Farbaufspaltung px, Entfernung Ziel, Zeit | uL: Versatz px, Fleckgröße px, Streckung, Weg | uM: Zugrichtung, Bildruck
vec2 wob(vec2 p,float t){ vec3 q=vec3(p*.25,t+dot(p,vec2(.0173,.0291))); return vec2(textureLod(uN3,q,0.).b,textureLod(uN3,q+vec3(.37,.61,.29),0.).b)-.55; }
vec2 lay(vec2 P,vec4 L,vec2 dir,float t){ if(L.x<.03) return vec2(0); vec2 q=vec2(dot(P,dir)/L.z,dot(P,vec2(-dir.y,dir.x)))/L.y; q.x-=L.w; return (wob(q,t)*4.2+wob(q*2.3+5.,t*1.7)*2.)*L.x; }
void main(){ vec2 px=1./uRes.xy, P=vUV*uRes.xy; float z=textureLod(uDepth,vUV,0.).r, k=1.; if(z<1.){ vec4 w=uInvVP*vec4(vUV*2.-1.,z*2.-1.,1.); k=clamp(pow(length(w.xyz/w.w)/uA.z,.8),0.,1.5); }
  vec2 a=lay(P,uL1,uM1.xy,uA.w*.10)+lay(P,uL2,uM2.xy,uA.w*.13+.5)+uM1.zw; vec2 q=vec2(dot(P,uM1.xy)/uL1.z,dot(P,vec2(-uM1.y,uM1.x)))/uL1.y; float ib=textureLod(uN3,vec3((q-vec2(uL1.w,0.))*.21,uA.w*.1),0.).b; vec2 U=vUV+a*k*px; float r=uA.x*k*mix(.8,1.2,clamp(ib*1.6-.35,0.,1.)); vec3 c=vec3(0),ws=vec3(0); vec2 dv=vec2(0,uA.y*k)*px;
  for(int i=0;i<19;i++){ float f=sqrt((float(i)+.5)/19.), an=float(i)*2.39996; vec2 g=vec2(cos(an),sin(an))*f*r*1.9*px; float w=exp(-f*f*1.8); c+=vec3(textureLod(uT,U+g-dv,0.).r,textureLod(uT,U+g,0.).g,textureLod(uT,U+g+dv,0.).b)*w; ws+=w; }
  o=vec4(c/ws,1.); }`;
