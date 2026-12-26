#include "flightplan.h"
#include "canvas.h"
#include "plane.h"
#include "realworld.h"
#include <algorithm>
constexpr double NM = 1852;
double courseTo(const V2 &a, const V2 &b) { return wrap360(std::atan2(b.x - a.x, a.y - b.y) / DEG); }
static double dist(const V2 &a, const V2 &b) { return hyp(a.x - b.x, a.y - b.y); }
static V2 ahead(const V2 &p, double hdg, double m, double right = 0) { const double h = hdg * DEG; return {p.x + std::sin(h) * m + std::cos(h) * right, p.y - std::cos(h) * m + std::sin(h) * right}; }
// ---------------------------------------------------------------- airfields
const ApRunway &ApInfo::runway(int e) const { return rwy[size_t(std::clamp(e, 0, ends() - 1)) / 2]; }
const ApEnd &ApInfo::end(int e) const { return runway(e).e[std::clamp(e, 0, ends() - 1) & 1]; }
double ApInfo::longest(bool *hard) const { double l = 0; bool h = false; for (auto &r : rwy) if (r.hard > h || (r.hard == h && r.len > l)) { l = r.len; h = r.hard; } if (hard) *hard = h; return l; }
bool ApInfo::fits(const Plane &p) const { if (!p.jet) return true; for (auto &r : rwy) if (r.len >= 1500 && r.hard) return true; return false; }
int NavData::index(const std::string &id) const { for (size_t i = 0; i < ap.size(); i++) if (ap[i].id == id) return int(i); return -1; }
const ApInfo *NavData::find(const std::string &id) const { const int i = id.empty() ? -1 : index(id); return i < 0 ? nullptr : &ap[size_t(i)]; }
int NavData::nearest(double x, double z, const Plane *p) const { int b = -1; double d = 1e18; for (size_t i = 0; i < ap.size(); i++) if (const double e = hyp(ap[i].x - x, ap[i].z - z); e < d && (!p || ap[i].fits(*p))) { d = e; b = int(i); } return b; }
static std::string fold(const std::string &s) { std::string o; for (const char *p = s.c_str(); *p;) { const uint32_t c = utf8(p); if (c == 0xe4 || c == 0xc4) o += "ae"; else if (c == 0xf6 || c == 0xd6) o += "oe"; else if (c == 0xfc || c == 0xdc) o += "ue"; else if (c == 0xdf) o += "ss"; else if (c < 128) o += char(tolower(int(c))); else o += '?'; } return o; }
std::vector<int> NavData::search(const std::string &q, size_t most) const { // identifier, then beginning of a word, then anywhere; larger airfields come first in the list already
  std::vector<int> o; std::string k = fold(q); while (!k.empty() && k.back() == ' ') k.pop_back(); if (k.empty()) return o;
  for (int pass = 0; pass < 3; pass++) for (size_t i = 0; i < ap.size() && o.size() < most; i++) { const std::string id = fold(ap[i].id), n = " " + fold(ap[i].name); const bool hit = pass == 0 ? !id.compare(0, k.size(), k) : pass == 1 ? n.find(" " + k) != std::string::npos : n.find(k) != std::string::npos; if (hit && std::find(o.begin(), o.end(), int(i)) == o.end()) o.push_back(int(i)); }
  return o;
}
NavData navNord() {
  NavData o; for (const Airport &a : AIRPORTS) {
    ApInfo q; q.id = a.id; q.name = a.name; q.x = a.x * 1000; q.z = a.z * 1000; q.elev = a.elev; q.size = a.ils ? 2 : 0; const V2 m{q.x, q.z}; const double hl = a.hl * 1000; ApRunway r; r.w = a.hw * 2; r.len = hl * 2; r.ils = a.ils;
    for (int k = 0; k < 2; k++) { const double h = wrap360(a.hdg + 180 * k); const int n = int(jsRound(h / 10)); char b[8]; snprintf(b, sizeof b, "%02d", (n ? n : 36) & 63); r.e[k] = {b, ahead(m, h, -hl), h, a.elev, 0}; } q.rwy.push_back(r);
    if (!a.ils) q.stand.push_back({ahead(m, a.hdg, a.ap, a.hw + a.to + a.tw + a.as[1]), wrap360(a.hdg - 90), 0}); else q.stand.push_back({ahead(m, a.hdg, -46, a.hw + a.to + a.tw + 34), wrap360(a.hdg - 90), 0}); if (a.ils) q.stand.push_back({ahead(m, a.hdg, -130, 212), wrap360(a.hdg - 90), 2}); o.ap.push_back(q); // the stands that the planes of the computer leave free
  } return o;
}
NavData navReal(const RealWorld &w) {
  NavData o; o.ap.reserve(w.fields.size()); for (const Field &f : w.fields) {
    ApInfo q; q.id = f.id; q.name = f.name; q.x = f.x; q.z = f.z; q.elev = f.elev; q.size = f.size; for (int k = 0; k < f.n; k++) { const Strip &s = w.strips[size_t(f.first + k)]; ApRunway r; r.w = s.w; r.len = s.len; r.hard = s.surf; r.ils = s.ils; for (int e = 0; e < 2; e++) r.e[e] = {s.n[e], s.p[e], wrap360(s.hdg + 180 * e), s.e[e], s.disp[e]}; q.rwy.push_back(r); }
    for (auto &t : f.stands) q.stand.push_back({{t.x, t.z}, t.h, t.size}); if (!q.rwy.empty()) o.ap.push_back(std::move(q));
  } return o;
}
// ---------------------------------------------------------------- stored flights: a line for the flight, one for each fix, columns between tabs
static std::string clean(const std::string &s) { std::string o; for (char c : s) o += c == '\t' || c == '\n' || c == '\r' ? ' ' : c; return o; }
static std::string num(double v) { return nil(v) ? "-" : fmt("%.8g", v); }
std::string saveFlights(const std::vector<Flight> &l) {
  std::string s; for (auto &f : l) { const Begin &b = f.from; const FlightPlan &p = f.plan; s += "flug\t" + clean(f.name) + "\t" + (f.real ? "echt" : "nord"); for (double v : {double(b.kind), double(b.end), double(b.stand), b.nm, b.x, b.z, b.alt, b.hdg, b.kt}) s += "\t" + num(v); s += "\t" + clean(b.field) + "\t" + clean(p.to); for (double v : {double(p.end), p.cruise, p.kt}) s += "\t" + num(v); s += "\n"; for (auto &q : p.via) s += "punkt\t" + clean(q.n) + "\t" + num(q.x) + "\t" + num(q.z) + "\t" + num(q.alt) + "\t" + num(q.kt) + "\t" + clean(q.field) + "\n"; }
  return s;
}
std::vector<Flight> loadFlights(const std::string &t) {
  std::vector<Flight> o; for (size_t i = 0; i < t.size();) {
    size_t e = t.find('\n', i); if (e == std::string::npos) e = t.size(); std::vector<std::string> f; for (size_t a = i; a <= e;) { size_t b = t.find('\t', a); if (b == std::string::npos || b > e) b = e; f.push_back(t.substr(a, b - a)); a = b + 1; } i = e + 1;
    auto n = [&](size_t k, double lo, double hi, double d) { if (k >= f.size() || f[k].empty() || f[k] == "-") return d; const double v = atof(f[k].c_str()); return v >= lo && v <= hi ? v : d; };
    if (f[0] == "flug" && f.size() >= 17 && o.size() < 200) { Flight q; q.name = f[1].substr(0, 60); q.real = f[2] == "echt"; Begin &b = q.from; b.kind = int(n(3, 0, 3, 0)); b.end = int(n(4, 0, 63, 0)); b.stand = int(n(5, -1, 4000, -1)); b.nm = n(6, 0, 40, 0); b.x = n(7, -1e6, 1e6, 0); b.z = n(8, -1e6, 1e6, 0); b.alt = n(9, 0, 6e4, 0); b.hdg = n(10, 0, 360, 0); b.kt = n(11, 0, 900, 0); b.field = f[12].substr(0, 12); q.plan.to = f[13].substr(0, 12); q.plan.end = int(n(14, -1, 63, -1)); q.plan.cruise = n(15, 0, 6e4, 0); q.plan.kt = n(16, 0, 900, 0); o.push_back(q); }
    else if (f[0] == "punkt" && f.size() >= 7 && !o.empty() && o.back().plan.via.size() < 200) { Fix q; q.n = f[1].substr(0, 60); q.x = n(2, -1e6, 1e6, 0); q.z = n(3, -1e6, 1e6, 0); q.alt = n(4, 0, 6e4, NIL); q.kt = n(5, 0, 900, NIL); q.field = f[6].substr(0, 12); o.back().plan.via.push_back(q); }
  } return o;
}
// ---------------------------------------------------------------- what a plane can do, roughly
Perf perfOf(const Plane &p) {
  const StartVals &q = p.start; const bool j = p.jet; Perf o; o.ceil = p.ac.ceil > 0 ? p.ac.ceil : 14000; o.airAlt = j ? 11000 : 2500; o.cruiseAlt = j ? q.cruiseAlt : 0; o.cruiseKt = jsRound(casOf(q.airV, o.airAlt * FT) / KT / 5) * 5;
  o.mach = j ? jsMin(q.cruiseV / sound(q.cruiseAlt * FT), p.jp.mmo - .02) : 9; o.lo = jsRound(q.finalV * (j ? 1.28 : 1.1) / 5) * 5; /* without flaps */ o.hi = jsRound((j && p.ac.vmo > 0 ? p.ac.vmo - 10 : o.cruiseKt * 1.17) / 5) * 5; o.nm = j ? 6.5 : 4; return o;
}
double fitSpeed(const Plane &p, double kt, double alt) { const Perf q = perfOf(p); double v = clamp(kt > 0 ? kt : q.cruiseKt, q.lo, q.hi); if (p.jet) v = jsMin(v, casOf((kt > 0 ? jsMax(p.jp.law > 0 ? p.jp.mmo - .03 : jsMin(p.jp.mmo - .03, q.mach + .06), q.mach) : q.mach) * sound(alt * FT), alt * FT) / KT); if (p.jp.nVmo && p.jp.mmo > 1) { /* a supersonic airliner stays high up only when it is fast */ const double M = casOf(q.mach * sound(alt * FT), alt * FT) / KT, m = casOf((q.mach - .12) * sound(alt * FT), alt * FT) / KT; v = jsMax(kt > 0 ? v : lerp(v, M, smooth(30000, 50000, alt)), lerp(q.lo, m, smooth(34000, 50000, alt))); v = jsMin(v, jsMin(vmoAt(p, alt) - 8, M)); } return jsRound(v); }
int bestEnd(const ApInfo &a, const Plane &p, double from, double kt) { int b = 0; double s = -1e9; for (int i = 0; i < a.ends(); i++) { const ApRunway &r = a.runway(i); const double v = std::cos((a.end(i).hdg - from) * DEG) * jsMin(kt, 20) / 10 + jsMin(r.len, 3000) / 1000 * (p.jet ? 3 : .4) + r.hard * (p.jet ? 6 : .5); if (v > s + 1e-6) { s = v; b = i; } } return b; }
StartPlace beginAt(const Begin &b, const NavData &nav, const Plane &p) {
  StartPlace o; const ApInfo *a = nav.find(b.field); if (b.kind == Begin::Air || !a) { o.p = {b.x, b.z}; o.alt = b.alt > 0 ? b.alt : perfOf(p).airAlt; o.hdg = b.hdg; o.ground = false; return o; }
  const ApEnd &e = a->end(b.end); o.p = e.p; o.alt = e.elev / FT; o.hdg = e.hdg; if (b.kind == Begin::Park) { o.alt = a->elev / FT; if (b.stand >= 0 && b.stand < int(a->stand.size())) { const ApStand &s = a->stand[size_t(b.stand)]; o.p = s.p; o.hdg = s.hdg; } }
  if (b.kind == Begin::Final) { const double d = (b.nm > 0 ? b.nm : perfOf(p).nm) * NM; o.p = ahead(e.p, e.hdg, e.disp - d); o.alt = (e.elev + d * std::tan(3 * DEG)) / FT + 50; o.ground = false; } return o;
}
// ---------------------------------------------------------------- the route
constexpr double UP = 400 / NM, DOWN = 318 / NM; // ft per metre: climb about as light planes and airliners do it on average, descent of 3 degrees
double Route::altAt(double s) const { for (size_t i = 1; i < prof.size(); i++) if (s <= prof[i].x) return lerp(prof[i - 1].y, prof[i].y, clamp((s - prof[i - 1].x) / jsMax(prof[i].x - prof[i - 1].x, 1e-6), 0, 1)); return prof.empty() ? 0 : prof.back().y; }
V2 Route::at(double s) const { for (size_t i = 1; i < p.size(); i++) if (s <= p[i].run || i + 1 == p.size()) { const double k = clamp((s - p[i - 1].run) / jsMax(p[i].run - p[i - 1].run, 1e-6), 0, 1); return {lerp(p[i - 1].p.x, p[i].p.x, k), lerp(p[i - 1].p.y, p[i].p.y, k)}; } return p.empty() ? V2{} : p[0].p; }
Route routeOf(const Flight &f, const NavData &nav, const Plane &pl, const Ground &ground) {
  Route r; const FlightPlan &q = f.plan; const Perf pf = perfOf(pl); const StartPlace b = beginAt(f.from, nav, pl); const ApInfo *from = f.from.kind == Begin::Air ? nullptr : nav.find(f.from.field), *to = nav.find(q.to); r.p.push_back({from ? from->id : "Start", b.p, b.alt}); r.p[0].kind = RoutePt::Start; r.p[0].hdg = b.hdg; if (q.via.empty() && !to) return r;
  std::vector<double> want{b.alt}; for (size_t i = 0; i < q.via.size(); i++) { const Fix &x = q.via[i]; RoutePt o; o.n = x.n; o.p = {x.x, x.z}; o.kt = nil(x.kt) ? 0 : x.kt; o.via = int(i); r.p.push_back(o); want.push_back(x.alt); }
  if (to) { RoutePt o; o.kind = RoutePt::Dest; o.n = to->id; o.p = {to->x, to->z}; o.alt = to->elev / FT; if (q.end >= 0 && q.end < to->ends()) { const ApEnd &e = to->end(q.end); const double d = (pl.jet ? 8 : 3) * NM; RoutePt m; m.kind = RoutePt::Final; m.n = "FI" + e.n; m.p = ahead(e.p, e.hdg, e.disp - d); o.p = ahead(e.p, e.hdg, e.disp); o.alt = e.elev / FT; r.p.push_back(m); want.push_back(jsRound((o.alt + d * std::tan(3 * DEG) / FT) / 100) * 100); } r.p.push_back(o); want.push_back(o.alt); }
  for (size_t i = 1; i < r.p.size(); i++) { r.p[i].run = r.p[i - 1].run + dist(r.p[i - 1].p, r.p[i].p); r.p[i].hdg = courseTo(r.p[i - 1].p, r.p[i].p); } const double L = r.dist(); constexpr int GN = 240; double top = 0; if (ground) for (int i = 0; i <= GN; i++) { const V2 g = r.at(L * i / GN); r.ground.push_back(jsMax(ground(g.x, g.y), 0) / FT); top = jsMax(top, r.ground.back()); }
  // cruising height: as chosen, otherwise a jet goes as high as the distance is worth and a propeller plane stays well above the ground
  double cr = q.cruise; if (cr <= 0) { const double c = pl.jet ? jsMin(L / NM * 105, pf.cruiseAlt) : top + 1500, m = jsMax(c, top + (pl.jet ? 2500 : 1500)); cr = std::ceil(m / (m > 10000 ? 1000 : 500)) * (m > 10000 ? 1000 : 500); } r.cruise = cr = jsMin(cr, pf.ceil); const size_t n = r.p.size(); std::vector<double> a(n);
  for (size_t i = 0; i < n; i++) { const double t = nil(want[i]) ? cr : jsMin(want[i], pf.ceil); if (!i) { a[0] = t; continue; } const double d = r.p[i].run - r.p[i - 1].run; a[i] = clamp(t, a[i - 1] - d * DOWN, a[i - 1] + d * UP); } if (to) a[n - 1] = want[n - 1]; for (size_t i = n - 1; i-- > 1;) a[i] = jsMin(a[i], a[i + 1] + (r.p[i + 1].run - r.p[i].run) * DOWN);
  r.prof.push_back({0, a[0]}); for (size_t i = 1; i < n; i++) { // climb at once, stay, go down as late as possible
    const double s0 = r.p[i - 1].run, s1 = r.p[i].run, d = s1 - s0, y0 = a[i - 1], y1 = a[i]; const bool open = nil(want[i]) || r.p[i].kind != RoutePt::Via; const double lv = open ? jsMax(cr, y1) : jsMax(y0, y1), d0 = lv >= y0 ? (lv - y0) / UP : (y0 - lv) / DOWN, d1 = (lv - y1) / DOWN;
    if (d0 + d1 <= d) { if (d0 > 0) r.prof.push_back({s0 + d0, lv}); if (d1 > 0 && d0 + d1 < d) r.prof.push_back({s1 - d1, lv}); } else if (const double x = (y1 - y0 + DOWN * d) / (UP + DOWN); x > 0 && x < d && lv > y0) r.prof.push_back({s0 + x, y0 + UP * x}); r.prof.push_back({s1, y1}); r.p[i].alt = y1;
  }
  size_t k = 1; double t = 0, s = 0; const double v0 = q.kt > 0 ? q.kt : 0; for (size_t i = 1; i < n; i++) { const double c = nil(r.p[i].kt) || r.p[i].kt <= 0 ? v0 : r.p[i].kt; double shown = 0; while (s < r.p[i].run - 1e-6) { while (k + 1 < r.prof.size() && r.prof[k].x <= s + 1e-6) k++; const double e = jsMin(r.p[i].run, r.prof[k].x > s ? r.prof[k].x : r.p[i].run), m = r.altAt((s + e) / 2); double v = fitSpeed(pl, c, m); if (pl.jet && c <= 0 && m < 10000) v = jsMin(v, 250); t += (e - s) / tasFrom(v * KT, m * FT); shown = v; s = e; } r.p[i].t = t; r.p[i].kt = shown > 0 ? shown : fitSpeed(pl, c, r.p[i].alt); }
  for (size_t i = 0; i < r.ground.size(); i++) { const double x = L * double(i) / GN; if ((from && x < 6000) || (to && x > L - 6000)) continue; if (const double h = r.altAt(x) - r.ground[i]; nil(r.low) || h < r.low) { r.low = h; r.lowAt = x; } } return r;
}
size_t routeNext(const Route &r, size_t i, const V2 &pos, double gs) {
  if (r.p.size() < 2) return 0; i = std::clamp<size_t>(i, 1, r.p.size() - 1); while (i + 1 < r.p.size()) { const V2 &a = r.p[i].p, &b = r.p[i - 1].p, &c = r.p[i + 1].p; const double d = dist(pos, a), turn = std::fabs(wrapPi((courseTo(a, c) - courseTo(b, a)) * DEG)), lead = clamp(sq(gs) / 9.81 / std::tan(25 * DEG) * std::tan(jsMin(turn, 2.2) / 2), 300, 8000); /* begins the turn early enough to come out on the next leg */
    const double l = jsMax(dist(a, b), 1), past = ((pos.x - a.x) * (a.x - b.x) + (pos.y - a.y) * (a.y - b.y)) / l; if (d < lead || (past > 0 && d < 9000)) i++; else break; } return i;
}
