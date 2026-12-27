#include "models.h"
#include <algorithm>
MB &MB::tri3(const V3 *p, const V3 *n, double m, const V2 *uv) { for (int i = 0; i < 3; i++) vtx(p[i], n[i], uv ? uv[i].x : 0, uv ? uv[i].y : 0, m); return *this; }
MB &MB::tri(const V3 &a, const V3 &b, const V3 &c, double m) { V3 n = V::norm(V::cross(b - a, c - a)); vtx(a, n, 0, 0, m); vtx(b, n, 0, 0, m); vtx(c, n, 0, 0, m); return *this; }
MB &MB::quad(const V3 &a, const V3 &b, const V3 &c, const V3 &d, double m, const V2 *uv) { V3 n = V::norm(V::cross(b - a, d - a)); const V3 *P[4] = {&a, &b, &c, &d}; for (int i : {0, 1, 2, 0, 2, 3}) vtx(*P[i], n, uv ? uv[i].x : 0, uv ? uv[i].y : 0, m); return *this; }
MB &MB::loft(const std::vector<Ring> &rings, double m, const LoftOpt &o) { // joins rings (closed point lists) into a smooth skin
  const int R = int(rings.size()), K = int(rings[0].size()), J = o.closed ? K : K - 1; auto P = [&](int i, int j) -> const V3 & { return rings[i][o.closed ? (j + K) % K : std::clamp(j, 0, K - 1)]; };
  std::vector<V3> F(size_t(R - 1) * J); for (int i = 0; i < R - 1; i++) for (int j = 0; j < J; j++) { V3 n = V::cross(P(i + 1, j + 1) - P(i, j), P(i, j + 1) - P(i + 1, j)); F[i * J + j] = V::len(n) > 1e-10 ? V::norm(n) : V3{}; }
  auto N = [&](int i, int j, const V3 &ref) { V3 s; for (int a = i - 1; a <= i; a++) for (int b = j - 1; b <= j; b++) { if (a < 0 || a >= R - 1) continue; int bb = b; if (o.closed) bb = (b + K) % K; else if (b < 0 || b >= J) continue; const V3 &f = F[a * J + bb]; if (V::dot(f, ref) > o.crease) s += f; } return V::len(s) > 1e-6 ? V::norm(s) : ref; };
  double sg = 1, mk = 0; if (const int k = int(m); skinOut && ((o.closed && (k <= 2 || k == 4 || (k >= 30 && k <= 36))) || k == 60 || k == 62)) { // which side is out: away from the middle of the rings
    double s = 0; for (int i = 0; i < R - 1; i++) { V3 c; for (int e = i; e < i + 2; e++) for (auto &q : rings[e]) c += q; c = c * (.5 / K); for (int j = 0; j < J; j++) { const V3 h = (P(i, j) + P(i + 1, j) + P(i + 1, j + 1) + P(i, j + 1)) * .25; s += V::dot(F[i * J + j], h - c) * V::len(V::cross(P(i + 1, j + 1) - P(i, j), P(i, j + 1) - P(i + 1, j))); } } sg = s < 0 ? -1 : 1; mk = -9; }
  for (int i = 0; i < R - 1; i++) for (int j = 0; j < J; j++) { const V3 &f = F[i * J + j]; if (V::len(f) == 0) continue; const V3 p[4] = {P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)}, n[4] = {N(i, j, f), N(i + 1, j, f), N(i + 1, j + 1, f), N(i, j + 1, f)}; for (int k : {0, 1, 2, 0, 2, 3}) vtx(p[k], n[k] * sg, mk, 0, m); }
  for (int e = 0; e < 2; e++) if (e ? o.cap1 : o.cap0) { const Ring &r = e ? rings[R - 1] : rings[0]; V3 c; for (auto &p : r) c += p; c = c * (1. / r.size()); for (int j = 0; j < K; j++) tri(c, r[j], r[(j + 1) % K], m); }
  return *this;
}
MB &MB::tube(const std::vector<V3> &pts, const std::vector<double> &rad, double m, int seg, double asp, bool caps) { // asp stretches along z
  std::vector<Ring> rs; const int n = int(pts.size()); for (int i = 0; i < n; i++) { V3 d = V::norm(pts[std::min(i + 1, n - 1)] - pts[std::max(i - 1, 0)]), u = std::fabs(d.z) > .8 ? V3{1, 0, 0} : V3{0, 0, 1}, s = V::norm(V::cross(d, u)); u = V::cross(s, d); Ring o; for (int k = 0; k < seg; k++) { double a = double(k) / seg * 6.28318; o.push_back(pts[i] + (s * (std::cos(a) * rad[i]) + u * (std::sin(a) * rad[i] * asp))); } rs.push_back(std::move(o)); }
  return loft(rs, m, {.cap0 = caps, .cap1 = caps});
}
MB &MB::box(const V3 &c, const V3 &s, double m, const Quat *rot) {
  const V3 h = s * .5; Mat3 q; if (rot) q = Q::mat(*rot); auto P = [&](const signed char *k) { V3 p{k[0] * h.x, k[1] * h.y, k[2] * h.z}; return c + (rot ? R3::mul(q, p) : p); };
  static const signed char F[6][4][3] = {{{-1, -1, 1}, {1, -1, 1}, {1, 1, 1}, {-1, 1, 1}}, {{1, -1, -1}, {-1, -1, -1}, {-1, 1, -1}, {1, 1, -1}}, {{1, -1, 1}, {1, -1, -1}, {1, 1, -1}, {1, 1, 1}}, {{-1, -1, -1}, {-1, -1, 1}, {-1, 1, 1}, {-1, 1, -1}}, {{-1, 1, 1}, {1, 1, 1}, {1, 1, -1}, {-1, 1, -1}}, {{-1, -1, -1}, {1, -1, -1}, {1, -1, 1}, {-1, -1, 1}}};
  for (auto &f : F) quad(P(f[0]), P(f[1]), P(f[2]), P(f[3]), m); return *this;
}
MB &MB::wheel(const V3 &c, double r, double w, double m) { static const double pr[7][2] = {{-.5, .55}, {-.5, .82}, {-.38, .96}, {0, 1}, {.38, .96}, {.5, .82}, {.5, .55}}; std::vector<Ring> rs; for (int i = 0; i <= 20; i++) { double a = i / 20. * 6.28318; Ring o; for (auto &p : pr) o.push_back({c.x + p[0] * w, c.y + std::cos(a) * p[1] * r, c.z + std::sin(a) * p[1] * r}); rs.push_back(std::move(o)); } loft(rs, m, {.closed = false}); return tube({{c.x - w * .42, c.y, c.z}, {c.x + w * .42, c.y, c.z}}, r * .56, 4, 14); }
double naca(double t, double x) { return 5 * t * (.2969 * std::sqrt(x) - .126 * x - .3516 * x * x + .2843 * std::pow(x, 3) - .1036 * std::pow(x, 4)); }
double camber(double m, double x) { return m ? (x < .4 ? m / .16 * (.8 * x - x * x) : m / .36 * (.2 + .8 * x - x * x)) : 0; }
Ring foilRing(const Sec &sec, double c0, double c1, bool vertical, double nose) {
  const int n = 14; Ring pts; auto X = [&](int i) { double k = double(i) / n; return c0 + (c1 - c0) * (c0 == 0 ? k * k * (1.6 - .6 * k) : k); };
  auto at = [&](double x, int s) -> V3 { double y = camber(sec.m, x) + s * jsMax(naca(sec.t, x), .0012), z = x; if (nose && x < c0 + nose) { double k = 1 - (x - c0) / nose; y = camber(sec.m, x) + s * naca(sec.t, x) * std::sqrt(jsMax(1 - k * k, .02)); } double yy = y - (z - .25) * sec.tw; return vertical ? V3{sec.p.x + yy * sec.c, sec.p.y, sec.p.z + z * sec.c} : V3{sec.p.x, sec.p.y + yy * sec.c, sec.p.z + z * sec.c}; };
  for (int i = 0; i <= n; i++) pts.push_back(at(X(i), 1)); for (int i = n; i >= (c0 == 0 ? 1 : 0); i--) pts.push_back(at(X(i), -1)); return pts;
}
MB &surf(MB &mb, const std::vector<Sec> &secs, double c0, double c1, double m, bool vert, double nose) { std::vector<Ring> r; for (auto &s : secs) r.push_back(foilRing(s, c0, c1, vert, nose)); return mb.loft(r, m, {.cap0 = true, .cap1 = true, .crease = .6}); }

