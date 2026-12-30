#include "cabinlight.h"
#include "plane.h"
#include "platform.h"
#include <algorithm>
#include <cstring>
#ifdef __EMSCRIPTEN__ // no threads there: the work stops every few milliseconds and goes on in the next picture. -DSLICED does the same elsewhere, to test it
#define SLICED
#endif
#ifdef SLICED
#if __has_include(<coroutine>)
#include <coroutine>
namespace co = std;
#else // Emscripten 3.1.6
#pragma clang diagnostic ignored "-Wdeprecated-experimental-coroutine"
#include <experimental/coroutine>
namespace co = std::experimental;
#endif
#else
#include <atomic>
#include <thread>
#endif
bool glazed(const float *u, int m, const V3 &p, const V3 &n, double mg) {
  auto G = [&](int i, int k) { return double(u[i * 4 + k]); }; const double x = std::fabs(p.x), y = p.y, z = p.z;
  if (m == 30) { // airliner: panes as angles around a point in the nose
    if (z >= G(10, 0) + mg) return false; const double az = std::atan2(x, -(z - G(10, 1)));
    if (G(99, 3) > .5) { // panes from their corners (`pane1` to `pane3`)
      const double r = hyp(x, z - G(10, 1)); double d = -1; for (int k = 0; k < 3; k++) { if (G(99 + k, 3) < .5) continue; double e = 1e3; for (int i = 0; i < 6; i++) { const int a = i * 2, b = (i + 1) % 6 * 2; const double ax = u[360 + k * 12 + a], ay = u[361 + k * 12 + a], ex = (u[360 + k * 12 + b] - ax) * r, ey = u[361 + k * 12 + b] - ay, l = hyp(ex, ey); if (l > 1e-6) e = jsMin(e, ((az - ax) * r * ey - (y - ay) * ex) / l); } d = jsMax(d, e); } return d > -mg; }
    const double lo = G(10, 2) + G(12, 2) * az, hi = G(10, 3) - G(12, 3) * jsMax(az - .8, 0), dy = jsMin(y - lo, hi - y); double d = -1; d = jsMax(d, jsMin(az - G(11, 0), G(11, 1) - az) * 2.1); d = jsMax(d, jsMin(az - G(11, 2), G(11, 3) - az) * 1.9); d = jsMax(d, jsMin(az - G(12, 0), G(12, 1) - (y - G(10, 2)) * .18 - az) * 1.7); return jsMin(d, dy) > .02 - mg; }
  if (m == 0) { // Cessna: two windows on each side, windscreen, rear window
    auto poly = [&](int a) { const V2 v[4] = {{G(a, 0), G(a, 1)}, {G(a, 2), G(a, 3)}, {G(a + 1, 0), G(a + 1, 1)}, {G(a + 1, 2), G(a + 1, 3)}}; double r = 1e3; for (int i = 0; i < 4; i++) { const V2 &s = v[i], &t = v[(i + 1) & 3]; const double ex = t.x - s.x, ey = t.y - s.y, l = hyp(ex, ey); if (l > 0) r = jsMin(r, ((z - s.x) * -ey + (y - s.y) * ex) / l); } return r; };
    double w = -1; if (std::fabs(n.x) > .35) w = jsMax(poly(48), poly(50)); if (z < G(56, 0) + mg && y > G(56, 1) - mg && (std::fabs(n.z) > .25 || std::fabs(n.y) > .35) && std::fabs(n.x) < .93) w = jsMax(w, jsMin(jsMin(G(56, 3) - x, y - G(56, 1) - .015), G(56, 2) - y)); if (z > G(57, 0) - .08 - mg && z < G(57, 1) + .13 + mg && std::fabs(n.y) > .25) w = jsMax(w, jsMin(jsMin(G(57, 2) - x - .06 * (z - G(57, 0) + .1), z - G(57, 0)), G(57, 1) - z)); return w > .015 - mg; }
  return false;
}
namespace {
struct F3 { float x, y, z; }; inline F3 f3(const V3 &a) { return {float(a.x), float(a.y), float(a.z)}; } inline F3 operator-(F3 a, F3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; } inline float dot(F3 a, F3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; } inline F3 cross(F3 a, F3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; } inline float at(const F3 &a, int k) { return k == 0 ? a.x : k == 1 ? a.y : a.z; }
struct Tri { F3 a, e1, e2, n; short m; bool hid; }; // hid: hull the pilot does not see; it may run through the room, because the cockpits are not modelled to its millimetre
struct Node { F3 lo, hi; int i, c; }; // c > 0: leaf with triangles i ... i + c, otherwise the children are at i and i + 1
struct Bvh {
  std::vector<Tri> t; std::vector<Node> N; const float *u = nullptr; bool own = false; // own: the cockpit has glass of its own in every window, so the painted windows of the hidden hull are not needed as walls
  std::vector<F3> lo, hi, ct; std::vector<int> ix; struct S { int node, a, b; }; std::vector<S> st;
  void begin() {
    const int n = int(t.size()); lo.resize(n); hi.resize(n); ct.resize(n); ix.resize(n); for (int i = 0; i < n; i++) { const Tri &q = t[i]; const F3 b{q.a.x + q.e1.x, q.a.y + q.e1.y, q.a.z + q.e1.z}, c{q.a.x + q.e2.x, q.a.y + q.e2.y, q.a.z + q.e2.z}; lo[i] = {std::min({q.a.x, b.x, c.x}), std::min({q.a.y, b.y, c.y}), std::min({q.a.z, b.z, c.z})}; hi[i] = {std::max({q.a.x, b.x, c.x}), std::max({q.a.y, b.y, c.y}), std::max({q.a.z, b.z, c.z})}; ct[i] = {(lo[i].x + hi[i].x) / 2, (lo[i].y + hi[i].y) / 2, (lo[i].z + hi[i].z) / 2}; ix[i] = i; }
    N.reserve(size_t(n) + 8); N.push_back({{}, {}, 0, n}); st = {{0, 0, n}};
  }
  bool more() { // one box further; false: finished
    if (st.empty()) { const size_t n = t.size(); std::vector<Tri> o(n); for (size_t i = 0; i < n; i++) o[i] = t[size_t(ix[i])]; t.swap(o); lo = hi = ct = {}; ix = {}; return false; }
    struct Bx { F3 l{1e9f, 1e9f, 1e9f}, h{-1e9f, -1e9f, -1e9f}; void add(F3 a, F3 b) { l = {std::min(l.x, a.x), std::min(l.y, a.y), std::min(l.z, a.z)}; h = {std::max(h.x, b.x), std::max(h.y, b.y), std::max(h.z, b.z)}; } float area() const { const F3 d = h - l; return d.x < 0 ? 0 : d.x * d.y + d.y * d.z + d.z * d.x; } };
    {
      const S s = st.back(); st.pop_back(); Bx b, c; for (int i = s.a; i < s.b; i++) { b.add(lo[ix[i]], hi[ix[i]]); c.add(ct[ix[i]], ct[ix[i]]); } N[s.node] = {b.l, b.h, s.a, s.b - s.a}; if (s.b - s.a <= 4) return true; float best = 1e30f; int ax = -1, cut = 0; constexpr int B = 12;
      for (int k = 0; k < 3; k++) { const float l = at(c.l, k), w = at(c.h, k) - l; if (w < 1e-6f) continue; Bx q[B]; int cn[B] = {}; for (int i = s.a; i < s.b; i++) { const int j = std::min(B - 1, int((at(ct[ix[i]], k) - l) / w * B)); cn[j]++; q[j].add(lo[ix[i]], hi[ix[i]]); } float ra[B]; int rn[B]; Bx r; int m = 0; for (int j = B - 1; j > 0; j--) { if (cn[j]) r.add(q[j].l, q[j].h); m += cn[j]; ra[j] = r.area(); rn[j] = m; } Bx e; m = 0; for (int j = 1; j < B; j++) { if (cn[j - 1]) e.add(q[j - 1].l, q[j - 1].h); m += cn[j - 1]; const float v = e.area() * m + ra[j] * rn[j]; if (m && rn[j] && v < best) { best = v; ax = k; cut = j; } } }
      if (ax < 0 || best >= b.area() * (s.b - s.a) * 1.5f) { if (s.b - s.a <= 16) return true; ax = -1; } int m; if (ax >= 0) { const float l = at(c.l, ax), w = at(c.h, ax) - l; m = int(std::partition(ix.begin() + s.a, ix.begin() + s.b, [&](int i) { return std::min(B - 1, int((at(ct[i], ax) - l) / w * B)) < cut; }) - ix.begin()); } else m = (s.a + s.b) / 2;
      const int k = int(N.size()); N[s.node].i = k; N[s.node].c = 0; N.push_back({}); N.push_back({}); st.push_back({k, s.a, m}); st.push_back({k + 1, m, s.b}); }
    return true;
  }
  // Look: light, hidden hull does not count. Way: is there a way from here to there; the glass counts as wall, and so do the painted windows if there is none (own). Hull: only hidden hull, outside its windows
  // last: triangle that was in the way of a similar ray, tried first; the answer to "any" stays the same
  enum Mode { Look, Way, Hull }; int hit(F3 o, F3 d, float &T, Mode mode, bool any, int *last = nullptr) const {
    auto tri = [&](int i) { const Tri &t_ = t[i]; if (mode == Hull ? !t_.hid : mode == Look ? t_.hid || t_.m == 61 : t_.hid && own) return false; const F3 h = cross(d, t_.e2); const float a = dot(t_.e1, h); if (std::fabs(a) < 1e-14f) return false; const float f = 1 / a; const F3 s = o - t_.a; const float U = f * dot(s, h); if (U < 0 || U > 1) return false; const F3 g = cross(s, t_.e1); const float V = f * dot(d, g); if (V < 0 || U + V > 1) return false; const float w = f * dot(t_.e2, g); if (w < 1e-4f || w >= T) return false; if (t_.hid && (mode == Hull) == glazed(u, t_.m, {double(o.x + d.x * w), double(o.y + d.y * w), double(o.z + d.z * w)}, {t_.n.x, t_.n.y, t_.n.z}, .10)) return false; T = w; return true; };
    if (last && *last >= 0 && tri(*last)) return *last;
    const F3 iv{1 / (d.x == 0 ? 1e-12f : d.x), 1 / (d.y == 0 ? 1e-12f : d.y), 1 / (d.z == 0 ? 1e-12f : d.z)}; int st[64], sp = 0, k = 0, r = -1; auto box = [&](const Node &q) { const float x0 = (q.lo.x - o.x) * iv.x, x1 = (q.hi.x - o.x) * iv.x, y0 = (q.lo.y - o.y) * iv.y, y1 = (q.hi.y - o.y) * iv.y, z0 = (q.lo.z - o.z) * iv.z, z1 = (q.hi.z - o.z) * iv.z; const float a = std::max(std::max(std::min(x0, x1), std::min(y0, y1)), std::max(std::min(z0, z1), 0.f)), b = std::min(std::min(std::max(x0, x1), std::max(y0, y1)), std::min(std::max(z0, z1), T)); return a <= b ? a : 1e30f; };
    if (N.empty() || box(N[0]) > 1e29f) return -1;
    for (;;) {
      const Node &q = N[k]; if (q.c) { for (int i = q.i; i < q.i + q.c; i++) if (tri(i)) { r = i; if (any) { if (last) *last = i; return r; } } }
      else { const float a = box(N[q.i]), b = box(N[q.i + 1]); if (a < 1e29f || b < 1e29f) { if (a < 1e29f && b < 1e29f) { st[sp++] = a < b ? q.i + 1 : q.i; k = a < b ? q.i : q.i + 1; } else k = a < 1e29f ? q.i : q.i + 1; if (sp > 62) sp = 62; continue; } }
      if (!sp) return r; k = st[--sp];
    }
  }
};
#ifdef SLICED
double sliceEnd = 0; struct Slices { struct promise_type { Slices get_return_object() { return {co::coroutine_handle<promise_type>::from_promise(*this)}; } co::suspend_always initial_suspend() { return {}; } co::suspend_always final_suspend() noexcept { return {}; } void return_void() {} void unhandled_exception() {} }; co::coroutine_handle<promise_type> h; };
#define PAUSE if (platNow() > sliceEnd) co_await co::suspend_always{}
#define PARALLEL(n, ...) { auto f_ = __VA_ARGS__; for (int i_ = 0, n_ = (n); i_ < n_; i_++) { f_(i_); PAUSE; } }
constexpr int CH = 64; // points at a time
#else
thread_local int crew = 0; // threads at most, 0: one for each core
template <class F> void parallel(int n, F f) { // every number once, on all cores
  std::atomic<int> k{0}; auto run = [&] { for (int i; (i = k++) < n;) f(i); }; const int c = crew ? crew : std::clamp(int(std::thread::hardware_concurrency()), 1, 16); std::vector<std::thread> t; for (int i = 1; i < c; i++) t.emplace_back(run); run(); for (auto &x : t) x.join();
}
#define PAUSE (void)0
#define PARALLEL(n, ...) parallel(n, __VA_ARGS__)
constexpr int CH = 1024;
#endif
float albedo(const float *u, int m) { // roughly: what the surfaces give back into the room
  if (m >= 53 && m <= 58) { const float *c = u + (m + 29) * 4; if (c[3] > .5f) return (c[0] + c[1] + c[2]) / 3; }
  switch (m) { case 3: case 5: case 9: case 44: return .035f; case 4: case 41: case 48: return .35f; case 7: case 50: return .33f; case 8: case 22: case 42: case 43: case 63: return .13f; case 40: return u[52 * 4 + 3] > .5f ? (u[208] + u[209] + u[210]) / 3 : .21f; case 45: return u[355] > .5f ? (u[352] + u[353] + u[354]) / 3 : .6f; case 46: return u[223] > .5f ? (u[220] + u[221] + u[222]) / 3 : .32f; case 10: case 19: return .12f; case 47: case 49: case 52: case 64: return .06f; case 51: return .20f; case 0: case 1: case 30: return .5f; default: return .2f; }
}
}
struct CabinJob {
  LightGrid g, rough; Bvh B; std::vector<float> u; V3 eye, lo, hi; int quality; bool liner, wait; std::vector<V3> strip; double t0; std::function<void(const LightGrid &)> then; bool begun = false;
#ifdef SLICED
  int have = 0; Slices run{}; ~CabinJob() { if (run.h) run.h.destroy(); }
#else
  std::atomic<int> have{0};
#endif
};
static void collect(CabinJob &J, const std::vector<CabinPart> &parts) { // copies the triangles around the pilot: nothing else of the plane is needed afterwards
  LightGrid &g = J.g; Bvh &B = J.B; const float *u = J.u.data(); const V3 &eye = J.eye; B.u = u; V3 lo{1e9, 1e9, 1e9}, hi{-1e9, -1e9, -1e9}; const V3 far{2.6, 2.2, 3.6}, R{9, 7, 12};
  for (auto &p : parts) for (size_t i = 0; i + 27 <= p.v->size(); i += 27) {
    const float *q = p.v->data() + i; const int m = int(q[8] + .5f); if (m == 20 || m == 21 || m == 6 || m == 65 || m == 66) continue; V3 c[3]; bool nah = false; for (int j = 0; j < 3; j++) { const float *w = q + j * 9; for (int k = 0; k < 3; k++) c[j][k] = p.m[k] * w[0] + p.m[4 + k] * w[1] + p.m[8 + k] * w[2] + p.m[12 + k]; }
    V3 a = c[0], b = c[0]; for (auto &e : c) for (int k = 0; k < 3; k++) { a[k] = jsMin(a[k], e[k]); b[k] = jsMax(b[k], e[k]); } nah = true; for (int k = 0; k < 3; k++) nah &= a[k] < eye[k] + R[k] && b[k] > eye[k] - R[k]; if (!nah) continue;
    if (p.in) for (auto &e : c) { bool ok = true; for (int k = 0; k < 3; k++) ok &= std::fabs(e[k] - eye[k]) < far[k]; if (ok) for (int k = 0; k < 3; k++) { lo[k] = jsMin(lo[k], e[k]); hi[k] = jsMax(hi[k], e[k]); } }
    const V3 n = V::norm(V::cross(c[1] - c[0], c[2] - c[0])); if (V::len(V::cross(c[1] - c[0], c[2] - c[0])) < 1e-12) continue; B.t.push_back({f3(c[0]), f3(c[1] - c[0]), f3(c[2] - c[0]), f3(n), short(m), (m == 30 && std::max({c[0].z, c[1].z, c[2].z}) < u[13 * 4]) || (m == 0 && std::min({c[0].z, c[1].z, c[2].z}) > u[59 * 4] && std::max({c[0].z, c[1].z, c[2].z}) < u[59 * 4 + 1])}); }
  for (int k = 0; k < 3; k++) { static const double A[3] = {.55, 1.05, .8}, C[3] = {.55, .45, .7}; lo[k] = jsMin(lo[k], eye[k] - A[k]); hi[k] = jsMax(hi[k], eye[k] + C[k]); } g.mid = (lo + hi) * .5; g.rad = V::len(hi - lo) * .5; g.tris = B.t.size(); J.lo = lo; J.hi = hi;
}
static void stripAt(const CabinJob &j, LightGrid &g) { // the light strip under the glareshield: where the plane file says, otherwise at the place that fits the built-in airliner
  const V3 e = j.eye; if (j.strip.size() > 1) { g.strip = true; g.lp[1] = j.strip[0]; g.lp[2] = j.strip[1]; } else if ((g.strip = j.liner)) { g.lp[1] = {-.95, e.y - .37, e.z - .38}; g.lp[2] = {.95, e.y - .37, e.z - .38}; }
}
#ifdef SLICED
static Slices work(CabinJob &J) {
#else
static void work(CabinJob &J) {
#endif
  Bvh &B = J.B; const float *u = J.u.data(); const V3 &eye = J.eye; const int quality = J.quality; const bool liner = J.liner; const V3 lo = J.lo, hi = J.hi; B.begin(); while (B.more()) PAUSE;
#ifdef __EMSCRIPTEN__
  const int CAP = quality ? 60000 : 25000, RAYS = quality ? 48 : 32;
#else
  const int CAP = quality > 1 ? 160000 : quality ? 90000 : 40000, RAYS = quality > 1 ? 96 : 64;
#endif
  { // glass in every window? Then all rays from the head to the sky meet it. If one window lacks it (or all do), the painted ones stay walls, otherwise the room would run out into the open there
    B.own = true; int sky = 0, gl = 0; for (int sd : {1, -1}) for (int i = 0; i < 4096; i++) { if (!(i & 63)) PAUSE; const double y = 1 - (i + .5) * 2 / 4096, s = std::sqrt(1 - y * y), a = i * 2.399963; const F3 o = f3({eye.x * sd, eye.y, eye.z}), d = f3({std::cos(a) * s, y, std::sin(a) * s}); float T = 1e9f; if (B.hit(o, d, T, Bvh::Look, true) >= 0 || B.hit(o, d, T, Bvh::Hull, true) >= 0) continue; sky++; T = 3; gl += B.hit(o, d, T, Bvh::Way, true) >= 0; } B.own = sky && gl > sky * .98; }
  for (int stage = J.wait ? 1 : 0; stage < 2; stage++) { // first a rough grid: after a thirtieth of the time the light is about right
  LightGrid &g = stage ? J.g : J.rough; const int cap = stage ? CAP : 5000, NR = stage ? RAYS : 24; g.mid = J.g.mid; g.rad = J.g.rad; g.tris = J.g.tris;
  const V3 sz = hi - lo; g.cell = jsMax(std::cbrt(sz.x * sz.y * sz.z / cap), .035); for (int k = 0; k < 3; k++) g.n[k] = int(std::ceil(sz[k] / g.cell)) + 3; g.lo = lo - V3{g.cell, g.cell, g.cell}; const int X = g.n[0], Y = g.n[1], Z = g.n[2], N = X * Y * Z; auto id = [&](int x, int y, int z) { return (z * Y + y) * X + x; }; auto pos = [&](int i) { return V3{g.lo.x + (i % X) * g.cell, g.lo.y + (i / X % Y) * g.cell, g.lo.z + (i / X / Y) * g.cell}; };
  // which points lie in the cockpit: a way without a wall leads to them from the pilot's head
  std::vector<char> in(N, 0), link(N, 1); { int c[3]; for (int k = 0; k < 3; k++) c[k] = std::clamp(int(jsRound((eye[k] - g.lo[k]) / g.cell)), 0, g.n[k] - 1); std::vector<int> q{id(c[0], c[1], c[2])}; in[q[0]] = 1; for (size_t h = 0; h < q.size(); h++) { if (!(h & 255)) PAUSE; const int i = q[h], x = i % X, y = i / X % Y, z = i / X / Y; static const int D[6][3] = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}}; for (auto &d : D) { const int a = x + d[0], b = y + d[1], e = z + d[2]; if (a < 0 || b < 0 || e < 0 || a >= X || b >= Y || e >= Z) continue; const int j = id(a, b, e); float T = 1; const V3 dv{d[0] * g.cell, d[1] * g.cell, d[2] * g.cell}; if (B.hit(f3(pos(i)), f3(dv), T, Bvh::Way, true) >= 0) continue; link[i] |= char(2 << (&d - D)); if (in[j]) continue; in[j] = 1; q.push_back(j); } } g.open = q.size(); }
  { // hollows behind the lining are dark and must not count: only what is seen from several of many places that are seen from the head belongs to the room, a look through a slit is not enough
    const V3 e = eye; std::vector<char> s(N, 0); auto free = [&](const V3 &a, const V3 &b, int &last) { const V3 d = b - a; float T = 1; return B.hit(f3(a), f3(d), T, Bvh::Way, true, &last) < 0; }; std::vector<V3> P1{e}; if (liner && std::fabs(eye.x) > .2) P1.push_back({-eye.x, eye.y, eye.z}); P1.push_back(e + V3{0, -.25, .05}); PARALLEL((N + CH - 1) / CH, [&](int b) { int last[3] = {-1, -1, -1}; for (int i = b * CH; i < std::min(N, b * CH + CH); i++) if (in[i]) for (auto &q : P1) if (free(q, pos(i), last[&q - P1.data()])) { s[i] = 1; break; } });
    std::vector<int> l; for (int i = 0; i < N; i++) if (s[i]) l.push_back(i); Rng R(7); std::vector<V3> P2; if (l.size()) for (int k = 0; k < 90; k++) P2.push_back(pos(l[std::min(l.size() - 1, size_t(R() * double(l.size())))])); PARALLEL((N + CH - 1) / CH, [&](int b) { int last[90]; std::fill_n(last, 90, -1); for (int i = b * CH; i < std::min(N, b * CH + CH); i++) if (in[i]) { int n = 0; const V3 p = pos(i); for (auto &q : P2) if (V::len(q - p) < 1.6 && free(q, p, last[&q - P2.data()]) && ++n == 5) break; s[i] = n == 5; } }); in.swap(s); g.open = 0; for (char c : in) g.open += c != 0; }
  std::vector<int> pts; for (int i = 0; i < N; i++) if (in[i]) pts.push_back(i); const int M = int(pts.size()); 
  // Eight sets of directions, a different one for each corner of a cube of 2 x 2 x 2 points: every eighth point of one fine spiral. The smoothing below weighs the eight alike, so a place gets the light of 8 * NR rays instead of NR. With one set for all, a window far away falls between the rays of a whole region at once, and that shows as dark clouds
  std::vector<F3> dirs(size_t(NR) * 8); for (int i = 0; i < NR * 8; i++) { const double y = 1 - (i + .5) * 2 / (NR * 8), s = std::sqrt(1 - y * y), a = i * 2.399963; dirs[size_t(i % 8) * NR + i / 8] = f3({std::cos(a) * s, y, std::sin(a) * s}); } auto dirOf = [&](int i) { return &dirs[size_t((i % X & 1) + (i / X % Y & 1) * 2 + (i / X / Y & 1) * 4) * NR]; };
  struct Hit { int cell, tri; }; std::vector<Hit> H(size_t(M) * NR); PARALLEL((M + CH / 4 - 1) / (CH / 4), [&](int b) { for (int q = b * (CH / 4); q < std::min(M, (b + 1) * (CH / 4)); q++) { const V3 p = pos(pts[q]); const F3 *dir = dirOf(pts[q]); for (int r = 0; r < NR; r++) { float T = 1e9f; const F3 d = dir[r]; const int t = B.hit(f3(p), d, T, Bvh::Look, false); Hit h{-1, t}; if (t < 0) { T = 1e9f; if (B.hit(f3(p), d, T, Bvh::Hull, true) >= 0) h.tri = -2; } if (t >= 0) for (float bk : {.6f, 1.4f}) { const float w = T - float(g.cell) * bk; int c[3]; bool ok = w > 0; for (int k = 0; k < 3; k++) { c[k] = int(std::floor((p[k] + at(d, k) * w - g.lo[k]) / g.cell + .5)); ok &= c[k] >= 0 && c[k] < g.n[k]; } if (ok && in[id(c[0], c[1], c[2])]) { h.cell = id(c[0], c[1], c[2]); break; } } H[size_t(q) * NR + r] = h; } } });
  std::vector<float> a(size_t(N) * 4, 0), b; for (int pass = 0; pass < 4; pass++) { b = a; PARALLEL((M + CH - 1) / CH, [&](int bl) { for (int q = bl * CH; q < std::min(M, bl * CH + CH); q++) { double s[4] = {}; const F3 *dir = dirOf(pts[q]); for (int r = 0; r < NR; r++) { const Hit &h = H[size_t(q) * NR + r]; const F3 d = dir[r]; double v = h.tri == -2 ? 0 : 1; if (h.tri >= 0) { v = 0; if (pass) { const Tri &t = B.t[h.tri]; const double al = albedo(u, t.m); if (h.cell < 0) v = al * .3; else { const float *e = &b[size_t(h.cell) * 4]; const double k = dot(t.n, d) > 0 ? -1 : 1; v = al * jsMax(e[0] + 2 * k * (e[1] * t.n.x + e[2] * t.n.y + e[3] * t.n.z), 0); } } } s[0] += v; s[1] += v * d.x; s[2] += v * d.y; s[3] += v * d.z; } for (int k = 0; k < 4; k++) a[size_t(pts[q]) * 4 + k] = float(s[k] / NR); } }); }
  { // dome light 6 cm under the ceiling. In an airliner in the middle, at the first place behind the pilots where the ceiling is as high as further back: right behind the head may hang an overhead panel, below which the lamp would leave everything above dark
    auto roof = [&](double z) { float T = 1.5f; B.hit(f3(eye + V3{liner ? -eye.x : 0, 0, z}), {0, 1, 0}, T, Bvh::Look, false); return double(T); }; double z = .25, T = roof(z);
    if (liner) { double t[13], q[13] = {}, top = 0; for (int k = 0; k < 13; k++) { t[k] = roof(.15 + k * .1); if (t[k] >= 1.5) t[k] = 0; } for (int k = 1; k < 12; k++) top = jsMax(top, q[k] = jsMin(t[k], jsMin(t[k - 1], t[k + 1]))); /* room around the lamp */ for (int k = 1; k < 12 && top > 0; k++) if (q[k] > top - .04) { z = .15 + k * .1; T = q[k]; break; } }
    g.lp[0] = eye + V3{liner ? -eye.x : 0, T < 1.5 ? clamp(T - .06, .15, .9) : .12, z}; /* without a roof: a lamp beside the head */ }
  { // glareshield: what lies less than half a metre below the eye half a metre to a metre ahead, the middle one of all heights found, so a handle or a yoke does not count
    std::vector<float> t; for (int k = 0; k < 17; k++) { float T = .5f; if (B.hit(f3(eye + V3{0, 0, -.5 - k * .04}), {0, -1, 0}, T, Bvh::Look, false) >= 0) t.push_back(T); } std::sort(t.begin(), t.end()); g.shield = eye.y - (t.size() ? double(t[t.size() / 2]) : .5); }
  stripAt(J, g); g.lamp.assign(size_t(N) * 2, 0); PARALLEL((M + CH - 1) / CH, [&](int bl) { int last[16]; std::fill_n(last, 16, -1); for (int q = bl * CH; q < std::min(M, bl * CH + CH); q++) { const V3 p = pos(pts[q]); float *o = &g.lamp[size_t(pts[q]) * 2]; auto sees = [&](const V3 &l, int &la) { const V3 d = l - p; float T = .97f; return B.hit(f3(p), f3(d), T, Bvh::Way, true, &la) < 0 ? 1.f : 0.f; }; for (int k = 0; k < 4; k++) o[0] += .25f * sees(g.lp[0] + V3{k & 1 ? .04 : -.04, -.01, k & 2 ? .04 : -.04}, last[k]); if (g.strip) for (int k = 0; k < 12; k++) o[1] += sees(V::lerp(g.lp[1], g.lp[2], (k + .5) / 12), last[4 + k]) / 12; } });
  for (int pass = 0; pass < 6; pass++) { // smoothed along x, y, z and once more, a quarter from each side, but never through a wall: what a wall cuts off the point gives itself. After three passes even and odd points count the same, see the directions
    b = a; const std::vector<float> lb = g.lamp; const int k = pass % 3, st = k == 0 ? 1 : k == 1 ? X : X * Y; PARALLEL((M + 4095) / 4096, [&](int bl) { for (int q = bl * 4096; q < std::min(M, bl * 4096 + 4096); q++) { const int i = pts[q], up = link[i] >> (1 + k * 2) & 1 && in[i + st] ? i + st : i, dn = link[i] >> (2 + k * 2) & 1 && in[i - st] ? i - st : i; for (int m = 0; m < 4; m++) a[size_t(i) * 4 + m] = b[size_t(i) * 4 + m] * .5f + (b[size_t(up) * 4 + m] + b[size_t(dn) * 4 + m]) * .25f; for (int m = 0; m < 2; m++) g.lamp[size_t(i) * 2 + m] = lb[size_t(i) * 2 + m] * .5f + (lb[size_t(up) * 2 + m] + lb[size_t(dn) * 2 + m]) * .25f; } }); }
  { int c[3]; for (int k = 0; k < 3; k++) c[k] = std::clamp(int(jsRound((eye[k] - g.lo[k]) / g.cell)), 0, g.n[k] - 1); g.gain = clamp(1.4 * std::pow(jsMax(a[size_t(id(c[0], c[1], c[2])) * 4], .05), -.68), 1.4, 5); } // from the smoothed light: a single point depends too much on where its rays go
  // Points in walls count next to nothing beside those in the room, points outside not at all: the shader divides by the weight (third number of lamp), so nothing leaks through a wall between two points. The fourth marks what is seen outside through a window
  std::vector<float> L(size_t(N) * 4, 0); std::vector<char> w = in; for (int i = 0; i < N; i++) if (in[i]) { L[size_t(i) * 4] = g.lamp[size_t(i) * 2]; L[size_t(i) * 4 + 1] = g.lamp[size_t(i) * 2 + 1]; L[size_t(i) * 4 + 2] = 1; } else for (int k = 0; k < 4; k++) a[size_t(i) * 4 + k] = 0;
  for (int pass = 0; pass < 7; pass++) { PAUSE; const std::vector<char> w0 = w; b = a; const std::vector<float> lb = L; const float W = pass ? 1.f : .02f; for (int i = 0; i < N; i++) if (!w0[i]) { const int x = i % X, y = i / X % Y, z = i / X / Y; double s[7] = {}, k = 0; for (int e = std::max(z - 1, 0); e <= std::min(z + 1, Z - 1); e++) for (int c = std::max(y - 1, 0); c <= std::min(y + 1, Y - 1); c++) for (int d = std::max(x - 1, 0); d <= std::min(x + 1, X - 1); d++) { const int j = id(d, c, e); if (!w0[j]) continue; for (int f = 0; f < 4; f++) s[f] += b[size_t(j) * 4 + f]; for (int f = 0; f < 3; f++) s[4 + f] += lb[size_t(j) * 4 + f]; k++; } if (k) { for (int f = 0; f < 4; f++) a[size_t(i) * 4 + f] = float(s[f] / k) * W; for (int f = 0; f < 3; f++) L[size_t(i) * 4 + f] = float(s[4 + f] / k) * W; w[i] = 1; } } }
  PARALLEL((N + CH - 1) / CH, [&](int bl) { for (int i = bl * CH; i < std::min(N, bl * CH + CH); i++) if (!in[i]) { const V3 d = pos(i) - eye; float T = 1; if (B.hit(f3(eye), f3(d), T, Bvh::Look, true) < 0) L[size_t(i) * 4 + 3] = 1; } }); g.lamp.swap(L);
  g.v.swap(a); g.ms = (platNow() - J.t0) * 1000; J.have = stage + 1; }
