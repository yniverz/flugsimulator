#pragma once
#include "renderer.h"
#include <map>
#include <memory>
// Port of trails.js (contrails, wing vapour, aerobatic smoke) and skywrite.js (smiley autopilot, air between telephoto lens and aircraft).
struct Smoke { const char *n; V3 c; }; constexpr int NSMOKE = 8; extern const Smoke SMOKE[NSMOKE];
struct TNode { double t = 0; V3 p, w; V2 rt; V3 fw; double s = 0, v = 0; int k = 0; double sg = 1, lx = 7.65, r = 0, L0 = 0, L = 0, sup = 0, wd = 1; V3 c; int i = 0; }; // k: 0 contrail, 1 vortex, 2 smoke, 3 wake in the clouds (wake.cpp): r distance of the two vortices, wd how often per second they sink by that distance, sup bank, sg heat, c drift
struct Trails {
  World &W; double t = 0; struct Chain { bool on = true; int key; int n = 1; std::vector<TNode> N; const Aircraft *ac = nullptr; double s = 0; }; std::vector<std::unique_ptr<Chain>> ch; V2 drift; /* how far the clouds have moved */ struct Src { Chain *on[14] = {}; double acc[14] = {}, s = 0, spin[5] = {}; /* s since a wheel touched down */ } own; std::map<const Aircraft *, Src> oth; Src *cur = &own; double gc = 0;
  explicit Trails(World &w) : W(w) {} void clear(); void step(double dt, Aircraft &ac, const SkyEnv &e, const V3 *smoke, bool sky); void other(double dt, Aircraft &ac, const SkyEnv &e, const V3 *smoke = nullptr); void forget(const Aircraft *ac); /* after step: contrails and wing vapour of another plane */ int build(float *D, int max, const V3 &cam, const Scene &S, double pix, const Renderer &r); double humid(const V3 &p, const SkyEnv &e) const; struct Con { double k, rhi, T, U; }; Con contrail(const V3 &p, double M, const SkyEnv &e) const; void at(const TNode &n, double *o) const;
void wake(double dt, Aircraft &ac, const SkyEnv &e);
private: void put(int key, double dt, double step, const TNode *p, const Aircraft *ac); void emit(double dt, Aircraft &ac, const SkyEnv &e, const V3 *smoke, bool sky);
};
struct Sky : Skywriter { // planned in the picture of the spectator on the ground, flown relative to the air
  double t = 0, drift[2] = {}, inte, thr, alt, V0, R = 380, dur = 0, e = 0; int i = 0, end = 0; bool smoke = false, done = false, justDone = false, free_ = false; V3 M, C; std::vector<V2> P; std::vector<double> H, K; std::vector<char> on; std::vector<V3> rm;
  Sky(Aircraft &ac, World &W, const SkyEnv &env, const V3 &sun); bool step(Aircraft &ac, double dt) override; V3 center() const { return {M.x + drift[0], alt, M.z + drift[1]}; } std::vector<V3> rim(); double prog() const { return clamp(double(i) / end, 0, 1); }
};
bool sightClear(const World &W, const V3 &p, const V3 &t); // terrain, forest and houses between two points
struct AirLayer { double amp = 0, patch = 0, str = 0, off = 0, c = 0, s = 0; }; struct AirState { double t = 0, off[2] = {37.3, 74.6}, a[2] = {}; }; struct AirMotion { AirLayer A, B; V2 shake; };
Air airPath(const Scene &S, const SkyEnv &e, const Lt &lt, bool sea, double eye); /* eye: height of the camera above the ground */ AirMotion airMotion(const Air &a, AirState &st, const Scene &S, double pa, const V3 &wind, double dt);
