#include "renderer.h"
#include "plane.h"
#include <algorithm>
#include <cstring>
#include <memory>
#include <unordered_map>
#include <unordered_set>
// How much of the sky each corner of a plane sees, for files with `finish` in [paint]: intakes, nozzles, wheel wells and the corners at wing roots and pylons get dark, and what is hidden there mirrors nothing (tools/patches_surface.js uses it).
// When a plane is seen for the first time, its meshes are cut finer and get for every corner: the middle of the open part of the sky and its share, for both sides, and for the materials from 70 the axis and the reach of the piece they belong to. The rays are spread over many pictures.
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
    if (b - a <= 6 || ch[ax] - cl[ax] < 1e-6) { q.l = a; q.n = b - a; return; } const int m = (a + b) / 2; std::nth_element(ix.begin() + a, ix.begin() + m, ix.begin() + b, [&](int x, int y) { const double u = mid(t[size_t(x)], ax), v = mid(t[size_t(y)], ax); return u < v || (u == v && x < y); });
    const int l = int(nd.size()); nd.push_back({}); nd.push_back({}); nd[size_t(k)].l = l; nd[size_t(k)].n = 0; split(l, a, m); split(l + 1, m, b);
  }
  int hit(const V3 &o, const V3 &d) const { // 0 nothing, 1 something, 2 the inside of a closed skin
    if (nd.empty()) return 0; int st[64], n = 0; st[n++] = 0; const double iv[3] = {1 / (std::fabs(d.x) > 1e-9 ? d.x : 1e-9), 1 / (std::fabs(d.y) > 1e-9 ? d.y : 1e-9), 1 / (std::fabs(d.z) > 1e-9 ? d.z : 1e-9)};
    while (n) { const Node &q = nd[size_t(st[--n])]; double t0 = 0, t1 = 1e9; for (int i = 0; i < 3; i++) { double a = (q.lo[i] - o[i]) * iv[i], b = (q.hi[i] - o[i]) * iv[i]; if (a > b) std::swap(a, b); if (a > t0) t0 = a; if (b < t1) t1 = b; } if (t0 > t1) continue;
      if (!q.n) { st[n++] = q.l; st[n++] = q.l + 1; continue; }
      for (int j = q.l; j < q.l + q.n; j++) { const Tri &c = t[size_t(j)]; const V3 p = V::cross(d, c.e2); const double det = V::dot(c.e1, p); if (std::fabs(det) < 1e-12) continue; const V3 s = o - c.a; const double u = V::dot(s, p) / det; if (u < 0 || u > 1) continue; const V3 r = V::cross(s, c.e1); const double v = V::dot(d, r) / det; if (v < 0 || u + v > 1) continue; if (V::dot(c.e2, r) / det > 1e-5) return c.skin && V::dot(c.n, d) > 0 ? 2 : 1; } }
    return 0;
  }
};
struct Corner { V3 p, n; bool skin; float w[2] = {1, 1}; V3 b[2]; bool bad[2] = {}; };
struct Piece { std::string k; std::vector<float> v; std::vector<float> c; std::vector<int> ix; std::vector<Corner> u; int kind = 0; /* 0 fixed, 1 gear, 2 moving part of an engine, 3 other */ Bvh own; Mat4 m; };
uint64_t key(const float *q, uint64_t h, int n, double s) { for (int i = 0; i < n; i++) { h ^= uint64_t(int64_t(std::llround(q[i] * s))) + 0x9e3779b97f4a7c15ull + (h << 6) + (h >> 2); h *= 0xff51afd7ed558ccdull; h ^= h >> 32; } return h; }
V3 apply(const Mat4 &m, const V3 &v) { return {m[0] * v.x + m[4] * v.y + m[8] * v.z + m[12], m[1] * v.x + m[5] * v.y + m[9] * v.z + m[13], m[2] * v.x + m[6] * v.y + m[10] * v.z + m[14]}; }
V3 turn(const Mat4 &m, const V3 &v) { return {m[0] * v.x + m[4] * v.y + m[8] * v.z, m[1] * v.x + m[5] * v.y + m[9] * v.z, m[2] * v.x + m[6] * v.y + m[10] * v.z}; }
bool glassy(int m) { return m == 6 || m == 20 || m == 61 || m == 65 || m == 66 || m == 84; }
bool engineMat(int m) { return m == 3 || (m >= 37 && m <= 39) || (m >= 70 && m <= 77) || m == 86; }
}
struct SurfaceBake {
  std::vector<std::unique_ptr<Piece>> ps; Bvh fix, gear; size_t part = 0, at = 0; bool done = false; double fade = 0, cost = 0; int tris0 = 0, tris1 = 0, corners = 0; std::vector<V3> dir;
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
    for (size_t i = 0; i < n; i++) { const float *q = &v[i * 9]; const int m = int(q[8] + .5f); if (m < 70) continue; float *c = &P.c[i * 4]; const B &b = box[root(int(i))];
      if (m == 74 || m == 75) { const B &h = blades(q[0]); const auto &l = edge[root(int(i))]; const int k = bin(q, h); float lo = l[size_t(k)].first, hi = l[size_t(k)].second; for (int j : {k - 1, k + 1}) if (hi - lo < 1e-3f && j >= 0 && j < 24) { lo = std::min(lo, l[size_t(j)].first); hi = std::max(hi, l[size_t(j)].second); } c[0] = float(h.mid(0)); c[1] = float(h.mid(1)); c[2] = hi - lo > 1e-4f ? (q[2] - lo) / (hi - lo) : .5f; c[3] = float((h.hi[1] - h.lo[1]) / 2); }
      else if (m == 78 || m == 79) { c[0] = float(b.mid(0)); c[1] = float(b.mid(1)); c[2] = float(b.mid(2)); c[3] = float((b.hi[1] - b.lo[1]) / 2); } else { c[0] = float(b.mid(0)); c[1] = float(b.mid(1)); c[2] = float(b.lo[2]); c[3] = float(b.hi[2]); } }
  }
  static void add(Bvh &b, const Piece &P) { auto at = [&](size_t i) { const float *q = &P.v[i * 9]; return apply(P.m, {q[0], q[1], q[2]}); }; for (size_t t = 0; t < P.v.size() / 9; t += 3) { const float *q = &P.v[t * 9]; if (glassy(int(q[8] + .5f))) continue; const V3 a = at(t), e1 = at(t + 1) - a, e2 = at(t + 2) - a; if (V::len(V::cross(e1, e2)) < 1e-10) continue; const V3 n{q[3] + q[12] + q[21], q[4] + q[13] + q[22], q[5] + q[14] + q[23]}; b.t.push_back({a, e1, e2, turn(P.m, n), q[6] < -8}); } }
  void start(const Plane &p, const std::map<std::string, std::vector<float>> &cpu) {
    const auto ac = makeAircraft(p); std::map<std::string, Mat4> up, down; ac->gearPos = 1; for (auto &q : planeParts(p, *ac, false)) down[q.k] = q.m; ac->gearPos = 0; for (auto &q : planeParts(p, *ac, false)) up[q.k] = q.m; const Rig &rig = rigOf(p); const double sz = p.look.size > 0 ? p.look.size : 20, L = clamp(sz * .012, .14, .60), Lc = clamp(sz * .0036, .05, .16);
    for (auto &[k, v] : cpu) { if (v.empty() || (!down.count(k) && !up.count(k))) continue; auto P = std::make_unique<Piece>(); P->k = k; P->v = v; P->m = down.count(k) ? down[k] : up[k]; tris0 += int(v.size() / 27); wheels(P->v); refine(P->v, L, Lc); tris1 += int(P->v.size() / 27); reach(*P);
      const bool gr = !down.count(k) || !up.count(k) || memcmp(&down[k], &up[k], sizeof(Mat4)); bool mv = false, eng = false; for (auto &m : rig.mv) if (m.part == k && !m.op.empty()) mv = true; for (size_t i = 8; i < v.size(); i += 27) eng |= engineMat(int(v[i] + .5f)); P->kind = gr ? 1 : !mv ? 0 : eng ? 2 : 3; if (k == "prop") P->kind = 3;
      if (k.compare(0, 4, "hole")) { if (P->kind == 0) add(fix, *P); else if (P->kind == 1) add(gear, *P); else { add(P->own, *P); P->own.build(); } }
      std::unordered_map<uint64_t, int> at; const size_t n = P->v.size() / 9; P->ix.resize(n); for (size_t i = 0; i < n; i++) { const float *q = &P->v[i * 9]; auto [e, neu] = at.emplace(key(q + 3, key(q, q[6] < -8 ? 3 : 5, 3, 4096), 3, 64), int(P->u.size())); if (neu) { Corner c; c.p = apply(P->m, {q[0], q[1], q[2]}); c.n = V::norm(turn(P->m, {q[3], q[4], q[5]})); c.skin = q[6] < -8; P->u.push_back(c); } P->ix[i] = e->second; } corners += int(P->u.size()); ps.push_back(std::move(P)); }
    fix.build(); gear.build(); const int N = 128; for (int i = 0; i < N; i++) { const double y = 1 - 2 * (i + .5) / N, r = std::sqrt(1 - y * y), a = i * 2.399963229728653; dir.push_back({r * std::cos(a), y, r * std::sin(a)}); }
  }
  void corner(const Piece &P, Corner &c) const { // the same rays for every corner: neighbours get neighbouring values
    double sum[2] = {}, open[2] = {}; int in[2] = {}, nr[2] = {}; const double e = .006; for (const V3 &d : dir) { const double q = V::dot(d, c.n); const int s = q < 0; if (s && c.skin) continue; const double w = std::fabs(q); sum[s] += w; nr[s]++; const V3 o = V::mad(V::mad(c.p, c.n, s ? -e : e), d, .002); int h = P.kind != 3 ? fix.hit(o, d) : 0; if (!h && P.kind == 1) h = gear.hit(o, d); if (!h && P.kind >= 2) h = P.own.hit(o, d); if (h) { in[s] += h == 2; continue; } open[s] += w; c.b[s] = V::mad(c.b[s], d, w); }
    for (int s = 0; s < 2; s++) if (sum[s] > 0) { c.w[s] = float(open[s] / sum[s]); const double l = V::len(c.b[s]); c.b[s] = l > 1e-6 ? c.b[s] * (1 / l) : V3{}; c.bad[s] = in[s] * 3 > nr[s]; }
  }
  bool step(double secs) { // true when everything is known
    const double t0 = platNow(); while (part < ps.size()) { Piece &P = *ps[part]; while (at < P.u.size()) { for (size_t e = std::min(at + 64, P.u.size()); at < e; at++) corner(P, P.u[at]); if (platNow() - t0 > secs) { cost += platNow() - t0; return false; } } mend(P); part++; at = 0; } cost += platNow() - t0; return done = true;
  }
  static void mend(Piece &P) { // a corner inside another body would pull darkness out into the visible part: it takes the value of its neighbours
    for (int s = 0; s < 2; s++) for (int it = 0; it < 4; it++) { std::vector<V4> q(P.u.size()); bool any = false; for (size_t t = 0; t < P.ix.size(); t += 3) for (int e = 0; e < 3; e++) { Corner &a = P.u[size_t(P.ix[t + size_t(e)])]; if (!a.bad[s]) continue; any = true; for (int f = 1; f < 3; f++) { const Corner &b = P.u[size_t(P.ix[t + size_t((e + f) % 3)])]; if (!b.bad[s]) { V4 &o = q[size_t(P.ix[t + size_t(e)])]; o.x += b.b[s].x * b.w[s]; o.y += b.b[s].y * b.w[s]; o.z += b.b[s].z * b.w[s]; o.w += b.w[s]; o.n++; } } } if (!any) break; for (size_t i = 0; i < q.size(); i++) if (q[i].n) { Corner &a = P.u[i]; a.w[s] = float(q[i].w / q[i].n); const V3 b{q[i].x, q[i].y, q[i].z}; const double l = V::len(b); a.b[s] = l > 1e-6 ? b * (1 / l) : a.n * (s ? -1 : 1); a.bad[s] = false; } }
  }
  struct V4 { double x = 0, y = 0, z = 0, w = 0; int n = 0; };
};
static void upload(GMesh &g, const Piece &P, GLuint ao) {
  if (g.vao) { glDeleteVertexArrays(1, &g.vao); glDeleteBuffers(1, &g.buf); } g.vao = newVao(); g.buf = mkBuf(P.v.data(), P.v.size() * 4); attr(0, 3, 36, 0); attr(1, 3, 36, 12); attr(2, 2, 36, 24); attr(3, 1, 36, 32); if (P.c.size()) { mkBuf(P.c.data(), P.c.size() * 4); attr(6, 4, 16, 0); } glBindBuffer(GL_ARRAY_BUFFER, ao); for (int k : {4, 5}) { glEnableVertexAttribArray(GLuint(k)); glVertexAttribPointer(GLuint(k), 4, GL_BYTE, GL_TRUE, 8, reinterpret_cast<const void *>(size_t((k - 4) * 4))); } glBindVertexArray(0); g.n = int(P.v.size() / 9);
}
static std::vector<int8_t> packed(const Piece &P, bool known) { std::vector<int8_t> d(P.ix.size() * 8); const Mat4 &m = P.m; for (size_t i = 0; i < P.ix.size(); i++) { const Corner &c = P.u[size_t(P.ix[i])]; for (int s = 0; s < 2; s++) { V3 b = c.b[s]; b = {m[0] * b.x + m[1] * b.y + m[2] * b.z, m[4] * b.x + m[5] * b.y + m[6] * b.z, m[8] * b.x + m[9] * b.y + m[10] * b.z}; int8_t *o = &d[i * 8 + size_t(s) * 4]; if (!known) { o[0] = o[1] = o[2] = 0; o[3] = 127; } else { for (int k = 0; k < 3; k++) o[k] = int8_t(std::lround(clamp(b[k], -1, 1) * 127)); o[3] = int8_t(std::lround(std::sqrt(clamp(c.w[s], 0, 1)) * 127)); } } } return d; }
void Renderer::surfaceTick(double dt) { // once per picture
  for (auto &[p, o] : types) { if (!o.p || p->look.u[75 * 4] < .5f) continue; auto &b = bakes[p]; if (!b) { b = std::make_shared<SurfaceBake>(); b->start(*p, o.cpu); for (auto &P : b->ps) { const auto d = packed(*P, false); surfBuf[{p, P->k}] = mkBuf(d.data(), d.size(), GL_ARRAY_BUFFER, GL_DYNAMIC_DRAW); upload(o.m[P->k], *P, surfBuf[{p, P->k}]); } } }
  double left = surfAll ? 1e9 : .006; for (int own = 1; own >= 0; own--) for (auto &[p, b] : bakes) { if ((&*types[p].p == ty->p) != (own == 1) || !b) continue; if (!b->done && left > 0) { const double t0 = platNow(); if (b->step(left)) { for (auto &P : b->ps) { const auto d = packed(*P, true); glBindBuffer(GL_ARRAY_BUFFER, surfBuf[{p, P->k}]); glBufferSubData(GL_ARRAY_BUFFER, 0, GLsizeiptr(d.size()), d.data()); } b->ps.clear(); b->fix = {}; b->gear = {}; if (surfAll) platLog(fmt("%s: %d -> %d triangles, %d corners, %.2f s", p->id.c_str(), b->tris0, b->tris1, b->corners, b->cost).c_str()); } left -= platNow() - t0; } else if (b->done) b->fade = surfAll ? 1 : jsMin(b->fade + dt * .8, 1); if (b->done && surfAll) b->fade = 1; }
}
double Renderer::surfaceKnown(const Plane *p) const { auto b = bakes.find(p); return b == bakes.end() || !b->second ? 0 : b->second->fade; }
