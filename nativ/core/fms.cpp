#include "fms.h"
#include "plane.h"
#include <algorithm>
constexpr double NM = 1852;
static double far(const V2 &a, const V2 &b) { return hyp(a.x - b.x, a.y - b.y); } static V2 posOf(const Aircraft &ac) { return {ac.pos.x, ac.pos.z}; }
Fms::Kind Fms::kindOf(const Plane &p) { return econPlane(p) ? Full : p.disp == "dials" ? None : Lateral; /* the Concorde had three inertial navigators that led the autopilot from point to point */ }
void Fms::load(const Flight &f, const NavData &nav, const Plane &p, Ground ground, const Wind &w) {
  const int v = version; clear(); version = v + 1; pl = &p; land = std::move(ground); wind = w; cruise = f.plan.cruise; pace = f.plan.pace; r = routeOf(f, nav, p, land, w); to = nav.find(f.plan.to); dest = to ? to->id : ""; from = f.from.kind == Begin::Air ? "" : f.from.field; keep = r.p.empty() ? 0 : r.p[0].alt;
}
size_t Fms::arrival() const { for (size_t i = 1; i < r.p.size(); i++) if (r.p[i].kind == RoutePt::Arr || r.p[i].kind == RoutePt::Final || r.p[i].kind == RoutePt::Dest) return i; return r.p.size(); }
double Fms::slowAt() const { if (r.p.size() < 2 || r.p.back().kind != RoutePt::Dest) return NIL; return r.dist() - (pl && pl->jet ? heavyJet(*pl) ? 31 : 26 : 5) * NM; }
double Fms::at(const Aircraft &ac) const { if (r.p.size() < 2) return 0; const RoutePt &q = next(); const V2 me = posOf(ac); const double h = q.hdg * DEG, dx = q.p.x - me.x, dz = q.p.y - me.y, al = dx * std::sin(h) - dz * std::cos(h), x = std::fabs(dx * std::cos(h) + dz * std::sin(h)), d = hyp(dx, dz); return jsMax(q.run - (al > x ? al + .57 * x : jsMin(d * 1.11, jsMax(al, 0) + .57 * x + d * .3)), leg > 1 ? r.p[leg - 1].run : 0); /* in a turn along the arc */ }
double Fms::eta(const Aircraft &ac, size_t i) const { if (r.p.size() < 2 || i >= r.p.size()) return 0; if (!flown || ac.gs < 25) return r.p[i].t; const RoutePt &q = next(); return far(posOf(ac), q.p) / ac.gs + jsMax(r.p[i].t - q.t, 0); }
double Fms::fuelAt(const Aircraft &ac, size_t i) const { // what is burnt now, less of it on the way down
  if (!pl || !pl->jet || ac.ff <= 0 || i >= r.p.size() || !flown) return NIL; const double t = eta(ac, i), td = nil(r.td) ? 1e9 : (r.td - at(ac)) / jsMax(ac.gs, 60), a = clamp(td, 0, t); return jsMax(ac.fuel - ac.ff * pl->jp.nEng / 3600 * (a + (t - a) * (td > 0 ? .4 : 1)), 0);
}
Fms::Phase Fms::phase(const Aircraft &ac) const { if (ended) return Done; if (!flown) return Ground_; if (near_) return Approach; const double s = at(ac), y = ac.pos.y / FT; if (!nil(r.td) && s >= r.td) return Descent; return y > r.cruise - 150 ? Cruise : Climb; }
size_t Fms::piece(double s) const { size_t k = 1; while (k + 1 < r.prof.size() && r.prof[k].x <= s) k++; return k; } int Fms::slope(size_t k) const { const V2 &a = r.prof[k - 1], &b = r.prof[k]; const double q = (b.y - a.y) / jsMax(b.x - a.x, 1); return q < -.02 ? -1 : q > .02 ? 1 : 0; }
bool Fms::falls(size_t k) const { for (; k > 0; k--) if (const int q = slope(k)) return q < 0; return sunk; } // on the way down, or level on it at a height that has to be kept
double Fms::window(const Aircraft &ac, bool &dn, double ahead) const {
  const auto &f = r.prof; dn = false; if (f.size() < 2) return ac.pos.y / FT; const size_t k = piece(at(ac) + ahead); dn = falls(k);
  double end = r.dist(), want = f[k].y; for (size_t i = leg; i < r.p.size(); i++) if (r.p[i].kind == RoutePt::Final) end = r.p[i].run; for (size_t j = k + 1; j < f.size(); j++) { if (dn ? f[j].y > want + 150 || f[j - 1].x >= end - 1 : slope(j) < 0) break; want = dn ? jsMin(want, f[j].y) : f[j].y; } if (dn) want = jsMax(want, r.altAt(end)); for (auto &q : r.p) if (q.kind == RoutePt::Final) want = jsMax(want, q.want); /* below that only the ILS leads down */ return jsRound(want / 100) * 100;
}
std::vector<size_t> Fms::lines() const { std::vector<size_t> o; if (r.p.size() < 2) return o; for (size_t i = leg - 1; i < r.p.size(); i++) o.push_back(i); return o; } // the last point passed and all that are still to come
// ---------------------------------------------------------------- on the way
void Fms::here(const Aircraft &ac, double m) { // the place of the plane becomes a point of the route: from here on it flies to the next one
  RoutePt o; o.kind = RoutePt::Start; o.n = "PPOS"; const double h = ac.trk * DEG; o.p = {ac.pos.x + std::sin(h) * m, ac.pos.z - std::cos(h) * m}; o.alt = ac.pos.y / FT; r.p.insert(r.p.begin() + long(std::min(leg, r.p.size())), o); leg = std::min(leg + 1, r.p.size());
}
void Fms::lay(const Aircraft &ac) { layRoute(r); wait = 5; if (!flown) return layHeights(r, *pl, cruise, pace, land); layHeights(r, *pl, cruise, pace, land, at(ac), ac.pos.y / FT); }
void Fms::update(const Aircraft &ac, double dt) {
  if (r.p.size() < 2 || !pl) return; const V2 me = posOf(ac);
  if (!flown) { if (ac.onGround || ac.agl < 5) return; flown = true; /* the runway that was really used, when nobody has chosen one or it was another */
    const bool dep = leg < r.p.size() && r.p[leg].kind == RoutePt::Dep; if (!from.empty() && (!dep || std::fabs(wrapPi((r.p[leg].hdg - ac.trk) * DEG)) > 30 * DEG)) { if (dep) r.p.erase(r.p.begin() + long(leg)); here(ac, 0); std::vector<RoutePt> d; addDeparture(d, me, ac.trk, 0, "", *pl); d[0].n = "DEP"; r.p.insert(r.p.begin() + long(leg), d[0]); version++; } keep = ac.pos.y / FT; lay(ac); }
  if (ended) return; if (ac.onGround) { if (leg + 1 >= r.p.size() || far(me, r.p.back().p) < 6000) { ended = true; version++; } return; }
  if (r.p[leg - 1].n == "PPOS" && std::fabs(wrapPi((courseTo(me, r.p[leg].p) - ac.trk) * DEG)) > 6 * DEG && far(me, r.p[leg].p) > 1500) { r.p[leg - 1].p = me; layRoute(r); wait = jsMin(wait, .3); } /* the line of a direct course begins where the turn ends */
  const size_t was = leg; if (r.p[leg].kind == RoutePt::Dep) { /* first straight on, no turn close to the ground */ const RoutePt &q = r.p[leg]; const double h = q.hdg * DEG, al = (q.p.x - me.x) * std::sin(h) - (q.p.y - me.y) * std::cos(h); if (al < 0 || (ac.agl > 450 && routeNext(r, leg, me, ac.gs, pl->jp.law > 0 ? 40 : pl->jet ? 25 : 20) > leg)) leg++; if (leg >= r.p.size()) leg = r.p.size() - 1; } else leg = routeNext(r, leg, me, ac.gs, pl->jp.law > 0 ? 40 : pl->jet ? 25 : 20); if (leg != was) version++;
  const RoutePt &q = r.p[leg], &a = r.p[leg - 1]; dist = far(me, q.p); if (leg + 1 == r.p.size()) { const double l = jsMax(far(a.p, q.p), 1); if (((me.x - q.p.x) * (q.p.x - a.p.x) + (me.y - q.p.y) * (q.p.y - a.p.y)) / l > 0 || dist < jsMin(l * .5, 150)) { ended = true; version++; return; } }
  const double s = at(ac), b = slowAt(); near_ = !nil(b) && s > jsMax(b, r.dist() * .4); { const bool dn = r.prof.size() > 1 && falls(piece(s)); sunk = dn; dev = dn ? ac.pos.y / FT - r.altAt(s) : NIL; if (!dn && (wait -= dt) <= 0) lay(ac); if (dn) now = false; } // on the way down the line stays where it is
}
// ---------------------------------------------------------------- course
bool Fms::steer(const Aircraft &ac, double most, double &bank) { // turns early onto the next line; far away from it at 45 degrees towards it
  if (!ready() || !flown) return false; const V2 me = posOf(ac), &a = r.p[leg - 1].p, &q = r.p[leg].p; course = courseTo(a, q); const double h = course * DEG, dx = me.x - a.x, dz = me.y - a.y, V = jsMax(ac.gs, 30); cross = dx * std::cos(h) + dz * std::sin(h); const double al = (q.x - me.x) * std::sin(h) - (q.y - me.y) * std::cos(h), len = far(a, q);
  double want = courseTo(me, q) * DEG; if (al > 0 && len > 50) { const double x = std::fabs(cross), R = V * V / (9.81 * std::tan(most * .85)), lin = x / (V * (ac.jet() ? 20 : 12)), arc = std::acos(clamp(1 - x / R, -1, 1)); double off = jsMin(jsMin(lin, arc), 45 * DEG); if (x > 500) off = jsMax(off, jsMin(std::atan2(x, al), 1.5)); want = h - sgn(cross) * off; } else cross = 0;
  const double out = ac.jet() && ac.pl->jp.law <= 0 ? 2 : 0; /* s: an airliner rolls slowly and turns on meanwhile, so it has to begin to roll out early */ bank = clamp((wrapPi(want - ac.trk * DEG) - 9.81 * std::tan(ac.roll * DEG) / V * out) * 1.7 * V / 72, -most, most); return true;
}
// ---------------------------------------------------------------- height
bool Fms::height(const Aircraft &ac, double window, double &goal, double &vs, const char *&what) {
  ask = false; if (!ready() || !flown || r.prof.size() < 2 || kind() != Full) return false; const double y = ac.pos.y / FT, s = at(ac); const auto &f = r.prof; const size_t n = f.size(), k = piece(s);
  const bool dn = falls(k); double sd = NIL; for (size_t j = k; j < n && nil(sd); j++) if (slope(j) < 0) sd = f[j - 1].x;
  const bool lower = window < y - 150; if (lower && !below && std::fabs(y - keep) > 300) keep = jsRound(y / 100) * 100; below = lower;
  if (!dn) { // up to the height of the window or the lowest one that has to be kept before the way down begins
    double lim = window; bool cst = false; if (const RoutePt &q = r.p[leg - 1]; q.kind == RoutePt::Via && !nil(q.want) && q.lim <= 0 && q.want < lim) { const double h = r.p[leg].hdg * DEG; if ((ac.pos.x - q.p.x) * std::sin(h) - (ac.pos.z - q.p.y) * std::cos(h) < 0) { lim = q.want; cst = true; } } /* turning early, but not abeam of it yet */ for (size_t i = leg; i < r.p.size() && (nil(sd) || r.p[i].run <= sd + 1); i++) if (const RoutePt &q = r.p[i]; !nil(q.want) && q.lim <= 0 && q.kind == RoutePt::Via && q.want < lim) { lim = q.want; cst = true; }
    if (lower && !nil(sd)) { if (now) { goal = window; vs = -1000 * FT / 60; what = "DES"; return true; } goal = keep; what = keep > r.cruise - 150 ? "ALT CRZ" : "ALT"; return true; }
    goal = lim; if (lim > y - 150) keep = lim; what = std::fabs(y - goal) < 60 ? cst ? "ALT CST" : goal > r.cruise - 150 ? "ALT CRZ" : "ALT" : y < goal ? "CLB" : "DES"; return true;
  }
  const double err = y - r.altAt(s); const bool fin = r.p[leg].kind == RoutePt::Dest && !r.ils; // the last part without an ILS goes down to the runway whatever the window says
  if (!fin && !lower) { ask = r.altAt(s) < jsMin(y, window) - 300; if (std::fabs(y - keep) > 300) keep = jsRound(y / 100) * 100; goal = window < keep ? window : keep; what = std::fabs(y - window) < 200 ? "ALT" : "ALT CRZ"; if (window < y && window > r.altAt(s) - 50) goal = window; return true; }
  const double e = s + ac.gs * 6, slope = (r.altAt(e) - r.altAt(s)) / jsMax(e - s, 1) * FT * ac.gs; keep = jsMax(window, r.altAt(s)); goal = fin ? r.p[leg].want : window; vs = slope - clamp(err * FT * .07, -7.5, 9); if (slope < -.5) vs = jsMin(vs, -2.5); else vs = jsMin(vs, 1.5); if (vs > 0 && y > goal) vs = jsMin(vs, 0);
  what = fin ? "FINAL" : slope > -.5 && std::fabs(err) < 80 ? "ALT CST" : "DES"; return true;
}
double Fms::speed(const Aircraft &ac, double k) const { if (!ready() || !flown || kind() != Full) return k; const double y = ac.pos.y / FT; if (const double c = r.p[leg].ktc; c > 0) return fitSpeed(*pl, c, y);
  if (!nil(pace.ci) || pace.des > 0) { // other speeds on the way down than before it
    const double s = at(ac), h = jsMax(y, 10000), up = paceKt(*pl, pace, h, false), down = paceKt(*pl, pace, h, true); bool dn = now || (r.prof.size() > 1 && falls(piece(s))); if (!dn && !nil(r.td) && down < up) dn = s > r.td - (sq(tasFrom(up * KT, h * FT)) - sq(tasFrom(down * KT, h * FT))) / .95; /* slows down before it, in idle */
    const double v = dn ? ask ? jsMin(down, up) : down : up; return jsMin(v, lerp(jsMin(k, 250), v, smooth(10000, 10200 + (dn ? slowBand(*pl, v) : 600), y))); }
  const double kt = pace.kt; if (kt > 0) return y > 10800 ? fitSpeed(*pl, kt, y) : jsMin(k, kt); return k; }
