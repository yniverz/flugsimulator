// Turns at the points of a route: make turns && build/turns      Limits: PLAN.md, section 34
#include "../core/fms.h"
#include "../core/plane.h"
#include "../core/world.h"
#include <cstdio>
#include <vector>
void platLog(const char *s) { puts(s); } std::string checkGauges(const Plane &) { return {}; }
struct Flat : Env { double height(double, double) const override { return 10; } V2 slope(double, double) const override { return {}; } bool onPavement(double, double) const override { return true; } bool nearObstacle(double, double) const override { return false; } bool obstacle(double, double, double) const override { return false; } };
static constexpr double NM = 1852; static int bad = 0; static void most(const std::string &where, const char *what, double x, double lim) { if (x <= lim) return; bad++; printf("WRONG %s: %s %.1f, at most %.1f\n", where.c_str(), what, x, lim); }
struct Leg { double turn, nm; }; struct Result { double back = 0 /* bank to the other side after the turn */, over = 0 /* m beyond the new line */, away = 0 /* degrees turned away from the leg it flies to */; std::string crash; };
static Result fly(const Plane &p, const std::vector<Leg> &legs, double ft, double kt) {
  Result q; Flat e; auto a = makeAircraft(p); Aircraft &ac = *a; ac.init(&e); AutoflightA P; ac.apRef = &P; NavData nav; Flight f; f.from.kind = Begin::Air; f.from.x = f.from.z = 0; f.from.hdg = 0; f.from.alt = ft; f.plan.cruise = ft; double x = 0, z = 0, h = 0; for (size_t i = 0; i < legs.size(); i++) { h += legs[i].turn; x += std::sin(h * DEG) * legs[i].nm * NM; z -= std::cos(h * DEG) * legs[i].nm * NM; f.plan.via.push_back({fmt("P%zu", i), x, z}); }
  Fms F; F.load(f, nav, p, [](double, double) { return 10.; }, {0, 0}); const double y = ft * FT, H = 1 / 240.; StartState o; o.pos = {0, y, 0}; o.hdg = 0; o.speed = tasFrom(kt * KT, y); o.throttle = .5; o.n1 = 70; o.pitch = .05; ac.reset(o); P.fms = &F; P.engage(ac); P.mach = ft > 29000; P.alt = ft; F.flown = true; F.lay(ac); P.nav = true; P.vnav = false;
  size_t leg = F.leg; double turn = 0, from = 0, since = 0; int k = 0; for (double t = 0; t < 1500 && ac.crashed.empty() && !F.ended; t += H, k++) { if (k % 4 == 0) F.update(ac, H * 4); if (F.ended) break; if (F.leg != leg) { leg = F.leg; from = ac.trk; turn = wrapPi((F.r.p[leg].hdg - ac.trk) * DEG) / DEG; since = t; }
    P.tick(ac, H); ac.step(H); if (leg < 2 || t - since > 150) continue; const double s = turn > 0 ? 1 : -1; q.back = jsMax(q.back, -ac.roll * s); q.over = jsMax(q.over, -F.cross * s); if (std::fabs(turn) > 8) q.away = jsMax(q.away, -wrapPi((ac.trk - from) * DEG) / DEG * s); }
  q.crash = ac.crashed; return q;
}
int main() {
  initPlanes(); for (int i = 0; i < builtins(); i++) { const Plane &p = builtin(i); if (!p.jet || p.small() || p.jp.law > 0) continue; printf("%s\n", p.name.c_str());
    for (double t : {10., 30., -60., 90., 120.}) { const Result r = fly(p, {{0, 25}, {t, 40}}, 15000, 300); printf("  turn %4.0f: banks back %4.1f degrees, %4.0f m beyond the line %s\n", t, r.back, std::fabs(t) < 100 ? r.over : 0, r.crash.c_str()); const std::string at = p.name + fmt(", turn %.0f", t); most(at, "bank to the other side, degrees", r.back, 6); if (std::fabs(t) < 100) most(at, "m beyond the line", r.over, 320); bad += !r.crash.empty(); }
    struct S { std::vector<Leg> l; double ft, kt; }; const S ss[] = {{{{0, 14}, {95, 28}, {-93, 6}, {102, 11}}, 27000, 290}, {{{0, 14}, {-92, 20}, {-108, 7}, {76, 24}}, 13000, 290}, {{{0, 14}, {47, 12}, {88, 6}, {-36, 21}}, 15000, 290}}; int n = 0; for (auto &q : ss) { const Result r = fly(p, q.l, q.ft, q.kt); printf("  points close together, %d: %4.1f degrees away from the next leg %s\n", ++n, r.away, r.crash.c_str()); most(p.name + fmt(", points close together %d", n), "degrees the wrong way", r.away, 13); bad += !r.crash.empty(); } }
  { Route r; for (V2 q : {V2{0, 0}, V2{0, -20000}, V2{9000, -20000}, V2{9000, 20000}}) { RoutePt k; k.p = q; r.p.push_back(k); } const size_t n = routeNext(r, 2, {9200, -9000}, 80); printf("  caught the next line before the point: point %zu\n", n); if (n != 3) { bad++; puts("WRONG the point before is still next"); } }
  for (double side : {0., 500.}) { Route r; for (V2 q : {V2{0, 0}, V2{0, -40000}, V2{side, 0}}) { RoutePt k; k.p = q; r.p.push_back(k); } const size_t n = routeNext(r, 1, {0, -2000}, 130); printf("  out 40 km and back, %.0f m beside: point %zu\n", side, n); if (n != 1) { bad++; puts("WRONG the turning point is left out"); } }
  printf("%s\n", bad ? "WRONG" : "all right"); return bad > 0;
}