#ifdef SLICED
  co_return;
#endif
}
std::shared_ptr<CabinJob> cabinStart(const float *u, const V3 &eye, const std::vector<CabinPart> &parts, int quality, bool liner, bool wait, std::function<void(const LightGrid &)> then, const std::vector<V3> &strip) {
  auto j = std::make_shared<CabinJob>(); j->u.assign(u, u + NUG * 4); j->eye = eye; j->quality = quality; j->liner = liner; j->wait = wait; j->strip = strip; j->then = std::move(then); j->t0 = platNow(); collect(*j, parts);
#ifdef SLICED
  j->run = work(*j); if (wait) cabinHas(j, 1e9);
#else
  if (wait) work(*j);
#endif
  return j;
}
int cabinHas(const std::shared_ptr<CabinJob> &p, double secs) {
  CabinJob &j = *p;
#ifdef SLICED
  if (j.have < 2) { sliceEnd = platNow() + secs; j.run.h.resume(); }
#else
  if (!j.wait && !j.begun) { j.begun = true; std::thread([p] { crew = std::max(1, int(std::thread::hardware_concurrency()) - 2); work(*p); if (p->then) p->then(p->g); }).detach(); } // it owns all it needs, so nobody has to wait for it, not even the end of the program
#endif
  return j.have;
}
const LightGrid &cabinLight(const CabinJob &j, bool rough) { return rough ? j.rough : j.g; }
LightGrid cabinGuess(const CabinJob &j) { // the means of the built-in cockpits by height, brighter the more of the sky is free over the pilot
  double sky = 0; for (int i = 0; i < 24; i++) { const double y = .1 + .9 * (i + .5) / 24, q = std::sqrt(1 - y * y), a = i * 2.399963; const F3 o = f3(j.eye), d = f3({std::cos(a) * q, y, std::sin(a) * q}); bool free = true; for (const Tri &t : j.B.t) { if (t.hid || t.m == 61) continue; const F3 h = cross(d, t.e2); const float e = dot(t.e1, h); if (std::fabs(e) < 1e-14f) continue; const F3 s = o - t.a; const float U = dot(s, h) / e; if (U < 0 || U > 1) continue; const F3 g = cross(s, t.e1); const float V = dot(d, g) / e; if (V < 0 || U + V > 1 || dot(t.e2, g) / e < 1e-3f) continue; free = false; break; } sky += free / 24.; }
  static const double Y[] = {-1.22, -.88, -.52, -.18, .18, .52, .88}, V0[] = {.022, .037, .087, .19, .22, .13, .07}, UP[] = {.45, .50, .45, .29, .05, -.15, -.15}, FW[] = {-.06, -.10, -.18, -.24, -.28, -.35, -.30}; LightGrid g; g.mid = j.g.mid; g.rad = j.g.rad; g.cell = .3; const V3 sz = j.hi - j.lo; for (int k = 0; k < 3; k++) g.n[k] = int(std::ceil(sz[k] / g.cell)) + 1; g.lo = j.lo;
  for (int z = 0; z < g.n[2]; z++) for (int y = 0; y < g.n[1]; y++) for (int x = 0; x < g.n[0]; x++) { const double h = clamp(g.lo.y + y * g.cell - j.eye.y, Y[0], Y[6]); int i = 0; while (i < 5 && Y[i + 1] < h) i++; const double k = (h - Y[i]) / (Y[i + 1] - Y[i]), v = jsMin(lerp(V0[i], V0[i + 1], k) / .205 * lerp(.10, .75, sky) + (h > 0 ? .5 * h * sky * sky : 0), 1); for (double c : {v, 0., v * lerp(UP[i], UP[i + 1], k), v * lerp(FW[i], FW[i + 1], k)}) g.v.push_back(float(c)); for (float c : {.75f, .7f, 1.f, 0.f}) g.lamp.push_back(c); }
  g.gain = clamp(1.4 * std::pow(lerp(.10, .75, sky), -.68), 1.4, 5); g.shield = j.eye.y - .4; g.lp[0] = j.eye + V3{j.liner ? -j.eye.x : 0, .4, .4}; stripAt(j, g); return g;
}
LightGrid cabinOn(const LightGrid &f, const LightGrid &t) {
  LightGrid o = t; const int X = t.n[0], Y = t.n[1], Z = t.n[2]; for (int z = 0; z < Z; z++) for (int y = 0; y < Y; y++) for (int x = 0; x < X; x++) {
    const V3 p{t.lo.x + x * t.cell, t.lo.y + y * t.cell, t.lo.z + z * t.cell}; int c[3]; double k[3]; for (int e = 0; e < 3; e++) { const double q = clamp((p[e] - f.lo[e]) / f.cell, 0, f.n[e] - 1.001); c[e] = int(q); k[e] = q - c[e]; } double s[8] = {}; for (int e = 0; e < 8; e++) { const double w = (e & 1 ? k[0] : 1 - k[0]) * (e & 2 ? k[1] : 1 - k[1]) * (e & 4 ? k[2] : 1 - k[2]); const size_t i = size_t(((c[2] + (e >> 2)) * f.n[1] + c[1] + (e >> 1 & 1)) * f.n[0] + c[0] + (e & 1)) * 4; for (size_t m = 0; m < 4; m++) { s[m] += w * f.v[i + m]; s[4 + m] += w * f.lamp[i + m]; } }
    const size_t i = size_t((z * Y + y) * X + x) * 4; for (size_t m = 0; m < 4; m++) { o.v[i + m] = float(s[m]); o.lamp[i + m] = float(s[4 + m]); } }
  o.gain = f.gain; o.shield = f.shield; for (int k = 0; k < 3; k++) o.lp[k] = f.lp[k]; return o;
}