// ---------------------------------------------------------------- changes
void Fms::direct(const Aircraft &ac, size_t i) { if (i < leg || i >= r.p.size() || ended) return; r.p.erase(r.p.begin() + long(leg), r.p.begin() + long(i)); if (flown) here(ac, ac.gs * 2); version++; now = false; lay(ac); }
bool Fms::erase(const Aircraft &ac, size_t i) { if (i < leg || i >= r.p.size() || r.p[i].kind != RoutePt::Via || r.p.size() - leg < 2) return false; if (i == leg && flown) { direct(ac, i + 1); return true; } r.p.erase(r.p.begin() + long(i)); version++; lay(ac); return true; }
bool Fms::insert(const Aircraft &ac, size_t i, const Fix &f) { // in front of point i
  if (r.p.empty() || r.p.size() > 90) return false; bool put = false; if (ended) { ended = false; leg = r.p.size(); if (flown) here(ac, 0); put = true; i = leg; } i = std::clamp(i, std::min(leg, r.p.size()), r.p.size()); i = std::min(i, std::max(arrival(), leg)); RoutePt o; o.n = f.n; o.p = {f.x, f.z}; o.ktc = nil(f.kt) ? 0 : f.kt; o.want = f.alt; o.lim = f.lim; if (i == leg && flown && !put) { here(ac, ac.gs * 2); i = leg; } r.p.insert(r.p.begin() + long(i), o); version++; lay(ac); return true;
}
void Fms::runway(const Aircraft &ac, int end) { if (!to || end < 0 || end >= to->ends()) return; const size_t a = arrival(); r.p.resize(std::max(a, size_t(1))); ended = false; if (leg > r.p.size()) leg = r.p.size(); if (flown && leg >= r.p.size()) { here(ac, ac.gs * 2); r.p.back().hdg = ac.trk; } addArrival(r, *to, end, *pl, land); rw = nullptr; version++; lay(ac); }
void Fms::limit(const Aircraft &ac, size_t i, double alt, int lim) { if (i < leg || i >= r.p.size() || r.p[i].kind != RoutePt::Via) return; r.p[i].want = alt; r.p[i].lim = lim; version++; lay(ac); }
void Fms::cruiseAt(const Aircraft &ac, double ft) { cruise = jsMin(ft, perfOf(*pl).ceil); version++; lay(ac); }
void Fms::paceAt(const Aircraft &ac, const Pace &q) { pace = q; version++; if (ready()) lay(ac); }
