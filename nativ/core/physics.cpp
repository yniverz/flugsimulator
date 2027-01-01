#include "plane.h"
#include "world.h"
#include <algorithm>
#include <cstdarg>
#include <cstdio>
#include <cstring>
std::string fmt(const char *f, ...) { char b[600]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); return b; }
const ACType &Aircraft::K() const { return pl->ac; } bool Aircraft::jet() const { return pl->jet; } Aircraft::Aircraft(const Plane *p) : pl(p ? p : &builtin(0)) {} Jet::Jet(const Plane *p) : Aircraft(p ? p : &builtin(1)) {} std::unique_ptr<Aircraft> makeAircraft(const Plane &p) { if (p.jet) return std::make_unique<Jet>(&p); return std::make_unique<Aircraft>(&p); }
static double tabN(int n, const double *xs, const double *ys, double x) { if (x <= xs[0]) return ys[0]; for (int i = 1; i < n; i++) if (x <= xs[i]) return lerp(ys[i - 1], ys[i], (x - xs[i - 1]) / (xs[i] - xs[i - 1])); return ys[n - 1]; }
// ============================================================================
// Rigid body with 6 degrees of freedom. Model axes: x right, y up, z back. Aerodynamics: x forward, y right, z down.
Isa isa(double h) { const double T = h < 11000 ? 288.15 - 0.0065 * h : 216.65, p = h < 11000 ? 101325 * std::pow(T / 288.15, 5.25588) : 22632 * std::exp((11000 - h) / 6341.6); return {T, p, p / (287.05 * T)}; } // standard atmosphere up to 20 km
double sound(double h) { return std::sqrt(1.4 * 287.05 * isa(h).T); }
// faster than sound a shock stands in front of the pitot tube (Rayleigh)
static double shock(double M) { return 166.921580 * std::pow(M, 7) / std::pow(7 * M * M - 1, 2.5) - 1; } static double unshock(double q) { double M = 1.5; for (int i = 0; i < 40; i++) M = .88128485 * std::sqrt((q + 1) * std::pow(1 - 1 / (7 * M * M), 2.5)); return M; } constexpr double QC1 = .892929; // impact pressure at Mach 1 over the pressure outside
double casOf(double tas, double h) { const Isa a = isa(h); if (const double M = tas / std::sqrt(1.4 * 287.05 * a.T); M > 1) { const double q = a.p * shock(M) / 101325; return 340.294 * (q > QC1 ? unshock(q) : std::sqrt(5 * (std::pow(q + 1, 2 / 7.) - 1))); } const double qc = a.p * (std::pow(1 + tas * tas / (7 * 287.05 * a.T), 3.5) - 1); return 340.294 * std::sqrt(5 * (std::pow(qc / 101325 + 1, 2 / 7.) - 1)); } // the pitot tube measures the pressure of compressed air
double tasFrom(double cas, double h) { const Isa a = isa(h); const double qc = 101325 * (cas > 340.294 ? shock(cas / 340.294) : std::pow(1 + .2 * sq(cas / 340.294), 3.5) - 1); if (qc / a.p > QC1) return unshock(qc / a.p) * std::sqrt(1.4 * 287.05 * a.T); return std::sqrt(7 * 287.05 * a.T * (std::pow(qc / a.p + 1, 2 / 7.) - 1)); }
static inline double mv(double cur, double tgt, double maxStep) { return cur + clamp(tgt - cur, -maxStep, maxStep); }

double Weather::gauss() { double a = std::sqrt(-2 * std::log(r() + 1e-9)); return a * std::cos(6.2832 * r()); }
// how much grip a wet grooved runway leaves at this speed (kt), 1 at a standstill: 14 CFR 25.109(d)(2), tyres with 200 psi. There times .8 for the brakes of a jet, which is .56 at a standstill
static double wetGrip(double kt) { const double x = jsMin(kt / 100, 1.8); return (((((.0498 * x - .398) * x + 1.14) * x - 1.285) * x + .14) * x + .701) / .701; }
V3 Weather::mean(double agl) const { if (nl > 0) { int i = 0; while (i < nl - 1 && agl > lh[i + 1]) i++; return i > nl - 2 ? lv[nl - 1] : V::lerp(lv[i], lv[i + 1], clamp((agl - lh[i]) / (lh[i + 1] - lh[i]), 0, 1)); } double f = 0.55 + 0.45 * smooth(0, 300, agl) + 0.35 * smooth(300, 2500, agl), a = (dir + 20 * smooth(50, 1500, agl)) * DEG, s = speed * KT * f; return {-std::sin(a) * s, 0, std::cos(a) * s}; }
V3 Weather::step(double dt, double agl, double tas, double slopeLift) {
  double L = clamp(agl, 20, 500), tau = L / jsMax(tas, 15), sig = (turb * 1.9 + speed * KT * 0.09) * (0.55 + 0.45 * smooth(1800, 300, agl)) * smooth(0, 8, agl + 2), k = std::exp(-dt / tau), s = std::sqrt(1 - k * k);
  for (int i = 0; i < 3; i++) g[i] = g[i] * k + gauss() * s * sig * (i == 1 ? 0.75 : 1);
  double kr = std::exp(-dt / (tau * 0.25 + 0.05)); rg = rg * kr + gauss() * std::sqrt(1 - kr * kr) * sig * 0.035;
  V3 m = mean(agl); if (cl.sig > 0 || cl.w || wc || gc.y) { // clouds. gc: the turbulence at the nose, gd: averaged over the plane, a large one does not feel the small eddies. Random numbers of its own, so that a flight without clouds stays the same
    const double V = jsMax(tas, 15), ts = cl.L / V, kc = std::exp(-dt / ts), sc = std::sqrt(1 - kc * kc), ka = 1 - std::exp(-dt * V / (cl.b * .6)); auto G = [&] { const double a = std::sqrt(-2 * std::log(rcl() + 1e-9)); return a * std::cos(6.2832 * rcl()); };
    for (int i = 0; i < 3; i++) { gc[i] = gc[i] * kc + G() * sc * cl.sig; gd[i] += (gc[i] - gd[i]) * ka; } wc += (cl.w - wc) * ka; if (std::fabs(wc) < 1e-4 && !cl.w) wc = 0;
    const double kq = std::exp(-dt * V / (cl.b * 1.3)); rc = rc * kq + G() * std::sqrt(1 - kq * kq) * cl.sig * .013 * std::pow(34 / cl.b, .67); /* rolling: MIL-F-8785C, its share for the span at eddies of 300 m */ m = m + gd; m.y += wc;
  }
  return {m.x + g.x, m.y + g.y + slopeLift, m.z + g.z};
}

