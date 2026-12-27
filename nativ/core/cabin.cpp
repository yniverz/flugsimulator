#include "renderer.h"
#include "plane.h"
#include <algorithm>
#include <cstring>
// The cabin of an airliner as it is seen from outside through the windows: lining with reveals, lockers, floor, seats and the glass. The [cabin] section of the plane file switches it on.
// It is not one of the plane's parts: a crash, the shadow, the reflections and the view of the pilot do not know it. The shaders are in tools/patches_cabin.js.
std::vector<V2> hullOutline(const Plane &p, double z, int n); // models.cpp
namespace {
struct Skin { // half width of the hull over z and y, as a table
  double z0, y0; int nz, ny; std::vector<float> t, top; static constexpr double DZ = .2, DY = .03;
  Skin(const Plane &p, double za, double zb, double ya, double yb) : z0(za), y0(ya), nz(int((zb - za) / DZ) + 3), ny(int((yb - ya) / DY) + 3) {
    t.assign(size_t(nz) * ny, 0); top.assign(nz, 0); for (int i = 0; i < nz; i++) { const auto o = hullOutline(p, z0 + i * DZ, 160); if (o.empty()) continue; top[i] = float(o.back().y); size_t k = 0; for (int j = 0; j < ny; j++) { const double y = y0 + j * DY; while (k + 2 < o.size() && o[k + 1].y < y) k++; if (y >= o[0].y && y <= o.back().y) t[size_t(i) * ny + j] = float(lerp(o[k].x, o[k + 1].x, clamp((y - o[k].y) / jsMax(o[k + 1].y - o[k].y, 1e-9), 0, 1))); } }
  }
  double at(double z, double y) const { const double a = clamp((z - z0) / DZ, 0, nz - 1.001), b = clamp((y - y0) / DY, 0, ny - 1.001); const int i = int(a), j = int(b); auto T = [&](int u, int v) { return double(t[size_t(u) * ny + v]); }; return lerp(lerp(T(i, j), T(i, j + 1), b - j), lerp(T(i + 1, j), T(i + 1, j + 1), b - j), a - i); }
  double roof(double z) const { const double a = clamp((z - z0) / DZ, 0, nz - 1.001); const int i = int(a); return lerp(top[i], top[i + 1], a - i); }
  V3 normal(double z, double y, int s) const { const double e = .05; return V::norm({double(s), -(at(z, y + e) - at(z, y - e)) / (2 * e), -(at(z + e * 3, y) - at(z - e * 3, y)) / (6 * e)}); } // outwards
};
struct Windows { // the same rule as in the hull shader
  double pitch, hw, hh, r, y, a, b, half; std::vector<double> door; bool on;
  Windows(const float *u, int row) : pitch(u[0]), hw(u[2]), hh(u[3]), r(u[6]), y(row ? u[8] : u[1]), a(row ? u[9] : u[4]), b(row ? u[10] : u[5]), half(u[12]), on(row == 0 || u[11] > .5) { if (row) door = {double(u[22])}; else door = {u[16], u[17], u[18], u[19], u[20], u[21]}; on = on && pitch > .2 && hw > .01 && hh > .01 && b > a; }
  double mid(int i) const { return (i + .5) * pitch; } bool has(int i) const { const double c = mid(i); if (c - hw < a || c + hw > b) return false; for (double d : door) if (std::fabs(c - d) < half + hw + .12) return false; return true; }
};
constexpr int C = 6; // segments of a rounded corner, even
struct Builder {
  const Skin &S; const Windows &W; MB &o, (&gl)[2]; double wall, fl, cl, mt; // mt: 10 for the upper deck
  double in(double z, double y) const { return jsMax(S.at(z, y) - wall, .12); }
  V3 lin(double z, double y, int s, double e = 0) const { return {s * (in(z, y) + e), y, z}; }
  void grid(const std::vector<double> &zs, const std::vector<double> &ys, int s, double m, double e = 0) { for (size_t i = 0; i + 1 < zs.size(); i++) for (size_t j = 0; j + 1 < ys.size(); j++) { const double z[4] = {zs[i], zs[i + 1], zs[i + 1], zs[i]}, y[4] = {ys[j], ys[j], ys[j + 1], ys[j + 1]}; for (int k : {0, 1, 2, 0, 2, 3}) o.vtx(lin(z[k], y[k], s, e), S.normal(z[k], y[k], s), 0, 0, m + mt); } }
  static V2 round(int k, double hx, double hy, double r) { const double a = k * PI / 2 / C; return {hx - r + r * std::cos(a), hy - r + r * std::sin(a)}; }
  template <class F> static std::vector<V3> loop(F f) { std::vector<V3> v; for (int q = 0; q < 4; q++) for (int k = 0; k <= C; k++) v.push_back(f(q & 1 ? C - k : k, q == 0 || q == 3 ? 1 : -1, q < 2 ? 1 : -1)); return v; } // around the window, k: place on the corner, 0 at the side
  void ring(const std::vector<V3> &a, const std::vector<V3> &b, const std::vector<V3> &na, const std::vector<V3> &nb, double va, double vb, double m) { const size_t n = a.size(); for (size_t i = 0; i < n; i++) { const size_t j = (i + 1) % n; o.vtx(a[i], na[i], 0, va, m + mt); o.vtx(a[j], na[j], 0, va, m + mt); o.vtx(b[j], nb[j], 0, vb, m + mt); o.vtx(a[i], na[i], 0, va, m + mt); o.vtx(b[j], nb[j], 0, vb, m + mt); o.vtx(b[i], nb[i], 0, vb, m + mt); } }
  void window(int i, double z0, double z1, double yb, double yt, int s) {
    const double cz = W.mid(i), y = W.y, gx = jsMin(W.hw * .24 + .012, wall * .45), hx = W.hw + gx, hy = W.hh + gx, r = W.r + gx; auto at = [&](double z, double yy, double deep) { return V3{s * (S.at(z, yy) - deep), yy, z}; };
    auto rr = [&](double g, double deep) { return loop([&](int k, int sz, int sy) { const V2 p = round(k, W.hw + g, W.hh + g, jsMax(W.r + g, .004)); return at(cz + sz * p.x, y + sy * p.y, deep); }); };
    const auto edge = loop([&](int k, int sz, int sy) { const V2 p = round(k, hx, hy, r); const double zz = k <= C / 2 ? (sz > 0 ? z1 : z0) : cz + sz * p.x, yy = k >= C / 2 ? (sy > 0 ? yt : yb) : y + sy * p.y; return lin(zz, yy, s); });
    // seal, reveal in steps that open towards the room, lining around it
    std::vector<V3> nw = loop([&](int, int, int) { return S.normal(cz, y, s); }); ring(rr(.03, .012), rr(-.0045, .012), nw, nw, 0, 0, 4); const double T[] = {0, .35, .75, 1}, D0 = .012; std::vector<V3> L[4], N[4]; for (int k = 0; k < 4; k++) L[k] = k == 3 ? loop([&](int q, int sz, int sy) { const V2 p = round(q, hx, hy, r); return lin(cz + sz * p.x, y + sy * p.y, s); }) : rr(-.0045 + (gx + .0045) * T[k] * T[k], lerp(D0, wall, T[k]));
    const size_t n = L[0].size(); for (int k = 0; k < 4; k++) for (size_t q = 0; q < n; q++) { const V3 a = L[std::min(k + 1, 3)][q] - L[std::max(k - 1, 0)][q], c{0, y, cz}; V3 b = L[k][(q + 1) % n] - L[k][(q + n - 1) % n], e = V::norm(V::cross(a, b)); if (e.y * (L[k][q].y - c.y) + e.z * (L[k][q].z - c.z) > 0) e = -e; if (k == 3) e = V::norm(e - nw[0]); N[k].push_back(e); }
    static const double F[] = {.52, .40, .26, .15}; for (int k = 0; k < 3; k++) ring(L[k], L[k + 1], N[k], N[k + 1], F[k], F[k + 1], 8); std::vector<V3> ne; for (auto &p : edge) ne.push_back(S.normal(p.z, p.y, s)); std::vector<V3> n3; for (auto &p : L[3]) n3.push_back(S.normal(p.z, p.y, s)); ring(L[3], edge, n3, ne, 0, 0, 0);
    { const double ds = jsMin(.045, wall * .5), w = W.hw + gx * .35, ty = y + W.hh * 1.06; for (int k : {0, 1, 2, 0, 2, 3}) { const double z = cz + (k == 1 || k == 2 ? w : -w); o.vtx(at(z, ty, ds), S.normal(z, y, s), 0, k > 1, 5 + mt); } } // shade, rolled up; the shader pulls it down
    { const auto g = rr(.014, .007); MB &G = gl[s > 0]; const V3 c = at(cz, y, .007); for (size_t q = 0; q < g.size(); q++) for (const V3 &p : {c, g[q], g[(q + 1) % g.size()]}) G.vtx(p, S.normal(p.z, p.y, s), 0, 0, 6 + mt); }
  }
};
// one seat: back with rounded shoulders and a cloth on top. z is its place at the height of the window
void seatBack(MB &o, double x, double z, double yw, double fl, double back, double w, double mt) {
  const double H[] = {.38, .62, .80, .93, .98, 1}, K[] = {1, 1, .98, .95, .86, .66}, D[] = {.075, .062, .050, .046, .040, .022}; std::vector<Ring> r[2]; for (int i = 0; i < 6; i++) { const double y = fl + back * H[i], hx = (w / 2 - .012) * K[i], hz = D[i], zz = z + (y - yw) * .21; Ring q; for (auto &e : {V2{1, .45}, V2{.86, 1}, V2{-.86, 1}, V2{-1, .45}, V2{-1, -.45}, V2{-.86, -1}, V2{.86, -1}, V2{1, -.45}}) q.push_back({x + e.x * hx, y, zz + e.y * hz}); if (i <= 2) r[0].push_back(q); if (i >= 2) r[1].push_back(q); }
  o.loft(r[0], 3 + mt, {.crease = .2}); o.loft(r[1], 9 + mt, {.cap1 = true, .crease = .2});
}
}
bool buildCabin(const Plane &p, MB &in, MB (&glass)[2], float *cb, V3 &from, V3 &to) {
  auto sec = p.sec.find("cabin"); if (sec == p.sec.end()) return false; const float *u = p.look.u; bool any = false; V3 seat{.045, .060, .105}; from = {0, 0, 1e9}; to = {0, 0, -1e9}; for (auto &s : sec->second) if (s.k == "colour") seat = {clamp(s.n(0), 0, 1), clamp(s.n(1), 0, 1), clamp(s.n(2), 0, 1)}; cb[4] = float(seat.x); cb[5] = float(seat.y); cb[6] = float(seat.z);
  for (auto &s : sec->second) { if (s.k != "deck" || s.a.size() < 3) continue; const int row = s.a[0] == "upper"; const Windows W(u, row); double z0 = s.n(1), z1 = s.n(2); const double fl = s.on("floor", W.y - 1), cl = s.on("ceil", W.y + 1.1), wall = clamp(s.on("wall", .1), .03, .4), bins = clamp(s.on("bins", 0), 0, 1), mid = clamp(s.on("centre", 0), 0, 1.5), mt = row * 10; if (!W.on || !(z1 - z0 > 1) || z1 - z0 > 120 || !(W.y - W.hh > fl + .2) || !(cl > W.y + W.hh + .3) || cl - fl > 6) continue;
    const Skin S(p, z0 - .3, z1 + .3, fl - .2, cl + .2); MB o; Builder B{S, W, o, glass, wall, fl, cl, mt}; const double gx = jsMin(W.hw * .24 + .012, wall * .45), hx = W.hw + gx, hy = W.hh + gx, r = W.r + gx, yb = W.y - hy - .07, yt = W.y + hy + .05; std::vector<double> dz, dy; for (int k = C / 2 + 1; k <= C; k++) dz.push_back(hx - r + r * std::cos(k * PI / 2 / C)); for (int k = 0; k < C / 2; k++) dy.push_back(hy - r + r * std::sin(k * PI / 2 / C)); const std::vector<double> low{fl, fl + .16, lerp(fl + .16, yb, .5), yb + .02}; std::vector<double> band{yb, yt}; for (double d : dy) { band.push_back(W.y - d); band.push_back(W.y + d); } std::sort(band.begin(), band.end());
    std::vector<double> Z; /* the wall below and the lockers overlap the strip with the windows a little, so they can do with fewer points */ for (int i = int(std::floor(z0 / W.pitch)); i * W.pitch < z1; i++) { const double a = jsMax(z0, i * W.pitch), b = jsMin(z1, (i + 1) * W.pitch), c = W.mid(i); if (b - a < 1e-3) continue; const bool w = W.has(i) && a < c - hx - .004 && b > c + hx + .004; std::vector<double> zs{a}; zs.push_back(b); if (w) for (double d : dz) { zs.push_back(c - d); zs.push_back(c + d); } std::sort(zs.begin(), zs.end()); for (int s2 : {-1, 1}) { B.grid({a, b}, low, s2, 0, .004); if (w) B.window(i, a, b, yb, yt, s2); else B.grid(zs, band, s2, 0); } if (Z.empty()) Z.push_back(a); Z.push_back(b); }
    // above the windows: lockers with a rounded front, a lamp in the gap, ceiling
    auto roof = [&](double z) { return jsMax(jsMin(cl, S.roof(z) - wall - .04), yt + .12); }; auto top = [&](double z) { const double c = roof(z), bb = jsMin(jsMax(yt + .03, fl + 1.48), c - .30), X = B.in(z, bb), d = bins, f = clamp(X * 1.2, 0, 1); auto x = [&](double k) { return jsMax(X - d * f * k, 0); }; std::vector<V2> v; if (d > 0 && c - bb > .28) v = {{B.in(z, yt - .02) + .004, yt - .02}, {X, bb}, {x(.70), bb + .012}, {x(.90), bb + .035}, {x(1), bb + .10}, {x(.99), bb + .17}, {x(.90), lerp(bb, c, .62)}, {x(.80), lerp(bb, c, .84)}, {x(1.05), c - .045}, {x(1.5), c - .01}, {0, c}}; else { const double e = lerp(yt, c, .5); v = {{B.in(z, yt - .02) + .004, yt - .02}, {B.in(z, lerp(yt, c, .25)), lerp(yt, c, .25)}, {B.in(z, e), e}, {B.in(z, lerp(yt, c, .75)), lerp(yt, c, .75)}, {B.in(z, c - .10) * .92, c - .06}, {B.in(z, c - .10) * .8, c - .025}, {B.in(z, c - .1) * .72, c - .01}, {B.in(z, c - .1) * .5, c}, {B.in(z, c - .1) * .3, c}, {B.in(z, c - .1) * .15, c}, {0, c}}; } for (auto &q : v) if (q.x > 0 && q.y > yt) q.x = jsMin(q.x, jsMax(S.at(z, q.y + .08) - wall, 0)); /* never through the skin */ return v; };
    for (int s2 : {-1, 1}) for (int part = 0; part < 3; part++) { const int a = part == 0 ? 0 : part == 1 ? 7 : 8, b = part == 0 ? 7 : part == 1 ? 8 : 10; std::vector<Ring> rs; for (double z : Z) { const auto v = top(z); Ring q; for (int k = a; k <= b; k++) q.push_back({s2 * v[k].x, v[k].y, z}); rs.push_back(std::move(q)); } o.loft(rs, (part == 1 ? 7 : 2) + mt, {.closed = false, .crease = .5}); }
    if (mid > 0) { std::vector<Ring> rs; for (double z : Z) { const double c = roof(z), m = B.in(z, W.y) > 2.5 ? mid : .01; rs.push_back({{-m, c, z}, {-m, c - .22, z}, {-m * .9, c - .36, z}, {-m * .6, c - .40, z}, {m * .6, c - .40, z}, {m * .9, c - .36, z}, {m, c - .22, z}, {m, c, z}}); } o.loft(rs, 2 + mt, {.closed = false, .crease = .5}); }
    { std::vector<Ring> rs; for (double z : Z) { const double x = B.in(z, fl); rs.push_back({{-x, fl, z}, {0, fl, z}, {x, fl, z}}); } o.loft(rs, 1 + mt, {.closed = false}); }
    for (double z : {z0, z1}) { std::vector<V2> v; for (double y : low) v.push_back({B.in(z, y), y}); for (double y : band) v.push_back({B.in(z, y), y}); for (auto &q : top(z)) v.push_back(q); for (size_t k = 0; k + 1 < v.size(); k++) o.quad({-v[k].x, v[k].y, z}, {v[k].x, v[k].y, z}, {v[k + 1].x, v[k + 1].y, z}, {-v[k + 1].x, v[k + 1].y, z}, 0 + mt); }
    for (auto &t : sec->second) { if (t.k != "seats" || t.a.size() < 3 || t.a[0] != s.a[0]) continue; const double e = jsMax(t.on("every", 1.5), .8), sh = t.on("shift", .25), back = clamp(t.on("back", 1), .6, 1.4), w = clamp(t.on("width", .46), .3, 1); const auto at = t.ov("at"); for (int k = int(std::ceil((jsMax(t.n(1), z0 + .3) / W.pitch - sh) / e)); (k * e + sh) * W.pitch < jsMin(t.n(2), z1 - .3); k++) {
        const double z = (k * e + sh) * W.pitch; bool dr = false; for (double d : W.door) dr |= std::fabs(z - .15 - d) < W.half + .45; if (dr) continue; for (size_t b = 0; b + 1 < at.size(); b += 2) { const int n = std::clamp(int(at[b + 1]), 0, 6); double a0 = 1e9, a1 = -1e9; for (int j = 0; j < n; j++) { const double x = at[b] + (j - (n - 1) / 2.) * w, X = jsMin(jsMin(S.at(z, fl + .62), S.at(z - .5, fl + .62)), S.at(z, fl + .3) + .06) - wall; if (std::fabs(x) + w / 2 > X) continue; seatBack(o, x, z, W.y, fl, back, w, mt); a0 = jsMin(a0, x - w / 2); a1 = jsMax(a1, x + w / 2); }
          if (a1 > a0) { const double zb = z + (fl + .42 - W.y) * .21; std::vector<Ring> rs; for (auto &h : {V2{.28, .9}, V2{.32, 1}, V2{.42, 1}, V2{.455, .93}}) { const double q = .5 - .5 * h.y; rs.push_back({{a0 + .02 + q * .1, fl + h.x, zb}, {a1 - .02 - q * .1, fl + h.x, zb}, {a1 - .02 - q * .1, fl + h.x, zb - .5 + q}, {a0 + .02 + q * .1, fl + h.x, zb - .5 + q}}); } o.loft(rs, 3 + mt, {.cap0 = true, .cap1 = true, .crease = .5}); } } } }
    for (size_t k = 0; k < o.v.size(); k += 9) o.v[k + 6] = float(S.at(o.v[k + 2], W.y)); for (auto &g : glass) for (size_t k = 0; k < g.v.size(); k += 9) if (int(g.v[k + 8]) == 6 + int(mt)) g.v[k + 6] = float(S.at(g.v[k + 2], W.y)); in.v.insert(in.v.end(), o.v.begin(), o.v.end());
    { const double z = (z0 + z1) / 2; cb[row] = float((S.at(z, W.y + .15) - S.at(z, W.y - .15)) / .3); } cb[8 + row * 2] = float(fl); from.z = jsMin(from.z, W.a); to.z = jsMax(to.z, W.b); from.y = W.y; any = true; }
  return any;
}
// ---------------------------------------------------------------- drawing
const CabinGfx &Renderer::cabinOf(const Plane &p) {
  CabinGfx &c = cabins[&p]; if (c.done) return c; c.done = true; MB in, gl[2]; V3 a, b; if (!buildCabin(p, in, gl, c.cb, a, b)) return c; c.on = true; c.z0 = a.z; c.z1 = b.z; c.y = a.y; c.w = p.look.u[2]; c.in = mesh(in.v); for (int i = 0; i < 2; i++) c.pane[i] = mesh(gl[i].v); return c;
}
// How wide a window of the plane is in the picture, in pixels; 0: draw it painted
double Renderer::windowPx(const Mat4 &m, int pass, double inside) {
  if (!winOn || inside > .5 || (pass && pass != 3) || qi == 0) return 0; const CabinGfx &c = cabinOf(*ty->p); if (!c.on) return 0; const V3 e = eyeIn(m); const double L = hyp(e.x, e.y - c.y, e.z - clamp(e.z, c.z0, c.z1)), px = c.w / jsMax(L, 1) / winT * winH; return px < (full ? 1.5 : 6) ? 0 : px;
}
void Renderer::windowsOpen(double px, int pass) { const Program &u = useProg(pass ? P_acD : P_ac); if (pass && px > 0) glUniform4fv(u["uG[0]"], NUG, ty->p->look.u); u4(u["uWin"], px > 0 ? 1 : 0, msN, px, 0); }
const Program &Renderer::cabinBegin(const CabinDraw &d) {
  const Program &u = useProg(P_cab); uM(u["uModel"], d.m); glUniform1f(u["uCurv"], float(d.curv)); glUniform1f(u["uAerial"], float(d.curv)); u4(u["uAcP"], d.inside, d.sun, 0, 1); glUniform4fv(u["uG[0]"], NUG, d.p->look.u); float cb[12]; memcpy(cb, d.c->cb, sizeof cb); cb[2] = .085f; glUniform4fv(u["uCb[0]"], 3, cb); u4(u["uEnvM"], d.env, envU.g, env3.n, q.envS); if (d.env) glUniform3fv(u["uEnvP[0]"], 6, envU.P); u4(u["uWin"], 1, msN, d.px, 0); return u;
}
void Renderer::drawCabin(const Mat4 &m, double px, int pass, double inside, double curv, double sunV) {
  const CabinGfx &c = cabinOf(*ty->p); const CabinDraw d{&c, ty->p, m, px, inside, curv, sunV, envOn}; cabinBegin(d); glBindVertexArray(c.in.vao); glDrawArrays(GL_TRIANGLES, 0, c.in.n); if (!pass) glassQ.push_back(d);
}
void Renderer::drawPanes() { // after everything behind the windows has been drawn; the far side first
  if (glassQ.empty()) return; glEnable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); glDepthMask(GL_FALSE); for (auto &d : glassQ) { cabinBegin(d); const int far_ = eyeIn(d.m).x > 0 ? 0 : 1; for (int i : {far_, 1 - far_}) { glBindVertexArray(d.c->pane[i].vao); glDrawArrays(GL_TRIANGLES, 0, d.c->pane[i].n); } } glDepthMask(GL_TRUE); glDisable(GL_BLEND); glassQ.clear();
}
