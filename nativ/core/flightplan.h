#pragma once
// Where a flight begins and where it goes: the airfields of both worlds in one list, the start, the fixes on the way and the route made from them.
// Nothing in here draws or knows the game. A computer in the plane that flies a plan by itself needs only this file: routeOf() gives every point with height, course and time, routeNext() says which one comes next.
#include "physics.h"
struct RealWorld; struct Plane;
struct ApEnd { std::string n; V2 p; double hdg = 0, elev = 0, disp = 0; }; // one end of a runway: name, where the pavement begins, direction of a start from here, height in metres, metres from the end to the threshold
struct ApRunway { ApEnd e[2]; double w = 30, len = 0; bool hard = true, ils = false; };
struct ApStand { V2 p; double hdg = 0; int size = 0; }; // 0 light planes, 1 airliners, 2 the largest
struct ApInfo {
  std::string id, name; double x = 0, z = 0, elev = 0; int size = 0; std::vector<ApRunway> rwy; std::vector<ApStand> stand;
  int ends() const { return int(rwy.size()) * 2; } const ApRunway &runway(int end) const; const ApEnd &end(int end) const; // an end counts through all runways: 2 * runway + side
  double longest(bool *hard = nullptr) const; bool fits(const Plane &p) const; // long and hard enough for a jet
};
struct NavData { std::vector<ApInfo> ap; int index(const std::string &id) const; const ApInfo *find(const std::string &id) const; int nearest(double x, double z, const Plane *usable = nullptr) const; std::vector<int> search(const std::string &q, size_t most) const; };
NavData navNord(), navReal(const RealWorld &w); // the invented world, the world of a server

struct Begin { // how a flight begins; what is 0 follows the plane
  enum Kind { Rwy, Park, Final, Air }; int kind = Rwy; std::string field; int end = 0, stand = -1; /* -1: a free one */ double nm = 0 /* final: distance to the threshold */, x = 0, z = 0, alt = 0 /* ft above the sea */, hdg = 0, kt = 0 /* indicated */;
};
struct Fix { std::string n; double x = 0, z = 0, alt = NIL /* ft */, kt = NIL /* indicated */; std::string field; /* an airfield on the way */ };
struct FlightPlan { std::vector<Fix> via; std::string to; int end = -1; /* runway of the landing, -1: open */ double cruise = 0 /* ft */, kt = 0; bool empty() const { return via.empty() && to.empty(); } };
struct Flight { std::string name; bool real = false; Begin from; FlightPlan plan; };
std::string saveFlights(const std::vector<Flight> &l); std::vector<Flight> loadFlights(const std::string &text); // readable text, one flight after the other

struct Perf { double ceil, cruiseAlt, cruiseKt, airAlt, lo, hi, nm, mach; }; Perf perfOf(const Plane &p); // ft, kt indicated; lo and hi: slowest and fastest sensible speed, nm: usual length of the final
double fitSpeed(const Plane &p, double kt, double alt); // kept inside what the plane can fly at this height
int bestEnd(const ApInfo &a, const Plane &p, double from, double kt); // runway for a start: against the wind, long and hard enough
struct StartPlace { V2 p; double alt = 0 /* ft */, hdg = 0; bool ground = true; }; StartPlace beginAt(const Begin &b, const NavData &nav, const Plane &p);
struct RoutePt { std::string n; V2 p; double alt = 0 /* ft */, kt = 0, run = 0 /* m from the start */, hdg = 0 /* course to here */, t = 0 /* s from the start */; enum Kind { Start, Via, Final, Dest } kind = Via; int via = -1; /* number in the plan */ };
struct Route { std::vector<RoutePt> p; std::vector<V2> prof; /* m from the start, ft: with the points where climb and descent end or begin */ double cruise = 0; /* ft */ std::vector<double> ground; /* ft, at even distances from start to end */ double low = NIL, lowAt = 0; /* least height above the ground on the way, ft, and where */ double dist() const { return p.empty() ? 0 : p.back().run; } double time() const { return p.empty() ? 0 : p.back().t; } double altAt(double run) const; V2 at(double run) const; };
using Ground = std::function<double(double, double)>; // metres above the sea
Route routeOf(const Flight &f, const NavData &nav, const Plane &p, const Ground &ground);
size_t routeNext(const Route &r, size_t next, const V2 &pos, double gs); // the point to fly to from here; moves on when one was reached or passed
double courseTo(const V2 &a, const V2 &b);