void Aircraft::reset(const StartState &o) {
  const int fl = std::min(o.flaps, K().nFlap - 1); const bool rest = o.speed < 1 && !o.pitch && K().ridePitch; pos = prevPos = o.pos; q = prevQ = Q::euler(o.hdg, rest ? K().ridePitch * DEG : o.pitch, 0); vel = {std::sin(o.hdg) * o.speed, o.vs, -std::cos(o.hdg) * o.speed}; om = {};
  ctl.pitch = ctl.roll = ctl.yaw = 0; ctl.throttle = o.throttle; ctl.trim = o.trim; ctl.flaps = fl; ctl.brake = 0; ctl.park = o.park;
  flapPos = K().flapStops[fl]; gearPos = 1; gearDown = true; engineOn = true; starter = 0; Om = (o.rpm ? o.rpm : o.speed > 10 ? pl->pp.rpmfly : pl->pp.rpmidle) * PI / 30;
  eps = 0; crashed.clear(); for (int i = 0; i < 5; i++) comp[i] = wheelW[i] = wheelA[i] = 0; airTime = o.speed > 10 ? 10 : 0; landing = landEvt = {}; stall = buffet = 0; G = 1; ay = 0; gSm = 1; aySm = 0; propAng = 0; power = 0; thrust = 0; scrape = 0;
  tas = ias = o.speed; alpha = beta = 0; onGround = o.speed < 10; skid = 0; maxG = 1; surf = {}; accB = {0, 9.81, 0}; t = 0; { const FlexS f; std::copy_n(f.up, 2, flex.up); flex.set = false; for (auto &n : flex.nod) n[0] = n[1] = 0; for (auto &n : flex.nodV) n[0] = n[1] = 0; } agl = jsMax(0, pos.y - jsMax(env->height(pos.x, pos.z), 0) - K().hgt); derive();
}
static constexpr double CNF = .005; // hull and wings brake a flat spin
static constexpr double CPS = .08; // where the flow tears off the lift moves back by this part of the chord: the nose drops
static void liftCurve(const PropP &P, double hold, double al, double dCL, double dStall, double &cl, double &st) { // al relative to the zero-lift line
  const double a = P.lift, as = P.stall * DEG - dStall, an = -P.stallneg * DEG, s = 1 / (1 + std::exp(-(al - as) / ((P.tear > 0 ? P.tear : 1.35) * DEG))) + 1 / (1 + std::exp((al - an) / (1.35 * DEG)));
  st = clamp(s, 0, 1); cl = (1 - st) * (a * al + dCL) + st * (1.05 * (1 + hold * (1 - smooth(28 * DEG, 50 * DEG, std::fabs(al)))) * std::sin(2 * al) + dCL * 0.45 * std::cos(al));
}
double Aircraft::aWarn() const {
  if (!jet()) { const PropP &P = pl->pp; return (P.stall - P.inc - (P.warn > 0 ? P.warn : 3.4) - flapPos * .09) * DEG; }
  const JetP &J = pl->jp; return aMax() + (J.yoke ? -(J.warn > 0 ? J.warn : 1.5) : J.law > 0 ? 5 : .9) * DEG;
}
double Aircraft::wander(int side) const { const double k = side * 2.1; return (std::sin(t * 2.3 + k) + std::sin(t * 3.9 + k * 2 + 1) + std::sin(t * 6.1 + k * 3 + 2)) / 3; }
double Aircraft::torn() const { const double w = jet() ? pl->jp.tear : pl->pp.tear; return stall - .055 * ((w > 0 ? w : 1.3) - 1.1); } // a wing that stalls gently has some torn-off flow at its root early, without shaking
void Aircraft::step(double dt) {
  if (!crashed.empty()) return; t += dt;
  Ctl &c = ctl; const ACType &K = this->K(); double m = mass(); prevPos = pos; prevQ = q; const Mat3 R = Q::mat(q);
  double gh = env->height(pos.x, pos.z), agl = this->agl = pos.y - jsMax(gh, 0) - K.hgt;
  // atmosphere and wind (with slope lift)
  double rho = isa(pos.y).rho; V2 sl; if (gh > 0) sl = env->slope(pos.x, pos.z); V3 mw = env->weather.mean(jsMax(agl, 0));
  double lift = clamp((mw.x * sl.x + mw.z * sl.y) * std::exp(-jsMax(agl, 0) / 350), -6, 6) * smooth(5, 60, agl); wind = env->weather.step(dt, jsMax(agl, 0), tas, lift);
  V3 va = R3::tmul(R, vel - wind); double u = -va.z, v = va.x, w = -va.y, p = om.x + (env->weather.rg + env->weather.rc) * (agl > 3 ? 1 : 0), q = om.y, r = om.z;
  double Vt = hyp(u, v, w), qb = 0.5 * rho * Vt * Vt; tas = Vt; ias = casOf(jsMax(u, 0), pos.y); alpha = Vt > 3 ? std::atan2(w, jsMax(u, 0.1)) : 0; beta = Vt > 3 ? std::asin(clamp(v / Vt, -1, 1)) : 0;
  Load ld = forces(dt, {u, v, w, p, q, r, rho, Vt, qb, agl}); buffet = std::pow(clamp(torn() / .5, 0, 1), .8) * smooth(8, 22, ias) * (onGround ? 0 : 1);
  V3 F = R3::mul(R, {ld.Y, -ld.Z, -ld.X}), Mo{ld.M, -ld.N, -ld.L}; F.y -= m * 9.80665;
  // landing gear
  int gnd = 0; skid = 0; V3 omReal{om.y, -om.z, -om.x}, fwdW = R3::mul(R, {0, 0, -1});
  for (int i = 0; i < K.nWheel; i++) {
    const Wheel &wh = K.wheels[i]; V3 P = pos + R3::mul(R, wh.p); double g = env->height(P.x, P.z), pen = g - P.y; comp[i] = clamp(pen, 0, K.penMax);
    if (pen <= 0 || gearPos < 0.95) { wheelW[i] *= 1 - dt * 0.4; wheelA[i] += wheelW[i] * dt; continue; }
    if (g < -0.3 || env->water(P.x, P.z)) return crash("Das Flugzeug ist ins Wasser gestürzt.");
    V2 s = env->slope(P.x, P.z); V3 nrm = V::norm({-s.x, 1, -s.y}), vp = vel + R3::mul(R, V::cross(omReal, wh.p)); double vn = V::dot(vp, nrm);
    if (vn < -K.vnMax || pen > K.penMax) return crash(fmt("Zu harter Aufprall (%.0f ft/min): Fahrwerk gebrochen.", jsRound(-vn / FT * 60)));
    double fn = clamp(wh.k * pen * (1 + sq(pen / K.penNl)) - wh.c * vn, 0, K.fnMax); gnd++;
    if (i > 0 || airTime > 1.5) touch(-vn);
    V3 f = fwdW; if (wh.steer) { double a = (wh.p.z > 0 ? 1 : -1) /* a tailwheel turns the other way */ * clamp(c.yaw * 1.0 + c.steer, -1, 1) * K.steerMax * DEG * lerp(1, K.steerHi, smooth(K.steerV[0], K.steerV[1], Vt)); f = R3::mul(R, {-std::sin(a), 0, -std::cos(a)}); }
    f = V::norm(V::mad(f, nrm, -V::dot(f, nrm))); V3 sd = V::cross(f, nrm); double vf = V::dot(vp, f), vs = V::dot(vp, sd); int rough = env->onPavement(P.x, P.z) ? 0 : 1;
    double br = wh.brake ? jsMax(jsMax(c.brake, c.abr), c.park ? 1 : 0) : 0, muR = 0.016 + rough * 0.045, grip = rough || env->weather.wet <= 0 ? 1 : lerp(1, wetGrip(std::fabs(vf) / KT), jsMin(env->weather.wet, 1)), muB = br * (rough ? 0.32 : jsMin(0.55, 0.56 * grip)), muS = rough ? 0.55 : 0.85 * grip;
    double ff = -(muR * clamp(vf / 0.3, -1, 1) + muB * clamp(vf / 0.25, -1, 1)), slip = std::atan2(vs, std::fabs(vf) + 0.8), fs = -muS * std::tanh(slip * 11), tot = hyp(ff, fs); if (tot > muS) { ff *= muS / tot; fs *= muS / tot; }
    skid = jsMax(jsMax(skid, smooth(0.12, 0.35, std::fabs(slip)) * smooth(4, 12, std::fabs(vf)) * (1 - rough)), br > .8 && !rough ? smooth(8, 20, vf) * .35 : 0);
    if (std::fabs(wheelW[i] * K.wheelR - vf) > 8 && vf > 10 && !rough) squeal = 1;
    wheelW[i] += (vf / K.wheelR - wheelW[i]) * jsMin(1, dt * 25); wheelA[i] = std::fmod(wheelA[i] + wheelW[i] * dt, 6.28318);
    double bump = rough ? fn * 0.10 * smooth(1, 15, std::fabs(vf)) * std::sin(P.x * 2.1 + i) * std::sin(P.z * 1.7 + i * 2) : 0;
    V3 fw = nrm * (fn + bump) + f * (ff * fn) + sd * (fs * fn); F += fw; Mo += V::cross(wh.p, R3::tmul(R, fw));
  }
  onGround = gnd > 0; this->gnd = gnd; if (gnd) airTime = 0; else airTime += dt;
  // hull contact
  if (agl < K.hullAgl || env->nearObstacle(pos.x, pos.z)) for (int i = 0; i < K.nHull; i++) {
    const HullPt &h = K.hull[i]; V3 P = pos + R3::mul(R, h.p); double g = env->height(P.x, P.z); bool tail = !strcmp(h.n, "Heck");
    if ((P.y < 0 && g < 0) || (P.y < g && env->water(P.x, P.z))) return crash("Das Flugzeug ist ins Wasser gestürzt."); if (P.y > g && P.y < g + env->canopy(P.x, P.z)) return crash("Kollision mit Bäumen."); if (env->obstacle(P.x, P.y, P.z)) return crash("Kollision mit einem Hindernis.");
    if (P.y < g) {
      V3 vp = vel + R3::mul(R, V::cross(omReal, h.p)); if (vp.y < -2.8 || (V::len(vp) > 14 && !tail) || !strcmp(h.n, "Propeller") || !strcmp(h.n, "Kabine")) return crash(std::string("Bodenberührung: ") + h.n + ".");
      scrape = 1; double fk = tail ? 40 : 900; V3 fw{-vp.x * fk, clamp((g - P.y) * m * 55 - vp.y * m * 2.7, 0, m * 27), -vp.z * fk}; F += fw; Mo += V::cross(h.p, R3::tmul(R, fw));
    }
  }
  // integration
  V3 acc = F * (1 / m); accB = R3::tmul(R, {acc.x, acc.y + 9.80665, acc.z}); G = accB.y / 9.80665; ay = accB.x / 9.80665; gSm += (G - gSm) * dt * 6; aySm += (ay - aySm) * dt * 3; if (airTime > 1) maxG = jsMax(maxG, std::fabs(gSm));
  vel = V::mad(vel, acc, dt); pos = V::mad(pos, vel, dt); const double rollWas = om.x; double Lm = -Mo.z, Mm = Mo.x, Nm = -Mo.y, p0 = om.x, q0 = om.y, r0 = om.z;
  p0 += (Lm + (K.Iyy - K.Izz) * q0 * r0) / K.Ixx * dt; q0 += (Mm + (K.Izz - K.Ixx) * p0 * r0) / K.Iyy * dt; r0 += (Nm + (K.Ixx - K.Iyy) * p0 * q0) / K.Izz * dt; om = {p0, q0, r0};
  V3 o{q0, -r0, -p0}; double ol = V::len(o); if (ol > 1e-9) this->q = Q::norm(Q::mul(this->q, Q::axis(o * (1 / ol), ol * dt)));
  if (gSm > K.gMax || gSm < K.gMin) return crash("Strukturversagen durch zu hohe Lastvielfache."); if (ias > K.vmax * KT) return crash("Strukturversagen: Höchstgeschwindigkeit weit überschritten.");
  derive(); if (pl->flex.on) flexStep(*this, dt, rho, (om.x - rollWas) / dt);
}
Load Aircraft::forces(double dt, const Flow &fl_) {
  const auto [u, v, w, p, q, r, rho, Vt, qb, agl] = fl_; Ctl &c = ctl; auto &sf = surf; const ACType &AC = pl->ac; const PropP &P = pl->pp;
  sf.ail = mv(sf.ail, clamp(c.roll, -1, 1), 5 * dt); double eleT = -clamp(c.pitch, -1, 1) * (c.pitch > 0 ? P.eleup : P.eledn) - c.trim * P.trimk; sf.ele = mv(sf.ele, clamp(eleT, -P.eleup, P.eledn) * DEG, 130 * DEG * dt); sf.rud = mv(sf.rud, clamp(c.yaw, -1, 1) * P.ruddeg * DEG, 90 * DEG * dt); flapPos = mv(flapPos, AC.flapStops[c.flaps], 5 * dt);
  // engine and propeller
  const double n = Om / (2 * PI), D = AC.propD, J = clamp(u / jsMax(n * D, 0.5), -0.2, 2);   double Ct = tabN(P.nj, P.jt, P.ct, J), Cp = tabN(P.nj, P.jt, P.cp, J), T = Ct * rho * n * n * std::pow(D, 4), Qp = Cp * rho * n * n * std::pow(D, 5) / (2 * PI), dens = jsMax(0, 1.132 * rho / 1.225 - 0.132); bool running = engineOn && fuel > 0;
  double thr = clamp(c.throttle, 0, 1), omI = P.rpmidle * PI / 30, map = P.qidle * (1 - thr) * clamp(omI / jsMax(Om, 1), .2, 1.4) /* closed throttle: little air, so ever less torque with rising speed */ + std::pow(thr, 0.9), Qe = running && Om > 25 ? P.qmax * dens * map * (1 - .05 * smooth(.88, 1, dens * map) * smooth(1200, 700, pos.y)) /* full power on a rich mixture; above 3,000 ft it is leaned */ * (1 - 0.1 * smooth(270, 320, Om)) * smooth(15, 60, Om) : 0; if (starter > 0) { starter -= dt; if (Om < 45) Qe += P.qstart; }
  double Qf = Om > 0.5 ? 30 + 0.1 * Om + (running ? 0 : 8) : 0; Om = jsMax(0, Om + (Qe - Qf - Qp) / AC.propI * dt); power = Qe > 0 ? jsMax(0, Qe - Qf) * Om : 0; if (running) fuel = jsMax(0, fuel - (power / 1000 * P.ff * (1 + .25 * smooth(.88, 1, dens * map)) /* rich mixture near full power */ + P.ffidle) / 3600 * dt);
  propAng = std::fmod(propAng + Om * dt, 2 * PI); thrust = T; double Ap = PI * D * D / 4, wi = 0.5 * (-jsMax(u, 0) + std::sqrt(jsMax(0, u * u + 2 * jsMax(T, 0) / (rho * Ap)))), uS = u + 1.6 * wi;
  Load l{T, 0, 0, 0, 0, 0}; double hb = 16 * jsMax(agl + 2.2, 0.5) / AC.b, ge = hb * hb / (1 + hb * hb);
  // wing in strips
  double CLs = 0, stallSum = 0; const int NS = 10; double fl = flapPos; double dF = tabN(AC.nFlap, AC.flapStops, P.dcl, fl), cdF = tabN(AC.nFlap, AC.flapStops, P.dcd, fl), dSt = fl / 30 * 3 * DEG; const double un = (P.drop > 0 ? P.drop : .5) * DEG * smooth(0, .2, torn()), us[2] = {un * wander(0), un * wander(1)}, spin = smooth(20 * DEG, 60 * DEG, std::fabs(r)), hold = P.hold * (1 - spin), cps = CPS * (1 - .6 * spin); // turning around its own axis the wing stays torn off: that is a spin
  for (int i = 0; i < NS; i++) {
    double eta = (i + 0.5) / NS * 2 - 1, ae = std::fabs(eta), y = eta * AC.b / 2, Si = AC.S / NS * std::sqrt(1 - eta * eta) / 0.7886, x = P.wx, z = P.wz, ui = u + q * z - r * y, wi2 = w + p * y - q * x, V2 = ui * ui + wi2 * wi2; if (V2 < 0.5) continue;
    double af = std::atan2(wi2, ui); bool flap = ae < P.flapspan, ail = ae > P.flapspan && ae < P.ailspan; double dA = ail ? sf.ail * (eta < 0 ? 1 : -1) * P.aildeg * DEG * P.ailk : 0, inc = (P.inc - P.wash * ae) * DEG, cl0, st; liftCurve(P, hold, af + inc + dA, flap ? dF : 0, (flap ? dSt : 0) + us[eta > 0], cl0, st);
    double cl = cl0 * (1 + 0.07 * (1 - ge)), cd = P.cd0 + cl * cl / (PI * AC.e * AC.AR) * ge + (flap ? cdF * 1.6 : 0) + st * st * 1.7 * sq(std::sin(af)) + std::fabs(dA) * 0.045, qs = 0.5 * rho * V2 * Si, ca = std::cos(af), sa = std::sin(af);
    l.add(qs * (cl * sa - cd * ca), 0, qs * (-cl * ca - cd * sa), x - st * cps * AC.c, y, z * 0.35); l.M += qs * AC.c * (-P.cmw - (flap ? dF * P.cmf : 0)); CLs += cl * Si / AC.S; stallSum += st * Si / AC.S;
  }
  CL = CLs; stall = stallSum;
  double CDp = P.cdp + P.cdside * sq(std::sin(beta)); l.X -= qb * AC.S * CDp * (Vt > 0.1 ? u / Vt : 0) * 1; l.Z -= 0.5 * rho * w * std::fabs(w) * P.dragz; l.Y -= qb * AC.S * P.cyb * beta + 0.5 * rho * v * std::fabs(v) * P.dragy; l.M += qb * AC.S * AC.c * P.cma * clamp(alpha, -.4, .4);
  l.N -= qb * AC.S * AC.b * P.cnb * clamp(beta, -.5, .5); l.L -= qb * AC.S * AC.b * P.clb * clamp(beta, -.5, .5); l.N -= 0.5 * rho * r * std::fabs(r) * P.dampr; l.M -= 0.5 * rho * q * std::fabs(q) * P.dampq; l.N -= CNF * rho * std::fabs(w) * r * AC.S * sq(AC.b);
  // tailplane with delayed downwash
  double epsT = P.epsk * CLs * (0.4 + 0.6 * ge); eps += (epsT - eps) * clamp(dt * jsMax(Vt, 2) / P.epsl, 0, 1);
  { double x = -P.xt, uu = uS * 0.6 + u * 0.4, ww = w - q * x, V2 = uu * uu + ww * ww, at = std::atan2(ww, jsMax(uu, 0.3)) - eps - P.it * DEG, ef = at + P.tau * sf.ele, cl = 1.05 * std::tanh(P.clt * ef / 1.05), cd = 0.01 + 0.08 * cl * cl, qs = 0.5 * rho * V2 * P.st * 0.95; l.add(-qs * cd, 0, -qs * cl, x, 0, -0.1); }
  { double x = -P.xf, z = -P.zf, uu = uS * 0.6 + u * 0.4, vv = v + r * x - p * z, wf = .35 * w * w /* a fin that falls belly first still stands in the wind */, V2 = uu * uu + vv * vv + wf, swirl = 0.085 * wi / (jsMax(u, 0) + wi + 1.5), bt = std::atan2(vv, jsMax(std::sqrt(uu * uu + wf), 0.3)) - swirl + P.tauf * sf.rud + 0.012, cl = 1.0 * std::tanh(P.clf * bt), qs = 0.5 * rho * V2 * P.sf; l.add(-qs * 0.05 * cl * cl, -qs * cl, 0, x, 0, z); }
  l.L += qb * AC.S * AC.b * 0.00022 - Qp * 0.45; l.N -= T * 0.35 * std::sin(clamp(alpha, -.35, .35)); l.M += T * 0.35 * std::sin(clamp(beta, -.3, .3)); double H = AC.propI * Om; l.M -= r * H; l.N += q * H; return l;
}
void Aircraft::derive() { R = Q::mat(q); V3 f{-R[2], -R[5], -R[8]}; hdg = wrap360(std::atan2(f.x, -f.z) / DEG); pitch = std::asin(clamp(f.y, -1, 1)) / DEG; roll = std::atan2(-R[3], R[4]) / DEG; vs = vel.y; gs = hyp(vel.x, vel.z); trk = wrap360(std::atan2(vel.x, -vel.z) / DEG); }
void Aircraft::touch(double sink) { if (airTime > 1.5) { landEvt = {true, sink, pos.x, pos.z, ias / KT, pitch, roll, t, landing && t - landing.t < 12 ? landing.bounces + 1 : 0}; landing = landEvt; } }
void Aircraft::crash(const std::string &msg) { impact = {msg, pos, q, vel, om}; crashed = msg; vel = {}; om = {}; }

