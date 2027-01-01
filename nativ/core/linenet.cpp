#include "linenet.h"
#include "platform.h"
#include <algorithm>
#include <cstring>
#include <unordered_map>
namespace {
using P = LineNet::P; using Chain = LineNet::Chain;
double len(P a, P b) { return hyp(b.x - a.x, b.z - a.z); }
uint64_t spot(double x, double z) { return uint64_t(uint32_t(int(jsRound(x * 8)))) << 32 | uint32_t(int(jsRound(z * 8))); } // points of the map lie on a grid of 1/8 m
// what is painted later lies on top: areas, then from the track through the forest up to the motorway, railways, taxiways
int rankOf(int c) { static const int R[] = {12, 11, 10, 9, 8, 7, 5, 4, 6, 13, 0, 15, 14}; return c < 13 ? R[c] : c == L_HOLD ? 16 : c == L_APRON ? 2 : 1; }

// the ways of the map end at every crossing and change of name. Those that go on straight become one, so that curves and dashes run through
std::vector<Chain> joined(const VecTile &t) {
  struct End { int w, e; }; const size_t n = t.ways.size(); std::unordered_map<uint64_t, std::vector<End>> at; std::vector<int> nx(n * 2, -1); // nx: the end that the end w * 2 + e goes on with
  auto pt = [&](size_t w, int k) { const auto &q = t.ways[w]; const float *s = &t.seg[size_t(q.first + std::min(k, q.n - 1)) * 6]; return k < q.n ? P{s[0], s[1]} : P{s[2], s[3]}; };
  for (size_t w = 0; w < n; w++) if (!(t.ways[w].flags & 2)) for (int e = 0; e < 2; e++) { const P p = pt(w, e ? t.ways[w].n : 0); at[spot(p.x, p.z)].push_back({int(w), e}); }
  for (auto &[k, l] : at) { if (l.size() < 2 || l.size() > 12) continue; struct Pair { double c; int a, b; }; std::vector<Pair> v;
    auto out = [&](const End &q) { const auto &w = t.ways[size_t(q.w)]; const P a = pt(size_t(q.w), q.e ? w.n : 0), b = pt(size_t(q.w), q.e ? w.n - 1 : 1); const double d = jsMax(len(a, b), 1e-6); return P{(b.x - a.x) / d, (b.z - a.z) / d}; };
    for (size_t i = 0; i < l.size(); i++) for (size_t j = i + 1; j < l.size(); j++) { const auto &a = t.ways[size_t(l[i].w)], &b = t.ways[size_t(l[j].w)]; if (l[i].w == l[j].w || a.cls != b.cls || (a.flags & 1) != (b.flags & 1) || ((a.cls == 0 || a.flags & 1) && l[i].e == l[j].e)) continue; const P p = out(l[i]), q = out(l[j]); const double c = p.x * q.x + p.z * q.z; if (c < (l.size() == 2 ? -.2 : -.75)) v.push_back({c + std::fabs(a.hw - b.hw) * .1, l[i].w * 2 + l[i].e, l[j].w * 2 + l[j].e}); }
    std::sort(v.begin(), v.end(), [](const Pair &a, const Pair &b) { return a.c < b.c; }); for (auto &q : v) if (nx[size_t(q.a)] < 0 && nx[size_t(q.b)] < 0) { nx[size_t(q.a)] = q.b; nx[size_t(q.b)] = q.a; } }
  std::vector<Chain> o; std::vector<char> done(n, 0);
  for (size_t w = 0; w < n; w++) done[w] = t.ways[w].flags >> 1 & 1; // what runs on a bridge is not on the ground
  for (size_t w = 0; w < n; w++) { if (done[w]) continue; int a = int(w) * 2; for (size_t k = 0; k < n && nx[size_t(a)] >= 0; k++) { const int b = nx[size_t(a)] ^ 1; if (b / 2 == int(w)) break; a = b; } // back to where it begins
    Chain c; c.cls = t.ways[size_t(a / 2)].cls; c.rank = rankOf(c.cls); double L = 0, H = 0; for (int e = a;;) { const size_t q = size_t(e / 2); if (done[q]) break; done[q] = 1; const auto &y = t.ways[q]; for (int k = 0; k <= y.n; k++) { const P p = pt(q, e & 1 ? y.n - k : k); if (c.p.empty() || len(c.p.back(), p) > .05) { if (!c.p.empty()) { const double l = len(c.p.back(), p); L += l; H += l * y.hw; } c.p.push_back(p); } } const int f = nx[size_t(e ^ 1)]; if (f < 0) break; e = f; }
    if (c.p.size() < 2) continue; c.hw = H / L; const V2 r = pcg2(uint32_t(int(c.p[0].x * 8)) + 7u, uint32_t(int(c.p[0].z * 8)) + 13u); c.look = float(r.x); c.one = t.ways[size_t(a / 2)].flags & 1; o.push_back(std::move(c)); }
  return o;
}
// every corner becomes an arc that touches the middle of both sides: what was drawn with a few points is a smooth curve then
void rounded(Chain &c) {
  const size_t n = c.p.size(); if (n < 3) return; std::vector<P> o; o.push_back(c.p[0]); const double most = c.cls >= 11 ? 60 : c.cls <= 3 ? 50 : c.cls == 9 ? 80 : 14;
  for (size_t i = 1; i + 1 < n; i++) { const P a = c.p[i - 1], b = c.p[i], d = c.p[i + 1]; const double l0 = len(a, b), l1 = len(b, d); const P u{(b.x - a.x) / l0, (b.z - a.z) / l0}, v{(d.x - b.x) / l1, (d.z - b.z) / l1}; const double th = std::fabs(std::atan2(u.x * v.z - u.z * v.x, u.x * v.x + u.z * v.z));
    if (th < .012 || th > 2.4) { o.push_back(b); continue; } const double T = std::min({l0 * .5, l1 * .5, th > .9 ? jsMax(c.hw * 1.6, c.cls >= 11 ? 22. : 4.) : most}); const P s{b.x - u.x * T, b.z - u.z * T}, e{b.x + v.x * T, b.z + v.z * T}; const int k = std::clamp(int(std::ceil(th / .05)), 1, 16);
    for (int j = 0; j <= k; j++) { const double f = double(j) / k, g = 1 - f, w = std::cos(th / 2), q = g * g + 2 * w * f * g + f * f; const P p{(g * g * s.x + 2 * w * f * g * b.x + f * f * e.x) / q, (g * g * s.z + 2 * w * f * g * b.z + f * f * e.z) / q}; if (len(o.back(), p) > .02) o.push_back(p); } }
  o.push_back(c.p[n - 1]); c.p.swap(o);
}
}
bool LineNet::step(const RealWorld &W, const VecTile *t, int most) { // one of four parts, 1 to 4 ms each; true: done. The tile is only needed for the first two
  const size_t N = size_t(LNC) * LNC; const double H = LNS / 2;
  auto cells = [&](const Piece &q, auto f) { // true as soon as f wants no more
    const Chain &c = C[q.c]; const double r = c.hw + (c.cls == 11 || c.cls == 12 ? 10 : c.cls == L_HOLD ? 2 : c.cls >= L_APRON ? 1.5 : 3.2), l = len(q.a, q.b), ux = (q.b.x - q.a.x) / l, uz = (q.b.z - q.a.z) / l; auto lo = [&](double v) { return std::max(0, int(std::floor((v - r) / LNS))); }; auto hi = [&](double v) { return std::min(LNC - 1, int(std::floor((v + r) / LNS))); };
    for (int j = lo(std::min(q.a.z, q.b.z)); j <= hi(std::max(q.a.z, q.b.z)); j++) for (int i = lo(std::min(q.a.x, q.b.x)); i <= hi(std::max(q.a.x, q.b.x)); i++) { const double x = i * LNS + H - q.a.x, z = j * LNS + H - q.a.z, s = clamp(x * ux + z * uz, 0, l); if (std::fabs(x * uz - z * ux) > r + H * (std::fabs(ux) + std::fabs(uz)) || hyp(x - ux * s, z - uz * s) > r + H * 1.4143) continue; if (f(size_t(j) * LNC + size_t(i))) return true; }
    return false; };
  switch (at++) {
  case 0: C = joined(*t); for (auto &c : C) rounded(c); return false;
  case 1: areas(W, *t); return false;
  case 2: { // the pieces that touch a cell, and how many each cell has
    L.clear(); int id = 0; for (size_t k = 0; k < C.size(); k++) { const Chain &c = C[k]; if (c.cls == 10) continue; /* streams stay in the picture */ double run = 0; for (size_t i = 0; i + 1 < c.p.size(); i++) { Piece q{c.p[i], c.p[i + 1], k, run, c.cls == L_APRON || c.cls == L_PARK ? -2 - (c.cls == L_PARK) : id}; run += len(q.a, q.b); if (cells(q, [](size_t) { return true; })) L.push_back(q); } id++; } // all edges of one kind of area count as one way
    cnt.assign(N, 0); for (auto &q : L) cells(q, [&](size_t c) { cnt[c] += cnt[c] < 255; return false; }); return false; }
  default: { // written into the cells; the order of the ways stays
    std::vector<uint32_t> first(N), n(N, 0); std::vector<int> was(N, -1); uint32_t sum = 0; for (size_t c = 0; c < N; c++) { first[c] = sum; sum += cnt[c]; } const size_t b = (N + sum + 3) / 4; base = int(b); rows = int((b + L.size() * 2 + LNW - 1) / LNW);
    if (rows > most || sum >= 1u << 20) { platLog(("roads of tile " + std::to_string(x) + " " + std::to_string(z) + ": too many for exact lines, " + std::to_string(rows) + " rows").c_str()); rows = 0; return true; }
    d.assign(size_t(rows) * LNW * 4, 0); for (size_t c = 0; c < N; c++) d[c] = first[c] | cnt[c] << 20 | uint32_t(in[c]) << 28; auto F = [](double v) { const float f = float(v); uint32_t u; memcpy(&u, &f, 4); return u; };
    for (size_t k = 0; k < L.size(); k++) { const Piece &q = L[k]; cells(q, [&](size_t c) { if (n[c] < cnt[c]) { d[N + first[c] + n[c]++] = uint32_t(k) | (was[c] != q.id ? 1u << 31 : 0) | (q.id < -1 ? 1u << 30 : 0); was[c] = q.id; } return false; }); const uint32_t v[8] = {F(q.a.x), F(q.a.z), F(q.b.x), F(q.b.z), F(C[q.c].hw), uint32_t(C[q.c].cls) | (C[q.c].one ? 256u : 0), F(q.run), F(C[q.c].look)}; memcpy(&d[(b + k * 2) * 4], v, 32); }
    return true; }
  }
}
void LineNet::areas(const RealWorld &W, const VecTile &t) {
  const double X = t.x * 5120., Z = t.z * 5120.;
  // holding positions: where a taxiway comes close to a runway
  { std::vector<Chain> h; for (auto &s : W.strips) { if (!s.surf) continue; const double mx = (s.p[0].x + s.p[1].x) / 2 - X, mz = (s.p[0].y + s.p[1].y) / 2 - Z; if (std::fabs(mx - 2560) > 2560 + s.len || std::fabs(mz - 2560) > 2560 + s.len) continue; const double a = s.hdg * DEG, S = std::sin(a), K = std::cos(a), D = s.ils ? 90 : s.len > 1400 ? 75 : s.w / 2 + 28; auto uv = [&](P p) { const double x = p.x + X - s.p[0].x, z = p.z + Z - s.p[0].y; return P{x * S - z * K, x * K + z * S}; };
      for (auto &c : C) { if (c.cls != 11) continue; for (size_t i = 0; i + 1 < c.p.size(); i++) { const P p = uv(c.p[i]), q = uv(c.p[i + 1]); if ((std::fabs(p.z) > D) == (std::fabs(q.z) > D) || p.z * q.z < 0) continue; const double f = (D - std::fabs(p.z)) / (std::fabs(q.z) - std::fabs(p.z)), u = lerp(p.x, q.x, f); if (u < -60 || u > s.len + 60) continue; const P m{lerp(c.p[i].x, c.p[i + 1].x, f), lerp(c.p[i].z, c.p[i + 1].z, f)}; const double l = len(c.p[i], c.p[i + 1]), g = std::fabs(q.z) < std::fabs(p.z) ? 1 : -1, dx = (c.p[i + 1].x - c.p[i].x) / l * g, dz = (c.p[i + 1].z - c.p[i].z) / l * g; /* towards the runway */ if (std::fabs(dx * K + dz * S) < .35) continue; h.push_back({{{m.x + dz * (c.hw - .6), m.z - dx * (c.hw - .6)}, {m.x - dz * (c.hw - .6), m.z + dx * (c.hw - .6)}}, 1.2, L_HOLD, rankOf(L_HOLD), 0, false}); } } }
    C.insert(C.end(), h.begin(), h.end()); }
  // paved areas: their edges, and for the cell's own point in how many of them it lies
  for (size_t i = 0; i + 4 < t.edge.size(); i += 5) { const float *q = &t.edge[i]; const int k = q[4] < .5f ? L_APRON : L_PARK; C.push_back({{{q[0], q[1]}, {q[2], q[3]}}, 0, k, rankOf(k), 0, false}); }
  in.assign(size_t(LNC) * LNC, 0); for (size_t i = 0; i + 8 < t.tri.size(); i += 9) { const float *q = &t.tri[i]; const P v[3] = {{q[0], q[1]}, {q[3], q[4]}, {q[6], q[7]}}; const int sh = q[2] < .5f ? 0 : 2;
    for (int j = std::max(0, int(std::floor(std::min({v[0].z, v[1].z, v[2].z}) / LNS - LN_RZ))); j < LNC && j * LNS <= std::max({v[0].z, v[1].z, v[2].z}); j++) { const double z = (j + LN_RZ) * LNS; double lo = 1e9, hi = -1e9; for (int s = 0; s < 3; s++) { const P p = v[s], r = v[(s + 1) % 3]; if ((p.z <= z) == (r.z <= z)) continue; const double x = p.x + (r.x - p.x) * (z - p.z) / (r.z - p.z); lo = jsMin(lo, x); hi = jsMax(hi, x); } for (int i = std::max(0, int(std::ceil(lo / LNS - LN_RX))); i < LNC && (i + LN_RX) * LNS < hi; i++) { uint8_t &f = in[size_t(j) * LNC + size_t(i)]; if ((f >> sh & 3) < 3) f = uint8_t(f + (1 << sh)); } } }
  std::stable_sort(C.begin(), C.end(), [](const Chain &a, const Chain &b) { return a.rank < b.rank; });
}
void areaEdges(VecTile &t) { // sides that belong to one triangle only; all of them have the area on the same hand
  struct Side { uint64_t b; float q[5]; }; std::unordered_map<uint64_t, std::vector<Side>> e; auto drop = [&](uint64_t a, uint64_t b, float k) { auto i = e.find(a); if (i == e.end()) return false; for (auto &q : i->second) if (q.b == b && q.q[4] == k) { q = i->second.back(); i->second.pop_back(); return true; } return false; };
  for (size_t i = 0; i + 8 < t.tri.size(); i += 9) { const float *q = &t.tri[i]; P v[3] = {{q[0], q[1]}, {q[3], q[4]}, {q[6], q[7]}}; const double ar = (v[1].x - v[0].x) * (v[2].z - v[0].z) - (v[1].z - v[0].z) * (v[2].x - v[0].x); if (std::fabs(ar) < 1e-6) continue; if (ar < 0) std::swap(v[1], v[2]); for (int j = 0; j < 3; j++) { const P a = v[j], b = v[(j + 1) % 3]; const uint64_t p = spot(a.x, a.z), r = spot(b.x, b.z); if (p != r && !drop(r, p, q[2])) e[p].push_back({r, {float(a.x), float(a.z), float(b.x), float(b.z), q[2]}}); } }
  for (auto &[a, l] : e) for (auto &q : l) t.edge.insert(t.edge.end(), q.q, q.q + 5);
}
