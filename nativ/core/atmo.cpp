#include "atmo.h"
namespace Atmo { // atmosphere on the CPU, for the light colours
static const double RE = 6371e3, R2 = 6471e3 * 6471e3; static const V3 bR{5.8e-6, 13.5e-6, 33.1e-6}, bO{.65e-6, 1.88e-6, .085e-6};
static V3 dens(double h, double HM) { h = jsMax(h, 0); return {std::exp(-h / 8000), std::exp(-h / HM), jsMax(0, 1 - std::fabs(h - 25e3) / 15e3)}; }
static V3 ext(const V3 &d, double bM) { V3 o; for (int i = 0; i < 3; i++) o[i] = bR[i] * d.x + bM * 1.1 * d.y + bO[i] * d.z; return o; }
V3 trans(double h, double mu, double bM, double HM) {
  double R = RE + h, hmin = mu < 0 ? R * std::sqrt(1 - mu * mu) - RE : h, vis = smooth(-6000, 1500, hmin); if (vis <= 0) return {}; double L = -R * mu + std::sqrt(jsMax(R * R * (mu * mu - 1) + R2, 0)), p = 0; V3 od;
  for (int i = 1; i <= 16; i++) { double t = L * sq(i / 16.), dt = t - p, tm = (t + p) / 2; p = t; od += ext(dens(std::sqrt(R * R + tm * tm + 2 * R * tm * mu) - RE, HM), bM) * dt; } return {std::exp(-od.x) * vis, std::exp(-od.y) * vis, std::exp(-od.z) * vis};
}
V3 sky(const V3 &d, const V3 &s, double h0, double bM, double HM) {
  double R = RE + h0, mu = jsMax(d.y, .01), L = -R * mu + std::sqrt(R * R * (mu * mu - 1) + R2), c = V::dot(d, s), pR = .0596831 * (1 + c * c), g = .78, pM = .1193662 * (1 - g * g) * (1 + c * c) / ((2 + g * g) * std::pow(1 + g * g - 2 * g * c, 1.5)), p = 0; V3 sum, T{1, 1, 1};
  for (int i = 1; i <= 14; i++) { double t = L * sq(i / 14.), dt = t - p, tm = (t + p) / 2; p = t; double h = std::sqrt(R * R + tm * tm + 2 * R * tm * mu) - RE, sm = (R * s.y + tm * c) / (RE + h); V3 de = dens(h, HM), ex = ext(de, bM), ts = trans(jsMax(h, 1), sm, bM, HM), t2 = trans(jsMax(h, 8000), jsMax(sm, .02), bM, HM); double k2 = smooth(-.12, .12, sm) * .35;
    for (int k = 0; k < 3; k++) { double sR = bR[k] * de.x, sM = bM * de.y, S = ts[k] * (sR * pR + sM * pM) + (ts[k] * .75 + t2[k] * k2) * (sR + sM * .8) * .062, e = std::exp(-ex[k] * dt); sum[k] += T[k] * (S - S * e) / jsMax(ex[k], 1e-9); T[k] *= e; } }
  return sum * 20;
}
}
