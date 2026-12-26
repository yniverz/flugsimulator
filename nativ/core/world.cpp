#include "world.h"
#include <algorithm>
#include <cstdio>
const Airport AIRPORTS[NAIR] = {
  {"EDNH", "Nordhaven", -14, 8, 70, 1.2, 14, 22.5, {0.40, 28, 1.6}, 9, 95, 0, {230, 70}, true},
  {"EDST", "Steinalm", 12, 1.5, 140, 0.45, 560, 10, {0.13, 170, 0.5}, 5, 42, 60, {55, 18}, false},
  {"EDIN", "Inselfeld", -31, -21, 100, 0.55, 9, 12, {0.14, 60, 0.6}, 5, 45, -40, {60, 20}, false}};
const double TOWNS[NTOWN][8] = { // x,z,r,elev, angle,bx,by,city
  {-8.5, 13.5, 2.3, 16, 0.35, 110, 78, 1.0}, {-17.5, 3.5, 0.62, 30, 1.1, 120, 70, .25}, {2, 12, 0.75, 58, 0.2, 120, 72, .3}, {-5, -1, 0.65, 95, 0.8, 115, 70, .25},
  {13.9, 2.1, 0.42, 592, 0.9, 100, 66, .2}, {-30.4, -19.4, 0.42, 16, 0.3, 100, 66, .2}, {16, 16, 0.85, 72, 0.6, 120, 74, .35}, {-2, 22, 0.6, 24, 1.3, 115, 70, .25}};
const double ROADS[NROAD][4] = {{-13.6, 9.4, -8.6, 12.5}, {-17.5, 3.5, -16.4, 9.0}, {-7.9, 12.6, 2, 12}, {2, 12, 16, 16}, {-8.1, 14.6, -2, 22}, {-17.5, 3.5, -5, -1}, {2, 12, -5, -1}, {16, 16, 13.9, 2.1}, {-16.4, 9.0, -13.6, 9.4}};
const double RIVER[NRIVER][2] = {{-31, 21}, {-24, 17.8}, {-18, 16.4}, {-12, 15}, {-7, 13.4}, {-1, 13.6}, {4.5, 9.5}, {8, 7}}, ISLES[4][3] = {{-31, -21, 5.8}, {-36, 6, 3}, {-24, 31, 3.8}, {31, 29, 5}}, FJORD[3][2] = {{-3, -34}, {1, -20}, {4.5, -11}};
const std::vector<int> CHAINS[NCHAIN] = {{1, 8, 0}, {2}, {3}, {4}, {5}, {6}, {7}};
static inline double S(double x) { return std::sin(x); }
V2 roadWarp(double x, double z) { return {S(z / 830 + 1.3) * 95 + S(z / 310 + 4) * 26 + S(x / 540) * 30, S(x / 910 + 2.1) * 95 + S(x / 290) * 26 + S(z / 620 + .7) * 30}; }
struct RoadGeo { double ax, az, bx, bz; explicit RoadGeo(int r) : ax(ROADS[r][0] * 1000), az(ROADS[r][1] * 1000), bx(ROADS[r][2] * 1000), bz(ROADS[r][3] * 1000) {} double f(double x, double z) const { return smooth(0, 1800, jsMin(hyp(x - ax, z - az), hyp(x - bx, z - bz))); } };
double roadDist(double x, double z) { double m = 1e9; V2 w = roadWarp(x, z); for (int r = 0; r < NROAD; r++) { RoadGeo g(r); double f = g.f(x, z), qx = x + w.x * f - g.ax, qz = z + w.y * f - g.az, dx = g.bx - g.ax, dz = g.bz - g.az, t = clamp((qx * dx + qz * dz) / (dx * dx + dz * dz), 0, 1); m = jsMin(m, hyp(qx - dx * t, qz - dz * t)); } return m; }
double World::roadNear(double x, double z) const { double m = 1e9; V2 w = roadWarp(x, z); for (int r = 0; r < NROAD; r++) { RoadGeo g(r); double f = g.f(x, z), qx = x + w.x * f - g.ax, qz = z + w.y * f - g.az, dx = g.bx - g.ax, dz = g.bz - g.az, L = hyp(dx, dz), t = clamp((qx * dx + qz * dz) / (L * L), range[r][0] / L, jsMin(range[r][1] / L, 1)); m = jsMin(m, hyp(qx - dx * t, qz - dz * t)); } return m; }
// town grid: world <-> grid coordinates (rotated and curved)
V2 townW(double x, double y, int t) {
  bool big = TOWNS[t][7] > .5; double a = big ? 1 : .55, r = hyp(x, y), m = big ? 1 + (r / jsMax(jsMax(std::fabs(x), std::fabs(y)), 1) - 1) * smooth(1300, 350, r) : 1, u = x * m, v = y * m;
  return {u + S(v / 230 + t) * 24 + S(v / 97) * 7 + a * 70 * S(v / 720 + t * 3) + 14 * S(u / 71 + t) + 21 * S(u / 163 + t * 2), v + S(u / 260 + t * 2) * 24 + S(u / 110) * 7 + a * 80 * S(u / 810 + t) + 9 * S(v / 53 + t * 2) + 17 * S(v / 131 + t)};
}
V2 townQ(int t, double x, double z) { const double *T = TOWNS[t]; double dx = x - T[0] * 1000, dz = z - T[1] * 1000, c = std::cos(T[4]), s = S(T[4]); return townW(c * dx + s * dz, -s * dx + c * dz, t); }
V2 townP(int t, double X, double Y) {
  const double *T = TOWNS[t]; double c = std::cos(T[4]), s = S(T[4]), x = X * .85, y = Y * .85;
  for (int k = 0; k < 14; k++) { V2 f = townW(x, y, t); double ex = X - f.x, ey = Y - f.y; if (std::fabs(ex) + std::fabs(ey) < .002) break; V2 a = townW(x + .5, y, t), b = townW(x, y + .5, t); double A = (a.x - f.x) * 2, C = (a.y - f.y) * 2, B = (b.x - f.x) * 2, D = (b.y - f.y) * 2, d = A * D - B * C, g = k < 7 ? 1 : .6; x += (ex * D - ey * B) / d * g; y += (ey * A - ex * C) / d * g; }
  return {T[0] * 1000 + c * x - s * y, T[1] * 1000 + s * x + c * y};
}
double townF(int t, double X, double Y) { double a = std::atan2(Y, X); return hyp(X, Y) / (TOWNS[t][2] * 1000) + .10 * S(a * 3 + t * 1.7) + .07 * S(a * 5 + t * 2.9) + .05 * S(a * 9 + t) + .11 * S(X / 310 + t) * S(Y / 270 + t * 2) + .07 * S(X / 140 + t * 3) * S(Y / 165); }
V2 pcg2(uint32_t x, uint32_t y) { const uint32_t M = 1664525; x = x * M + 1013904223u; y = y * M + 1013904223u; x += y * M; y += x * M; x ^= x >> 16; y ^= y >> 16; x += y * M; y += x * M; x ^= x >> 16; y ^= y >> 16; return {x / 4294967295., y / 4294967295.}; }
// lay the country roads into the terrain: at most 9 % gradient, cuttings and embankments with soft slopes
std::vector<RoadPt> roadLine(int ri) {
  RoadGeo g(ri); double L = hyp(g.bx - g.ax, g.bz - g.az); int n = int(jsRound(L / 4)); std::vector<RoadPt> P; P.reserve(n + 1);
  for (int k = 0; k <= n; k++) { double X = lerp(g.ax, g.bx, double(k) / n), Z = lerp(g.az, g.bz, double(k) / n), x = X, z = Z; for (int i = 0; i < 16; i++) { double f = g.f(x, z); V2 w = roadWarp(x, z); x = X - w.x * f; z = Z - w.y * f; } P.push_back({x, z, ri, double(k) / n * L}); }
  return P;
}
std::vector<RoadPt> chainLine(int c) { std::vector<RoadPt> P; for (size_t q = 0; q < CHAINS[c].size(); q++) { auto l = roadLine(CHAINS[c][q]); P.insert(P.end(), l.begin() + (q ? 1 : 0), l.end()); } return P; }
void gradeRoads(float *H, int N) {
  const double c = W_SIZE / N; auto at = [&](double x, double z) { double u = (x + W_HALF) / c, v = (z + W_HALF) / c; int i = int(u), j = int(v); double f = u - i, g = v - j; int k = j * N + i; return lerp(lerp(H[k], H[k + 1], f), lerp(H[k + N], H[k + N + 1], f), g); };
  struct Best { double d, y; }; std::unordered_map<int, Best> best;
  for (int ch = 0; ch < NCHAIN; ch++) {
    auto P = chainLine(ch); int n = int(P.size()); const double g = .42; std::vector<double> up(n), lo(n), mx(n), mn(n), y(n), yy(n);
    for (int i = 0; i < n; i++) { double h = jsMax(at(P[i].x, P[i].z), 3.6); up[i] = lo[i] = h; bool pin = false; for (auto &t : TOWNS) if (hyp(P[i].x - t[0] * 1000, P[i].z - t[1] * 1000) < t[2] * 980) pin = true; mx[i] = pin ? h : 1e9; mn[i] = pin ? h : -1e9; }
    for (int i = 1; i < n; i++) { up[i] = jsMin(up[i], up[i - 1] + g); lo[i] = jsMax(lo[i], lo[i - 1] - g); mx[i] = jsMin(mx[i], mx[i - 1] + g); mn[i] = jsMax(mn[i], mn[i - 1] - g); }
    for (int i = n - 2; i >= 0; i--) { up[i] = jsMin(up[i], up[i + 1] + g); lo[i] = jsMax(lo[i], lo[i + 1] - g); mx[i] = jsMin(mx[i], mx[i + 1] + g); mn[i] = jsMax(mn[i], mn[i + 1] - g); }
    for (int i = 0; i < n; i++) y[i] = jsMax(jsMin((up[i] + lo[i]) / 2, mx[i]), mn[i]); // towns keep their height
    for (int k = 0; k < 40; k++) { for (int i = 0; i < n; i++) yy[i] = i && i < n - 1 ? (y[i - 1] + 2 * y[i] + y[i + 1]) / 4 : y[i]; y.swap(yy); }
    for (int i = 0; i < n; i += 2) { double x = P[i].x, z = P[i].z; int u = int(jsRound((x + W_HALF) / c)), v = int(jsRound((z + W_HALF) / c)), R = int(std::ceil(170 / c)); for (int b = -R; b <= R; b++) for (int a = -R; a <= R; a++) { double d = hyp((u + a) * c - W_HALF - x, (v + b) * c - W_HALF - z); if (d > 170) continue; int k = (v + b) * N + u + a; auto it = best.find(k); if (it == best.end()) best.emplace(k, Best{d, y[i]}); else if (d < it->second.d) it->second = {d, y[i]}; } }
  }
  for (auto &[k, b] : best) { if (H[k] < 1.5) continue; double w = 1 - smooth(27, jsMin(48 + std::fabs(H[k] - b.y) * 2.6, 168), b.d); H[k] = float(lerp(H[k], b.y, w)); }
}

