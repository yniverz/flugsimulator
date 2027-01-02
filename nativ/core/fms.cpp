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
  RoutePt o; o.kind = RoutePt::Start; o.n = "PPOS"; const double h = ac.trk * DEG; o.p = {ac.pos.x + std::sin(h) * m, ac.pos.z - std::cos(h) * m}; o.alt = ac.pos.y / FT; r.p.insert(r.p.begin() + long(std::min(leg, r.p.size())), o); leg = std::min(leg + 1, r.p.size()); fo = {leg, {}}; behind = 0;
}
void Fms::lay(const Aircraft &ac) { layRoute(r); wait = 5; if (!flown) return layHeights(r, *pl, cruise, pace, land); layHeights(r, *pl, cruise, pace, land, at(ac), ac.pos.y / FT); }
void Fms::update(const Aircraft &ac, double dt) { if (r.p.size() < 2 || !pl) return; if (!ac.onGround) { const double H = ac.hdg * DEG, T = ac.trk * DEG, v = std::sqrt(jsMax(ac.tas * ac.tas - ac.vs * ac.vs, 0)), k = clamp(dt / 4, 0, 1); blow.x += (std::sin(T) * ac.gs - std::sin(H) * v - blow.x) * k; blow.y += (-std::cos(T) * ac.gs + std::cos(H) * v - blow.y) * k; } go(ac, dt); if (!ended && r.p.size() > 1) { leg = std::clamp<size_t>(leg, 1, r.p.size() - 1); look(ac, dt); } }
void Fms::go(const Aircraft &ac, double dt) {
  if (r.p.size() < 2 || !pl) return; const V2 me = posOf(ac);
  if (!flown) { if (ac.onGround || ac.agl < 5) return; flown = true; /* the runway that was really used, when nobody has chosen one or it was another */
    const bool dep = leg < r.p.size() && r.p[leg].kind == RoutePt::Dep; if (!from.empty() && (!dep || std::fabs(wrapPi((r.p[leg].hdg - ac.trk) * DEG)) > 30 * DEG)) { if (dep) r.p.erase(r.p.begin() + long(leg)); here(ac, 0); std::vector<RoutePt> d; addDeparture(d, me, ac.trk, 0, "", *pl); d[0].n = "DEP"; r.p.insert(r.p.begin() + long(leg), d[0]); version++; } keep = ac.pos.y / FT; lay(ac); }
  if (ended) return; if (ac.onGround) { if (leg + 1 >= r.p.size() || far(me, r.p.back().p) < 6000) { ended = true; version++; } return; }
  if (turnsFirst(r, leg, me, ac.trk * DEG)) wait = jsMin(wait, .3);
  const size_t was = leg; if (fo.leg != leg) { fo.leg = leg; fo.bend.on = false; } followNext(fo, r, me, ac.trk * DEG, air(ac), bankOf(*pl), ac.agl < 400 * FT); leg = fo.leg; if (leg != was) { version++; behind = fo.bend.on ? leg : 0; }
  const RoutePt &q = r.p[leg], &a = r.p[leg - 1]; dist = far(me, q.p); if (leg + 1 == r.p.size()) { const double l = jsMax(far(a.p, q.p), 1); if (((me.x - q.p.x) * (q.p.x - a.p.x) + (me.y - q.p.y) * (q.p.y - a.p.y)) / l > 0 || dist < jsMin(l * .5, 150)) { ended = true; version++; return; } }
  const double s = at(ac), b = slowAt(); near_ = !nil(b) && s > jsMax(b, r.dist() * .4); { const bool dn = r.prof.size() > 1 && falls(piece(s)); sunk = dn; dev = dn ? ac.pos.y / FT - r.altAt(s) : NIL; if (!dn && (wait -= dt) <= 0) lay(ac); if (dn) now = false; } // on the way down the line stays where it is
}
// ---------------------------------------------------------------- course
bool Fms::steer(const Aircraft &ac, double most, double &bank) { // the turns are in flightplan.cpp, shared with the line on the displays
  if (!ready() || !flown) return false; if (fo.leg != leg) { fo.leg = leg; fo.bend.on = false; } bank = followBank(fo, r, posOf(ac), ac.trk * DEG, ac.gs, ac.roll * DEG, bankOf(*pl), most, ac.jet()); cross = fo.cross; course = fo.course; return true;
}
Drift Fms::air(const Aircraft &ac) const { return {jsMax(std::sqrt(jsMax(ac.tas * ac.tas - ac.vs * ac.vs, 0)), 20), blow}; }
void Fms::look(const Aircraft &ac, double dt) { // the line of the displays: what will be flown. It stays where it is during a turn, so that it shows whether the plane keeps to it
  const V2 me = posOf(ac); const double trk = ac.trk * DEG; const RoutePt &q = r.p[leg]; const double h = q.hdg * DEG, off = std::fabs((me.x - q.p.x) * std::cos(h) + (me.y - q.p.y) * std::sin(h)); if (leg != wayLeg && flown && wayV == version - 1 && !way.empty()) turnT = 300; /* a turn has begun */ const bool to = r.p[leg - 1].n == "PPOS", calm = off < 150 && std::fabs(wrapPi(trk - h)) < 8 * DEG && !fo.bend.on; if (calm || to) turnT = 0; else turnT -= dt;
  if (leg != wayLeg && turnT > 0) { wayLeg = leg; wayV = version; } if (wayV == version && ((turnT > 0 && fo.bend.on) || (wayT -= dt) > 0)) return; wayV = version; wayLeg = leg; wayT = flown && !to && far(me, q.p) > ac.gs * 240 ? 5 : 1; WayFrom w; w.pos = me; w.f = fo; w.f.leg = leg; w.w = blow; if (!flown) { way = wayOf(r, *pl); return; }
  w.agl = ac.agl; w.climb = jsMax(ac.vs / jsMax(ac.gs, 20), .02); w.tas = air(ac).tas; w.trk = trk; w.roll = ac.roll * DEG; if ((to || turnT > 0) && !calm) { /* no arc to keep to: the line shows the turn from here */ way = wayOf(r, *pl, w); return; }
  const V2 &a = r.p[leg - 1].p; const double al = jsMax((q.p.x - me.x) * std::sin(h) - (q.p.y - me.y) * std::cos(h), 0), l = far(a, q.p); w.pos = {q.p.x - std::sin(h) * al, q.p.y + std::cos(h) * al}; w.trk = h; w.roll = 0; w.f.bend.on = false; way = wayOf(r, *pl, w); if (al < l) way.insert(way.begin(), {behind == leg ? fo.bend.b : a, leg}); // on the line, also when the plane is beside it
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