// ============================================================================ trees: real models with branches and leaves
std::vector<float> floraMesh(int kind, int seed) {
  Rng R(seed); std::vector<float> v; v.reserve(1 << 20); auto rr = [&](double a, double b) { return a + (b - a) * R(); }; auto dirR = [&] { double y = rr(-1, 1), a = rr(0, 6.2832), s = std::sqrt(1 - y * y); return V3{std::cos(a) * s, y, std::sin(a) * s}; };
  auto P = [&](const V3 &p, const V3 &n, double u, double w, const V3 &c, double t, double ao) { for (double x : {p.x, p.y, p.z, n.x, n.y, n.z, u, w, c.x, c.y, c.z, t, ao}) v.push_back(float(x)); };
  auto card = [&](const V3 &p, const V3 &U, const V3 &W, const V3 &n, const V3 &c, double t, double ao, double s) { double k = t + s * .98; V3 a = p - U - W, b = p + U - W, d = p + U + W, e = p - U + W; P(a, n, -1, -1, c, k, ao); P(b, n, 1, -1, c, k, ao); P(d, n, 1, 1, c, k, ao); P(a, n, -1, -1, c, k, ao); P(d, n, 1, 1, c, k, ao); P(e, n, -1, 1, c, k, ao); };
  auto limb = [&](const V3 &a, const V3 &b, double r0, double r1, const V3 &c, double ao) { V3 d = V::norm(b - a), x = V::norm(V::cross(std::fabs(d.y) > .9 ? V3{1, 0, 0} : V3{0, 1, 0}, d)), y = V::cross(d, x); const int N = 7; for (int i = 0; i < N; i++) { V3 q[2]; for (int k = 0; k < 2; k++) { double t = double(i + k) / N * 6.2832; q[k] = x * std::cos(t) + y * std::sin(t); } V3 p[4] = {V::mad(a, q[0], r0), V::mad(a, q[1], r0), V::mad(b, q[1], r1), V::mad(b, q[0], r1)}; static const int T[6][4] = {{0, 0, 0, 0}, {1, 1, 1, 0}, {2, 1, 1, 1}, {0, 0, 0, 0}, {2, 1, 1, 1}, {3, 0, 0, 1}}; for (auto &t : T) P(p[t[0]], q[t[1]], t[2] + i, t[3] * 9, c, 0, ao); } };
  struct Cr { int n; double rx, cy, ry, br, fork, tr; V3 bark; double cards, ls; V3 c; double yl, t; };
  auto crown = [&](const Cr &o) { // many balls of leaves
    struct Ball { V3 c; double r, h; }; std::vector<Ball> B; for (int i = 0; i < o.n; i++) { double g = i * 2.39996 + rr(-.4, .4), y = 1 - 2 * (i + .5) / o.n, s = std::sqrt(1 - y * y), k = rr(.52, .80), yy = y < -.45 ? y * .7 : y, r = o.br * rr(.75, 1.25), h = rr(.80, 1.18); B.push_back({{std::cos(g) * s * o.rx * k, o.cy + yy * o.ry * k, std::sin(g) * s * o.rx * k}, r, h}); }
    double a = rr(-.03, .03), b = rr(-.03, .03); B.push_back({{a, o.cy + o.ry * .72, b}, o.br * .95, 1.05}); a = rr(-.012, .012); b = rr(-.012, .012); limb({0, -.02, 0}, {a, o.fork, b}, o.tr, o.tr * .62, o.bark, .6); a = rr(-.03, .03); b = rr(-.03, .03); limb({0, o.fork, 0}, {a, o.cy + o.ry * .5, b}, o.tr * .6, o.tr * .16, o.bark, .4);
    for (auto &b : B) limb({0, lerp(o.fork * .9, o.cy, R() * .6), 0}, b.c, o.tr * .34, o.tr * .08, o.bark, .35);
    for (auto &b : B) { int N = int(jsRound(o.cards * sq(b.r / o.br))); for (int i = 0; i < N; i++) {
      V3 d = dirR(); if (d.y < -.55 && R() < .6) continue; V3 p = V::mad(b.c, d, b.r * rr(.70, 1.10)); double cr = 1; for (auto &q : B) if (&q != &b) { double e = V::len(p - q.c) - q.r; if (e < cr) cr = e; } if (cr < -.055) continue;
      V3 out = V::norm(p - V3{0, o.cy - o.ry * .25, 0}), n = V::norm(d * .75 + out * .6), cn = V::norm(n + dirR() * .85), U = V::norm(V::cross(std::fabs(cn.y) > .9 ? V3{1, 0, 0} : V3{0, 1, 0}, cn)), W = V::cross(cn, U); double a = rr(0, 6.28), s = o.ls * rr(.7, 1.3), ca = std::cos(a) * s, sa = std::sin(a) * s;
      double rel = hyp(p.x / o.rx, (p.y - o.cy) / o.ry, p.z / o.rx), ao = clamp(lerp(.30, 1, smooth(.35, .98, rel)) * lerp(.42, 1, smooth(-.05, .06, cr)) * lerp(.62, 1, d.y * .5 + .5), .12, 1), h = b.h * rr(.82, 1.18), yl = std::pow(rr(0, 1), 3) * o.yl; card(p, U * ca + W * sa, U * -sa + W * ca, n, {o.c.x * h * (1 + yl), o.c.y * h * (1 + yl * .35), o.c.z * h}, o.t, ao, R());
    } }
  };
  auto spruce = [&](int T, double y0, double rx, const V3 &oc) {
    limb({0, -.02, 0}, {0, .98, 0}, .015, .002, {.085, .055, .036}, .45); for (int k = 0; k < T; k++) { double y = lerp(y0, .985, std::pow(double(k) / T, .92)), rad = rx * std::pow(1 - y, .80) * rr(.82, 1.12) + .012; int n = int(jsRound(lerp(13, 5, y))); for (int i = 0; i < n; i++) {
      double a = double(i) / n * 6.2832 + k * 1.7 + rr(-.25, .25), L = rad * rr(.72, 1.16), dx = std::cos(a), dz = std::sin(a), dr = lerp(.42, -.35, y) * rr(.7, 1.3); auto at = [&](double s) { return V3{dx * L * s, y - dr * L * s * s + .10 * L * s * s * s, dz * L * s}; }; int m = std::max(3, int(jsRound(L / .020)));
      for (int j = 0; j < m; j++) { double s = (j + .55) / m; V3 p = at(s), q = at(jsMin(s + .12, 1.05)), d = V::norm(q - p), side{-dz, 0, dx}; double wd = lerp(.030, .014, s) * (.55 + L * 4.2) * rr(.8, 1.25); V3 n = V::norm({dx * .55, .85, dz * .55}); double h = lerp(.70, 1.22, s) * rr(.85, 1.15), ao = clamp(lerp(.20, 1, std::pow(s, .8)) * lerp(.72, 1, y), .1, 1); V3 c = oc * h; card(p, d * (L / m * .95), side * wd + V3{0, -wd * .25, 0}, n, c, 2, ao, R()); card(p + V3{0, -wd * .42, 0}, d * (L / m * .85), {side.x * wd * .3, -wd * .62, side.z * wd * .3}, V::norm({dx, .15, dz}), c * .8, 2, ao * .75, R()); } } }
  };
  const V3 bk{.10, .075, .055};
  switch (kind) {
    case 0: crown({30, .43, .60, .36, .125, .30, .026, bk, 230, .024, {.050, .080, .017}, .5, 1}); break; case 1: crown({26, .33, .58, .40, .120, .26, .020, {.16, .15, .13}, 230, .023, {.040, .074, .016}, .35, 1}); break; case 2: crown({24, .36, .57, .40, .130, .22, .021, bk, 230, .023, {.062, .092, .021}, .6, 1}); break;
    case 3: crown({24, .21, .57, .41, .085, .30, .012, {.52, .50, .46}, 170, .019, {.078, .108, .026}, .7, 1}); break; case 4: spruce(46, .05, .205, {.017, .037, .017}); break; case 5: spruce(50, .10, .150, {.021, .042, .020}); break;
    case 6: crown({15, .23, .77, .20, .085, .56, .014, {.24, .115, .055}, 230, .020, {.030, .052, .022}, .3, 2}); break; case 7: crown({18, .44, .42, .42, .150, .10, .018, bk, 220, .034, {.052, .080, .020}, .6, 1}); break;
  }
  return v;
}
MB &MB::rbox(const V3 &c, const V3 &s, double m, double r, const Quat *rot, int N) { // box with soft edges, N: sides
  const V3 h = s * .5; Mat3 q; if (rot) q = Q::mat(*rot); std::vector<Ring> rs; const int L = N / 2; const double e = 2 * r; auto sp = [e](double v) { return sgn(v) * std::pow(std::fabs(v), e); }; for (int i = 0; i <= L; i++) { const double a = (double(i) / L - .5) * PI, y = sp(std::sin(a)), k = std::pow(std::fabs(std::cos(a)), e); Ring o; for (int j = 0; j < N; j++) { const double b = double(j) / N * 6.28318; const V3 p{sp(std::cos(b)) * k * h.x, y * h.y, sp(std::sin(b)) * k * h.z}; o.push_back(c + (rot ? R3::mul(q, p) : p)); } rs.push_back(std::move(o)); } return loft(rs, m, {.crease = .25});
}
MB &MB::sq(const V3 *p, double m, const V2 *uv, const V3 &n0, const V3 &n1) { static const int I[6] = {0, 1, 2, 0, 2, 3}; for (int i : I) vtx(p[i], i < 2 ? n0 : n1, uv[i].x, uv[i].y, m); return *this; }