World::World(std::vector<float> &&heights, int n, std::vector<uint8_t> &&m, int mn) : h(std::move(heights)), N(n), cell(W_SIZE / n), mat(std::move(m)), MN(mn) { minmax(); treeTiles(); initBlocks(); buildTowns(); buildAirports(); buildFarms(); }
World::World(int) : N(0), cell(1), MN(0) { addRunways(); } // only what planes of the computer need, for the server
void World::addRunways() {
  ports.assign(AIRPORTS, AIRPORTS + NAIR); for (int i = 0; i < NAIR; i++) for (int s : {-1, 1}) { const Airport &a = ports[i]; double hdg = wrap360(a.hdg + (s > 0 ? 180 : 0)); V2 p = apPos(a, s * a.hl * 1000, 0); int n = int(jsRound(hdg / 10)); char b[8]; snprintf(b, 8, "%02d", (n ? n : 36) & 63); runways.push_back({&a, i, hdg, p.x, p.y, a.elev, a.hl * 2000, b}); }
}
double World::height(double x, double z) const {
  double tx = (x + W_HALF) / cell, tz = (z + W_HALF) / cell; if (!(tx >= 0 && tz >= 0 && tx < N - 1 && tz < N - 1)) return -160;
  int i = int(tx), j = int(tz); double fx = tx - i, fz = tz - j; const float *p = &h[size_t(j) * N + i]; return lerp(lerp(p[0], p[1], fx), lerp(p[N], p[N + 1], fx), fz);
}
V2 World::slope(double x, double z) const { const double e = 6; return {(height(x + e, z) - height(x - e, z)) / (2 * e), (height(x, z + e) - height(x, z - e)) / (2 * e)}; }
double World::meshH(double x, double z) const { double u = (x + W_HALF) / 20, v = (z + W_HALF) / 20; int i = int(std::floor(u)), j = int(std::floor(v)); double f = u - i, g = v - j; auto H = [&](int a, int b) { return height(a * 20 - W_HALF, b * 20 - W_HALF); }; double a = H(i, j), b = H(i, j + 1), c = H(i + 1, j), d = H(i + 1, j + 1); return (i + j) & 1 ? (f + g < 1 ? a + (c - a) * f + (b - a) * g : d + (b - d) * (1 - f) + (c - d) * (1 - g)) : (g > f ? a + (b - a) * g + (d - b) * f : a + (c - a) * f + (d - c) * g); }
double World::matAt(double x, double z, int c) const { int i = int(clamp(std::trunc((x + W_HALF) / W_SIZE * MN), 0, MN - 1)), j = int(clamp(std::trunc((z + W_HALF) / W_SIZE * MN), 0, MN - 1)); return mat[(size_t(j) * MN + i) * 4 + c] / 255.; }
void World::minmax() { // height limits per 1280 m tile, then a pyramid
  const int n = 64, st = N / n; Pyr p{n, std::vector<float>(n * n), std::vector<float>(n * n)}; maxH = 0;
  for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { double a = 1e9, b = -1e9; for (int y = 0; y <= st; y += 2) for (int x = 0; x <= st; x += 2) { double v = h[size_t(std::min(j * st + y, N - 1)) * N + std::min(i * st + x, N - 1)]; if (v < a) a = v; if (v > b) b = v; } p.mi[j * n + i] = float(jsMax(a - 4, 0)); p.ma[j * n + i] = float(jsMax(b + 12, 0)); maxH = jsMax(maxH, b); }
  pyr.push_back(std::move(p));
  for (int m = n / 2; m >= 1; m /= 2) { const Pyr &P = pyr.back(); int q = P.n; Pyr o{m, std::vector<float>(m * m), std::vector<float>(m * m)}; for (int j = 0; j < m; j++) for (int i = 0; i < m; i++) { int k = j * 2 * q + i * 2; o.mi[j * m + i] = std::min({P.mi[k], P.mi[k + 1], P.mi[k + q], P.mi[k + q + 1]}); o.ma[j * m + i] = std::max({P.ma[k], P.ma[k + 1], P.ma[k + q], P.ma[k + q + 1]}); } pyr.push_back(std::move(o)); }
}
V2 World::bounds(int lvl, double x, double z) const { // level 0 = 1280 m
  if (lvl > 5 || lvl >= int(pyr.size())) return {0, maxH + 20}; const double s = 1280 << lvl, half = pyr[0].n * 640.; int n = pyr[lvl].n, i = int(jsRound((x + half) / s)), j = int(jsRound((z + half) / s)); if (i < 0 || j < 0 || i >= n || j >= n) return {0, 1}; return {pyr[lvl].mi[j * n + i], pyr[lvl].ma[j * n + i]};
}
void World::treeTiles() { const int n = 256, st = MN / n; tt.resize(n * n); for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { bool f = false, l = false; for (int y = 0; y < st; y++) for (int x = 0; x < st; x++) { size_t k = (size_t(j * st + y) * MN + i * st + x) * 4; if (mat[k] > 45) f = true; if (mat[k + 1] > 100 || mat[k + 2] > 100) l = true; } tt[j * n + i] = f ? 2 : l; } }
static inline int cellKey(double x, double z) { return int(std::floor(x / 100)) * 4096 + int(std::floor(z / 100)); }
void World::addObs(double x, double z, double rot, double hx, double hz, double y0, double y1) { double r = hyp(hx, hz); Obs o{x, z, std::cos(rot), S(rot), hx, hz, y0, y1}; for (int i = int(std::floor((x - r) / 100)); i <= int(std::floor((x + r) / 100)); i++) for (int j = int(std::floor((z - r) / 100)); j <= int(std::floor((z + r) / 100)); j++) obs[i * 4096 + j].push_back(o); }
bool World::nearObstacle(double x, double z) const { return obs.find(cellKey(x, z)) != obs.end(); }
bool World::obstacle(double x, double y, double z) const { auto l = obs.find(cellKey(x, z)); if (l == obs.end()) return false; for (auto &o : l->second) { if (y > o.y1 || y < o.y0) continue; double dx = x - o.x, dz = z - o.z; if (std::fabs(o.c * dx + o.s * dz) < o.hx && std::fabs(-o.s * dx + o.c * dz) < o.hz) return true; } return false; }
bool World::obstacleAt(double x, double y, double z, V3 &n) const { // obstacle with push-out direction for the debris
  auto l = obs.find(cellKey(x, z)); if (l == obs.end()) return false;
  for (auto &o : l->second) { if (y > o.y1 || y < o.y0) continue; double dx = x - o.x, dz = z - o.z, u = o.c * dx + o.s * dz, v = -o.s * dx + o.c * dz, pu = o.hx - std::fabs(u), pv = o.hz - std::fabs(v); if (pu < 0 || pv < 0) continue; double pt = o.y1 - y; if (pt < jsMin(pu, pv) && pt < 2.5) { n = {0, 1, 0}; return true; } if (pu < pv) { double s = u < 0 ? -1 : 1; n = {o.c * s, 0, o.s * s}; } else { double s = v < 0 ? -1 : 1; n = {-o.s * s, 0, o.c * s}; } return true; }
  return false;
}
double World::canopy(double x, double z) const { double m = matAt(x, z, 0); if (m < .25 || !nz) return 0; return m + (nzR(x / 190, z / 190) - .5) * .55 > .54 ? 8.5 : 0; } // same mask as in the tree shader
double World::addB(BData &g, double x, double z, double rot, double sx, double sy, double sz, int type, double seed) {
  double e = jsMax(sx, sz) * .4, y = std::min({height(x, z), height(x + e, z), height(x - e, z), height(x, z + e), height(x, z - e)}); if (y < 1.5) return NIL;
  for (double v : {x, y, z, rot, sx, sy, sz, type + clamp(seed, .001, .998)}) g.data.push_back(float(v)); g.n++; addObs(x, z, rot, sx / 2, sz / 2, y - 3, y + sy + (type == 0 ? 2 : 0)); return y;
}
// town plan. use: 1 houses, 2 perimeter blocks, 3 towers, 4 park, 5 sports, 6 industry, 7 market, 8 old town, 9 slabs, 10 square
void World::initTown(int t) {
  const double *T = TOWNS[t], r = T[2], bx = T[5], by = T[6]; const bool big = T[7] > .5; Rng R(t * 131 + 17); auto k_ = [t](int i, int j) { return K(t, i, j); }; struct Blk { int i, j; double d; }; std::vector<Blk> L; auto &B = blk; const int NN = int(blk.size());
  for (int j = -47; j < 47; j++) for (int i = -47; i < 47; i++) { if (townF(t, (i + .5) * bx, (j + .5) * by) >= .93) continue; static const double UV[5][2] = {{.5, .5}, {0, 0}, {1, 0}, {0, 1}, {1, 1}}; bool ok = true; for (int k = 0; k < 5 && ok; k++) { V2 p = townP(t, (i + UV[k][0]) * bx, (j + UV[k][1]) * by); V2 s; ok = height(p.x, p.y) >= 3 && (s = slope(p.x, p.y), hyp(s.x, s.y) < .30) && (k || matAt(p.x, p.y, 3) < .05); } if (ok) { B[k_(i, j)] = 1; L.push_back({i, j, hyp((i + .5) * bx, (j + .5) * by) / (r * 1000)}); } }
  if (L.empty()) return; Blk near = L[0]; for (auto &b : L) if (b.d < near.d) near = b; auto pick = [&](auto f) -> const Blk * { for (int k = 0; k < 60; k++) { const Blk &q = L[int(R() * L.size())]; if (f(q)) return &q; } return nullptr; };
  for (auto &[i, j, d] : L) { double a = std::atan2((j + .5) * by, (i + .5) * bx), n = S(i * .52 + 1) * S(j * .61 + 2); B[k_(i, j)] = big ? d < .17 ? 8 : hyp(i - 6, j + 6) < 4.3 ? 3 : a > 1.75 && a < 2.75 && d > .40 ? 6 : d < .50 + .10 * n ? 2 : n > .60 ? 9 : R() < .035 ? 7 : 1 : d < .30 ? R() < .7 ? 8 : 1 : 1; }
  auto rect = [&](const Blk *q, int w, int h, int c) { if (q) for (int v = 0; v < h; v++) for (int u = 0; u < w; u++) { int k = k_(q->i + u, q->j + v); if (k < NN && B[k] && B[k] != 10) B[k] = c; } };
  if (big) {
    rect(pick([](const Blk &q) { return q.d > .20 && q.d < .42; }), 4, 5, 4); for (int k = 0; k < 11; k++) { auto q = pick([](const Blk &q) { return q.d > .16; }); int w = 1 + int(R() * 3), h = 1 + int(R() * 3); rect(q, w, h, 4); }
    for (int k = 0; k < 9; k++) rect(pick([&](const Blk &q) { return q.d > .45 && B[k_(q.i, q.j)] != 6; }), 1, 1, 5); for (int k = 0; k < 3; k++) rect(pick([](const Blk &q) { return q.d < .5; }), 1, 1, 10);
  } else { rect(pick([](const Blk &q) { return q.d > .4; }), 1, 1, 5); { auto q = pick([](const Blk &q) { return q.d > .2; }); int w = 1 + (R() < .5); rect(q, w, 1, 4); } for (int k = 0; k < 2; k++) { auto q = pick([](const Blk &q) { return q.d > .6; }); int w = 1 + (R() < .4); rect(q, w, 1, k ? 7 : 6); } }
  B[k_(near.i, near.j)] = 10;
  // street classes: irregularly spread main and collector streets
  struct Line { uint8_t v[128] = {}; int get(int i) const { return v[i + 64] ? v[i + 64] : 1; } }; auto line = [&] { Line m; m.v[64] = big ? 3 : 2; if (big) for (int s : {-1, 1}) for (int k = 0, c = 3; k < 47;) { k += 2 + int(R() * 4); c = c == 3 ? 2 : R() < .6 ? 3 : 2; m.v[k * s + 64] = c; } return m; }; Line cx = line(), cy = line(); auto &X = exA, &Y = eyA; static const double dens[] = {0, .36, .16, .10, 1, .4, .62, .45, .20, .50, 0};
  for (int j = -47; j < 48; j++) for (int i = -47; i < 48; i++) { int k = k_(i, j), c = B[k], l = B[k_(i - 1, j)], d = B[k_(i, j - 1)]; if (c || l) X[k] = c == 4 && l == 4 && cx.get(i) < 3 ? 0 : cx.get(i); if (c || d) Y[k] = c == 4 && d == 4 && cy.get(j) < 3 ? 0 : cy.get(j); }
  auto deg = [&](int i, int j) { return (X[k_(i, j)] > 0) + (X[k_(i, j - 1)] > 0) + (Y[k_(i, j)] > 0) + (Y[k_(i - 1, j)] > 0); }; struct Ed { bool x; int i, j; double r; }; std::vector<Ed> E; for (auto &b : L) { E.push_back({true, b.i, b.j, R()}); E.push_back({true, b.i + 1, b.j, R()}); E.push_back({false, b.i, b.j, R()}); E.push_back({false, b.i, b.j + 1, R()}); } std::stable_sort(E.begin(), E.end(), [](const Ed &p, const Ed &q) { return p.r < q.r; });
  // avoid dead ends: a street is dropped only if at least two others remain at both ends
  for (auto &[x, i, j, _] : E) { int k = k_(i, j); auto &a = x ? X : Y; if (a[k] != 1) continue; int p = B[k], q = B[x ? k_(i - 1, j) : k_(i, j - 1)]; if (R() < (p && q ? jsMax(dens[p], dens[q]) : .55) && deg(i, j) >= 3 && deg(x ? i : i + 1, x ? j + 1 : j) >= 3) a[k] = 0; }
  for (auto &b : L) for (int c = 0; c < 4; c++) { int i = b.i, j = b.j, u = c & 1, v = c >> 1, ni = i + u, nj = j + v; if (deg(ni, nj) != 2 || R() > .75) continue; int kx = k_(ni, v ? nj - 1 : nj), ky = k_(u ? ni - 1 : ni, nj); if (X[kx] != 1 || Y[ky] != 1) continue; if (B[k_(u ? ni : ni - 1, j)] || B[k_(i, v ? nj : nj - 1)]) continue; if (deg(ni, v ? nj - 1 : nj + 1) >= 3 && deg(u ? ni - 1 : ni + 1, nj) >= 3) X[kx] = Y[ky] = 0; }
  for (int j = -47; j < 48; j++) for (int i = -47; i < 48; i++) { int k = k_(i, j); city[k * 4] = B[k] * 20; city[k * 4 + 1] = X[k] * 80; city[k * 4 + 2] = Y[k] * 80; city[k * 4 + 3] = S(i * .35 + t) * S(j * .41 + t * 2) > .1 ? 255 : 0; }
}
void World::initBlocks() {
  const int NN = 96 * 96 * NTOWN; blk.assign(NN, 0); exA.assign(NN, 0); eyA.assign(NN, 0); city.assign(NN * 4, 0); for (int t = 0; t < NTOWN; t++) initTown(t);
  // where the country roads meet the first town street
  for (auto &r : range) { r[0] = 0; r[1] = 1e9; }
  for (int c = 0; c < NCHAIN; c++) {
    Entry &e = entry[c]; auto P = chainLine(c); const int n = int(P.size()); int m = -1; for (int k = 0; k < n / 2. && m < 0; k++) for (int i : {(n >> 1) + k, (n >> 1) - k}) if (i >= 0 && i < n && !blockAt(P[i].x, P[i].z) && meshH(P[i].x, P[i].z) > 2) { m = i; break; } if (m < 0) continue;
    auto go = [&](int s) { for (int i = m; i + s >= 0 && i + s < n; i += s) { Cross h = crossStreet(P[i], P[i + s]); if (h.on) { h.pi = i; h.sr = P[i].ri; h.s = P[i].s; return h; } } return Cross{}; }; Cross A = go(-1), B = go(1); if (!A.on || !B.on) continue;
    range[CHAINS[c].front()][0] = A.s - 5; range[CHAINS[c].back()][1] = B.s + 5; e.on = true; e.P = std::move(P); e.A = A; e.B = B;
  }
}
Cross World::crossStreet(const RoadPt &a, const RoadPt &b) const {
  for (int t = 0; t < NTOWN; t++) { const double *T = TOWNS[t]; if (hyp(a.x - T[0] * 1000, a.z - T[1] * 1000) > T[2] * 1500) continue; V2 p = townQ(t, a.x, a.z), q = townQ(t, b.x, b.z); for (int k = 0; k < 2; k++) { bool vx = !k; double w = vx ? T[5] : T[6], u0 = p[k] / w, u1 = q[k] / w; if (std::floor(u0) == std::floor(u1)) continue; int l = int(jsMax(std::floor(u0), std::floor(u1))); double f = (l - u0) / (u1 - u0), o = lerp(p[1 - k], q[1 - k], f) / (vx ? T[6] : T[5]); int m = int(std::floor(o)); if (vx ? eX(t, l, m) : eY(t, m, l)) return {true, t, vx ? l : m, vx ? m : l, vx, o - m, {lerp(a.x, b.x, f), lerp(a.z, b.z, f)}}; } }
  return {};
}
bool World::blockAt(double x, double z) const { for (int t = 0; t < NTOWN; t++) { const double *T = TOWNS[t]; if (hyp(x - T[0] * 1000, z - T[1] * 1000) > T[2] * 1400) continue; V2 q = townQ(t, x, z); if (inBlk(t, int(std::floor(q.x / T[5])), int(std::floor(q.y / T[6])))) return true; } return false; }
void World::buildTowns() {
  for (int t = 0; t < NTOWN; t++) {
    const double *T = TOWNS[t], bx = T[5], by = T[6], HP = PI / 2; Rng R(t * 97 + 5); BGroup g{T[0] * 1000, T[1] * 1000, T[2] * 1350}; auto ln = [&](double a, double b) { return lerp(a, b, R()); };
    for (int j = -47; j < 47; j++) for (int i = -47; i < 47; i++) {
      const int c = blk[K(t, i, j)]; if (!c || c == 4) continue; const V2 o = townP(t, (i + .5) * bx, (j + .5) * by), px = townP(t, (i + .5) * bx + 8, (j + .5) * by), py = townP(t, (i + .5) * bx, (j + .5) * by + 8); const double gx = hyp(px.x - o.x, px.y - o.y) / 8, gy = hyp(py.x - o.x, py.y - o.y) / 8, W = bx * gx, H = by * gy;
      const int L = eX(t, i, j), Q = eX(t, i + 1, j), D = eY(t, i, j), U = eY(t, i, j + 1); auto mg = [](int k) { return k ? STW[k] + 2.7 : 1.2; }; const double l = mg(L), q = mg(Q), d = mg(D), u = mg(U);
      // position in the block in metres: a across, b along; size sx, sy, sz
      auto put = [&](bool flat, double a, double b, double rot, double sx, double sy, double sz, int ty) { const double X = i * bx + a / gx, Y = j * by + b / gy; const V2 p = townP(t, X, Y), e = townP(t, X + 1, Y); const double f = hyp(sx, sz) / 2; if (roadNear(p.x, p.y) < f + 7) return; const V2 s = slope(p.x, p.y); if (hyp(s.x, s.y) > .35) return; const double y = addB(flat ? g.flat : g.gable, p.x, p.y, rot + std::atan2(e.y - p.y, e.x - p.x), sx, sy, sz, ty, R()); if (!nil(y) && sy > 45) for (double v : {-.35, .35}) lights.push_back({p.x + v * sx, y + sy + 1.5, p.y + v * sz, 0, 1, .05, .03, 2.5}); };
      // a row along one side of the block: 0 bottom, 1 top, 2 left, 3 right
      auto row = [&](int sd, double w0, double w1, double dep, double back, double g0, double g1, auto f, double in0 = 0) { const bool hor = sd < 2; const double A = (hor ? l : d) + in0, B = (hor ? W - q : H - u) - in0; double p = A + (g1 > 2 ? ln(0, 4) : 0); while (p < B - w0 * .8) { double w = ln(w0, w1); if (p + w > B) { w = B - p; if (w < w0 * .7) break; } const double dp = dep * ln(.92, 1.08), off = back + dp / 2, m = p + w / 2, a = hor ? m : sd == 2 ? l + off : W - q - off, b = hor ? sd == 0 ? d + off : H - u - off : m; f(a, b, hor ? 0 : HP, w, dp); p += w + ln(g0, g1); } };
      if (c == 1) {
        int V[4], nv = 0, nh = 0; { const int e[] = {D, U, L, Q}; for (int k = 0; k < 4; k++) if (e[k]) { V[nv++] = k; nh += k < 2; } } const bool hor = nh == 2 || (nh && R() < .6); const int nu = hor ? nh : std::min(nv, 3); const double bk = ln(3, 8), wd = ln(9, 12); const bool tall = R() < .16;
        for (int z = 0; z < nu; z++) { const int k = V[z]; const double dep = ln(8.5, 10.5), back = bk + ln(0, 2); row(k, wd, wd + 3.5, dep, back, tall ? 3 : 5, tall ? 6 : 15, [&](double a, double b, double ro, double w, double dp) { if (R() < .07) return; const double rt = ro + (R() < .28 ? HP : ln(-.05, .05)), h = tall ? ln(6, 8.2) : ln(3.6, 6.2); put(false, a, b, rt, w, h, dp, 0); if (R() < .3) put(true, a + (ro ? 0 : w / 2 + 2.6), b + (ro ? w / 2 + 2.6 : 0), ro, 3.2, 2.6, 5.8, 2); }, k > 1 && nh ? 20 : 0); }
      } else if (c == 2) {
        const double h0 = ln(10, 19); const bool fl = R() < .4; const double dp = ln(11, 13); auto f = [&](double a, double b, double ro, double w, double z) { const bool ft = fl ? R() < .85 : R() < .12; const double h = h0 * ln(.86, 1.14); put(ft, a, b, ro, w + .2, h, z, 0); };
        for (int k : {0, 1}) if ((k ? U : D) || R() < .5) { const double g1 = R() < .3 ? 9 : .1; row(k, 13, 25, dp, .3, 0, g1, f); } for (int k : {2, 3}) if ((k > 2 ? Q : L) || R() < .35) row(k, 12, 22, dp, .3, 0, .1, f, dp + 1); if (R() < .4) { const double a = W / 2 + ln(-8, 8), x = ln(12, 26), y = ln(4, 8), z = ln(8, 13); put(true, a, H / 2, 0, x, y, z, 2); }
      } else if (c == 8) {
        auto f = [&](double a, double b, double ro, double w, double z) { if (R() < .05) return; const double r1 = ro + ln(-.05, .05), r2 = r1 + (R() < .35 ? HP : 0), h = ln(7, 13); put(false, a, b, r2, w, h, z, 0); }; for (int k : {0, 1}) row(k, 7, 11.5, 10, .2, 0, .9, f); for (int k : {2, 3}) row(k, 7, 11, 9.5, .2, 0, .9, f, 11);
        if (H > 58) for (int k = 0; k < 3; k++) { const double a = ln(l + 22, W - q - 22), b = H / 2 + ln(-5, 5), r = ln(0, 3), x = ln(6, 10), y = ln(4, 7), z = ln(6, 9); put(false, a, b, r, x, y, z, 0); }
      } else if (c == 3) {
        const int n = R() < .5 ? 1 : 2; const double iw = W - l - q; for (int k = 0; k < n; k++) { const double w = iw / n, h = R() < .55 ? ln(45, 105) : ln(18, 36), sx = jsMin(w * .8, h > 45 ? ln(24, 36) : 60), sz = jsMin((H - d - u) * .8, h > 45 ? ln(24, 34) : 48); if (h > 45) { const double y = ln(7, 12); put(true, l + w * (k + .5), H / 2, 0, jsMin(w * .92, sx + 14), y, jsMin(H - d - u - 3, sz + 14), 1); } put(true, l + w * (k + .5), H / 2, 0, sx, h, sz, 1); }
      } else if (c == 9) { const int n = H > 84 ? 3 : 2; const double h = ln(14, 32); for (int k = 0; k < n; k++) { const double a = W / 2 + ln(-9, 9), x = jsMin(W - l - q - 12, ln(46, 68)), y = h * ln(.9, 1.1); put(true, a, d + 10 + (H - d - u - 20) * (double(k) / (n - 1)), 0, x, y, 12, 0); } }
      else if (c == 6) { double p = l + 5; while (p < W - q - 24) { const double w = jsMin(ln(28, 66), W - q - 5 - p), z = jsMin(ln(22, 42), H - d - u - 14); const bool up = R() < .5, ft = R() < .45; const double y = ln(6.5, 12.5); put(ft, p + w / 2, up ? d + 6 + z / 2 : H - u - 6 - z / 2, 0, w, y, z, 2); if (R() < .5) { const double a = p + ln(6, w - 6), x2 = ln(10, 18), y2 = ln(6, 11); put(true, a, up ? H - u - 9 : d + 9, 0, x2, y2, 10, 1); } p += w + ln(8, 18); } }
      else if (c == 7) { const double w = jsMin(W - l - q - 14, 58), y = ln(6, 8); put(true, l + 7 + w / 2, d + 24, 0, w, y, 32, 2); if (R() < .6) put(true, W - q - 10, H - u - 9, 0, 13, 4.5, 9, 1); }
      else if (c == 5) put(false, l + 13, H - u - 6, 0, 15, 3.4, 7, 0);
      else if (c == 10) { const double a = W / 2 + ln(-6, 6), b = H / 2; put(false, a, b, 0, 30, 11, 13, 0); put(false, a - 19, b, 0, 8.5, 27, 8.5, 0); for (int k : {0, 1}) row(k, 8, 13, 10, .2, 0, 1, [&](double x, double y, double ro, double w, double z) { if (R() < .75) { const double h = ln(8, 14); put(false, x, y, ro, w, h, z, 0); } }); }
    }
    buildings.push_back(std::move(g));
    // lamps per street class
    auto lamp = [&](double X, double Y, int k, bool sod) { static const float C[4][4] = {{1, .86f, .64f, 1.45f}, {1, .74f, .44f, 1.1f}, {1, .53f, .19f, .85f}, {1, .80f, .55f, .60f}}; const V2 p = townP(t, X, Y); const double y = height(p.x, p.y); const float *c = C[k == 3 ? 0 : k == 2 ? 1 : sod ? 2 : 3]; if (y > 1.5) lamps.insert(lamps.end(), {float(p.x), float(y + (k > 2 ? 9 : 6.5)), float(p.y), -30, c[0], c[1], c[2], c[3], 0, 0, 0, 0}); };
    for (int j = -47; j < 48; j++) for (int i = -47; i < 48; i++) { const bool sod = city[K(t, i, j) * 4 + 3] > 0; for (int e = 0; e < 2; e++) { const int c = e ? eY(t, i, j) : eX(t, i, j); const double w = e ? bx : by; if (!c) continue; auto f = [&](double v, double o) { e ? lamp(v, j * by + o, c, sod) : lamp(i * bx + o, v, c, sod); }; const double Sp = LSP[c], z = (e ? i : j) * w; for (int k = int(std::ceil(z / Sp - .5)); (k + .5) * Sp < z + w; k++) if (c == 3) { f((k + .5) * Sp, STW[3]); f((k + .5) * Sp, -STW[3]); } else f((k + .5) * Sp, (k & 1 ? 1 : -1) * STW[c]); } }
  }
}
void World::buildFarms() { // single farms in the fields
  std::vector<int> keys; std::vector<BGroup> cells;
  for (int i = -46; i < 46; i++) for (int j = -46; j < 46; j++) {
    const V2 ab = pcg2(i + 4000, j + 7000); const double a = ab.x, b = ab.y; if (a > .42) continue; const double x = (i + .2 + .6 * b) * 720, z = (j + .2 + .6 * std::fmod(a * 9, 1)) * 720; if (matAt(x, z, 1) < .8 || matAt(x, z, 2) > .05 || matAt(x, z, 3) > .02 || matAt(x, z, 0) > .2) continue; if (roadDist(x, z) < 75) continue; const double h = height(x, z); const V2 sl = slope(x, z); if (h < 6 || hyp(sl.x, sl.y) > .11) continue;
    bool nearAp = false; for (auto &p : AIRPORTS) { const double dx = x - p.x * 1000, dz = z - p.z * 1000, t = p.hdg * DEG; if (std::fabs(dx * S(t) - dz * std::cos(t)) < 5500 && std::fabs(dx * std::cos(t) + dz * S(t)) < 420) nearAp = true; } if (nearAp) continue;
    const int cx = int(std::floor(x / 9000)), cz = int(std::floor(z / 9000)), key = cx * 100 + cz; size_t q = std::find(keys.begin(), keys.end(), key) - keys.begin(); if (q == keys.size()) { keys.push_back(key); cells.push_back({(cx + .5) * 9000, (cz + .5) * 9000, 6400}); } BGroup &g = cells[q];
    Rng R(i * 131 + j + 9999); const double t = b * 3.14, c = std::cos(t), s = S(t); auto P = [&](double u, double v, double r, double sx, double sy, double sz, int ty) { addB(g.gable, x + c * u - s * v, z + s * u + c * v, t + r, sx, sy, sz, ty, R()); }; auto ln = [&](double a, double b) { return lerp(a, b, R()); }; double X, Y, Z;
    X = ln(11, 16); Y = ln(4.2, 6); Z = ln(9, 11); P(0, 0, 0, X, Y, Z, 0); X = ln(22, 38); Y = ln(5, 7.5); Z = ln(11, 15); P(26, 12, PI / 2, X, Y, Z, 3); if (R() < .7) { X = ln(16, 26); Y = ln(3.6, 5.5); Z = ln(8, 12); const int ty = R() < .5 ? 3 : 2; P(-4, 27, 0, X, Y, Z, ty); } if (R() < .35) P(-24, 10, PI / 2, 12, 3.4, 7, 3);
    lamps.insert(lamps.end(), {float(x + c * 13 - s * 10), float(h + 5), float(z + s * 13 + c * 10), -30, 1, .72f, .42f, .9f, 0, 0, 0, 0});
  }
  for (auto &g : cells) buildings.push_back(std::move(g));
}
V2 World::apPos(const Airport &a, double u, double v) const { double h = a.hdg * DEG; return {a.x * 1000 + S(h) * u + std::cos(h) * v, a.z * 1000 - std::cos(h) * u + S(h) * v}; }
void World::buildAirports() {
  towers.resize(NAIR); for (int i = 0; i < NAIR; i++) towers[i].name = AIRPORTS[i].name;
  for (int ai = 0; ai < NAIR; ai++) {
    const Airport &a = AIRPORTS[ai]; const double hl = a.hl * 1000, rot = (a.hdg - 90) * DEG, ty = a.hw + a.to + a.tw, back = ty + a.as[1] * 2 + 4; const bool big = a.hw > 20; BGroup g{a.x * 1000, a.z * 1000, 900}; Rng R(ai + 40);
    auto b = [&](bool flat, double u, double v, double sx, double sy, double sz, int type) { V2 p = apPos(a, u, v); addB(flat ? g.flat : g.gable, p.x, p.y, rot + 0, sx, sy, sz, type, R()); };
    if (big) {
      b(true, -50, back + 24, 150, 13, 34, 1); b(true, 60, back + 20, 60, 8, 24, 1); b(false, 135, back + 22, 34, 8, 32, 2); b(false, 178, back + 22, 34, 8, 32, 2); b(false, 221, back + 22, 34, 8, 32, 2); b(true, -190, back + 40, 40, 7, 20, 1); b(false, 280, back + 14, 26, 6, 18, 2);
      V2 p = apPos(a, -152, back + 22); props.push_back({Prop::Tower, p.x, p.y, a.elev, -rot, {}}); addObs(p.x, p.y, rot, 4.5, 4.5, a.elev - 3, a.elev + 37); lights.push_back({p.x, a.elev + 40, p.y, 0, 1, .05, .03, 4}); towers[ai].p = {p.x, a.elev, p.y};
    } else { b(false, a.ap - 28, back + 12, 20, 5, 18, 2); b(false, a.ap + 2, back + 12, 20, 5, 18, 2); b(false, a.ap + 32, back + 11, 14, 3.6, 9, 0); const V2 p = apPos(a, a.ap - 52, back + 9); props.push_back({Prop::Tower, p.x, p.y, a.elev, -rot, {}, .5}); addObs(p.x, p.y, rot, 2.6, 2.6, a.elev - 2, a.elev + 18); towers[ai].p = {p.x, a.elev, p.y}; towers[ai].s = .5; /* only in the native version */ }
    if (big) for (int k = 0; k < 2; k++) { V2 p = apPos(a, k ? -75 : -30, 243); double h = a.hdg * DEG; props.push_back({Prop::Jet, p.x, p.y, a.elev, std::atan2(-std::cos(h), -S(h)), k ? V3{.30, .02, .03} : V3{.012, .045, .14}}); addObs(p.x, p.y, rot, 2.3, 19, a.elev - 2, a.elev + 6); addObs(p.x, p.y, rot, 17, 4, a.elev - 2, a.elev + 5); }
    const int np = big ? 7 : 3; for (int i = 0; i < np; i++) { if (R() < .2) continue; static const V3 C[] = {{.5, .04, .04}, {.04, .12, .42}, {.03, .28, .12}, {.6, .33, .02}}; double u = big ? 40 + i * 26 : a.ap - 32 + i * 26, v = back - (big ? 28 : 13); V2 p = apPos(a, u, v); props.push_back({Prop::Plane, p.x, p.y, a.elev, -rot + PI, C[i % 4]}); addObs(p.x, p.y, rot, 4.5, 4, a.elev - 2, a.elev + 2.4); }
    { V2 p = apPos(a, -hl + 260, -(a.hw + 32)); props.push_back({Prop::Sock, p.x, p.y, a.elev, 0, {}}); addObs(p.x, p.y, 0, .3, .3, a.elev - 1, a.elev + 6); }
    buildings.push_back(std::move(g));
    // lighting
    auto Lt = [&](double u, double v, const V3 &c, double I, double y = .5, double w = 0) { V2 p = apPos(a, u, v); return Light{{p.x, jsMax(height(p.x, p.y), a.elev - 4) + y, p.y, w, c.x, c.y, c.z, I}}; }; const V3 wh{1, .9, .72}, gr{.1, 1, .35}, rd{1, .05, .03}, bl{.12, .25, 1};
    for (double u = -hl; u <= hl + 1; u += 60) for (int s : {-1, 1}) lights.push_back(Lt(u, s * (a.hw + 1.5), wh, 3));
    for (int k = -5; k <= 5; k++) for (int s : {-1, 1}) { lights.push_back(Lt(s * (hl + 3), k / 5. * a.hw, gr, 3.2)); lights.push_back(Lt(s * (hl + 1), k / 5. * a.hw + .8, rd, 1.2)); }
    const double tyC = a.hw + a.to; for (double u = -hl; u <= hl; u += big ? 40 : 30) { lights.push_back(Lt(u, tyC - a.tw - 1, bl, 1)); lights.push_back(Lt(u, tyC + a.tw + 1, bl, 1)); }
    if (big) for (int s : {-1, 1}) for (int d = 30; d <= 720; d += 30) { static const double W11[] = {-14, -11, -8, -5, -2, 0, 2, 5, 8, 11, 14}, W3[] = {-1.8, 0, 1.8}; const double *w = d == 300 ? W11 : W3; for (int k = 0; k < (d == 300 ? 11 : 3); k++) lights.push_back(Lt(s * (hl + d), w[k], wh, 5, 1.2)); lights.push_back(Lt(s * (hl + d), 0, {1, 1, 1}, d > 300 ? 9 : 0, 1.4, -1 - d / 90.)); }
    for (int s : {-1, 1}) { static const double an[] = {2.5, 2.83, 3.17, 3.5}; Papi p; for (int i = 0; i < 4; i++) p.l[i] = Lt(s * (hl - 290), s * (a.hw + 15 + (3 - i) * 8), wh, 14, .8, an[i]); double h = (a.hdg + (s > 0 ? 180 : 0)) * DEG; V2 q = apPos(a, s * hl, 0); p.x = q.x; p.z = q.y; p.dir = {S(h), -std::cos(h)}; papi.push_back(p); }
  }
  addRunways();
}
bool World::onPavement(double x, double z) const {
  for (auto &a : AIRPORTS) {
    double dx = x - a.x * 1000, dz = z - a.z * 1000; if (std::fabs(dx) + std::fabs(dz) > 2200) continue; double h = a.hdg * DEG, u = dx * S(h) - dz * std::cos(h), v = dx * std::cos(h) + dz * S(h), hl = a.hl * 1000, ty = a.hw + a.to;
    if (std::fabs(u) < hl + 2 && std::fabs(v) < a.hw + 1) return true; if (std::fabs(u) < hl + 2 && std::fabs(v - ty) < a.tw + 1) return true; if (std::fabs(u - a.ap) < a.as[0] + 2 && std::fabs(v - (ty + a.tw + a.as[1] - 2)) < a.as[1] + 2) return true;
    if (v > 0 && v < ty) for (double c : {-hl + 9, hl - 9, -hl * .33, hl * .33}) if (std::fabs(u - c) < a.tw + 1) return true;
  }
  return false;
}
NavFix World::navTo(const Runway &r, const Aircraft &ac) { const double dx = r.x - ac.pos.x, dz = r.z - ac.pos.z, d = hyp(dx, dz), h = r.hdg * DEG, along = dx * S(h) - dz * std::cos(h), cross = dx * std::cos(h) + dz * S(h); return {d, d, along, std::atan2(cross, jsMax(std::fabs(along) + 900, 900)) / DEG * (along + 900 < 0 ? -1 : 1), std::atan2(ac.pos.y - ac.K().hgt - r.elev, jsMax(along + 290, 1)) / DEG, &r}; } // the same numbers for one runway
NavFix World::nav(const Aircraft &ac, bool ils) const { // best runway ahead of the nose
  NavFix best; for (auto &r : runways) { if (ils && !r.ap->ils) continue; double dx = r.x - ac.pos.x, dz = r.z - ac.pos.z, d = hyp(dx, dz), h = r.hdg * DEG, along = dx * S(h) - dz * std::cos(h), cross = dx * std::cos(h) + dz * S(h), dh = std::fabs(wrapPi((r.hdg - ac.hdg) * DEG)), sc = d + (along < -r.len ? 60000 : 0) + dh * 6000 + (real ? std::fabs(cross) * 8 : 0) /* parallel runways: the one straight ahead */; if (!best.r || sc < best.sc) best = {sc, d, along, std::atan2(cross, jsMax(std::fabs(along) + 900, 900)) / DEG * (along + 900 < 0 ? -1 : 1), std::atan2(ac.pos.y - ac.K().hgt - r.elev, jsMax(along + 290, 1)) / DEG, &r}; }
  return best;
}
double World::nzR(double u, double v) const { double x = (u - std::floor(u)) * 512 - .5, y = (v - std::floor(v)) * 512 - .5; int i = int(std::floor(x)), j = int(std::floor(y)); auto g = [&](int a, int b) { return double(nz[(((b + 512) % 512) * 512 + (a + 512) % 512) * 4]); }; return lerp(lerp(g(i, j), g(i + 1, j), x - i), lerp(g(i, j + 1), g(i + 1, j + 1), x - i), y - j); }
