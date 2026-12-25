#pragma once
#include "models.h"
#include "world.h"
#include <memory>
// Port of traffic.js: road network as a graph, bridges, cars with distance control and right of way at junctions
struct CarType { double p, L, W, b, r, z[4], w[3]; }; constexpr int NCAR = 5; extern const CarType CAR[NCAR]; MB carMesh(int k);
struct Seg; struct Car; struct TNodeR; struct TEdge { int a, b; std::vector<V2> P; bool city; double v; std::vector<double> dk; double len = 0; Seg *lane[2] = {}; int c = 0; bool dead = false; };
struct Seg { // a lane or a turn, evenly sampled; per point x,y,z, direction x,z, gradient, bank, speed limit, steering
  double len, st; int n; std::vector<float> D; std::vector<Car *> cars; TEdge *e = nullptr; int r = 0, to = 0, from = 0; std::map<Seg *, Seg *> turn; Seg *in = nullptr, *out = nullptr; std::map<Seg *, bool> con; struct Ends { double y0, y1, d0[2], d1[2]; }; Seg(const World &W, const std::vector<V2> &P, const std::vector<double> *dk, double v0, const Ends *ends); void at(double s, double *o) const;
};
struct Dest { int n, t, c; std::vector<double> D; };
struct Car { int id, gen = 0, k = 0; V3 c; double s0 = 0; Seg *seg = nullptr; double s = 0, a = 0, v = 0, dist = 0, H = 0, vf = 1; const Dest *goal = nullptr; bool ok = false; TNodeR *rel = nullptr; double wait = 0; bool hasPose = false; double pose[5], dn = NIL; Seg *nx = nullptr, *tn = nullptr, *rt = nullptr; };
struct TNodeR { double x, z; int t; std::vector<TEdge *> e; std::vector<Car *> res; Car *first = nullptr; };
struct Bridge { std::vector<V3> P; double w; bool arch; };
struct BridgeGeo { MB mb; V3 O; double L; std::vector<V3> P, si; std::vector<double> cum; V3 at(int i, double x, double y) const; V3 as(double s, double x, double y) const; };
struct Traffic {
  const World &W; std::vector<std::unique_ptr<TNodeR>> nodes; std::vector<std::unique_ptr<TEdge>> edges; std::vector<Bridge> bridges; std::vector<int> joints; std::vector<V4> rb; std::vector<Car *> live, idle; int want = 0; Rng R; explicit Traffic(const World &W); void step(double dt, const V3 &cam); void at(Car &c, double *o); BridgeGeo bridgeMesh(const Bridge &B) const; struct Far { int NX, NY; std::vector<float> D, cars; int n; }; Far farPaths();
private:
  struct Spot_ { double x, z; TEdge *e; int r; double s, w; }; std::vector<std::unique_ptr<Seg>> segs; std::vector<std::unique_ptr<Car>> pool; std::map<std::string, TEdge *> key; std::vector<std::map<int, int>> ids; std::vector<std::pair<int, int>> spans; std::vector<int> comp; std::vector<std::unique_ptr<Dest>> dest; std::unordered_map<int, std::vector<Spot_>> grid; double town[NTOWN] = {}; bool hasEar = false; V3 ear; std::vector<const Spot_ *> all, rim; int rr = 0;
  int node(double x, double z, int t); TEdge *edge(int a, int b, std::vector<V2> P, bool city, double v, std::vector<double> dk = {}); void streets(); int joint(const Cross &h); bool deck(const std::vector<V2> &P, double end, double clear, std::vector<double> &dk); void road(const Entry &h); void cityBridges(); Seg *lane(TEdge *e, int r); Seg *turnSeg(Seg *A, Seg *B); bool conflict(Seg *p, Seg *q); void routing(); std::vector<double> dijkstra(int s) const; void goal(Car &c, int k); void next(Car &c, Seg *A); void populate(); bool spawn(const std::vector<const Spot_ *> &l); bool drop(int i); void bubble(const V3 &p); void sub(double h);
};
