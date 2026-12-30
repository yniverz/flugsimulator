#include "renderer.h"
#include "plane.h"
#include "bakecache.h"
#include <algorithm>
#include <cstring>
#include <memory>
#include <unordered_map>
#include <unordered_set>
#ifndef __EMSCRIPTEN__
#include <atomic>
#include <thread>
#endif
// How much of the sky each corner of a plane sees, for files with `finish` in [paint]: intakes, nozzles, wheel wells and the corners at wing roots and pylons get dark, and what is hidden there mirrors nothing (tools/patches_surface.js uses it).
// When a plane is seen for the first time, its meshes are cut finer and get for every corner: the middle of the open part of the sky and its share, for both sides, and for the materials from 70 the axis and the reach of the piece they belong to.
// The rays run on threads beside the game (in the browser they are spread over many pictures), first those of the places that get dark: pipes, wells, wheels. Each piece fades in as soon as it is known. On disk the result is kept for the next start (bakecache.h).
static GLuint newVao() { GLuint v; glGenVertexArrays(1, &v); glBindVertexArray(v); return v; }
namespace {
struct Tri { V3 a, e1, e2; V3 n; bool skin; };
struct Bvh { // boxes around triangles
  struct Node { float lo[3], hi[3]; int l, n; }; std::vector<Tri> t; std::vector<Node> nd; std::vector<int> ix;
  void build() { ix.resize(t.size()); for (size_t i = 0; i < ix.size(); i++) ix[i] = int(i); nd.clear(); if (t.empty()) return; nd.reserve(t.size()); nd.push_back({}); split(0, 0, int(t.size())); std::vector<Tri> s; s.reserve(t.size()); for (int i : ix) s.push_back(t[size_t(i)]); t = std::move(s); ix.clear(); ix.shrink_to_fit(); }
  void split(int k, int a, int b) {
    double lo[3], hi[3], cl[3], ch[3]; for (int i = 0; i < 3; i++) lo[i] = cl[i] = 1e9, hi[i] = ch[i] = -1e9; auto mid = [&](const Tri &q, int i) { return q.a[i] + (q.e1[i] + q.e2[i]) / 3; };
    for (int j = a; j < b; j++) { const Tri &q = t[size_t(ix[size_t(j)])]; for (int i = 0; i < 3; i++) { for (double v : {q.a[i], q.a[i] + q.e1[i], q.a[i] + q.e2[i]}) { lo[i] = jsMin(lo[i], v); hi[i] = jsMax(hi[i], v); } const double m = mid(q, i); cl[i] = jsMin(cl[i], m); ch[i] = jsMax(ch[i], m); } }
    Node &q = nd[size_t(k)]; for (int i = 0; i < 3; i++) { q.lo[i] = float(lo[i] - 1e-4); q.hi[i] = float(hi[i] + 1e-4); } int ax = 0; for (int i = 1; i < 3; i++) if (ch[i] - cl[i] > ch[ax] - cl[ax]) ax = i;
    if (b - a <= 6 || ch[ax] - cl[ax] < 1e-6) { q.l = a; q.n = b - a; return; } int m = (a + b) / 2; { // where to cut: 12 places, the cheapest one for the rays
      double best = 1e30, cut = 0; const double w = ch[ax] - cl[ax]; struct Bin { double lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}; int n = 0; double area() const { const double x = hi[0] - lo[0], y = hi[1] - lo[1], z = hi[2] - lo[2]; return n ? x * y + y * z + z * x : 0; } void add(const Bin &o) { for (int i = 0; i < 3; i++) { lo[i] = jsMin(lo[i], o.lo[i]); hi[i] = jsMax(hi[i], o.hi[i]); } n += o.n; } } bn[12];
      auto slot = [&](const Tri &c) { return std::clamp(int((mid(c, ax) - cl[ax]) / w * 12), 0, 11); }; for (int j = a; j < b; j++) { const Tri &c = t[size_t(ix[size_t(j)])]; Bin o; o.n = 1; for (int i = 0; i < 3; i++) for (double v : {c.a[i], c.a[i] + c.e1[i], c.a[i] + c.e2[i]}) { o.lo[i] = jsMin(o.lo[i], v); o.hi[i] = jsMax(o.hi[i], v); } bn[slot(c)].add(o); }
      for (int k2 = 1; k2 < 12; k2++) { Bin l, r; for (int i = 0; i < 12; i++) (i < k2 ? l : r).add(bn[i]); if (!l.n || !r.n) continue; if (const double c = l.area() * l.n + r.area() * r.n; c < best) { best = c; cut = k2; } } if (cut > 0) m = int(std::stable_partition(ix.begin() + a, ix.begin() + b, [&](int i) { return slot(t[size_t(i)]) < cut; }) - ix.begin()); if (m <= a || m >= b) m = (a + b) / 2; }
    const int l = int(nd.size()); nd.push_back({}); nd.push_back({}); nd[size_t(k)].l = l; nd[size_t(k)].n = 0; split(l, a, m); split(l + 1, m, b);
  }
  int hit(const V3 &o, const V3 &d) const { // 0 nothing, 1 something, 2 the inside of a closed skin
    if (nd.empty()) return 0; int st[128], n = 0; st[n++] = 0; const double iv[3] = {1 / (std::fabs(d.x) > 1e-9 ? d.x : 1e-9), 1 / (std::fabs(d.y) > 1e-9 ? d.y : 1e-9), 1 / (std::fabs(d.z) > 1e-9 ? d.z : 1e-9)};
    while (n) { const Node &q = nd[size_t(st[--n])]; double t0 = 0, t1 = 1e9; for (int i = 0; i < 3; i++) { double a = (q.lo[i] - o[i]) * iv[i], b = (q.hi[i] - o[i]) * iv[i]; if (a > b) std::swap(a, b); if (a > t0) t0 = a; if (b < t1) t1 = b; } if (t0 > t1) continue;
      if (!q.n) { st[n++] = q.l; st[n++] = q.l + 1; continue; }
      for (int j = q.l; j < q.l + q.n; j++) { const Tri &c = t[size_t(j)]; const V3 p = V::cross(d, c.e2); const double det = V::dot(c.e1, p); if (std::fabs(det) < 1e-12) continue; const V3 s = o - c.a; const double u = V::dot(s, p) / det; if (u < 0 || u > 1) continue; const V3 r = V::cross(s, c.e1); const double v = V::dot(d, r) / det; if (v < 0 || u + v > 1) continue; if (V::dot(c.e2, r) / det > 1e-5) return c.skin && V::dot(c.n, d) > 0 ? 2 : 1; } }
    return 0;
  }
};
struct Corner { V3 p, n; bool skin; float w[2] = {1, 1}; V3 b[2]; bool bad[2] = {}; };
#ifdef __EMSCRIPTEN__
template <class T> using Shared = T; int threads(int) { return 1; }
#else
template <class T> using Shared = std::atomic<T>; int threads(int spare) { return std::clamp(int(std::thread::hardware_concurrency()) - spare, 1, 16); }
#endif
template <class F> void each(size_t n, F f) { // on all cores, the caller waits
  Shared<size_t> k{0}; auto run = [&] { for (size_t i; (i = k++) < n;) f(i); };
#ifndef __EMSCRIPTEN__
  std::vector<std::thread> t; for (int i = std::min(threads(0), int(n)); i > 1; i--) t.emplace_back(run); run(); for (auto &x : t) x.join();
#else
  run();
#endif
}
struct Piece { size_t dark = 0, cut = 0; /* the pipes, wells and wheels come first: so many places, so many corners of triangles */ Shared<int> left{0}, rest{0}, ready{0}; /* bundles of the dark places and of all still to do; 1: the dark places are known, 2: all */ std::vector<int8_t> out[2]; double k01[2] = {}; int up = 0; GLuint vao = 0; std::string k; int blades = 0; std::vector<float> v; std::vector<float> c; std::vector<int> ix; std::vector<Corner> u; int kind = 0; /* 0 fixed, 1 gear, 2 moving part of an engine, 3 other */ Bvh own; Mat4 m; };
uint64_t key(const float *q, uint64_t h, int n, double s) { for (int i = 0; i < n; i++) { h ^= uint64_t(int64_t(std::llround(q[i] * s))) + 0x9e3779b97f4a7c15ull + (h << 6) + (h >> 2); h *= 0xff51afd7ed558ccdull; h ^= h >> 32; } return h; }
V3 apply(const Mat4 &m, const V3 &v) { return {m[0] * v.x + m[4] * v.y + m[8] * v.z + m[12], m[1] * v.x + m[5] * v.y + m[9] * v.z + m[13], m[2] * v.x + m[6] * v.y + m[10] * v.z + m[14]}; }
V3 turn(const Mat4 &m, const V3 &v) { return {m[0] * v.x + m[4] * v.y + m[8] * v.z, m[1] * v.x + m[5] * v.y + m[9] * v.z, m[2] * v.x + m[6] * v.y + m[10] * v.z}; }
bool glassy(int m) { return m == 6 || m == 20 || m == 61 || m == 65 || m == 66 || m == 84; }
bool engineMat(int m) { return m == 3 || (m >= 37 && m <= 39) || (m >= 70 && m <= 77) || m == 86; }
}
struct SurfaceBake {
  std::vector<std::unique_ptr<Piece>> ps; Bvh fix, gear; bool done = false, begun = false; double prep = 0, born = 0; struct Chunk { int p, a, b, s; double d; }; std::vector<Chunk> todo; size_t jobs = 0; /* size of todo; stays when todo is thrown away, because a thread may still ask then */ Shared<size_t> next{0}; Shared<int> open{0}, over{0}; BakeFile file; std::vector<std::vector<int8_t>> bytes; int tris0 = 0, tris1 = 0, corners = 0; std::vector<V3> dir; double cell = .2;
  // no edge longer than this; a cut edge is cut in both triangles that share it, so no gaps open
  static void refine(std::vector<float> &v, double L, double Lc) {
    for (int it = 0; it < 7; it++) { std::unordered_set<uint64_t> cut; auto ek = [&](size_t t, int e) { const uint64_t a = key(&v[t + size_t(e) * 9], 1, 3, 4096), b = key(&v[t + size_t((e + 1) % 3) * 9], 1, 3, 4096); return (a ^ b) + (a < b ? a : b) * 31; };
      for (size_t t = 0; t < v.size(); t += 27) { const int m = int(v[t + 8] + .5f); const double l = engineMat(m) || m == 81 ? Lc : L; for (int e = 0; e < 3; e++) { const float *a = &v[t + size_t(e) * 9], *b = &v[t + size_t((e + 1) % 3) * 9]; if (sq(a[0] - b[0]) + sq(a[1] - b[1]) + sq(a[2] - b[2]) > l * l) cut.insert(ek(t, e)); } }
      if (cut.empty()) return; std::vector<float> o; o.reserve(v.size() * 2);
      for (size_t t = 0; t < v.size(); t += 27) { float p[6][9]; memcpy(p, &v[t], 27 * 4); int k = 0; for (int e = 0; e < 3; e++) if (cut.count(ek(t, e))) { k |= 1 << e; const float *a = p[e], *b = p[(e + 1) % 3]; float *c = p[3 + e]; for (int i = 0; i < 9; i++) c[i] = (a[i] + b[i]) * .5f; c[8] = a[8]; const float l = std::sqrt(c[3] * c[3] + c[4] * c[4] + c[5] * c[5]); if (l > 1e-4f) for (int i = 3; i < 6; i++) c[i] /= l; else for (int i = 3; i < 6; i++) c[i] = a[i]; }
        auto put = [&](int a, int b, int c) { for (int i : {a, b, c}) o.insert(o.end(), p[i], p[i] + 9); };
        switch (k) { case 0: put(0, 1, 2); break; case 1: put(0, 3, 2); put(3, 1, 2); break; case 2: put(0, 1, 4); put(0, 4, 2); break; case 4: put(0, 1, 5); put(5, 1, 2); break; case 3: put(3, 1, 4); put(0, 3, 4); put(0, 4, 2); break; case 6: put(4, 2, 5); put(0, 1, 4); put(0, 4, 5); break; case 5: put(0, 3, 5); put(3, 1, 2); put(3, 2, 5); break; default: put(0, 3, 5); put(3, 1, 4); put(5, 4, 2); put(3, 4, 5); } }
      v = std::move(o); if (v.size() > 60000000) return; }
  }
  // tyres of `wheel` (5) and the discs in them (4) become 79 and 78
  static void wheels(std::vector<float> &v) {
    bool any = false; for (size_t i = 8; i < v.size() && !any; i += 27) any = v[i] == 5; if (!any) return; const size_t n = v.size() / 9; std::vector<int> up(n); for (size_t i = 0; i < n; i++) up[i] = int(i); auto root = [&](int i) { while (up[size_t(i)] != i) i = up[size_t(i)] = up[size_t(up[size_t(i)])]; return i; }; std::unordered_map<uint64_t, int> at; auto mat = [&](size_t i) { return int(v[i * 9 + 8] + .5f); };
    for (size_t i = 0; i < n; i++) { if (mat(i) != 4 && mat(i) != 5) continue; auto [q, neu] = at.emplace(key(&v[i * 9], uint64_t(mat(i)), 3, 4096), int(i)); if (!neu) up[size_t(root(int(i)))] = root(q->second); if (i % 3) up[size_t(root(int(i)))] = root(int(i) - 1); }
    struct B { double lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}; int m = 0; bool ok = false; }; std::map<int, B> b; for (size_t i = 0; i < n; i++) if (mat(i) == 4 || mat(i) == 5) { B &q = b[root(int(i))]; q.m = mat(i); for (size_t k = 0; k < 3; k++) { q.lo[k] = jsMin(q.lo[k], v[i * 9 + k]); q.hi[k] = jsMax(q.hi[k], v[i * 9 + k]); } }
    for (auto &[k, t] : b) if (t.m == 5 && std::fabs((t.hi[1] - t.lo[1]) - (t.hi[2] - t.lo[2])) < .05 * (t.hi[1] - t.lo[1]) && t.hi[0] - t.lo[0] < t.hi[1] - t.lo[1]) { t.ok = true; for (auto &[j, h] : b) if (h.m == 4 && h.lo[1] > t.lo[1] && h.hi[1] < t.hi[1] && h.lo[2] > t.lo[2] && h.hi[2] < t.hi[2] && std::fabs(h.lo[1] + h.hi[1] - t.lo[1] - t.hi[1]) < .02 && std::fabs(h.lo[2] + h.hi[2] - t.lo[2] - t.hi[2]) < .02 && std::fabs(h.lo[0] + h.hi[0] - t.lo[0] - t.hi[0]) < t.hi[0] - t.lo[0]) h.ok = true; }
    for (size_t i = 0; i < n; i++) if (mat(i) == 4 || mat(i) == 5) if (b[root(int(i))].ok) v[i * 9 + 8] = mat(i) == 5 ? 79.f : 78.f;
  }
  // axis and reach of each connected piece of the materials from 70 on
  static void reach(Piece &P) {
    const std::vector<float> &v = P.v; const size_t n = v.size() / 9; P.c.assign(n * 4, 0); for (size_t i = 0; i < n; i++) P.c[i * 4 + 3] = 1; std::vector<int> up(n); for (size_t i = 0; i < n; i++) up[i] = int(i); auto root = [&](int i) { while (up[size_t(i)] != i) i = up[size_t(i)] = up[size_t(up[size_t(i)])]; return i; }; auto join = [&](size_t a, size_t b) { up[size_t(root(int(a)))] = root(int(b)); };
    std::unordered_map<uint64_t, int> at; bool any = false; for (size_t i = 0; i < n; i++) { const int m = int(v[i * 9 + 8] + .5f); if (m < 70) continue; any = true; auto [q, neu] = at.emplace(key(&v[i * 9], uint64_t(m), 3, 4096), int(i)); if (!neu) join(i, size_t(q->second)); if (i % 3) join(i, i - 1); } if (!any) return;
    struct B { double lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}; void add(const float *q) { for (int i = 0; i < 3; i++) { lo[i] = jsMin(lo[i], q[i]); hi[i] = jsMax(hi[i], q[i]); } } double mid(int i) const { return (lo[i] + hi[i]) / 2; } }; std::unordered_map<int, B> box; std::map<std::pair<int, int>, B> all; // all blades of one side together: their middle is the axis of the fan
    for (size_t i = 0; i < n; i++) { const int m = int(v[i * 9 + 8] + .5f); if (m >= 70) box[root(int(i))].add(&v[i * 9]); if (m == 74 || m == 75) all[{0, 0}].add(&v[i * 9]); }
    if (all.size() && all[{0, 0}].lo[0] < -.5 && all[{0, 0}].hi[0] > .5 && all[{0, 0}].hi[0] - all[{0, 0}].lo[0] > 1.6 * (all[{0, 0}].hi[1] - all[{0, 0}].lo[1])) { all.clear(); for (size_t i = 0; i < n; i++) if (const int m = int(v[i * 9 + 8] + .5f); m == 74 || m == 75) all[{v[i * 9] < 0 ? -1 : 1, 0}].add(&v[i * 9]); } auto blades = [&](double x) -> const B & { return all.size() > 1 ? all[{x < 0 ? -1 : 1, 0}] : all.begin()->second; };
    // blades: how far behind the front edge, at the same distance from the axis
    std::unordered_map<int, std::array<std::pair<float, float>, 24>> edge; auto bin = [&](const float *q, const B &b) { const double R = jsMax((b.hi[1] - b.lo[1]) / 2, .01); return std::clamp(int(hyp(q[0] - b.mid(0), q[1] - b.mid(1)) / R * 23.99), 0, 23); };
    for (size_t i = 0; i < n; i++) { const float *q = &v[i * 9]; const int m = int(q[8] + .5f); if (m != 74 && m != 75) continue; auto [e, neu] = edge.emplace(root(int(i)), std::array<std::pair<float, float>, 24>{}); if (neu) e->second.fill({1e9f, -1e9f}); auto &c = e->second[size_t(bin(q, blades(q[0])))]; c.first = std::min(c.first, q[2]); c.second = std::max(c.second, q[2]); }
    P.blades = int(edge.size()); for (size_t i = 0; i < n; i++) { const float *q = &v[i * 9]; const int m = int(q[8] + .5f); if (m < 70) continue; float *c = &P.c[i * 4]; const B &b = box[root(int(i))];
      if (m == 74 || m == 75) { const B &h = blades(q[0]); const auto &l = edge[root(int(i))]; const int k = bin(q, h); float lo = l[size_t(k)].first, hi = l[size_t(k)].second; for (int j : {k - 1, k + 1}) if (hi - lo < 1e-3f && j >= 0 && j < 24) { lo = std::min(lo, l[size_t(j)].first); hi = std::max(hi, l[size_t(j)].second); } c[0] = float(h.mid(0)); c[1] = float(h.mid(1)); c[2] = hi - lo > 1e-4f ? (q[2] - lo) / (hi - lo) : .5f; c[3] = float((h.hi[1] - h.lo[1]) / 2); }
      else if (m == 78 || m == 79) { c[0] = float(b.mid(0)); c[1] = float(b.mid(1)); c[2] = float(b.mid(2)); c[3] = float((b.hi[1] - b.lo[1]) / 2); } else { c[0] = float(b.mid(0)); c[1] = float(b.mid(1)); c[2] = float(b.lo[2]); c[3] = float(b.hi[2]); } }
  }
  // Takes the straight wires and rods with a radius of up to 12 mm out of v: they are drawn on their own, see drawThin. 16 numbers per corner: those of a mesh, the way from the axis to the corner, the radius, the axis
  static std::vector<float> wires(std::vector<float> &v) {
    const size_t n = v.size() / 9; std::vector<int> up(n); for (size_t i = 0; i < n; i++) up[i] = int(i); auto root = [&](int i) { while (up[size_t(i)] != i) i = up[size_t(i)] = up[size_t(up[size_t(i)])]; return i; }; std::unordered_map<uint64_t, int> at; for (size_t i = 0; i < n; i++) { auto [q, neu] = at.emplace(key(&v[i * 9], uint64_t(v[i * 9 + 8] + .5f), 3, 4096), int(i)); if (!neu) up[size_t(root(int(i)))] = root(q->second); if (i % 3) up[size_t(root(int(i)))] = root(int(i) - 1); }
    std::unordered_map<int, std::vector<int>> c; for (size_t i = 0; i < n; i++) c[root(int(i))].push_back(int(i)); std::vector<float> o; std::vector<char> gone(n); auto P = [&](int i) { const float *q = &v[size_t(i) * 9]; return V3{q[0], q[1], q[2]}; };
    for (auto &e : c) { const int r = e.first; const std::vector<int> &l = e.second; const int m = int(v[size_t(r) * 9 + 8] + .5f); if (l.size() < 18 || glassy(m) || m == 3 || (m >= 70 && m <= 79)) continue; auto far_ = [&](const V3 &a) { V3 b = a; double d = -1; for (int i : l) if (const double e = V::len(P(i) - a); e > d) d = e, b = P(i); return b; }; V3 a = far_(P(l[0])), b = far_(a); double L = V::len(b - a); if (L < .15) continue; V3 d = (b - a) * (1 / L), sa, sb; int na = 0, nb = 0;
      for (int i : l) { const double t = V::dot(P(i) - a, d); if (t < L * .02) sa = sa + P(i), na++; if (t > L * .98) sb = sb + P(i), nb++; } a = sa * (1. / na); b = sb * (1. / nb); L = V::len(b - a); d = (b - a) * (1 / L); double R = 0; auto off = [&](int i) { const V3 q = P(i) - a; return q - d * V::dot(q, d); }; for (int i : l) R = jsMax(R, V::len(off(i))); if (R > .012 || L < R * 25) continue;
      for (int i : l) { const V3 q = off(i); const float *f = &v[size_t(i) * 9]; o.insert(o.end(), f, f + 9); for (double x : {q.x, q.y, q.z, R, d.x, d.y, d.z}) o.push_back(float(x)); gone[size_t(i)] = 1; } }
    if (o.empty()) return o; std::vector<float> w; for (size_t i = 0; i < n; i++) if (!gone[i]) w.insert(w.end(), &v[i * 9], &v[i * 9] + 9); v = std::move(w); return o;
  }
  std::map<std::string, std::vector<float>> thin;
  static void add(Bvh &b, const Piece &P, double small) { // what is smaller than `small` throws no occlusion: an aerial or a lamp would leave a dark patch as wide as the corners are apart
    const size_t n = P.v.size() / 9; std::vector<int> up(n); for (size_t i = 0; i < n; i++) up[i] = int(i); auto root = [&](int i) { while (up[size_t(i)] != i) i = up[size_t(i)] = up[size_t(up[size_t(i)])]; return i; }; std::unordered_map<uint64_t, int> seen; for (size_t i = 0; i < n; i++) { auto [q, neu] = seen.emplace(key(&P.v[i * 9], 1, 3, 4096), int(i)); if (!neu) up[size_t(root(int(i)))] = root(q->second); if (i % 3) up[size_t(root(int(i)))] = root(int(i) - 1); }
    std::unordered_map<int, std::array<float, 6>> box; for (size_t i = 0; i < n; i++) { auto [q, neu] = box.emplace(root(int(i)), std::array<float, 6>{1e9f, 1e9f, 1e9f, -1e9f, -1e9f, -1e9f}); for (size_t k = 0; k < 3; k++) { q->second[k] = std::min(q->second[k], P.v[i * 9 + k]); q->second[k + 3] = std::max(q->second[k + 3], P.v[i * 9 + k]); } }
    auto at = [&](size_t i) { const float *q = &P.v[i * 9]; return apply(P.m, {q[0], q[1], q[2]}); }; for (size_t t = 0; t < P.v.size() / 9; t += 3) { const float *q = &P.v[t * 9]; if (glassy(int(q[8] + .5f))) continue; const auto &e = box[root(int(t))]; if (std::max({e[3] - e[0], e[4] - e[1], e[5] - e[2]}) < small) continue; const V3 a = at(t), e1 = at(t + 1) - a, e2 = at(t + 2) - a; if (V::len(V::cross(e1, e2)) < 1e-10) continue; const V3 n{q[3] + q[12] + q[21], q[4] + q[13] + q[22], q[5] + q[14] + q[23]}; b.t.push_back({a, e1, e2, turn(P.m, n), q[6] < -8}); } }
  void start(const Plane &p, const std::map<std::string, std::vector<float>> &cpu, bool full) { // not full: cut only where the light changes a lot over a short way, and half the rays
    const auto ac = makeAircraft(p); std::map<std::string, Mat4> up, down; ac->gearPos = 1; for (auto &q : planeParts(p, *ac, false)) down[q.k] = q.m; ac->gearPos = 0; for (auto &q : planeParts(p, *ac, false)) up[q.k] = q.m; const Rig &rig = rigOf(p); const double sz = p.look.size > 0 ? p.look.size : 20, L = clamp(sz * .022, .28, 1) * (full ? 1 : 3), Lc = clamp(sz * .0045, .08, .20) * (full ? 1 : 2.5); cell = Lc * 1.5;
    std::vector<const std::vector<float> *> src; for (auto &[k, v] : cpu) { if (v.empty() || (!down.count(k) && !up.count(k))) continue; auto P = std::make_unique<Piece>(); P->k = k; P->v = v; P->m = down.count(k) ? down[k] : up[k]; ps.push_back(std::move(P)); src.push_back(&v); }
    std::vector<std::vector<float>> wi(ps.size()); each(ps.size(), [&](size_t i) { Piece &P = *ps[i]; wheels(P.v); wi[i] = wires(P.v); refine(P.v, L, Lc); reach(P); });
    for (size_t i = 0; i < ps.size(); i++) { Piece *P = ps[i].get(); const std::string &k = P->k; const std::vector<float> &v = *src[i]; if (wi[i].size()) thin[k] = std::move(wi[i]); tris0 += int(v.size() / 27); tris1 += int(P->v.size() / 27);
      const bool gr = !down.count(k) || !up.count(k) || memcmp(&down[k], &up[k], sizeof(Mat4)); bool mv = false, eng = false; for (auto &m : rig.mv) if (m.part == k && !m.op.empty()) mv = true; for (size_t i = 8; i < v.size(); i += 27) eng |= engineMat(int(v[i] + .5f)); P->kind = gr ? 1 : !mv ? 0 : eng ? 2 : 3; if (k == "prop" || !k.compare(0, 3, "lid")) P->kind = 3; /* lid...: a door that is open now lies flush in the skin later, it must not keep the shadow of the open well */
      if (k.compare(0, 4, "hole")) { if (P->kind == 0) add(fix, *P, L * .8); else if (P->kind == 1) add(gear, *P, .1); else add(P->own, *P, .05); } }
    each(ps.size(), [&](size_t i) { Piece &P = *ps[i]; P.own.build(); darkFirst(P); std::unordered_map<uint64_t, int> at; const size_t n = P.v.size() / 9; P.ix.resize(n); for (size_t j = 0; j < n; j++) { const float *q = &P.v[j * 9]; auto [e, neu] = at.emplace(key(q + 3, key(q, q[6] < -8 ? 3 : 5, 3, 4096), 3, 64), int(P.u.size())); if (neu) { Corner c; c.p = apply(P.m, {q[0], q[1], q[2]}); c.n = V::norm(turn(P.m, {q[3], q[4], q[5]})); c.skin = q[6] < -8; P.u.push_back(c); if (j < P.cut) P.dark = P.u.size(); } P.ix[j] = e->second; } });
    for (auto &P : ps) corners += int(P->u.size());
    fix.build(); gear.build(); const int N = full ? 96 : 48; for (int j = 0; j < N; j++) { const int i = j * 37 % N; const double y = 1 - 2 * (i + .5) / N, r = std::sqrt(1 - y * y), a = i * 2.399963229728653; dir.push_back({r * std::cos(a), y, r * std::sin(a)}); }
  }
  static void darkFirst(Piece &P) { // the triangles of pipes, wells and gear to the front
    const size_t n = P.v.size() / 27; std::vector<int> o(n); for (size_t i = 0; i < n; i++) o[i] = int(i); auto dark = [&](int i) { const int m = int(P.v[size_t(i) * 27 + 8] + .5f); return P.kind == 1 || engineMat(m) || m == 81; }; P.cut = size_t(std::stable_partition(o.begin(), o.end(), dark) - o.begin()) * 3; if (!P.cut || P.cut == n * 3) return;
    std::vector<float> v(P.v.size()), c(P.c.size()); for (size_t i = 0; i < n; i++) { memcpy(&v[i * 27], &P.v[size_t(o[i]) * 27], 108); memcpy(&c[i * 12], &P.c[size_t(o[i]) * 12], 48); } P.v.swap(v); P.c.swap(c);
  }
  void corner(const Piece &P, Corner &c) const { // the same rays for every corner: neighbours get neighbouring values
    double sum[2] = {}, open[2] = {}; int in[2] = {}, nr[2] = {}, k = 0, hits = 0; const int most = dir.size() > 48 ? 41 : 25; const double e = .006; for (const V3 &d : dir) { if (++k == most && !hits && P.kind != 1) { for (int s = 0; s < 2; s++) c.w[s] = 1, c.b[s] = c.n * (s ? -1 : 1); return; } /* nothing in the first 40 (24 of 48): open */ const double q = V::dot(d, c.n); const int s = q < 0; if (s && c.skin) continue; const double w = std::fabs(q); sum[s] += w; nr[s]++; const V3 o = V::mad(V::mad(c.p, c.n, s ? -e : e), d, .002); int h = P.kind != 3 ? fix.hit(o, d) : 0; if (!h && P.kind == 1) h = gear.hit(o, d); if (!h && P.kind >= 2) h = P.own.hit(o, d); if (h) { hits++; in[s] += h == 2; continue; } open[s] += w; c.b[s] = V::mad(c.b[s], d, w); }
    for (int s = 0; s < 2; s++) if (sum[s] > 0) { c.w[s] = float(open[s] / sum[s]); const double l = V::len(c.b[s]); c.b[s] = l > 1e-6 ? c.b[s] * (1 / l) : V3{}; c.bad[s] = in[s] * 3 > nr[s]; }
  }
  void plan(const V3 &eye) { // what has to be done, nearest to the camera first within the dark places and within the rest
    const int N = 128; for (size_t p = 0; p < ps.size(); p++) { Piece &P = *ps[p]; const int n = int(P.u.size()), d = int(P.dark); for (int s = 0; s < 2; s++) { const int a = s ? d : 0, b = s ? n : d, m = (b - a + N - 1) / N; double w = 1e9; for (int i = a; i < b; i += 16) w = jsMin(w, V::len(P.u[size_t(i)].p - eye)); /* a piece can only be shown as a whole */ for (int i = a; i < b; i += N) todo.push_back({int(p), i, std::min(i + N, b), s, w}); if (!s) P.left = m; P.rest += m; } if (n) open += 1; else P.ready = 2; }
    std::stable_sort(todo.begin(), todo.end(), [](const Chunk &a, const Chunk &b) { return a.s != b.s ? a.s < b.s : a.d < b.d; }); jobs = todo.size(); if (!jobs) over = 1; bytes.resize(ps.size());
  }
  bool work() { // one bundle; false: nothing left to do. Any number of threads
    const size_t i = next++; if (i >= jobs) return false; const Chunk &c = todo[i]; Piece &P = *ps[size_t(c.p)]; for (int k = c.a; k < c.b; k++) corner(P, P.u[size_t(k)]);
    if (!c.s && --P.left == 0 && P.dark < P.u.size()) { std::vector<Corner> u(P.u.begin(), P.u.begin() + long(P.dark)); mend(P, u, P.cut); deep(P, u, P.cut); P.out[0] = spread(P, packed(P, u), P.cut); P.ready = 1; }
    if (--P.rest == 0) { const size_t n = P.ix.size(); mend(P, P.u, n); deep(P, P.u, n); bytes[size_t(c.p)] = packed(P, P.u); P.out[1] = spread(P, bytes[size_t(c.p)], n); P.ready = 2; if (--open == 0) { save(); over = 1; } } return true;
  }
  void save() const { if (file.name.empty()) return; std::string d; for (auto &b : bytes) { const uint32_t n = uint32_t(b.size()); d.append(reinterpret_cast<const char *>(&n), 4); d.append(reinterpret_cast<const char *>(b.data()), n); } bakeSave(file, d); }
  bool load() { // the result of an earlier start
    std::string d; if (!bakeLoad(file, d)) return false; size_t at = 0; std::vector<std::vector<int8_t>> l; for (auto &P : ps) { uint32_t n; if (at + 4 > d.size()) return false; memcpy(&n, &d[at], 4); at += 4; if (n != P->u.size() * 8 || at + n > d.size()) return false; l.emplace_back(d.begin() + long(at), d.begin() + long(at + n)); at += n; }
    for (size_t i = 0; i < ps.size(); i++) { ps[i]->out[1] = spread(*ps[i], l[i], ps[i]->ix.size()); ps[i]->ready = 2; } over = 1; return true;
  }
  static std::vector<int8_t> packed(const Piece &P, const std::vector<Corner> &u) { std::vector<int8_t> d(u.size() * 8); const Mat4 &m = P.m; for (size_t i = 0; i < u.size(); i++) { const Corner &c = u[i]; for (int s = 0; s < 2; s++) { V3 b = c.b[s]; b = {m[0] * b.x + m[1] * b.y + m[2] * b.z, m[4] * b.x + m[5] * b.y + m[6] * b.z, m[8] * b.x + m[9] * b.y + m[10] * b.z}; int8_t *o = &d[i * 8 + size_t(s) * 4]; for (int k = 0; k < 3; k++) o[k] = int8_t(std::lround(clamp(b[k], -1, 1) * 127)); o[3] = int8_t(std::lround(std::sqrt(clamp(c.w[s], 0, 1)) * 127)); } } return d; } // 8 numbers per place, in the axes of the part
  static std::vector<int8_t> spread(const Piece &P, const std::vector<int8_t> &b, size_t n) { std::vector<int8_t> d(n * 8); for (size_t i = 0; i < n; i++) memcpy(&d[i * 8], &b[size_t(P.ix[i]) * 8], 8); return d; } // and per corner of the triangles
  static void mend(const Piece &P, std::vector<Corner> &u, size_t n) { // a corner inside another body would pull darkness out into the visible part: it takes the value of its neighbours
    for (int s = 0; s < 2; s++) for (int it = 0; it < 4; it++) { std::vector<V4> q(u.size()); bool any = false; for (size_t t = 0; t < n; t += 3) for (int e = 0; e < 3; e++) { Corner &a = u[size_t(P.ix[t + size_t(e)])]; if (!a.bad[s]) continue; any = true; for (int f = 1; f < 3; f++) { const Corner &b = u[size_t(P.ix[t + size_t((e + f) % 3)])]; if (!b.bad[s]) { V4 &o = q[size_t(P.ix[t + size_t(e)])]; o.x += b.b[s].x * b.w[s]; o.y += b.b[s].y * b.w[s]; o.z += b.b[s].z * b.w[s]; o.w += b.w[s]; o.n++; } } } if (!any) break; for (size_t i = 0; i < q.size(); i++) if (q[i].n) { Corner &a = u[i]; a.w[s] = float(q[i].w / q[i].n); const V3 b{q[i].x, q[i].y, q[i].z}; const double l = V::len(b); a.b[s] = l > 1e-6 ? b * (1 / l) : a.n * (s ? -1 : 1); a.bad[s] = false; } }
  }
  // Deep in a pipe or a well no ray finds the way out any more, but light still gets there from wall to wall: in cubes of space it is handed on from the bright ones to their neighbours, weaker each time
  void deep(const Piece &P, std::vector<Corner> &u, size_t n) const {
    std::vector<char> in(u.size()); bool any = false; for (size_t i = 0; i < n; i++) if (const int m = int(P.v[i * 9 + 8] + .5f); engineMat(m) || m == 81) in[size_t(P.ix[i])] = 1, any = true; if (!any) return;
    auto id = [](int x, int y, int z) { return (int64_t(x + 4096) << 40) | (int64_t(y + 4096) << 20) | int64_t(z + 4096); }; auto fl = [&](double v) { return int(std::floor(v / cell)); }; std::unordered_map<int64_t, std::array<double, 3>> g; // sum, number, light
    for (size_t i = 0; i < u.size(); i++) if (in[i]) for (int s = 0; s < 2; s++) { const Corner &c = u[i]; if (c.w[s] > .6 || c.w[s] <= 0) continue; auto &q = g[id(fl(c.p.x), fl(c.p.y), fl(c.p.z))]; q[0] += c.w[s]; q[1]++; } for (size_t i = 0; i < u.size(); i++) if (in[i]) g[id(fl(u[i].p.x), fl(u[i].p.y), fl(u[i].p.z))]; for (auto &[k, q] : g) q[2] = q[1] ? q[0] / q[1] : 0;
    for (int it = 0; it < 14; it++) { auto h = g; for (auto &[k, q] : h) { double b = 0; for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) if (const auto f = g.find(k + (int64_t(x) << 40) + (int64_t(y) << 20) + z); f != g.end()) b = jsMax(b, f->second[2] * (1 - .17 * std::sqrt(double(x * x + y * y + z * z)))); q[2] = jsMax(q[2], b); } g = std::move(h); }
    for (size_t i = 0; i < u.size(); i++) if (in[i]) { Corner &c = u[i]; const V3 q{c.p.x / cell - .5, c.p.y / cell - .5, c.p.z / cell - .5}; const int x = int(std::floor(q.x)), y = int(std::floor(q.y)), z = int(std::floor(q.z)); double a = 0, n = 0; for (int e = 0; e < 8; e++) if (const auto f = g.find(id(x + (e & 1), y + (e >> 1 & 1), z + (e >> 2))); f != g.end()) { const double w = (e & 1 ? q.x - x : 1 - q.x + x) * (e >> 1 & 1 ? q.y - y : 1 - q.y + y) * (e >> 2 ? q.z - z : 1 - q.z + z) + 1e-6; a += f->second[2] * w; n += w; } if (n > 0) for (int s = 0; s < 2; s++) c.w[s] = float(jsMax(c.w[s], a / n * .3)); }
  }
  struct V4 { double x = 0, y = 0, z = 0, w = 0; int n = 0; };
};
static void upload(GMesh &g, const Piece &P, GLuint ao) {
  g.vao = newVao(); g.buf = mkBuf(P.v.data(), P.v.size() * 4); attr(0, 3, 36, 0); attr(1, 3, 36, 12); attr(2, 2, 36, 24); attr(3, 1, 36, 32); if (P.c.size()) { mkBuf(P.c.data(), P.c.size() * 4); attr(6, 4, 16, 0); } glBindBuffer(GL_ARRAY_BUFFER, ao); for (int k : {4, 5}) { glEnableVertexAttribArray(GLuint(k)); glVertexAttribPointer(GLuint(k), 4, GL_BYTE, GL_TRUE, 8, reinterpret_cast<const void *>(size_t((k - 4) * 4))); } glBindVertexArray(0); g.n = int(P.v.size() / 9);
}
void Renderer::surfaceTick(double dt, const V3 &eye, bool wait) { // once per picture. eye: the camera in the axes of the own plane; wait: do not begin yet, something else is more urgent
  for (auto &[p, o] : types) { if (!o.p || p->look.u[75 * 4] < .5f) continue; auto &b = bakes[p]; if (!b) { const double t0 = platNow(); b = std::make_shared<SurfaceBake>(); b->start(*p, o.cpu, full); b->prep = platNow() - t0; for (auto &P : b->ps) if (P->blades) blades[{p, P->k}] = P->blades; for (auto &[k, v] : b->thin) { Thin &t = thin[p][k]; t.g.vao = newVao(); t.g.buf = mkBuf(v.data(), v.size() * 4); attr(0, 3, 64, 0); attr(1, 3, 64, 12); attr(2, 2, 64, 24); attr(3, 1, 64, 32); attr(7, 4, 64, 36); attr(4, 3, 64, 52); glBindVertexArray(0); t.g.n = int(v.size() / 16); for (size_t i = 12; i < v.size(); i += 16) t.r = jsMin(t.r, v[i]); if (surfAll) platLog(fmt("%s: wires in %s: %d triangles", p->id.c_str(), k.c_str(), t.g.n / 3).c_str()); } b->thin.clear();
      for (auto &P : b->ps) { std::vector<int8_t> d(P->ix.size() * 8, 0); for (size_t i = 3; i < d.size(); i += 4) d[i] = 127; o.coarse[P->k] = o.m[P->k]; surfBuf[{p, P->k}] = mkBuf(d.data(), d.size(), GL_ARRAY_BUFFER, GL_DYNAMIC_DRAW); upload(o.m[P->k], *P, surfBuf[{p, P->k}]); P->vao = o.m[P->k].vao; }
      if (!surfAll) b->file = bakeFile(*p, "aussen", 0, full); if (!b->load()) b->plan(&*p == ty->p ? eye : V3{0, 0, -1e3}); } }
  bool busy = false; for (int own = 1; own >= 0; own--) for (auto &e : bakes) if (const Plane *const p = e.first; auto b = e.second) if (!b->done && (p == ty->p) == (own == 1) && !busy && (!wait || b->begun)) { // one plane after the other, the own one first
    busy = true; const bool first = !b->begun; if (first) { b->begun = true; b->born = platNow(); } if (surfAll) each(size_t(threads(0)), [&](size_t) { while (b->work()) {} });
#ifdef __EMSCRIPTEN__
    else for (const double t0 = platNow(), t1 = t0 + (full ? .006 : .004); platNow() < t1 && b->work();) {}
#else
    else if (first) { for (int i = threads(2); i > 0; i--) std::thread([b] { while (b->work()) {} }).detach(); } // they own all they need, so nobody waits for them, not even the end of the program
#endif
    bool all = true; for (auto &P : b->ps) { const int r = P->ready; if (r > P->up) { const auto &d = P->out[r - 1]; glBindBuffer(GL_ARRAY_BUFFER, surfBuf[{p, P->k}]); glBufferSubData(GL_ARRAY_BUFFER, 0, GLsizeiptr(d.size()), d.data()); P->up = r; } for (int i = 0; i < 2; i++) if (P->up > i) P->k01[i] = surfAll ? 1 : jsMin(P->k01[i] + dt * .8, 1); if (P->up == 2) P->k01[0] = jsMax(P->k01[0], P->k01[1]); all &= P->k01[1] >= 1 && P->k01[0] >= 1; }
    if (all && b->over) { b->done = true; platLog(fmt("%s: %d -> %d triangles, %d corners, shading outside after %.2f + %.2f s", p->id.c_str(), b->tris0, b->tris1, b->corners, b->prep, platNow() - b->born).c_str()); b->ps.clear(); b->fix = {}; b->gear = {}; b->todo = {}; b->bytes = {}; } }
}
void Renderer::surfaceFar(bool on) { if (!on || !ty->coarse.empty()) for (auto &[k, g] : ty->coarse) std::swap(ty->m[k], g); }
double Renderer::surfaceKnown(const Plane *p) const { auto b = bakes.find(p); return b == bakes.end() || !b->second || !b->second->done ? 0 : 1; }
bool Renderer::surfaceGrow(const PartDraw &p, const GMesh &g) { // while the shading of the plane fades in piece by piece. true: has drawn it
  const auto b = bakes.find(ty->p); if (b == bakes.end() || !b->second || b->second->done) return false; const GLint l = useProg(P_ac)["uAoK"]; for (auto &P : b->second->ps) if (P->k == p.k && P->vao == g.vao) { const int c = int(P->cut); const double *k = P->k01; glUniform1f(l, float(k[c ? 0 : 1])); if (!c || c >= g.n || k[0] == k[1]) return false; glBindVertexArray(g.vao); glDrawArrays(GL_TRIANGLES, 0, c); glUniform1f(l, float(k[1])); glDrawArrays(GL_TRIANGLES, c, g.n - c); return true; } glUniform1f(l, 1); return false;
}
// A wire gets at least about 1.5 pixels wide, with soft edges, and lets through what is behind it by as much as it has grown: a line that gets fainter with the distance, not a row of dots. Drawn after the sky, because it is blended
void Renderer::drawThin(const std::vector<PartDraw> &ps, const Mat4 &model, int pass, double inside, const V3 &base, double ambIn, double curv, double sunV) {
  const auto l = thin.find(ty->p); if (l == thin.end()) return; const double a = 1.15 * 2 * winT / jsMax(h, 1), L = hyp(hyp(model[12], model[13]), model[14]); if (!pass) { beginAc(model, 0, inside, base, ambIn, curv, sunV); glUniform1f(useProg(P_ac)["uThin"], float(a)); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); }
  for (auto &p : ps) if (const auto t = l->second.find(p.k); t != l->second.end() && !(inside > .5 && !p.k.compare(0, 4, "wipo"))) { const bool near_ = L * a < t->second.r * 2; /* it covers more than half: then the picture behind counts as the wire for blur and clouds */ if (pass == 3 && !near_) continue; partU(useProg(pass ? P_acD : P_ac), p); if (!pass) glDepthMask(near_); glBindVertexArray(t->second.g.vao); glDrawArrays(GL_TRIANGLES, 0, t->second.g.n); }
  flat(useProg(pass ? P_acD : P_ac)); if (!pass) { glUniform1f(useProg(P_ac)["uThin"], 0); glDisable(GL_BLEND); glDepthMask(GL_TRUE); }
}
// A fan that turns: each of the samples of a pixel sees the blades at another moment while the shutter is open, and the four pixels (blocks of 2 x 2, so that the shader can work out slopes) next to each other see four sets of moments: 16 in all, which is no longer a row of single blades. The resolve takes the mean over a cell of 4 x 4 pixels (on the spinner only when it turns fast), so that the four sets do not show as a pattern (tools/patches_surface.js). Browsers cannot choose the samples: there it stays sharp
bool Renderer::drawFan(const PartDraw &p, const GMesh &g, int pass, double inside) {
  if (!pass && surfaceGrow(p, g)) return true;
  if (WEB || pass || inside > .5 || fanA < .02 || q.msaa < 4 || msN < 4 || p.k.compare(0, 3, "fan")) return false; const auto b = blades.find({ty->p, p.k}); if (b == blades.end() || b->second < 5) return false; constexpr int N = 16; const double T = 2 * PI / b->second, st = jsMin(fanA, T) / N, gaps = jsMax(fanA / T - 1, 0) / N; /* evenly over the gap between two blades; what it turns beyond that in whole gaps, which only blurs what is painted on the spinner */
  const GLint u = useProg(P_ac)["uMsk"]; glBindVertexArray(g.vao); for (int i = 0; i < N; i++) { uM(uPart, M4::mul(p.m, M4::rot({0, 0, 1}, st * (i - (N - 1) * .5) + T * jsRound(gaps * (i - (N - 1) * .5))))); glUniform1i(u, 1 << (i >> 2) | ((i & 3) + 1) << 4 | (fanA > .3) << 7); glDrawArrays(GL_TRIANGLES, 0, g.n); } glUniform1i(u, 0); return true;
}
