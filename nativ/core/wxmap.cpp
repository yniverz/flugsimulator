#include "wxmap.h"
#include "inflate.h"
#include <algorithm>
#include <cstring>
static constexpr size_t HEAD = 12 + 8 * 4; // version, cells, planes, levels, length of the text (2 bytes each, one spare); x0, z0, cell, latitude, declination, noon, speed and direction of the drift
double WxMap::bil(const std::vector<float> &d, int k, int n, double u, double w) const { // u, w: in cells, the values stand in their middle
  u = clamp(u - .5, 0, n - 1.001); w = clamp(w - .5, 0, n - 1.001); const int i = int(u), j = int(w); const double a = u - i, b = w - j; const float *p = &d[size_t(k * n * n + j * n + i)]; return lerp(lerp(p[0], p[1], a), lerp(p[n], p[n + 1], a), b);
}
// share of the sky that is really covered -> value for the noise. Counted with cloudAt() over 100 x 100 km: columns with an optical depth above 1, base 1150 m, top 2700 m
static double coverOf(double f) { static const double F[] = {.002, .007, .022, .057, .139, .266, .446, .639, .803, .917, .972, .993, 1}; if (f < .004) return 0; int i = 0; while (i < 11 && f > F[i + 1]) i++; return i > 10 ? lerp(.90, 1, clamp((f - .993) / .007, 0, 1)) : .35 + .05 * (i + (f - F[i]) / (F[i + 1] - F[i])); }
bool WxMap::read(const std::string &m) {
  if (m.size() < 3) return false; const bool jump = m[0] & 1; const std::string d = inflate(m.substr(1), 1 << 20); if (d.size() < HEAD) return false; uint16_t h[6]; float f[8]; memcpy(h, d.data(), 12); memcpy(f, d.data() + 12, 32); const size_t nl_ = h[3], tl = h[4], cells = size_t(N) * N, wc = size_t(NW) * NW;
  if (h[0] != 1 || h[1] != N || h[2] != NC || nl_ < 1 || nl_ > size_t(NL) || d.size() != HEAD + nl_ * 4 + tl + cells * NC + wc * (nl_ * 4 + 1)) return false; for (float x : f) if (!(std::fabs(x) < 1e7f)) return false; if (f[2] < 100 || f[2] > 20000) return false;
  float lv[NL]; memcpy(lv, d.data() + HEAD, nl_ * 4); for (size_t i = 0; i < nl_; i++) if (!(lv[i] >= 0 && lv[i] < 30000)) return false; const WxMap was = std::move(*this); *this = {}; n = was.n + 1; on = true; x0 = f[0]; z0 = f[1]; cell = f[2]; lat = clamp(f[3], -89, 89); dec = clamp(f[4], -24, 24); noon = f[5]; drift.speed = clamp(f[6], 0, 100); drift.dir = f[7]; info = d.substr(HEAD + nl_ * 4, tl); nl = int(nl_); for (int i = 0; i < nl; i++) lh[i] = lv[i];
  const auto *p = (const unsigned char *)d.data() + HEAD + nl_ * 4 + tl; to.resize(cells * NC); for (int k = 0; k < NC; k++) for (size_t i = 0; i < cells; i++) { const double q = *p++ / 255.; to[size_t(k) * cells + i] = float(k == 0 || k == 3 ? coverOf(q) : k == 1 || k == 2 || k == 4 || k == 5 ? q * q * 13000 : k == 9 ? std::log(1e-6) + q * std::log(3e4) : q); }
  w10.resize(wc * (nl_ * 2 + 1)); for (size_t i = 0; i < wc * nl_ * 2; i++, p += 2) w10[i] = float(int16_t(p[0] | p[1] << 8)) / 20; for (size_t i = 0; i < wc; i++) w10[wc * nl_ * 2 + i] = float(*p++) / 4;
  if (!was.on || jump) { now = to; fade = 1; } else { from.resize(to.size()); for (int k = 0; k < NC; k++) for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) from[size_t(k * N * N + j * N + i)] = float(was.bil(was.now, k, N, (x0 + (i + .5) * cell - was.x0) / was.cell, (z0 + (j + .5) * cell - was.z0) / was.cell)); now = from; fade = 0; } // the new weather comes in slowly
  fresh = true; return true;
}
void WxMap::tick(double dt) { if (!on || fade >= 1) return; fade = jsMin(fade + dt / 40, 1); const float k = float(smooth(0, 1, fade)); for (size_t i = 0; i < now.size(); i++) now[i] = from[i] + (to[i] - from[i]) * k; if (fade >= 1) from.clear(); fresh = true; }
WxCell WxMap::at(double x, double z) const {
  WxCell c; if (!on) return c; const double u = (x - x0) / cell, w = (z - z0) / cell; auto g = [&](int k) { return bil(now, k, N, u, w); }; c.cover = g(0); c.base = g(1); c.top = jsMax(g(2), c.base + 100); c.cover2 = g(3); c.base2 = jsMax(g(4), c.top); c.top2 = jsMax(g(5), c.base2 + 100); c.cirrus = g(6); c.rain = g(7); c.storm = g(8); c.haze = std::exp(g(9)); c.wet = g(10); return c;
}
void WxMap::wind(double x, double z, double ground, Weather &o) const {
  if (!on) return; const double s = cell * N / NW, u = (x - x0) / s, w = (z - z0) / s; o.nl = nl; double last = -100; for (int l = 0; l < nl; l++) { o.lh[l] = last = jsMax(l ? lh[l] - ground : lh[0], last + 100); o.lv[l] = {bil(w10, l * 2, NW, u, w), 0, bil(w10, l * 2 + 1, NW, u, w)}; } // the lowest one is 10 m above the ground, the others above the sea
  const V3 g = o.lv[0]; const double v = hyp(g.x, g.z); o.speed = v / KT / .55; /* speed is meant 300 m up, on the ground it is 55 % of it */ o.dir = wrap360(std::atan2(-g.x, g.z) / DEG); o.turb = clamp((bil(w10, nl * 2, NW, u, w) - v * 1.35) / 12, .03, 1);
}
void WxMap::picture(std::vector<float> &o) const {
  o.resize(size_t(N) * N * 16); for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { float *a = &o[size_t(j * N * 2 + i) * 4], *b = a + N * 4; a[0] = v(0, i, j); a[1] = v(1, i, j); a[2] = std::max(v(2, i, j), a[1] + 100); a[3] = std::min(v(8, i, j) + .55f * v(7, i, j), 1.f); b[0] = v(3, i, j); b[1] = std::max(v(4, i, j), a[2]); b[2] = std::max(v(5, i, j), b[1] + 100); b[3] = v(6, i, j); }
  // lowest base and highest top of the cells up to two away, for the low clouds and the ones above: a ray that is outside of both can go on by one cell without looking. Where the cover is 0 in all of them there is nothing, in the others also the heights of cells without clouds count, because the shader interpolates
  static constexpr float NONE = 30000; std::vector<float> t(size_t(N) * N * 6), s(t.size()); for (int i = 0; i < N * N; i++) for (int m = 0; m < 2; m++) { const float *a = &o[size_t((i / N) * N * 2 + i % N + m * N) * 4]; float *q = &t[size_t(i) * 6 + m * 3]; q[0] = a[1]; q[1] = a[2]; q[2] = a[0]; }
  for (int pass = 0; pass < 2; pass++) { for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { float *q = &s[size_t(j * N + i) * 6]; for (int m = 0; m < 6; m++) q[m] = m % 3 ? 0 : NONE; for (int k = -2; k <= 2; k++) { const int x = std::clamp(pass ? i : i + k, 0, N - 1), y = std::clamp(pass ? j + k : j, 0, N - 1); const float *a = &t[size_t(y * N + x) * 6]; for (int m = 0; m < 6; m++) q[m] = m % 3 ? std::max(q[m], a[m]) : std::min(q[m], a[m]); } } t.swap(s); }
  for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { float *a = &o[size_t((N + j) * N * 2 + i) * 4]; const float *q = &t[size_t(j * N + i) * 6]; for (int m = 0; m < 2; m++) { const bool any = q[m * 3 + 2] >= .01f; a[m * 2] = any ? q[m * 3] : NONE; a[m * 2 + 1] = any ? q[m * 3 + 1] : NONE; } }
}
void WxMap::range(double x, double z, double r, double &lo, double &hi, bool &any) const {
  lo = 1e9; hi = 0; any = false; for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) if (hyp(x0 + (i + .5) * cell - x, z0 + (j + .5) * cell - z) < r) { if (v(0, i, j) > .01f) { any = true; lo = jsMin(lo, v(1, i, j)); hi = jsMax(hi, jsMax(v(2, i, j), v(1, i, j) + 100)); } if (v(3, i, j) > .01f) { any = true; const double b = jsMax(v(4, i, j), v(2, i, j)); lo = jsMin(lo, b); hi = jsMax(hi, jsMax(v(5, i, j), b + 100)); } } if (!any) { lo = 1000; hi = 2000; }
}
V3 WxMap::cellOf(double x, double z, double r, double pick, int &count) const {
  count = 0; if (!on) return {}; for (int pass = 0, k = 0, want = 0; pass < 2; pass++) { for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { const V3 p{x0 + (i + .5) * cell, 0, z0 + (j + .5) * cell}; if (v(8, i, j) < .4f || hyp(p.x - x, p.z - z) > r) continue; if (!pass) count++; else if (k++ == want) return p; } if (!count) return {}; want = std::min(int(pick * count), count - 1); } return {};
}