void Autopilot::engage(Aircraft &ac) { on = true; nav = vnav = false; sky = nullptr; hdg = jsRound(ac.hdg); alt = jsRound(ac.pos.y / FT / 100) * 100; i = ac.ctl.pitch; }
double Autopilot::rate(const Aircraft &ac, bool climb) const { const double v = climb ? up : dn; return !nil(v) ? v : ac.pl->jp.vs > 0 ? jsRound(ac.pl->jp.vs / FT * .6) * 100 : ac.jet() ? climb ? 2500 : 2200 : climb ? 650 : 600; } // ft/min; the built-in values are rounded
void Autopilot::resume(Aircraft &ac) { const double h = hdg, y = alt, s = sel, m = selM; const bool n = nav, v = vnav; engage(ac); hdg = h; alt = y; sel = s; selM = m; nav = n; vnav = v; }
void Autopilot::athr(Aircraft &ac, bool o) { const double s = sel, m = selM; setAth(ac, o); sel = s; selM = m; }
void Autopilot::limit(const Aircraft &ac, bool climb, int dir) { const double st = ac.jet() ? 100 : 50; (climb ? up : dn) = clamp((jsRound(rate(ac, climb) / st) + dir) * st, st, ac.pl->jp.vs > 0 ? 30000 : ac.jet() ? 6000 : 1500); }
void Autopilot::step(Aircraft &ac, double dt) {
  if (sky) { auto s = sky; if (!s->step(ac, dt)) { sky = nullptr; engage(ac); } return; }
  Ctl &c = ac.ctl; double e = wrapPi((hdg - ac.hdg) * DEG) / DEG, rc = clamp(e * 1.1, -20, 20); if (nav && fms) { double b = 0; if (fms->steer(ac, 20 * DEG, b)) rc = b / DEG; else { nav = false; lost = true; hdg = jsRound(ac.hdg); rc = 0; } } c.roll = clamp((rc - ac.roll) * 0.022 - ac.om.x * 0.28, -.6, .6);
  const double U = nil(up) ? 3.2 : up * FT / 60, D = nil(dn) ? 3 : jsMin(dn * FT / 60, jsMax(3, (ac.K().vmax * .8 - ac.ias / KT) * .5)); /* never steeper than the speed allows */ double vsT = clamp((alt * FT - ac.pos.y) * 0.07, -D, lerp(-2.6, U, clamp((ac.ias / KT - 56 + ac.flapPos * .2) / 14, 0, 1))), pc = clamp((vsT - ac.vs) * 1.5, -7, 7) * DEG, err = pc - ac.om.y * 0.9;
  i = clamp(i + clamp(vsT - ac.vs, -2, 2) * 0.016 * dt, -.5, .5); c.pitch = clamp(i + err * 0.9 * clamp(50 / jsMax(ac.tas, 20), .5, 1.6), -.6, .6); double d = clamp(i, -1, 1) * dt * 0.25; c.trim = clamp(c.trim + d, -1, 1); i -= d * 2;
}

