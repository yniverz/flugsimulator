#pragma once
// Where a flight begins and where it goes: the airfields of both worlds in one list, the start, the fixes on the way and the route made from them.
// Nothing in here draws or knows the game. The computer in the plane that flies a plan by itself (fms.h) is built on this file.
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
struct NavAid { std::string id, name; enum Kind { Vor, VorDme, Dme, Ndb, Tacan, Point } kind = Vor; double khz = 0, x = 0, z = 0; std::string about() const; bool vhf() const { return kind != Ndb && kind != Point; } }; // radio beacons, and named points without any transmitter
std::vector<NavAid> readAids(const std::string &lines); // from the server: identifier, name, kind, kHz, x, z between tabs
struct NavData { std::vector<ApInfo> ap; std::vector<NavAid> aids; const NavAid *aid(const std::string &id, double x, double z) const; /* the closest one with this identifier */ const NavAid *closest(double x, double z, bool vhf, int nth = 0) const; std::vector<int> searchAids(const std::string &q, size_t most) const; int index(const std::string &id) const; const ApInfo *find(const std::string &id) const; int nearest(double x, double z, const Plane *usable = nullptr) const; std::vector<int> search(const std::string &q, size_t most) const; };
NavData navNord(), navReal(const RealWorld &w); // the invented world, the world of a server

struct Begin { // how a flight begins; what is 0 follows the plane
  enum Kind { Rwy, Park, Final, Air }; int kind = Rwy; std::string field; int end = 0, stand = -1; /* -1: a free one */ double nm = 0 /* final: distance to the threshold */, x = 0, z = 0, alt = 0 /* ft above the sea */, hdg = 0, kt = 0 /* indicated */;
};
struct Fix { std::string n; double x = 0, z = 0, alt = NIL /* ft */, kt = NIL /* indicated */; std::string field; /* an airfield on the way */ int lim = 0; /* the height is meant: 0 exactly, 1 at least, -1 at most */ };
struct Pace { double kt = 0 /* indicated, climb and cruise; 0: automatic */, ci = NIL /* cost index, NIL: the usual speeds of the plane */, des = 0 /* indicated, on the way down; 0: automatic */; }; // how fast
struct FlightPlan { std::vector<Fix> via; std::string to; int end = -1; /* runway of the landing, -1: the one that suits the wind */ double cruise = 0 /* ft */; Pace pace; bool empty() const { return via.empty() && to.empty(); } };
struct Flight { std::string name; bool real = false; Begin from; FlightPlan plan; };
std::string saveFlights(const std::vector<Flight> &l); std::vector<Flight> loadFlights(const std::string &text); // readable text, one flight after the other

