#pragma once
// Planes flown by the computer: parked, push-back, taxi, take-off, route, approach, landing, back to the stand; airliners passing high above.
// They do not use the full physics but a point with air mass, bank and climb plus paths on the ground; everything the picture needs is written into an ordinary Aircraft. Planes of other players could be drawn from the same state.
#include "cockpits.h"
#include "plane.h"
#include "world.h"
#include <functional>
#include <map>
struct GPath { std::vector<V2> p; std::vector<double> h, v; double len() const { return double(p.size()) - 1; } void at(double s, V2 &o, double &hd, double &vm) const; }; // one point per metre: place, direction, highest speed
struct Way { double x, z, y; };
struct Bot {
  enum Phase { Park, Push, TaxiOut, Hold, LineUp, Takeoff, Climb, Route, Final, Rollout, TaxiIn, Cruise, Lost, Away } ph = Away;
  int id = 0, kind = 0; /* 0 light plane, 1 airliner, 2 passing high above */ const Plane *pl = nullptr; std::unique_ptr<Aircraft> a; CockpitState cp; bool ll = false; double sun = 1, sunT = 0, seeT = 0; bool see = true; bool hidden() const { return ph == Away || a->hidden; }
  GPath path; double s = 0, V = 0, hdg = 0, phi = 0, gam = 0, pit = 0, acc = 0, p = 0, T = 0, zm = 0, seed = 0, stuck = 0, fly = 0; int stand = -1, ap = 0, to = 0; std::vector<Way> wp; size_t wi = 0; bool slot = false, gs = false, orbit = false, down = false; double n1T = 20, exit = 0; const Runway *rw = nullptr; V2 g; int rounds = 0; double rank = 0, ghost = 0, held = 0; /* seconds it has been circling before the approach without a landing time */ int by = 0, thru = 0; /* waits on the ground for this plane; ignores this one while ghost > 0 */ std::string own; /* callsign from the server of a real map */ int tint = 0; double seen = 0; const char *call() const; /* callsign, belongs to the number, so it is the same for all players */ std::string name() const { return (own.empty() ? std::string(call()) : own) + " · " + pl->name; }
};
// Tower: runway times for the player(s). A slot is a time at which somebody lands (touches down) or starts (begins to roll).
struct Ask { int who = 0, kind = 0, ap = 0, seq = 0; }; // what a player wants: kind 0 nothing, 1 landing, 2 take-off; a new seq is a new request
struct Slot { enum St { Given, Clear, Done, Gone } st = Given; int who = 0, seq = 0, ap = 0; bool land = false; double at = 0; }; // Clear: cleared to land or to start; Gone: not used in time
struct RwyMove { int id = 0, ap = 0, st = 0; /* 0 planned, 1 has its time, 2 under way */ bool land = false; double at = 0; bool wait = false; /* could go at once, but has to wait */ bool slow = false; /* light plane of the computer */ }; // id: plane of the computer, or 1000 + player
struct AirTraffic {
  std::vector<int> ids; /* who the players given to step() are */ std::vector<Slot> slots; std::vector<RwyMove> board; std::map<int, double> told; void tower(const std::vector<Ask> &asks); /* once or twice a second */ double reach(const Aircraft &a, int ap, bool land) const; /* seconds a player needs to the runway */ static constexpr double EARLY = 20, LATE_L = 75, LATE_S = 60; V2 uvOf(int ap, const V3 &p) const { return uv(ap, p); }
  World &W; std::vector<std::unique_ptr<Bot>> b; Rng R{1}; int level = 0; double now = 0; std::function<void(const std::string &)> log; std::function<void(const Aircraft *)> gone; /* called before a plane is deleted: others may still point to it, such as its trails in the sky */
  explicit AirTraffic(World &w) : W(w) {} void start(int level, double seed); void step(double dt, const std::vector<const Aircraft *> &players); void step(double dt, const Aircraft &p) { step(dt, std::vector<const Aircraft *>(size_t(!p.hidden), &p)); } Bot *find(int id) const { for (auto &q : b) if (q->id == id) return q->hidden() ? nullptr : q.get(); return nullptr; }
  int hits(Aircraft &me); /* touches the player's plane: which one */ void lose(Bot &q) { q.ph = Bot::Lost; q.T = 40; q.slot = false; q.by = 0; } void adopt(Bot &q, bool nothing); /* goes on flying a plane whose state came from another computer */ std::vector<V3> route(const Bot &q) const; /* the way ahead of it, on the ground and in the air */ std::string text(const Bot &q) const; // what it is doing, for the display
private:
  struct Me { int who = 0; bool ground = false; V3 p, v; double r = 0; }; std::vector<Me> me; std::vector<const Aircraft *> craft; /* only valid until step() returns to its caller */ double lastTo[NAIR] = {}; Runway const *land(int ap) const { return &W.runways[size_t(ap * 2 + (ap == 1))]; }
  V2 uv(int ap, const V3 &p) const; GPath road(int ap, const std::vector<V2> &c, double r, double vmax, double vend) const; void init(Bot &q, bool first); void spawnFar(Bot &q); void tick(Bot &q, double dt); void finish(Bot &q, double dt, const V3 &p0); void air(Bot &q, double dt, double trk, double vs, double ias, double bank, double gr); bool follow(Bot &q, double dt, bool back); bool blocked(const Bot &q, double d, int *by = nullptr) const; bool jammed(const Bot &q) const; double contact(const Bot &q, double pit) const; void plan(Bot &q, int to); int freeStand(int ap, int kind) const; bool rwyBusy(int ap, const Bot *not_) const; double eta(const Bot &q) const, meEta(int ap) const, roll(const Bot &q) const; bool held(int ap, bool land, double at, bool slow = false) const; bool occupied(int ap, int who, bool start) const; bool mayLand(const Bot &q) const, mayGo(const Bot &q) const; void config(Bot &q, double kt, int flaps, bool gear); double speed(const Bot &q, int flaps) const;
};
