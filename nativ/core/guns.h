#pragma once
#include "plane.h"
#include "world.h"
#include <functional>
// Guns of all planes: mechanism and recoil, the flight of every shell, what it hits, and flash, smoke, tracers and dust that belong to it. No OpenGL here (guns_gl.cpp draws), no plane is known by name: every number comes from [guns] of its file.
// who: 0 the own plane, a Bot, or 1000 + number of another player, as Game::foc
struct Shell { V3 p, v; const GunType *g = nullptr; int who = 0; double t = 0, late = 0; /* flown so far; time of this picture it still has to fly */ bool tracer = false, own = false; double burn = 0; /* seconds a tracer glows */ double from = NIL, near_ = 0; /* distance from the ear at first, and the closest so far (-1: has gone past) */ };
struct Puff { enum K { Smoke, Spark, Spray, Burst, Solid }; V3 p, v, ax; /* ax: half of its length, the gas of one shot lies along the way of the muzzle */ double s0 = .1, s1 = 1, life = 1, a = .5, alb = .5, tint = 0, drag = 1, buoy = 0, heat = 0, tau = .1; K kind = Smoke; V3 side; double sk = 0; /* pushed aside by the hull: way and how fast */ double fade = .01, age = 0, seed = 0, rot = 0, vr = 0, d = 0; };
struct Flash { const Aircraft *a = nullptr; V3 p, d; double size = 1, age = 0, seed = 0; bool seen = false; }; // fire at the muzzle, moves with the plane; seen: was in a picture, each shot gets at least one
struct GunEv { enum K { Shot, Stop, Pass, Dirt, Burst, Splash, Metal } k; V3 p; const GunType *g; int who; double t; /* seconds before the end of this step */ double r = 0; /* Pass: closest distance */ };
struct GunTarget { int id; Aircraft *a; };
struct GunSight { // what a computing sight shows: directions in the world as seen from the plane
  bool on = false, hasTarget = false, inRange = false, ground = false; V3 line[24]; double range[24] = {}; int n = 0; /* where shells that left the muzzle a moment ago would be now, and how far away: the line to lay on the target */ V3 pip, target; double dist = 0, closing = 0, span = 10; };
double shellDrag(double mach); // drag coefficient of a usual spin-stabilised shell
enum Tracers { TR_BELT, TR_ALL, TR_NONE, NTRACERS }; // which shells glow: as the plane file says, every one, none. Wish of the player (Opt::tracers), also sent to the others in this order
struct GunFire {
  World &W; std::vector<Shell> shells; std::vector<Puff> puffs; std::vector<Flash> flashes; std::vector<GunEv> ev; size_t most = 2200; V3 ear, earV; bool hasEar = false; /* the camera, and how fast it moves */ double light = 0, glare = 0; /* light of the last shots, and of those of this step */ const Aircraft *lightA = nullptr; V3 lightP; double lightR = 3; Rng r{5};
  std::function<void(int id, double kJ, const V3 &local, const Shell &s)> onHit; // a shell of the own plane has hit this one
  explicit GunFire(World &w) : W(w) {} void clear() { shells.clear(); puffs.clear(); flashes.clear(); ev.clear(); ghosts.clear(); light = glare = 0; }
  static void load(Aircraft &a); /* fills up, safe */ static const char *lock(const Aircraft &a); // why the guns do not fire at the moment, nullptr: they are free
  void run(Aircraft &a, double dt, int who, bool trigger, bool kick, int tracers = TR_BELT); // the mechanism for dt seconds: fires what is due. kick: recoil acts on the plane
  void step(double dt, const std::vector<GunTarget> &on); // shells, smoke and all the rest, once per picture, after run()
  void only(const std::vector<GunTarget> &on); // forgets the fire of planes that are gone: it points to them. Also right before drawing, because a player can leave after step()
  void hurtSmoke(const Aircraft &a, double dt); // damaged planes trail smoke
  void sight(GunSight &o, const Aircraft &a, const std::vector<GunTarget> &on, double dt); // the computing sight of this plane
  static double worth(const Shell &s, double v); /* what a hit does, kJ */ static double tough(const Aircraft &a); /* what a plane can take, kJ */
  static void fly(V3 &p, V3 &v, const GunType &g, const V3 &wind, double h); // one step of the flight of a shell
private:
  struct Ghost { V3 p, v; double t; }; std::vector<Ghost> ghosts; double ghostT = 0; double u(double a = 1) { return (r() * 2 - 1) * a; } double u(double a, double b) { return a + r() * (b - a); } V3 ball(double a); void add(Puff p); void shot(Aircraft &a, const Barrel &b, int i, double ago, int who, bool own, int tracers); void ground(const Shell &s, const V3 &at, const V3 &n, int kind); void struck(const Shell &s, const V3 &at, const Aircraft &a); double far(const V3 &p) const { return hasEar ? V::len(p - ear) : 0; }
};
bool shellHits(const Aircraft &a, const V3 &p0, const V3 &p1, V3 &local, double &k); // way of a shell against the bodies of a plane; k: share of the way
