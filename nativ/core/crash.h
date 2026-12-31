#pragma once
#include "renderer.h"
#include "plane.h"
#include <memory>
// Port of crash.js: the aircraft breaks into rigid bodies; fire, smoke, dust, sparks and spray are particles.
using PartDef = CrashPart;
struct Particle { V3 pos, vel; double s0 = 0, s1 = 0, life = 1, heat = 0, tau = 1, a = 1, alb = 0, buoy = 0, drag = 0; int kind = 0; double fade = .06, tint = 0, age = 0, seed = 0, rot = 0, vr = 0, d = 0; }; // kind: 0 cloud, 1 spark, 2 spray
struct Particles { size_t max; std::vector<Particle> p; std::vector<float> buf; int n = 0; explicit Particles(size_t m) : max(m) {} void add(Particle o); void step(double dt, const V3 &wind, const World &W); void fill(const V3 &cam); };
struct Wreck {
  struct Body; struct Part { const PartDef *d = nullptr; bool has = false; std::vector<V3> pts; std::vector<char> wet; double wear = 0, chr = 0, m = 0, fuel = 0; Body *b = nullptr; bool em = false; GMesh mesh; };
  struct Body { std::vector<int> ks; double m; V3 I, com, pos; Quat q; V3 vel, om; double rest = 0; bool sleep = false; double air = 0, A = 0; }; struct Shard { V3 pos, vel; Quat q; V3 w, s; double c; bool rest = false; }; struct Emit { Part *p; V3 pos; double life, t = 0, s = 1, acc = 0, r = 0; }; struct Ev { enum K { Hit, Crack, Boom, Splash } k; double v; };
  World &W; Renderer &r; double t = 0; Particles P; const Plane *sp; int np; Impact im; bool jet; double K = 1, scale; std::vector<Ev> events; std::vector<Emit> emit; std::vector<Shard> shards; double flash = 0, fireR = 0, shake = 0, n1 = 0, scorch = 0, sinkT, leak = 0, later = 0, heat = 0, scrape = 0, speed = 0, vn = 0, acc = 0; V3 fireP, wind, focus; int exploded = 0; bool hasGouge = false, hitB = false; double gouge[4] = {}; enum Kind { Ground, Water, Air, Obst, Tree } kind = Ground; Part part[24]; std::vector<std::unique_ptr<Body>> bodies;
  int ahead[24]; /* hull: the piece in front of it, -1 at the nose, -2: no piece of the hull */ void airOn(Body &b, const Mat3 &R, double h);
  Wreck(Aircraft &ac, World &w, Renderer &r); ~Wreck(); void step(double dt); void apart(double f); double spread() const; struct L { V3 p; double i, R; }; L light() const; void result(std::string &title, std::string &text) const;
private:
  int find(const char *k) const; double gnd(double x, double z) const { return W.height(x, z); } double take(double f); Body *body(const std::vector<int> &ks, const V3 &pos, const Quat &q, const V3 &vel, const V3 &om, const V3 &ref); void split(int k, double kick = 2); void split(const char *k, double kick) { int i = find(k); if (i >= 0) split(i, kick); }
  V3 wpos(const Part &p) const; void addEmit(Part *p, double life, double s = 1); void boom(const V3 &pos, const V3 &vel, double fuel, double str); void dust(const V3 &pos, int n, double v, double alb = .26); void splash(const V3 &pos, double s); void shard(const V3 &pos, const V3 &vel, int n, double sp); void sub(double h); void sparks(const V3 &p, const V3 &v, int n); void spray(const V3 &p, const V3 &v, double s);
};
double rnd(double a = 1); double rnd(double a, double b);
