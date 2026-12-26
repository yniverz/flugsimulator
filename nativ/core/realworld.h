#pragma once
#include "world.h"
#include <list>
#include <map>
#include <set>
// The real world of a server with a map (server/map/build_map.py makes it, server/map.js gives it out): heights and land cover in tiles that are loaded around the plane.
// Positions are metres on the flat map, x to the east and z to the south. Two levels are kept in arrays that are used in a circle: near (82 km, points 20 m apart) and far (328 km, 160 m); beyond that the overview of the whole region.
struct Strip { std::string n[2]; V2 p[2]; double w = 30, e[2] = {}, disp[2] = {}, len = 0, hdg = 0; int surf = 0; bool lit = false, ils = false; int field = 0; }; // a runway, seen from its first end
struct Field { std::string id, name; double x = 0, z = 0, elev = 0; int size = 0, first = 0, n = 0; }; // an airfield and its runways
struct RealWorld : World {
  struct Slot { int x = 1 << 30, z = 0, st = 0, src = 0; bool dirty = false; }; // the tile that lies here; 0 nothing, 1 filled from the coarser level (src: 2 from a real far tile), 2 the tile itself
  struct Level { char key; double cell, T; int S, n, N; std::vector<float> h; std::vector<uint8_t> a, b; int C = 0; std::vector<float> lo, hi; /* limits of every 1280 m, C of them side by side in a tile */ std::vector<Slot> slot; int cx = 1 << 30, cz = 0, x0 = 0, z0 = 0, x1 = 0, z1 = 0; bool moved = false; /* a: forest, fields, houses, water; b: roads, bare ground; x0 .. z1: tiles that may be shown */
    void init(char k, double cell_, double tile, int side); Slot &at(int x, int z) { return slot[size_t(((z + S / 2) & (S - 1)) * S + ((x + S / 2) & (S - 1)))]; } bool in(double x, double z) const { return x >= x0 * T && x < x1 * T && z >= z0 * T && z < z1 * T; } double height(double x, double z) const; int nearest(double x, double z) const; };
  Level nr, fr, own; /* own: 20 km around the player's plane while the camera is far away from it */ bool useOwn = false; double ovX = 0, ovZ = 0; int ovW = 0, ovH_ = 0; std::vector<float> ov; std::vector<uint8_t> ovA; bool ovDirty = false, landed = false; /* overview is here, airfields are here */
  std::string id, name, credits, base; std::vector<Strip> strips; std::vector<Field> fields; std::vector<int> close; /* runways around the camera */ bool stripsMoved = false; int fails = 0; double bytes = 0; size_t loads = 0;
  RealWorld(const std::string &id_, const std::string &name_, const std::string &credits_, const std::string &base_, int res); ~RealWorld() override;
  void tick(const V3 &cam, const V3 &plane, double dt); double progress() const; /* 1: everything needed for a start is here */ bool failed() const { return fails > 12 && !landed; }
  double height(double x, double z) const override; double matAt(double x, double z, int c) const override; bool water(double x, double z) const override; bool onPavement(double x, double z) const override; V2 picture(double x, double z) const override; int ready() const override { return done_; } int done_ = 0; /* 0 loading, 1 all tiles nearby are here */
  V2 on_(const Strip &s, double u, double v) const { const double h = s.hdg * DEG; return {(s.p[0].x + s.p[1].x) / 2 + std::sin(h) * u + std::cos(h) * v, (s.p[0].y + s.p[1].y) / 2 - std::cos(h) * u + std::sin(h) * v}; } /* u along from the middle, v to the right */
private:
  std::map<int, std::string> on; std::set<std::string> asked, none; std::map<std::string, double> later; std::map<std::string, std::string> mem; std::list<std::string> use; size_t held = 0; int next = 1; double clock = 0, plan = 0, look = 0; bool changed = false; V3 eye; V2 seen{1e9, 1e9};
  void want(Level &l, const V3 &c, double hyst); void jobs(Level &l, const V3 &c, double first, std::vector<std::pair<double, std::string>> &o); bool work(Level &l, const V3 &c); void done(Level &l, int x, int z); void coarse(Level &l, int x, int z); bool tile(Level &l, int x, int z, const std::string &d); void grade(Level &l, int x, int z); void ask(const std::string &key); const std::string *have(const std::string &key); void keep(const std::string &key, std::string &&d); void take(const std::string &key, std::string &&d); double disk = 0; bool overview(const std::string &d); void airfields(const std::string &t); void sample(const Level *l, double x, double z, float &h, uint8_t *a, uint8_t *b) const; void limits(); void surroundings(); std::string key(const Level &l, int x, int z) const;
};
