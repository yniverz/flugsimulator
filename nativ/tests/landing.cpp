// Landings of the autopilot in rough air: make landing && build/landing [plane] [v]      Sources and limits: PLAN.md, section 34
#include "../core/plane.h"
#include "../core/world.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>
void platLog(const char *s) { puts(s); } std::string checkGauges(const Plane &) { return {}; }
struct Flat : Env { double height(double, double) const override { return 10; } V2 slope(double, double) const override { return {}; } bool onPavement(double, double) const override { return true; } bool nearObstacle(double, double) const override { return false; } bool obstacle(double, double, double) const override { return false; } };
struct Result { double td = NIL, sink = 0, low = 0, roll = NIL, side = 0; std::string crash; }; // m behind the threshold, ft/min, seconds below 3 m, m until it stands, m beside the centre line
static Result land(const Plane &p, double wind, double dir, double turb, double wet, int abrk, int seed) {
  Result q; Flat e; e.weather.speed = wind; e.weather.dir = dir; e.weather.turb = turb; e.weather.wet = wet; e.weather.r = Rng{double(seed * 7919 + 7)}; auto a = makeAircraft(p); Aircraft &ac = *a; ac.init(&e); AutoflightA P; ac.apRef = &P; static Airport A{"EDAA", "A", 0, 0, 0, 1.5, 0, 22, {}, 0, 0, 0, {}, true}; static const Runway rw{&A, 0, 0, 0, 0, 10, 3345, "36"};
  const double y = 10 + p.ac.hgt + 12290 * std::tan(3 * DEG), H = 1 / 240.; const int fl = p.ac.nFlap - 1; StartState o; o.pos = {0, y, 12000}; o.hdg = 0; o.flaps = fl; o.gear = true; o.throttle = .4; o.n1 = 55; o.pitch = .04; o.speed = tasFrom(150 * KT, y); ac.reset(o); ac.ctl.flaps = fl; ac.gearDown = true; ac.abrk = abrk; P.engage(ac); P.rw = &rw; P.appr = "GS"; P.ver = "G/S";
  for (double t = 0; t < 400 && ac.crashed.empty(); t += H) { P.tick(ac, H); ac.step(H); if (ac.onGround) q.side = jsMax(q.side, std::fabs(ac.pos.x)); if (!ac.landing && ac.agl < 3) q.low += H; if (ac.landing && nil(q.td)) { q.td = -ac.pos.z; q.sink = ac.landing.sink / FT * 60; } if (!nil(q.td) && ac.gs < 3) { q.roll = -ac.pos.z - q.td; break; } }
  q.crash = nil(q.td) && ac.crashed.empty() ? "never came down" : ac.crashed; return q;
}
static int bad = 0; static void most(const std::string &where, const char *what, double x, double lim) { if (x <= lim) return; bad++; printf("WRONG %s: %s %.0f, at most %.0f\n", where.c_str(), what, x, lim); }
int main(int c, char **v) {
  initPlanes(); const int only = c > 1 ? atoi(v[1]) : -1; const bool talk = c > 2; struct Case { const char *n; double wind, dir, turb; }; const Case cs[] = {{"usual air", 6, 20, .15}, {"rain", 12, 20, .3}, {"storm, head wind", 20, 20, .6}, {"storm, cross wind", 20, 80, .6}, {"storm, tail wind", 15, 170, .6}};
  for (int i = 0; i < builtins(); i++) { const Plane &p = builtin(i); if (!p.jet || p.small() || p.jp.law > 0 || (only >= 0 && only != i)) continue; printf("%s\n", p.name.c_str());
    for (const Case &w : cs) { const int N = 24; std::vector<double> td, sk; double sum = 0, hard = 0, side = 0, low = 0; int lost = 0; for (int s = 1; s <= N; s++) { const Result r = land(p, w.wind, w.dir, w.turb, w.turb > .2, 1, s); if (talk) printf("    %2d: %5.0f m behind the threshold, %4.0f ft/min, %4.1f s below 3 m, %5.0f m until it stands, %4.0f m beside the line %s\n", s, r.td, r.sink, r.low, r.roll, r.side, r.crash.c_str()); if (!r.crash.empty()) { lost++; continue; } td.push_back(r.td); sum += r.td / N; hard += r.sink / N; sk.push_back(r.sink); side = jsMax(side, r.side); low = jsMax(low, r.low); }
      std::sort(td.begin(), td.end()); std::sort(sk.begin(), sk.end()); if (td.empty()) { bad++; continue; } const double far = td.back(), sink = sk.back(); printf("  %-18s| touches down %4.0f m behind the threshold, at most %4.0f | %3.0f ft/min, at most %3.0f | at most %4.1f s below 3 m, %3.0f m beside the line | lost %d\n", w.n, sum, far, hard, sink, low, side, lost);
      const std::string at = p.name + ", " + w.n; const bool storm = w.turb > .5; most(at, "m behind the threshold", far, storm ? 1150 : 900); most(at, "m behind the threshold on average", sum, 750); most(at, "ft/min on average", hard, storm ? 340 : 300); most(at, "ft/min", sink, storm ? 950 : 440); most(at, "m beside the centre line", side, 27); most(at, "lost", lost, 0); } }
  const Plane *b = nullptr; for (int i = 0; i < builtins(); i++) if (builtin(i).id == "b748") b = &builtin(i);
  if (b && (only < 0 || &builtin(only) == b)) { double d[2][3] = {}; for (int w = 0; w < 2; w++) for (int k = 1; k < 3; k++) d[w][k] = land(*b, 0, 0, 0, w, k, 1).roll; printf("  stops after: autobrake 2 %.0f m, 4 %.0f m; wet %.0f and %.0f m\n", d[0][1], d[0][2], d[1][1], d[1][2]); if (!(d[0][2] > 1000 && d[0][2] < 1250 && d[0][1] > 1450 && d[0][1] < 1750 && d[1][2] >= d[0][2] - 5)) { bad++; puts("WRONG distance to stop"); } }
  printf("%s\n", bad ? "WRONG" : "all right"); return bad > 0;
}