double vmoAt(const Plane &p, double ft) { const JetP &J = p.jp; return J.nVmo > 1 ? tabN(J.nVmo, J.vmoh, J.vmov, ft) : p.ac.vmo; } double Aircraft::vmo() const { return vmoAt(*pl, pos.y / FT); }
// ============================================================================ jets
void Jet::reset(const StartState &o) {
  for (double &x : n1) x = 20; rev = revT = sb = sbPos = gsp = 0; abrk = 1; abrkOn = false; trimI = fbI = 0; gRef = phRef = thRef = NIL; apc = {}; floor = protA = false; dIas = 0; ip = NIL; slip = 0; CL = ff = 0; egt = 400; abP = rI = relT = 0; ab = aeroM = machN = 0; cgx = NIL; chuteOn = false;
  Aircraft::reset(o); if (o.vs && o.speed > 20) { ias = casOf(o.speed, pos.y); eps = NIL; } /* on the final: otherwise the tail pushes the nose down until the air behind the wing flows downwards */ if (o.trim) trimI = -.035 - o.trim * .16; if (o.n1) for (double &x : n1) x = o.n1; else if (o.speed > 20) for (double &x : n1) x = 55; Om = 0; if (!o.gear) { gearPos = 0; gearDown = false; } air = o.speed > 20 ? 1 : 0;
}
double Jet::aMax() const { return tabN(pl->ac.nFlap, pl->ac.flapStops, pl->jp.amax, flapPos) * DEG; }
AfSpeeds Jet::speeds() const {
  const ACType &A3 = pl->ac; const JetP &J = pl->jp; double k = std::sqrt(mass() / J.mref), cl = tabN(A3.nFlap, A3.flapStops, J.cls, flapPos), vs = std::sqrt(2 * mass() * 9.81 / (1.225 * A3.S * cl)) / KT;
  return {vs * (airTime < 60 && !landing && flapPos > 0 && flapPos < J.toflap ? 1.13 : 1.23), vs, vs * 1.08, vs * 1.0, J.gdot * k + (J.yoke ? 0 : jsMax(0, pos.y / FT - 20000) / 1000), A3.vfe[ctl.flaps], J.man[ctl.flaps] * (ctl.flaps ? k : 1)};
}
void Jet::control(double dt, double V, double qb, double p, double q, double r, double nzB) {
  if (pl->jp.law > 0) return fighter(dt, V, qb, p, q, r, nzB);
  // the side stick demands load factor and roll rate, the computers move the surfaces
  const ACType &A3 = pl->ac; const JetP &J = pl->jp; Ctl &c = ctl; auto &sf = surf; const double g = 9.80665, st = clamp(c.pitch, -1, 1), sr = clamp(c.roll, -1, 1), Vr = jsMax(V, 40), Qb = jsMax(qb, 600), th = pitch * DEG, ph = roll * DEG, gam = std::asin(clamp(vel.y / jsMax(V, 20), -1, 1)), cph = std::cos(ph);
  this->air = clamp(this->air + (onGround ? -dt * 2 : dt * 2.5), 0, 1); const bool air = this->air > .5, ap = apc.on; const double al = alpha; double qc = 0, pc = 0;
  const double nzMax = flapPos > 1 ? 2.0 : 2.5, nzMin = flapPos > 1 ? 0 : -1, base = std::cos(gam) / jsMax(std::cos(jsMin(std::fabs(ph), 33 * DEG)), .5); auto qOf = [&](double nz) { return g / Vr * (nz - std::cos(th) * cph); };
  flareLaw = false; const double am_ = aMax();
  if (!air) { // ground: rotation law, limited before a tail strike
    qc = V > 42 && gsp < .3 ? clamp(st, -1, 1) * 3.6 * DEG : st * 1.5 * DEG; bool hq = ap && !nil(apc.qc); if (hq) qc = apc.qc; if (std::fabs(st) < .03 && !hq) qc = clamp(-(th + 0) * .35, -2.2 * DEG, 1 * DEG); if (onGround) qc = jsMin(qc, (J.tailstrike * DEG - th) * 1.2); gRef = NIL; thRef = NIL;
  } else {
    if (ap) { qc = qOf(base + clamp(Vr / g * (apc.gam - gam) * apc.k, -apc.push, .45)); gRef = NIL; thRef = NIL; }
    else if (agl < 15 && gearPos > .9 && airTime > 8 && vs < 1.5) { // flare law below 50 ft
      flareLaw = true; if (nil(thRef)) thRef = th; thRef += (st * 4.2 - .28) * DEG * dt; thRef = jsMin(clamp(thRef, th - 3 * DEG, th + 3 * DEG), 9 * DEG); qc = (thRef - th) * 1.8 + st * 2.4 * DEG; gRef = NIL;
    } else {
      thRef = NIL; double nz = base; if (std::fabs(st) > .02) { nz += st > 0 ? st * (nzMax - 1) : st * (1 - nzMin); gRef = NIL; relT = .5; } else { relT = jsMax(0, relT - dt); if (nil(gRef) && relT <= 0 && std::fabs(q - qOf(base)) < 1.2 * DEG) gRef = gam; if (!nil(gRef)) nz += clamp(Vr / g * (gRef - gam) * .4, -.3, .3); } qc = qOf(nz);
    }
    const double am = aMax(), apr = am - 3.2 * DEG, lim = apr + jsMax(st, 0) * (am - apr), path = qOf(clamp(nzB, 0, 2.5)); protA = al > apr - .3 * DEG; const double qa = path + (lim - al) * .9; if (qa < qc) { qc = qa; if (!ap) gRef = NIL; }
    qc = clamp(qc, (-15 * DEG - th) * .8, ((flapPos > J.landflap ? 25 : 30) * DEG - th) * .8); if (ap && J.gel > 0 && agl < 12 && gearPos > .5) qc = jsMin(qc, (J.tailstrike * DEG - th) * 1.2); /* a slender delta lets the air under the wing do the rest of the flare */ if (ias > (A3.vmo + 5) * KT) qc = jsMax(qc, (ias - (A3.vmo + 5) * KT) * .0022);
  }
  if (J.yoke && !ap) { // yoke: the pilot moves the surfaces directly, the feel unit takes authority away with rising speed, the stabiliser carries the trim
    gRef = thRef = phRef = NIL; fbI = 0; protA = al > am_ - 2.2 * DEG && air; const double feel = clamp(sq(J.rudv * KT / Vr), .09, 1) * (air && J.soft > 0 ? J.soft : 1), push = air && J.pusher > 0 ? smooth(J.pusher * DEG, (J.pusher + 4) * DEG, al) : 0 /* pushes the column forward before the angle of attack gets dangerous */, s2 = st > 0 ? st * (1 - push) : st, e = -(st > 0 ? J.eleup : J.eledn) * s2 * feel * DEG + push * 5 * DEG + q * .55 * clamp(100 / Vr, .3, 1) * (J.soft > 0 ? 1.6 : 1); sf.ele = mv(sf.ele, clamp(e, -J.eleup * DEG, J.eledn * DEG), J.elerate * DEG * dt); trimI = clamp(-.035 - c.trim * .16, -.21, .10);
    const double af = clamp(sq(J.rudv * 1.6 * KT / Vr), .3, 1); sf.ail = mv(sf.ail, clamp(sr * af - p * .5, -1, 1), J.ailrate * dt); rI = 0;
  } else {
  // pitch: command an angular acceleration, trim follows by itself
  const double Md = Qb * 0.95 * J.st * J.clt * J.tau * J.xt, eq = qc - q; fbI = clamp(fbI + eq * dt * 1.7, -.35, .35); if (onGround && V < 35) fbI *= 1 - dt * 2;
  const double need = -(A3.Iyy * (2.6 * eq + 1.6 * fbI)) / Md; sf.ele = mv(sf.ele, clamp(need, -J.eleup * DEG, J.eledn * DEG), J.elerate * DEG * dt); if (air && !flareLaw) trimI = clamp(trimI + sf.ele * dt * .22, -.16, .10); else if (onGround && V < 30) trimI += (-.035 - trimI) * dt * .3;
  // roll
  if (!air) pc = ap ? (apc.phi - ph) * .8 : sr * 9 * DEG - ph * .5; else if (ap) pc = clamp(apc.p + (apc.phi - ph) * .7, -6 * DEG, 6 * DEG); else if (std::fabs(sr) > .02) { pc = sr * J.rollrate * DEG; phRef = NIL; } else { if (nil(phRef)) { if (std::fabs(p) < 3 * DEG) phRef = std::fabs(ph) < 1.2 * DEG ? 0 : ph; pc = 0; } if (!nil(phRef)) { if (std::fabs(phRef) > 33 * DEG) phRef = 33 * DEG * sgn(phRef); pc = clamp((phRef - ph) * 1.0, -7 * DEG, 7 * DEG); } }
  if (air) pc = clamp(pc, (-67 * DEG - ph) * 1.2, (67 * DEG - ph) * 1.2); rI = clamp(rI + (pc - p) * dt * .8, -.3, .3); const double kp = ap && air ? .9 : 2.2, ki = kp < 2 ? kp * .3 : .8; /* the autopilot lets the plane give way a little instead of fighting every gust */
  const double da = (A3.Ixx * (kp * (pc - p) + ki * rI) / (Qb * A3.S * A3.b) + J.aildamp * pc * A3.b / (2 * Vr)) / J.ailk; sf.ail = mv(sf.ail, clamp(da, -1, 1), J.ailrate * dt); if (J.yoke) c.trim = clamp((-.035 - trimI) / .16, -1, 1);
  }
  // yaw: damper, turn coordination, limited pedal travel
  const double lim = clamp(J.rudmax * sq(J.rudv / jsMax(ias / KT, J.rudv)), 3.5, J.rudmax) * DEG, YD = ap ? 2.5 : .9; double dr = clamp(c.yaw, -1, 1) * lim; if (air) dr += slip * (std::fabs(c.yaw) > .05 ? .3 : 1.1) - (r - g / Vr * std::sin(ph) * std::cos(th)) * YD /* yaw damper. Too weak, the nose swings for a minute, and the heading hold follows it with the ailerons */; else dr -= r * .5; sf.rud = mv(sf.rud, clamp(dr, -lim, lim), 40 * DEG * dt);
}
double Jet::pitchPower(double qb, double M) const { const JetP &J = pl->jp; const ACType &K = pl->ac; return qb * (.95 * J.st * J.clt * J.tau * -J.xt + K.S * K.c * J.elp * lerp(1, .5, smooth(.9, 1.4, M))); } // moment per radian of foreplanes and elevons together
void Jet::fighter(double dt, double V, double qb, double p, double q, double r, double nzB) { // unstable delta with foreplanes: the stick demands load factor and roll rate, limits of load and angle of attack are kept by the computers. surf.ele > 0 is nose up here
  const ACType &K = pl->ac; const JetP &J = pl->jp; Ctl &c = ctl; auto &sf = surf; const double g = 9.80665, st = clamp(c.pitch, -1, 1), sr = clamp(c.roll, -1, 1), Vr = jsMax(V, 40), Qb = jsMax(qb, 500), th = pitch * DEG, ph = roll * DEG, gam = std::asin(clamp(vel.y / jsMax(V, 20), -1, 1)), cph = std::cos(ph), al = alpha, am = aMax();
  this->air = clamp(this->air + (onGround ? -dt * 2 : dt * 3), 0, 1); const bool air = this->air > .5, ap = apc.on; auto qOf = [&](double nz) { return g / Vr * (nz - std::cos(th) * cph); }; double qc, pc; flareLaw = protA = false; thRef = NIL; trimI = 0;
  const double lvl = std::cos(gam) / jsMax(std::cos(jsMin(std::fabs(ph), (ap ? 65 : 45) * DEG)), .4), base = ap ? lvl : lerp(lvl, std::cos(th) * cph, smooth(45 * DEG, 65 * DEG, std::fabs(ph))); // hands off: holds the flight path, in steep banks the attitude
  if (!air) { gRef = NIL; qc = V > 42 ? st * 10 * DEG : st * 1.5 * DEG; const bool hq = ap && !nil(apc.qc); if (hq) qc = apc.qc; if (std::fabs(st) < .03 && !hq) qc = clamp(-th * .35, -2.2 * DEG, 1 * DEG); if (onGround) qc = jsMin(qc, (J.tailstrike * DEG - th) * 1.5); }
  else {
    if (ap) { qc = qOf(base + clamp(Vr / g * (apc.gam - gam) * apc.k, -apc.push, 1.2)); gRef = NIL; }
    else { double nz = base; if (std::fabs(st) > .02) { const double s = std::pow(std::fabs(st), 1.7); nz += st > 0 ? s * (J.nzmax - 1) : s * (J.nzmin - 1); gRef = NIL; relT = .3; } else { relT = jsMax(0, relT - dt); if (std::fabs(ph) > 50 * DEG) gRef = NIL; else if (nil(gRef) && relT <= 0 && std::fabs(q - qOf(base)) < 2 * DEG) gRef = gam; if (!nil(gRef)) nz += clamp(Vr / g * (gRef - gam) * .5, -.4, .4); } qc = qOf(clamp(nz, J.nzmin, J.nzmax)); }
    const double path = qOf(clamp(nzB, J.nzmin, J.nzmax)), up = path + (am - al) * 1.8, lo = path + (-9 * DEG - al) * 1.8; protA = al > am - 2 * DEG; if (up < qc) { qc = up; gRef = NIL; } else if (lo > qc) qc = lo; if (agl < 6 && gearPos > .5) qc = jsMin(qc, ((J.tailstrike + 1) * DEG - th) * 2);
  }
  const double Md = pitchPower(Qb, machN), eq = qc - q; fbI = clamp(fbI + eq * dt * 2.2, -.35, .35); if (onGround && V < 35) fbI *= 1 - dt * 2;
  const double fade = smooth(25, 60, V), need = (K.Iyy * (5.5 * eq + 6 * fbI) - aeroM * fade * (onGround ? .5 : 1)) / Md; sf.ele = mv(sf.ele, clamp(need, -J.eledn * DEG, J.eleup * DEG), J.elerate * DEG * dt);
  const double rr = J.rollrate * DEG * clamp(ias / (300 * KT), .3, 1) * (1 - .6 * smooth(12 * DEG, am, al)); if (!air) pc = ap ? (apc.phi - ph) * .8 : sr * 12 * DEG - ph * .5; else if (ap) pc = clamp(apc.p + (apc.phi - ph) * 1.6, -25 * DEG, 25 * DEG);
  else if (std::fabs(sr) > .02) { pc = sr * std::pow(std::fabs(sr), .5) * rr; phRef = NIL; } else { pc = 0; if (nil(phRef) && std::fabs(p) < 8 * DEG) phRef = std::fabs(ph) < 2.5 * DEG ? 0 : ph; if (!nil(phRef)) { if (std::fabs(th) > 70 * DEG) phRef = ph; pc = clamp(wrapPi(phRef - ph) * 2, -10 * DEG, 10 * DEG); } }
  rI = clamp(rI + (pc - p) * dt * 1.5, -.3, .3); const double da = (K.Ixx * (5 * (pc - p) + 2 * rI) / (Qb * K.S * K.b) + J.aildamp * pc * K.b / (2 * Vr)) / J.ailk; sf.ail = mv(sf.ail, clamp(da, -1, 1), J.ailrate * dt);
  // rolls around the flight path, not around the nose: the rudder keeps the air straight on
  const double lim = clamp(J.rudmax * sq(J.rudv / jsMax(ias / KT, J.rudv)), 2.5, J.rudmax) * DEG; double dr = clamp(c.yaw, -1, 1) * lim; if (air) dr += slip * (std::fabs(c.yaw) > .05 ? .4 : 1.6) - (r - p * std::tan(clamp(al, -.2, .5)) - g / Vr * std::sin(ph) * std::cos(th)) * 1.1; else dr -= r * .5; sf.rud = mv(sf.rud, clamp(dr, -lim, lim), 70 * DEG * dt);
}
Load Jet::forces(double dt, const Flow &f_) {
  const auto [u, v, w, p, q, r, rho, Vt, qb, agl] = f_; Ctl &c = ctl; auto &sf = surf; const ACType &K = pl->ac; const JetP &J = pl->jp; machN = Vt / sound(pos.y); slip += (beta - slip) * clamp(dt / .4, 0, 1); control(dt, Vt, qb, om.x, om.y, om.z, G); /* gyros measure how the plane turns, not how the gusts turn around it */
  flapPos = mv(flapPos, K.flapStops[c.flaps], K.flapRate * dt); if (onGround) gearDown = true; gearPos = clamp(gearPos + (gearDown ? dt : -dt) / J.geartime, 0, 1); dIas += ((ias - (nil(ip) ? ias : ip)) / dt - dIas) * dt * 1.2; ip = ias;
  // ground spoilers, autobrake
  const bool td = onGround && gnd >= 2 && gs > 10, spool = c.throttle < .06 || rev > 0; if (td && spool && landing && t - landing.t < 60) gspArm = true; const bool own = pl->autobrake(), rto = own && td && spool && !(landing && t - landing.t < 60); if (rto && gs > 37) gspArm = true; /* take-off broken off above 72 kt: spoilers and autobrake as after a landing */ if (c.throttle > .2 || (!onGround && airTime > 4) || gs < 8) gspArm = false; gsp = mv(gsp, gspArm ? 1 : 0, 1.6 * dt); sbPos = mv(sbPos, onGround ? 0 : c.flaps == K.nFlap - 1 && !J.sbfull ? 0 : clamp(sb, 0, 1), .8 * dt);
  abrkOn = ((gspArm && gs > 3) || (own && abrkOn && onGround && spool)) /* brakes to a full stop and holds, until thrust or the pedals switch it off; planes without a real autobrake are only slowed down to 8 m/s */ && abrk > 0 && c.brake < .3 && !(J.law > 0 && pitch > 4) /* first the nose comes down */; if (abrkOn) { const double WANT[] = {0, J.brakelo, rto ? 9 : J.brakemed}; /* MAX: all there is */ const double dec = -accB.z * -1; abP = clamp(abP + (WANT[abrk] - dec) * dt * .35, 0, .8); c.abr = abP; } else { abP = 0; c.abr = 0; }
  // engines
  if (J.chute > 0) { if (onGround && c.rev > .05 && c.throttle < .05 && gs > 15) chuteOn = true; if (!onGround || gs < 6 || c.throttle > .3) chuteOn = false; }
  const bool run = engineOn && fuel > 0, revOn = J.chute > 0 ? chuteOn : onGround && c.rev > .05 && c.throttle < .05; rev = mv(rev, revOn ? 1 : 0, (J.chute > 0 ? 1.2 : .6) * dt); const Isa atm = isa(pos.y); const double M = Vt / std::sqrt(1.4 * 287.05 * atm.T), th = std::sqrt(atm.T / 288.15), dl = atm.p / 101325, idle = onGround ? J.idle : J.idleair + J.idleapp * smooth(5, 20, flapPos);
  const bool tb = J.tdry[0] > 0 && J.nMach > 1, fj = tb || J.tr > 0; const double thr = clamp(c.throttle, 0, 1), dry = J.abgate > 0 ? jsMin(1, thr / J.abgate) : thr; if (J.T0ab > 0) { const double w = J.abgate > 0 ? (thr - J.abgate - .01) / (.99 - J.abgate) : 0; ab = mv(ab, run && n1[0] > 95 && w > 0 ? .2 + .8 * w : 0, J.abrate * dt); }
  double Tsum = 0; for (int i = 0; i < J.nEng; i++) {
    const double n = n1[i], tgt = !run ? 0 : rev > .6 && revOn && !J.chute ? lerp(22, J.revn1, c.rev) : idle + (J.n1max - idle) * std::pow(dry, .82), up = lerp(3.6, J.spool, smooth(20, 58, n)) * J.k[i]; n1[i] = clamp(n + clamp((tgt - n) * 1.3, n < 18 && run ? -2 : -13, n < 18 ? 2.2 : up) * dt, 0, 102);
    if (fj) { // military engine: thrust follows the total pressure in front of it until the turbine gets too hot, then falls (after Mattingly)
      const double t0 = atm.T / 288.15 * (1 + .2 * M * M), d0 = dl * std::pow(1 + .2 * M * M, 3.5) * (M > 1 ? 1 - .075 * std::pow(M - 1, 1.35) : 1), fn = std::pow(clamp((n1[i] - 11) / 89, 0, 1), 2.25); auto hot = [&](double tr, double k) { return t0 > tr ? jsMax(0, 1 - k * (t0 - tr) / t0) : 1; };
      const double Td = K.T0 * fn * (tb ? std::pow(dl, J.lapsen) * tabN(J.nMach, J.mach, J.tdry, M) : d0 * hot(J.trdry, J.kdry)), Ta = tb ? Td * tabN(J.nMach, J.mach, J.twet, M) : J.T0ab * d0 * hot(J.tr, J.kab), T = lerp(Td, Ta, ab); Tsum += rev > .5 && J.revk > 0 ? -T * J.revk * smooth(12, 40, gs) * (rev - .5) * 2 : T - K.T0 * J.ram * M * dl * (1 - fn); const double ff = !run ? 0 : (J.ff0 * dl * th + lerp(J.tsfc, J.tsfcab, ab) * (1 + J.tsfcm * M) * th * T / 1000) / 3600; fuel = jsMax(0, fuel - ff * dt); if (!i) this->ff = ff * 3600; continue;
    }
    const bool nw = J.tsfc > 0; /* newer files: thrust follows the corrected fan speed, cold air gives more, and the pressure */ const double f = std::pow(clamp((n1[i] / (nw ? th * std::sqrt(1 + .2 * M * M) : 1) - 11) / 87, 0, nw ? 1.15 : 1.05), 2.25), lapse = std::pow(nw ? dl : rho / 1.225, J.lapsen) * (nw ? 1 - J.thin * smooth(.32, .10, dl) : 1) /* early engines burn badly in thin air */ * (1 - J.lapse1 * M + J.lapse2 * M * M), T = K.T0 * f * lapse, ram = K.T0 * J.ram * (n < 15 ? M * 1.5 : 0); Tsum += rev > .5 ? -T * J.revk * smooth(12, 40, gs) * (rev - .5) * 2 : T - ram;
    const double ff = !run ? 0 : J.tsfc > 0 ? (J.ff0 * dl * th + J.tsfc * (1 + J.tsfcm * M) * th * T / 1000) / 3600 /* thrust times specific consumption, plus what the engine needs to turn itself */ : (J.ff0 + J.ff1 * std::pow(clamp((n1[i] - 18) / 80, 0, 1), 1.7) * std::pow(rho / 1.225, .6)) / 3600; fuel = jsMax(0, fuel - ff * dt); if (!i) this->ff = ff * 3600;
  }
  thrust = Tsum; power = std::fabs(Tsum) * 60; egt = run ? 380 + 470 * std::pow(clamp((n1[0] - 18) / 82, 0, 1), 1.2) : jsMax(30, (egt ? egt : 30) - dt * 15); propAng = std::fmod(propAng + n1[0] * J.fanrate * dt * 1.7, 6.28318);
  Load l{Tsum, 0, 0, 0, Tsum * J.thrustarm, 0};
  if (J.cgrate > 0 && J.nMach) { const double to = tabN(J.nMach, J.mach, J.cg, M); cgx = nil(cgx) ? to : mv(cgx, to, J.cgrate * dt); } // the flight engineer pumps fuel aft while the lift moves back
  // wing in strips, slats move the stall
  const double hb = 16 * jsMax(agl + J.geh, 1) / K.b, ge = hb * hb / (1 + hb * hb), fl = flapPos, dF = tabN(K.nFlap, K.flapStops, J.dcl, fl), cdF = tabN(K.nFlap, K.flapStops, J.dcd, fl), aS = tabN(K.nFlap, K.flapStops, J.astall, fl) * DEG; const int NS = 12; double CLs = 0, st0 = 0, stT = 0, wT = 0; /* the same for the outer wing, where the ailerons are */ const double sw = (J.tear > 0 ? J.tear : 1.3) * DEG, un = (J.drop > 0 ? J.drop : .5) * DEG * smooth(0, .2, torn()), us[2] = {un * wander(0), un * wander(1)}; const int nM = J.nMach; const double kd = PI * K.e * K.AR, wx = nM ? J.wx - tabN(nM, J.mach, J.acm, M) + (J.cgrate > 0 ? cgx : 0) : J.wx, aM = nM ? J.lift * tabN(nM, J.mach, J.clm, M) : 0, kM = nM ? jsMax(1 / kd, lerp(1 / kd, 1 / aM, smooth(1, 1.25, M))) : 0; // no suction at the leading edge faster than sound
  const FlexP &fx = pl->flex; double bend[2] = {}; // load of each wing, weighed with how far it bends there: flex.cpp
  for (int i = 0; i < NS; i++) {
    const double eta = (i + .5) / NS * 2 - 1, ae = std::fabs(eta), y = eta * K.b / 2, Si = K.S / NS * std::sqrt(1 - eta * eta) / .7868, z = J.wz, ui = u + q * z - r * y, wi = w + p * y, V2 = ui * ui + wi * wi; if (V2 < 1) continue; const double af = std::atan2(wi, ui), al = af + (J.inc - J.wash * ae) * DEG; const bool flp = ae < J.flapspan; const double dc = flp ? dF : 0, a = nM ? aM : J.lift * (1 + .25 * M * M);
    const double s = clamp(1 / (1 + std::exp(-(al - aS + us[eta > 0]) / sw)) + 1 / (1 + std::exp((al + 12 * DEG) / (1.3 * DEG))), 0, 1); double cl = (1 - s) * (a * al + dc + (nM ? J.vort * std::sin(al) * std::fabs(std::sin(al)) * std::cos(al) : 0) /* vortex above a delta wing */) + s * (1.0 * std::sin(2 * al) + dc * .4 * std::cos(al)); if (flp) cl = cl * (1 - J.spl * gsp) - J.sbl * sbPos; cl *= 1 + (J.gel > 0 ? J.gel : .06) * (1 - ge);
    const double cd = J.cd0 + (nM ? cl * cl * kM : cl * cl / kd) * ge + (flp ? cdF * 1.25 : 0) + s * 1.7 * sq(std::sin(af)) + (flp ? J.sbd * sbPos + J.spd * gsp : 0), qs = .5 * rho * V2 * Si, ca = std::cos(af), sa = std::sin(af); l.add(qs * (cl * sa - cd * ca), 0, qs * (-cl * ca - cd * sa), wx - s * CPS * K.c, y, z * .5); l.M -= qs * K.c * (J.cmw + (flp ? dF * J.cmf : 0)); CLs += cl * Si / K.S; st0 += s * Si / K.S; if (fx.on) bend[eta > 0] += qs * (cl * ca + cd * sa) * flexShape((std::fabs(y) - fx.x0) / (fx.x1 - fx.x0)); if (!flp) { stT += s * Si; wT += Si; }
  }
  CL = CLs; stall = st0; const double B = clamp(beta, -.5, .5);
  const double CDp = J.cdp + J.cdgear * gearPos + .5 * sq(std::sin(beta)) + (M > J.mdd ? J.mdk * std::pow(M - J.mdd, 3) : 0) + (nM ? tabN(nM, J.mach, J.wave, M) : 0) + (run ? 0 : .003); l.X -= qb * K.S * CDp * (Vt > .1 ? u / Vt : 0); l.Z -= .5 * rho * w * std::fabs(w) * J.dragz; l.Y -= qb * K.S * J.cyb * B + .5 * rho * v * std::fabs(v) * J.dragy;
  l.M += qb * K.S * K.c * J.cma * clamp(alpha, -.35, .35); l.N -= qb * K.S * K.b * J.cnb * B; l.L -= qb * K.S * K.b * (J.clb + J.clbl * CLs) * B; const double sa = wT > 0 ? stT / wT : st0; /* ailerons in torn-off flow turn little and drag a lot */ l.L += qb * K.S * K.b * J.ailk * (1 - .75 * sa) * sf.ail; if (fx.on) { const double u = qb * K.S * K.b * J.ailk * (1 - .75 * sa) * sf.ail / (2 * jsMax(fx.ail, 1)) * flexShape((fx.ail - fx.x0) / (fx.x1 - fx.x0)), m = fx.liftM * 9.80665 * fx.norm; flex.lift[0] = (bend[0] + u) / m; flex.lift[1] = (bend[1] - u) / m; } l.N -= qb * K.S * K.b * (J.adverse + .06 * J.ailk * sa) * sf.ail; l.N -= .5 * rho * r * std::fabs(r) * J.dampr; l.M -= .5 * rho * q * std::fabs(q) * J.dampq; l.N -= CNF * rho * std::fabs(w) * r * K.S * sq(K.b);
  if (nil(eps)) eps = J.epsk * CLs * (.45 + .55 * ge); eps += (J.epsk * CLs * (.45 + .55 * ge) - eps) * clamp(dt * jsMax(Vt, 5) / J.epsl, 0, 1);
  { const double x = -J.xt, ww = w - q * x, V2 = u * u + ww * ww, at = std::atan2(ww, jsMax(u, 1)) - eps - J.it * DEG + trimI + J.tau * sf.ele - (J.cana ? J.cana * clamp(alpha, -.2, .6) : 0) /* foreplanes turn into the wind */, cl = 1.2 * std::tanh(J.clt * at / 1.2), qs = .5 * rho * V2 * J.st * .95; l.add(-qs * (.009 + .06 * cl * cl), 0, -qs * cl, x, 0, -J.tz); }
  { const double x = -J.xf, z = -J.zf, vv = v + r * x - p * z, wf = .35 * w * w, V2 = u * u + vv * vv + wf, bt = std::atan2(vv, jsMax(std::sqrt(u * u + wf), 1)) + J.tauf * sf.rud, cl = 1.1 * std::tanh(J.clf * bt / 1.1), qs = .5 * rho * V2 * J.sf; l.add(-qs * .05 * cl * cl, -qs * cl, 0, x, 0, z); }
  if (J.elp) { const double k = qb * K.S * lerp(1, .5, smooth(.9, 1.4, M)) * sf.ele; l.M += k * K.c * J.elp; l.Z += k * J.elz; } if (J.chute > 0) l.X -= qb * J.chute * smooth(.2, 1, rev); aeroM = l.M - pitchPower(qb, M) * sf.ele;
  return l;
}
// ---------------------------------------------------------------- autopilot with autothrust, ILS approach and autoland
double tasOf(const Aircraft &ac, double kt) { return tasFrom(kt * KT, ac.pos.y) / KT; } double machOf(const Aircraft &ac, double kt) { return tasOf(ac, kt) * KT / sound(ac.pos.y); } double machIas(const Aircraft &ac, double M) { return casOf(M * sound(ac.pos.y), ac.pos.y) / KT; }
void Autopilot::hold(const Aircraft &ac) { if (mach) { selM = jsRound(machOf(ac, ac.ias / KT) * 100) / 100; sel = NIL; } else { sel = jsRound(ac.ias / KT); selM = NIL; } }
void Autopilot::bump(const Aircraft &ac, int dir, int step) { if (ac.pos.y > 29000 * FT) mach = ac.jet(); const double t = target(ac); if (mach) { selM = clamp((jsRound(machOf(ac, t) * 100) + dir) / 100, .40, ac.pl->jp.mmo); sel = NIL; } else { sel = clamp(jsRound(t / step) * step + dir * step, 110, ac.pl->jp.vsel); selM = NIL; } }
void AutoflightA::engage(Aircraft &ac) { on = true; nav = vnav = false; hdg = jsRound(ac.hdg); alt = jsMax(500, jsRound((ac.pos.y + clamp(ac.vs * 12, -200, 300)) / FT / 100) * 100); phi = ac.roll * DEG; gam = std::atan2(ac.vs, jsMax(ac.gs, 20)); appr = ""; lat = "HDG"; ver = "ALT"; phR = ac.om.x; gamR = 0; goal0 = lc = NIL; if (!ath) setAth(ac, true); }
void AutoflightA::setAth(Aircraft &ac, bool o) { ath = o; sel = selM = NIL; lev = 0; }
void AutoflightA::sense(const Aircraft &ac, double dt) { // as the real computers: the gyros know at once how the speed changes, the pitot tube tells over 10 s how the wind is. So gusts do not move the thrust levers (Boeing, US 3,955,071)
  known += dt; wf = ac.onGround ? ac.wind : wf + (ac.wind - wf) * clamp(dt / jsMin(known, 10), 0, 1); const double v = casOf(jsMax(-R3::tmul(ac.R, ac.vel - wf).z, 0), ac.pos.y), a = nil(spd) ? 0 : (v - spd) / dt; if (std::fabs(a) < 30) acc += (a - acc) * clamp(dt * 2, 0, 1); spd = v;
}
double AutoflightA::target(const Aircraft &ac) const {
  if (!managed()) return jsMin(jsMin(nil(sel) ? machIas(ac, selM) : sel, ac.pl->jp.vsel), machIas(ac, ac.pl->jp.mmo)); AfSpeeds s = ac.speeds(); const bool land = !appr.empty() || (nav && fms && fms->slow()); if (ac.pl->jp.law > 0 && (ac.gearDown || !appr.empty())) return s.gdot; /* no flap lever: the undercarriage tells that it is going to land */
  if (!ac.ctl.flaps && !land) { const double v = lerp(s.man, jsMin(jsMin(ac.pl->jp.vclimb, ac.pl->jp.nVmo ? ac.vmo() - 8 : 9999), machIas(ac, ac.pl->jp.mcruise)), smooth(10000, 10800, ac.pos.y / FT)); /* 250 kt up to 10,000 ft, then 300 kt, in cruise Mach .78 */ return nav && fms ? fms->speed(ac, v) : v; } return land && !ac.ctl.flaps ? jsMin(s.gdot, ac.pl->jp.gdot + 1) : s.man;
}
std::string AutoflightA::arm(Aircraft &ac, Env &env) { if (!appr.empty()) { appr = ""; lat = "HDG"; ver = "ALT"; return "ILS-Anflug aus"; } const Runway *r = fms ? fms->landing() : nullptr; if (r && hyp(r->x - ac.pos.x, r->z - ac.pos.z) > 75000) r = nullptr; if (!r) r = env.nav(ac, true).r; if (!r) return "Kein ILS in Reichweite"; appr = "ARM"; rw = r; return std::string("ILS ") + r->ap->name + " Piste " + r->name + " vorgewählt"; }
AutoflightA::Geo AutoflightA::geo(const Aircraft &ac) const { const Runway &r = *rw; double h = r.hdg * DEG, dx = r.x - ac.pos.x, dz = r.z - ac.pos.z, al = dx * std::sin(h) - dz * std::cos(h), cr = dx * std::cos(h) + dz * std::sin(h); return {al, cr, ac.pos.y - ac.K().hgt - r.elev - jsMax(al + 290, 0) * std::tan(3 * DEG), wrapPi((r.hdg - ac.trk) * DEG)}; }
void AutoflightA::tick(Aircraft &ac, double dt) {
  sense(ac, dt); if (!on || ver != "FLARE") closing = false;
  { const double ft = ac.pos.y / FT; const bool m = ft > (mach ? 28000 : 29000); if (m != mach) { if (m && !nil(sel)) { selM = clamp(jsRound(machOf(ac, sel) * 100) / 100, .4, ac.pl->jp.mmo); sel = NIL; } else if (!m && !nil(selM)) { sel = clamp(jsRound(machIas(ac, selM)), 110, ac.pl->jp.vsel); selM = NIL; } mach = m; } }
  if (ac.protA && !ac.pl->small() && !ac.pl->dials() && !ac.onGround && ac.agl > 30 && ac.alpha > ac.aMax() - 1.6 * DEG) ac.floor = true; if (ac.floor) { ac.ctl.throttle = jsMin(1, ac.ctl.throttle + dt * .8); ath = true; if (ac.ias > (ac.speeds().vls + 8) * KT) ac.floor = false; }
  else if (ath && ac.engineOn) { const JetP &J = ac.pl->jp; const bool land = on && ver == "FLARE", rt = land && (closing || ac.agl < (J.retard > 0 ? J.retard : 9)), war = J.law > 0; double &th = ac.ctl.throttle;
    closing = rt; /* once they close they go on closing, also when a gust lifts the plane again */ if (rt || ac.onGround) { if (ac.landing || rt) { th = jsMax(0, th - (ac.onGround ? .25 : clamp(th / 6 + .027 + .027 * clamp((ac.ias / KT - target(ac)) / 8.5, -1, 1), .04, .08)) * dt); /* 2 to 3.5 degrees a second, faster when the plane is fast (Boeing, US 6,186,447) */ if (ac.onGround && th <= 0) ath = false; } lev = 0; }
    else { const double top = war || ac.ctl.flaps ? 1 : lerp(.9, 1, smooth(8000, 24000, ac.pos.y / FT)) /* climb thrust */, rat = ac.ias / jsMax(ac.tas, 30), slow = (ac.speeds().vls - 2) * KT - ac.ias; double go, most = war ? .3 : .05; // levers travel 45 degrees: .05 are 2 degrees a second, the servo could do 13 (Boeing, US 4,912,642)
      if (on && thr) go = clamp(((thr > 0 ? top : 0) - th) * 1.2, -most, most);
      else { // the change of speed that is wanted, at most 1 knot a second, and what the path needs on top: when the nose goes up the thrust comes along, before speed is lost
        const double e = target(ac) * KT - spd, want = clamp(e / 10, -KT * (war ? 4 : 1), KT * (war ? 4 : 1)), pw = on && !land ? 9.81 * rat * (gam - std::atan2(ac.vs, jsMax(ac.tas, 40))) : 0, path = pw * (1 - smooth(1, 5, pw > 0 ? -e : e)) /* too fast: what is too much pays for the climb */; go = (want + path - acc) * .08; if (slow > 0 && !war) { go = jsMax(go, slow * .02); most = .08; } /* close to the stall every gust counts */ if (land) go = jsMin(go, 0); /* no more thrust in the flare */ go = clamp(go, -most, most); if (th > top && slow <= 0) go = jsMin(go, -.02); else if (slow <= 0) go = jsMin(go, (top - th) * 2); }
      lev = mv(lev, go, (war ? .6 : .05) * dt); th = clamp(th + lev * dt, 0, 1); if ((th <= 0 && lev < 0) || (th >= 1 && lev > 0)) lev = 0;
      if (J.abhi > 0) if (const double M = ac.tas / sound(ac.pos.y); M < J.ablo || M > J.abhi - (ac.ab > .02 ? 0 : .08)) { if (th > J.abgate) th = jsMax(J.abgate, th - .15 * dt); } /* reheat only to get through the speed of sound */ } } else lev = 0;
  tot += (ac.vs + ac.tas * acc * ac.tas / jsMax(ac.ias, 30) / 9.81 - tot) * clamp(dt * .7, 0, 1); fd = false; if (!on) { thr = 0; ac.apc.on = false; if (nav && fms && !ac.onGround && ac.agl > 10 && ac.crashed.empty()) { const double y = ac.ctl.yaw; step(ac, dt); ac.ctl.yaw = y; on = ac.apc.on = false; fd = true; } return; } step(ac, dt); // by hand along the route: only the bars of the flight director move
}
void AutoflightA::step(Aircraft &ac, double dt) {
  const double Vg = jsMax(ac.gs, 40); Ctl &c = ac.ctl; double ph, vsT, k = .55; Geo g{}; const bool hg = rw; if (hg) g = geo(ac);
  if (!appr.empty() && hg) { if (appr == "ARM" && std::fabs(g.cr) < jsMax(140, std::fabs(std::sin(g.te)) * 2600) && g.al > 1500 && std::fabs(g.te) < 100 * DEG) appr = "LOC"; if (appr == "LOC" && std::fabs(g.cr) < 400 && g.he > -12) appr = "GS"; }
  const bool trk = appr == "LOC" || appr == "GS"; what = ""; thr = 0;
  if (ac.onGround && ac.landing) { // roll out on the centre line
    lat = "ROLL OUT"; ver = ""; const double e = clamp(hg ? g.cr * .012 + 0 : 0, -.08, .08) + (hg ? wrapPi((rw->hdg - ac.hdg) * DEG) : 0); c.yaw = clamp(e * 7 - ac.om.z * 5, -1, 1); ac.apc = {true, 0, 0, .55, clamp(-ac.pitch * DEG * .32, -1.7 * DEG, 1 * DEG)}; if (ac.gs < 16) { on = false; ac.apc.on = false; c.yaw = 0; } return; }
  if (ac.onGround) { on = false; ac.apc.on = false; return; }
  if (trk) { const double off = clamp(g.cr * .00065 * clamp(9000 / jsMax(g.al + 2500, 2500), .5, 1.8), -35 * DEG, 35 * DEG), out = ac.pl->jp.law > 0 ? 0 : 3 * 9.81 * std::tan(ac.roll * DEG) / Vg; /* how far it still turns while it rolls out (Fms::steer): without this it swung wider and wider in rough air close to the runway */ ph = clamp((g.te + off - out) * 2.3 * Vg / 72, -25 * DEG, 25 * DEG); lat = "LOC"; c.yaw = 0; if (ac.agl < 60) ph = clamp(ph, -6 * DEG, 6 * DEG); }
  else if (nav && fms && fms->steer(ac, (ac.pl->jp.law > 0 ? 45 : 25) * DEG, ph)) { c.yaw = 0; lat = "NAV"; }
  else { if (nav) { nav = false; lost = true; hdg = jsRound(ac.hdg); } c.yaw = 0; const double e = wrapPi((hdg - ac.hdg) * DEG); const double bk = (ac.pl->jp.law > 0 ? 50 : 25) * DEG; ph = clamp(e * 1.15 * (bk > .5 ? jsMax(1, Vg / 150) : 1), -bk, bk); lat = "HDG"; }
  if (appr == "GS") { vsT = -std::tan(3 * DEG) * ac.gs - clamp(g.he * .13, -4, 3.5); k = .8; ver = "G/S"; const double fh = ac.pl->jp.flare; if (ac.agl < fh) { ver = "FLARE"; vsT = -((ac.pl->jp.yoke ? .7 : .55) + jsMax(ac.agl, 0) * (.185 * 17 / fh)); k = 1.25; const double dc = wrapPi((rw->hdg - ac.hdg) * DEG); if (ac.agl < 7) { c.yaw = clamp(dc * 3.2, -.8, .8); ph = clamp(ac.beta * -.2, -3 * DEG, 3 * DEG); } } }
  else { double goal = alt, path = NIL; if (vnav && fms && !fms->height(ac, alt, goal, path, what)) { goal = alt; path = NIL; what = ""; } const double e = goal * FT - ac.pos.y; const double vs0 = ac.pl->jp.vs, U = nil(up) ? vs0 > 0 ? vs0 : 12.5 : up * FT / 60, D = nil(dn) ? vs0 > 0 ? vs0 : 11 : jsMin(dn * FT / 60, jsMax(11, 3 + jsMin(ac.pl->jp.vsel, machIas(ac, ac.pl->jp.mmo)) - spd / KT)); /* steeper than usual only while the speed allows it */ const double soft = sgn(e) * (ac.pl->small() ? std::fabs(e) * .09 : jsMin(std::fabs(e) * .09, std::sqrt(1.1 * std::fabs(e)))); /* an airliner levels off gently */ vsT = clamp(soft, -D, U); if (!nil(path)) { const double fast = clamp((spd / KT - target(ac) - 12) / 12, 0, 1); /* too fast on the way down: the speed comes first */ vsT = e < 0 ? jsMax(jsMax(lerp(path, jsMax(path, -4.), fast), -25.), jsMin(soft, 0)) : vsT; } if (goal != goal0) { const double d = std::fabs(e); goal0 = goal; lc = ac.pl->small() || ac.pl->jp.law > 0 || vnav || d < 12 ? NIL : ac.pl->jp.yoke ? jsMax(d / 120, 500 * FT / 60) : d < 1200 * FT ? 1000 * FT / 60 : NIL; } /* a small change of height needs no climb thrust: Boeing takes two minutes for it, Airbus 1,000 ft/min below 1,200 ft */
    const double vls = ac.speeds().vls, tg = target(ac), kt = spd / KT, lo = kt - jsMax(vls, tg - 12), least = ac.pl->small() ? -1. : -5 * clamp((vls + 4 - kt) / 9, 0, 1); /* an airliner that is too slow climbs less, but goes down only close to its lowest speed */
    if (vsT > 0) vsT = jsMin(vsT, clamp((3 + lo * .7) * jsMax(1, U / 12.5), least, U)); // a rate chosen by the pilot: the autothrust holds the speed, the climb becomes flatter when it cannot
    if (const bool up_ = e > 0; !ac.pl->small() && ath && ac.engineOn && std::fabs(e) > 12 && nil(path) && nil(up_ ? up : dn)) { if (!nil(lc) && (up_ ? c.throttle > .88 && kt < tg - 3 : c.throttle < .02 && kt > tg + 3)) lc = NIL; /* not enough thrust or drag for it */ if (!nil(lc)) vsT = clamp(vsT, -lc, lc); else { // as in reality: thrust for climb or idle, the pitch holds the speed. Faster or slower: part of the energy goes into the speed
      const double a = clamp((tg - kt) * KT * .09, -.55, .55) * ac.tas / jsMax(ac.ias, 30), v = tot - ac.tas * a / 9.81; double w = up_ ? clamp(v, jsMax(least, jsMin(tot * .3, 5)), 25) : clamp(v, -25, -2.5); if (up_ && least < 0) w = jsMax(jsMin(v, w), least); if (std::fabs(w) < std::fabs(soft) || w * e < 0) { thr = up_ ? kt > tg + 4 && v > 25 ? 0 : 1 : kt < tg - 4 && v < -25 ? 0 : -1; /* more thrust or drag than the steepest path can use: the autothrust takes the speed again */ vsT = w; } }
    } ver = std::fabs(e) < 12 ? "ALT" : e > 0 ? "CLB" : "DES"; }
  const bool war = ac.pl->jp.law > 0 && !trk, fl = ver == "FLARE"; const double pm = (war ? 15 : 3) * DEG, pa = (war ? 30 : 2) * DEG, ep = ph - phi; // bank: 3 degrees a second as in airliners (Honeywell, US 5,023,796), beginning and ending softly
  phR = mv(phR, clamp(sgn(ep) * jsMin(std::fabs(ep) * 1.5, std::sqrt(1.4 * pa * std::fabs(ep))), -pm, pm), pa * 1.5 * dt); phi += phR * dt;
  const double gt = std::atan2(vsT, jsMax(ac.tas, 40)), gm = fl ? 3 * DEG : ac.pl->small() || trk ? 1.1 * DEG : war ? 3.3 * DEG : jsMin(1.1 * DEG, lerp(.8, 1.4, smooth(10, 25, std::fabs(spd / KT - target(ac)))) / jsMax(ac.tas, 40)) /* .08 g: nobody spills the coffee. More only when the speed is far off */; if (fl) { gamR = 0; gam = mv(gam, gt, gm * dt); } else { gamR = mv(gamR, clamp((gt - gam) * 1.5, -gm, gm), gm * 1.5 * dt); gam += gamR * dt; }
  ac.apc = {true, phi, gam, k, NIL}; ac.apc.p = phR; if ((ac.pl->jp.yoke || ac.pl->jp.law > 0) && ver == "FLARE") { ac.apc.k = 1.5; ac.apc.push = lerp(.06, .15, smooth(3, 12, ac.agl)); } // a heavy plane is not pushed onto the runway when a gust carries it, but higher up it has to come down again: with .05 g everywhere it floated to the end of the runway
}
