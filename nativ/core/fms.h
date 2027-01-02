#pragma once
// The flight computer in the plane: holds the route of this flight, knows where on it the plane is and steers the autopilot along it (Navigator in physics.h).
// Airliners get course, height and speed from it (Airbus: NAV, CLB, DES; Boeing: LNAV, VNAV), the Cessna, the Eurofighter and the Concorde only the course, the old planes have none.
#include "flightplan.h"
struct Fms : Navigator {
  enum Kind { None, Lateral, Full }; static Kind kindOf(const Plane &p); enum Phase { Ground_, Climb, Cruise, Descent, Approach, Done };
  Route r; size_t leg = 1; /* the point that comes next; those before it have been passed */ const Plane *pl = nullptr; const ApInfo *to = nullptr; std::string from, dest; double cruise = 0; Pace pace; /* as in FlightPlan */ Ground land; Wind wind; const Runway *rw = nullptr; /* of the landing */
  bool flown = false, ended = false; /* off the ground; nothing left to follow */ bool now = false; /* down already before the calculated place */ bool ask = false; /* it is time to go down, but the height set by the pilot does not allow it */ int version = 0; /* counts every change of the plan */
  std::vector<WayPt> way; /* the line over the ground as it will be flown, with its turns */ double cross = 0 /* m to the right of the line */, course = 0 /* of the line */, dist = 0 /* m to the next point */, dev = NIL /* ft above the calculated way down */;
  bool ready() const { return r.p.size() > 1 && !ended; } Kind kind() const { return pl ? kindOf(*pl) : None; } const RoutePt &next() const { return r.p[std::min(leg, r.p.size() - 1)]; }
  void load(const Flight &f, const NavData &nav, const Plane &p, Ground ground, const Wind &w); void clear() { *this = {}; }
  void update(const Aircraft &ac, double dt); // once per picture: which point comes next, calculates again now and then
  double at(const Aircraft &ac) const; /* m from the start of the route */ double left(const Aircraft &ac) const { return ready() ? jsMax(r.dist() - at(ac), 0) : 0; } double eta(const Aircraft &ac, size_t i) const; /* seconds from now to this point */ Phase phase(const Aircraft &ac) const; double fuelAt(const Aircraft &ac, size_t i) const; /* kg, NIL: not known */ size_t arrival() const; /* first point of the way in, or the size of the route */ double window(const Aircraft &ac, bool &down, double ahead = 7500) const; /* ft: what a copilot would set, as far down as the way allows before it rises again or the final begins, otherwise up to the highest place before the next way down. down: it is time for that */ std::vector<size_t> lines() const; /* what the pages of the computer list */ double slowAt() const; /* where the approach speed begins, NIL: nowhere */
  // changes during the flight
  void direct(const Aircraft &ac, size_t i); /* straight to this point, those before it are left out */ bool erase(const Aircraft &ac, size_t i); bool insert(const Aircraft &ac, size_t i, const Fix &f); void runway(const Aircraft &ac, int end); void limit(const Aircraft &ac, size_t i, double alt, int lim); void cruiseAt(const Aircraft &ac, double ft); void paceAt(const Aircraft &ac, const Pace &q); void lay(const Aircraft &ac); /* heights, speeds and times from here on */
  // for the autopilot
  bool steer(const Aircraft &ac, double most, double &bank) override; bool height(const Aircraft &ac, double window, double &goal, double &vs, const char *&what) override; double speed(const Aircraft &ac, double k) const override; bool slow() const override { return near_; } const Runway *landing() const override { return r.ils ? rw : nullptr; }
private:
  Follow fo; V2 blow; /* wind, m/s, where it goes to */ size_t behind = 0, wayLeg = 0; int wayV = -1; double wayT = 0, turnT = 0; Drift air(const Aircraft &ac) const; void go(const Aircraft &ac, double dt); void look(const Aircraft &ac, double dt);
  bool sunk = false; /* the way down had begun when the heights were calculated last */ size_t piece(double s) const; int slope(size_t k) const; bool falls(size_t k) const; double keep = 0; /* ft: held until the way down begins */ bool below = false, near_ = false; double wait = 0; void here(const Aircraft &ac, double ahead);
};