struct Perf { double ceil, cruiseAlt, cruiseKt, airAlt, lo, hi, nm, mach; }; Perf perfOf(const Plane &p); // ft, kt indicated; lo and hi: slowest and fastest sensible speed, nm: usual length of the final
double fitSpeed(const Plane &p, double kt, double alt); // kept inside what the plane can fly at this height
bool econPlane(const Plane &p); /* an airliner whose computer knows a cost index */ double ciMost(const Plane &p); /* from here on it changes nothing */
struct Econ { double climb, mach, des; }; Econ econOf(const Plane &p, const Pace &q); // speeds of a plane with a cost index: kt indicated on the way up, Mach number, kt indicated on the way down
double paceKt(const Plane &p, const Pace &q, double alt, bool down); /* kt indicated at this height */ double slowBand(const Plane &p, double des); // ft above 10,000 in which it slows down to 250 kt
int bestEnd(const ApInfo &a, const Plane &p, double from, double kt, bool land = false); // against the wind, long and hard enough, for a landing better with an ILS
struct StartPlace { V2 p; double alt = 0 /* ft */, hdg = 0; bool ground = true; }; StartPlace beginAt(const Begin &b, const NavData &nav, const Plane &p);
struct RoutePt { std::string n; V2 p; double alt = 0 /* ft */, kt = 0, run = 0 /* m from the start */, hdg = 0 /* course to here */, t = 0 /* s from the start */; enum Kind { Start, Via, Final, Dest, Dep /* straight on after take-off */, Arr /* turns onto the final */ } kind = Via; int via = -1; /* number in the plan */ double want = NIL /* height that has to be kept here */, ktc = 0 /* speed to here chosen by the pilot */; int lim = 0; /* as in Fix */ bool miss = false; /* the plane cannot reach that height by then */ double room = 0; /* Dep: m from the end of the runway to here, no turn before it */ };
bool heavyJet(const Plane &p); /* takes longer to slow down */
struct Route { std::vector<RoutePt> p; std::vector<V2> prof; /* m from the start, ft: with the points where climb and descent end or begin */ double cruise = 0; /* ft */ Pace pace; double tc = NIL, td = NIL; /* top of climb and of descent, m from the start */ int end = -1; /* the runway of the landing */ bool ils = false; std::vector<double> ground; /* ft, at even distances from start to end */ double low = NIL, lowAt = 0; /* least height above the ground on the way, ft, and where */ double dist() const { return p.empty() ? 0 : p.back().run; } double time() const { return p.empty() ? 0 : p.back().t; } double altAt(double run) const; V2 at(double run) const; };
using Ground = std::function<double(double, double)>; // metres above the sea
struct Wind { double dir = 0, kt = 0; };
Route routeOf(const Flight &f, const NavData &nav, const Plane &p, const Ground &ground, const Wind &wind = {});
// the parts of it, for changes during the flight
void addDeparture(std::vector<RoutePt> &p, const V2 &from, double hdg, double len, const std::string &name, const Plane &pl); // a point straight ahead behind the runway
void addArrival(Route &r, const ApInfo &to, int end, const Plane &pl, const Ground &ground); // downwind and base as far as they are needed, the way in, the threshold
void layRoute(Route &r); /* distances and courses */ void layHeights(Route &r, const Plane &pl, double cruise, const Pace &pace, const Ground &ground, double s0 = 0, double y0 = NIL); // heights, speeds and times from the place s0 at y0 ft on; cruise and pace as in FlightPlan
size_t routeNext(const Route &r, size_t next, const V2 &pos, double gs, double bank = 25, bool early = true); // the point to fly to from here; moves on when one was reached or passed. early: also when it is time to turn
// turns at the points (PLAN.md, section 43): flown as an arc that lies in front of the point, and drawn as they are flown
struct BankLaw { double most, use, rate, soft; /* degrees: limit, planned for turns, a second, a second squared */ double half(double deg) const { return .8 + deg / rate / 2; } /* s from the order to half of the bank */ }; BankLaw bankOf(const Plane &p);
struct Drift { double tas = 0; V2 w; double gs(double course) const; }; // speed through the air and wind (where it blows to), m/s; course in radians
struct Bend { bool on = false; V2 c /* centre */, a /* begins */, b /* ends */; double R = 0, t = 0 /* radians, to the right */, h = 0 /* course before */, cut = 0 /* m from a to the point */, half = 0; };
Bend bendAt(const Route &r, size_t i, const Drift &air, const BankLaw &b, double most = 1e9 /* m in front of the point that are left for it */); // off: does not fit, the plane comes out beside the line and goes back to it
struct Follow { size_t leg = 1; Bend bend; /* at the point before leg, while it is flown */ double cross = 0 /* m to the right of the way */, course = 0 /* degrees */; };
void followNext(Follow &f, const Route &r, const V2 &pos, double trk, const Drift &air, const BankLaw &b, bool low); // which point comes next. low: too close to the ground for the first turn
double followBank(Follow &f, const Route &r, const V2 &pos, double trk, double gs, double roll, const BankLaw &b, double most, bool jet); // all in radians
bool turnsFirst(Route &r, size_t leg, const V2 &pos, double trk); // straight to a point: the line begins where the turn ends
struct WayPt { V2 p; size_t leg; }; struct WayFrom { V2 pos; double trk = 0, roll = 0 /* radians */, tas = 0; V2 w; Follow f; double agl = NIL /* m, NIL: as planned */, climb = 0 /* m up per m */; };
std::vector<WayPt> wayOf(Route r, const Plane &p, const WayFrom &from); std::vector<WayPt> wayOf(const Route &r, const Plane &p); // the line over the ground that the autopilot will fly, from here or from the start; leg: the point it leads to
double courseTo(const V2 &a, const V2 &b);
