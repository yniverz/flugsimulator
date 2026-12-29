#include "flex.h"
#include "plane.h"
#include <algorithm>
FlexTest flexTest; static const double G0 = 9.80665;
// A tapered cantilever: the curvature is that of the root at both ends and half as much again in the middle, so most of the way is made by the outer half
double flexShape(double s) { return s <= 0 ? 0 : s * s * (.75 + s * (.5 - .25 * s)); } double flexSlope(double s) { return s <= 0 ? 0 : s * (1.5 + s * (1.5 - s)); }
static double shorter(double s) { return s * s * s * (.75 + s * (1.125 + s * (-.15 + s * (-.5 + s * (1 / 7.))))); } // half of the integral of slope squared, times two
void flexLoad(FlexP &f, const std::vector<Stmt> &sec, double span, double twist, double fuel0) {
  constexpr double S12 = 1 / 12.;
  f = {}; for (auto &s : sec) {
    if (s.k == "wing") { f.on = true; f.x0 = s.n(0); f.x1 = jsMax(s.n(1), f.x0 + .1); f.y0 = s.n(2); f.ys = s.n(3); f.z1 = s.n(4, 1e9); f.ail = .8 * f.x1; } else if (s.k == "sweep") { f.sweep = s.n(0); f.e0 = s.n(1); f.es = s.n(2); } else if (s.k == "lift") { f.lift = s.n(0); f.liftM = jsMax(s.n(1), 1); } else if (s.k == "own") f.own = s.n(0);
    else if (s.k == "fuel") { f.fuel = s.n(0); f.fuelM = s.n(1); f.tanks = s.n(2, 1e9); } else if (s.k == "rest") { f.rest = s.n(0); } else if (s.k == "swing") { f.hz = clamp(s.n(0), .05, 20); f.damp = clamp(s.n(1, .03), 0, 2); f.air = clamp(s.n(2, .1), 0, 2); } else if (s.k == "ailerons") f.ail = s.n(0);
    else if (s.k == "engine" && s.a.size() > 5) { FlexP::Hang h; h.p = {s.n(0), s.n(1), s.n(2)}; h.nod = s.n(3); h.hz = clamp(s.n(4), .1, 20); h.parts.assign(s.a.begin() + 5, s.a.end()); if (f.hang.size() < 4) f.hang.push_back(h); } else if (s.k == "still") f.still.insert(f.still.end(), s.a.begin(), s.a.end());
  }
  f.restKg = jsMin(fuel0, f.tanks) / 2; double a = 0, m = 0; auto Si = [](double e) { return S12 * std::sqrt(1 - e * e) / .7868; }; for (int k = 0; k < 2; k++) for (int i = 0; i < 6; i++) { const double e = (i + .5) / 6; if (!k) m += Si(e) * e * 2; else a += Si(e) * (1 + twist * (m - e)) * flexShape((e * span / 2 - f.x0) / (f.x1 - f.x0)); } f.norm = a; if (!(f.norm > 1e-6)) f.on = false; // the strips of Jet::forces: lift of one wing times shape in level flight, less at the tip by the twist of the wing
}
double flexFuel(const Aircraft &ac, int side) { const double t = ac.flex.tank[side]; return t == t ? t : jsMin(ac.fuel, ac.pl->flex.tanks) / 2; } // the tanks in the wings are filled first and emptied last
static double hangs(const Aircraft &ac, const FlexP &f, int s, double n) { return (f.own + f.fuel * flexFuel(ac, s) / 1000) * n; }
static void shown(Aircraft &ac) { // tip against the shape in the file
  const FlexP &f = ac.pl->flex; FlexS &x = ac.flex; for (int s = 0; s < 2; s++) x.up[s] = flexTest.off ? 0 : !nil(flexTest.bend) ? flexTest.bend : clamp(x.q[s] + f.own + f.fuel * f.restKg / 1000 + f.rest, -.2 * f.x1, .35 * f.x1);
}
static bool held(Aircraft &ac) { if (nil(flexTest.nz)) return false; const FlexP &f = ac.pl->flex; FlexS &x = ac.flex; for (int s = 0; s < 2; s++) { x.v[s] = 0; x.q[s] = f.lift * flexTest.nz * ac.mass() / f.liftM - hangs(ac, f, s, flexTest.nz); } shown(ac); return true; }
static void swing(Aircraft &ac, double dt, double air, double roll) { // two damped springs, one per wing, pulled by lift[] and the weight that hangs on the wing; the engines on theirs
  const FlexP &f = ac.pl->flex; FlexS &x = ac.flex; const double T = ac.jet() && ac.pl->jp.nEng > 0 ? clamp(ac.thrust / (ac.pl->jp.nEng * ac.K().T0), -1, 1) : 0;
  for (int s = 0; s < 2; s++) {
    const int sg = s ? 1 : -1; const double n = x.n - sg * roll * .7 * f.x1 / G0, goal = f.lift * x.lift[s] - hangs(ac, f, s, n), w = 2 * PI * f.hz / std::sqrt(1 + f.fuelM * flexFuel(ac, s) / 1000), z = f.damp + f.air * air / 100, a = w * w * (goal - x.q[s]) - 2 * z * w * x.v[s];
    x.v[s] = clamp(x.v[s] + a * dt, -60, 60); x.q[s] = clamp(x.q[s] + x.v[s] * dt, -.4 * f.x1, .6 * f.x1);
    for (size_t i = 0; i < f.hang.size(); i++) { const auto &h = f.hang[i]; const double ne = x.n - sg * roll * h.p.x / G0 + flexShape((h.p.x - f.x0) / (f.x1 - f.x0)) * a / G0, to = h.nod * (T - (clamp(ne, -3, 6) - 1)), w1 = 2 * PI * h.hz; x.nodV[i][s] += (w1 * w1 * (to - x.nod[i][s]) - .24 * w1 * x.nodV[i][s]) * dt; x.nod[i][s] = clamp(x.nod[i][s] + x.nodV[i][s] * dt, -4 * h.nod, 4 * h.nod); }
  } shown(ac);
}
static void settle(Aircraft &ac) { const FlexP &f = ac.pl->flex; FlexS &x = ac.flex; for (int s = 0; s < 2; s++) { x.q[s] = f.lift * x.lift[s] - hangs(ac, f, s, x.n); x.v[s] = 0; } x.set = true; x.p = 0; x.vel = ac.vel; shown(ac); }
void flexSettle(Aircraft &ac, double nz) { if (!ac.pl->flex.on) return; FlexS &x = ac.flex; x.n = 1; x.lift[0] = x.lift[1] = nz * ac.mass() / ac.pl->flex.liftM; settle(ac); held(ac); }
static double rough(double way, int side) { return (std::sin(way / 1.3 + side) + std::sin(way / 2.9 + 1 + side * .6) + std::sin(way / 6.7 + 2)) / 3; } // the joints and waves of a paved surface, which the physics takes as flat
void flexStep(Aircraft &ac, double dt, double rho, double roll) {
  const FlexP &f = ac.pl->flex; if (!f.on || held(ac)) return; FlexS &x = ac.flex; x.way += ac.gs * dt; if (!x.set || ac.t < 1) { x.n = 1; settle(ac); return; } /* at the start of a flight the plane sinks onto its wheels: that is no landing */ const double g = ac.onGround ? .05 * smooth(1, 14, ac.gs) : .22 * ac.buffet; const double l0 = x.lift[0], l1 = x.lift[1]; x.n = ac.G + g * rough(x.way, 0); x.lift[1] += ac.onGround ? 0 : .5 * g * (rough(x.way, 1) - rough(x.way, 0)); swing(ac, dt, rho * ac.tas, roll); x.lift[0] = l0; x.lift[1] = l1;
}
void flexFollow(Aircraft &ac, double dt) {
  const FlexP &f = ac.pl->flex; if (!f.on || ac.hidden || held(ac)) return; FlexS &x = ac.flex; if (!x.set || dt <= 0) { flexSettle(ac, ac.onGround ? 0 : 1); return; } const Mat3 R = Q::mat(ac.q); const V3 a = (ac.vel - x.vel) * (1 / dt); x.vel = ac.vel; if (V::len(a) > 60) return; // put somewhere else
  const double n = clamp(a.x * R[1] + (a.y + G0) * R[4] + a.z * R[7], -5, 25) / G0; x.n += (n - x.n) * clamp(dt * 4, 0, 1); x.way += ac.gs * dt; const double l = ac.onGround ? .5 * smooth(20, 80, ac.gs) * (1 - ac.gsp) : x.n; for (double &q : x.lift) q = l * ac.mass() / f.liftM; for (double left = jsMin(dt, .1); left > 1e-9;) { const double h = jsMin(left, 1 / 120.); left -= h; swing(ac, h, 80, 0); }
}
static void bent(const FlexP &f, const double *up, const V3 &p, double &w, double &t, double &c) { const double k = 1 / (f.x1 - f.x0), s = (std::fabs(p.x) - f.x0) * k, q = up[p.x > 0]; w = q * flexShape(s); t = q * flexSlope(s) * k; c = s <= 0 ? 0 : f.ys * w + .5 * q * q * k * shorter(s); }
V3 flexPoint(const FlexP &f, const double *up, const V3 &p) {
  if (!f.on || p.z > f.z1 || std::fabs(p.x) <= f.x0) return p; double w, t, c; bent(f, up, p, w, t, c); const double ax = std::fabs(p.x), yc = p.y - f.y0 - f.ys * ax, zc = p.z - f.e0 - f.es * ax, tz = t * f.sweep; return {p.x - sgn(p.x) * (t * yc + c), p.y + w + tz * zc, p.z - tz * yc};
}
static bool named(const std::vector<std::string> &l, const std::string &part, int *side = nullptr) { for (auto &n : l) { const size_t k = n.find('%'); if (k == std::string::npos ? n == part : n.size() == part.size() && !part.compare(0, k, n, 0, k) && !part.compare(k + 1, std::string::npos, n, k + 1, std::string::npos) && (part[k] == 'L' || part[k] == 'R')) { if (side) *side = k != std::string::npos && part[k] == 'R'; return true; } } return false; }
bool flexStill(const FlexP &f, const std::string &part) { return named(f.still, part); }
bool flexHang(const FlexP &f, const FlexS &x, const std::string &part, Mat4 &m) {
  for (size_t i = 0; i < f.hang.size(); i++) { int s = 0; if (!named(f.hang[i].parts, part, &s)) continue; if (x.up[s] == 0 && x.nod[i][s] == 0) return true; V3 p = f.hang[i].p; if (!s) p.x = -p.x; double w, t, c; bent(f, x.up, p, w, t, c); const V3 to = flexPoint(f, x.up, p); m = M4::mul(M4::trans(to), M4::mul(M4::rot({0, 0, 1}, std::atan(t) * (s ? 1 : -1)), M4::mul(M4::rot({1, 0, 0}, -std::atan(t * f.sweep) + (flexTest.off || !nil(flexTest.bend) || !nil(flexTest.nz) ? 0 : x.nod[i][s] * DEG)), M4::trans(p * -1.)))); return true; }
  return false;
}
void flexUni(const FlexP &f, const double *up, float *o) { const double v[16] = {f.x0, 1 / (f.x1 - f.x0), up[0], up[1], f.y0, f.ys, f.e0, f.es, f.sweep, f.z1, 1, 0, 0, 0, 0, 0}; for (int i = 0; i < 16; i++) o[i] = float(v[i]); }
