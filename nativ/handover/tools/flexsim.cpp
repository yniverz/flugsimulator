// Wings that bend, in numbers and without a picture: height of the wing tips against the shape in the file. Usage: flexsim <1 A320, 2 747-8>; build: handover/tools/flexsim.sh
#include "../../core/platform.h"
#include "../../core/plane.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <functional>
void platLog(const char *m) { printf("%s\n", m); } std::string checkGauges(const Plane &) { return {}; }
struct Flat : Env { double h0 = 0; double height(double, double) const override { return h0; } V2 slope(double, double) const override { return {}; } bool onPavement(double, double) const override { return true; } bool nearObstacle(double, double) const override { return false; } bool obstacle(double, double, double) const override { return false; } };
int main(int n, char **v) {
  const int type = n > 1 ? atoi(v[1]) : 1; const Plane &p = builtin(type); const double DT = 1 / 240.; struct S { double lo = 1e9, hi = -1e9, sum = 0; int n = 0; void add(double x) { lo = std::min(lo, x); hi = std::max(hi, x); sum += x; n++; } };
  auto fly = [&](const char *what, double ft, double V, int flaps, bool gear, double turb, double secs, double skip, std::function<void(Aircraft &, double)> f, bool trace = false) {
    Flat env; env.h0 = 0; env.weather.turb = turb; auto a = makeAircraft(p); a->init(&env); a->reset({.pos = {0, ft * FT, 0}, .speed = V, .pitch = .045, .throttle = .5, .flaps = flaps, .gear = gear, .n1 = 60}); if (!gear) a->gearPos = 0, a->gearDown = false; S l, r, g, nd; double t = 0, next = 0; if (trace) printf("  %s\n", what);
    for (; t < secs && a->crashed.empty(); t += DT) { f(*a, t); a->step(DT); if (t > skip) { l.add(a->flex.up[0]); r.add(a->flex.up[1]); g.add(a->G); nd.add(a->flex.nod[0][1]); } if (trace && t >= next) { next += .25; printf("    %5.2f s  tips %6.2f %6.2f m  load %5.2f g  ground %d\n", t, a->flex.up[0], a->flex.up[1], a->G, a->onGround); } }
    printf("%-34s left %6.2f (%5.2f to %5.2f)  right %6.2f (%5.2f to %5.2f)  load %5.2f (%5.2f to %5.2f)  nod %4.2f to %4.2f deg, %.1f t, %.1f m/s %s\n", what, l.sum / l.n, l.lo, l.hi, r.sum / r.n, r.lo, r.hi, g.sum / g.n, g.lo, g.hi, nd.lo, nd.hi, a->mass() / 1000, a->gs, a->crashed.c_str()); };
  auto level = [](double nz, double phi) { return [=](Aircraft &a, double) { a.apc = {true, phi, 0, .55, NIL}; (void)nz; }; };
  const double hg = p.ac.rideY / FT, vc = type == 2 ? 252 : 233, va = type == 2 ? 78 : 70;
  fly("parked", hg, 0, 0, true, 0, 12, 6, [](Aircraft &a, double) { a.ctl.park = true; a.ctl.throttle = 0; });
  fly("taxi 20 kt", hg, 10, 0, true, 0, 12, 4, [](Aircraft &a, double) { a.ctl.throttle = a.gs < 10.3 ? .3 : 0; });
  fly("cruise 34000 ft", 34000, vc, 0, false, 0, 20, 10, level(1, 0)); fly("turn 60 degrees, 2 g, 5000 ft", 5000, 150, 0, false, 0, 24, 14, level(2, 60 * DEG)); fly("approach, flaps out", 1500, va, p.ac.nFlap - 1, true, 0, 20, 10, [](Aircraft &a, double) { a.apc = {true, 0, -3 * DEG, .55, NIL}; });
  fly("turbulence .5, 5000 ft", 5000, 130, 0, false, .5, 60, 5, level(1, 0)); fly("turbulence 1, 5000 ft", 5000, 130, 0, false, 1, 60, 5, level(1, 0)); fly("roll left and right", 5000, 130, 0, false, 0, 16, 2, [](Aircraft &a, double t) { a.apc = {true, (std::fmod(t, 8) < 4 ? 1 : -1) * 25 * DEG, 0, .55, NIL}; });
  fly("touchdown", hg + 12, va, p.ac.nFlap - 1, true, 0, 9, 0, [](Aircraft &a, double) { a.ctl.throttle = 0; a.apc = {!a.onGround, 0, -1.6 * DEG, .55, NIL}; }, true);
}
