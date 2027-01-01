#include <algorithm>
#include "plane.h"
#include "unpack.h"
#include "platform.h"
#ifdef FLIGHT_ONLY
#include "../build/gen/planes_flight.h" // the server: no shapes, no cockpits
#else
#include "../build/gen/planes_gen.h"
#endif
#include <cstddef>
#include <cstdlib>
#include <cstring>
#include <set>
std::vector<std::unique_ptr<Plane>> PLANES;
static const char *keep(const std::string &s) { static std::set<std::string> all; return all.insert(s).first->c_str(); } // texts that structs point to
std::vector<double> Stmt::ov(const char *key) const { std::vector<double> r; if (auto s = opt(key)) for (const char *p = s->c_str(); *p;) { char *e; const double v = strtod(p, &e); if (e == p) break; r.push_back(v == v ? clamp(v, -1e4, 1e4) : 0); p = *e == ',' ? e + 1 : e; } return r; }
static V3 v3(const Stmt &s, size_t i = 0) { return {s.n(i), s.n(i + 1), s.n(i + 2)}; }
// one statement per line; words, "texts", key=value; lines that begin with a number belong to the statement above; # starts a comment
static void parse(const std::string &t, std::map<std::string, Section> &out) {
  Section *cur = &out[""]; int line = 0; for (size_t i = 0; i < t.size();) {
    size_t e = t.find('\n', i); if (e == std::string::npos) e = t.size(); line++; size_t p = i; i = e + 1; std::vector<std::string> w; std::vector<char> q;
    while (p < e) { const char c = t[p]; if (c == ' ' || c == '\t' || c == '\r') { p++; continue; } if (c == '#' && w.empty()) break; if (c == '#' && (p + 1 >= e || t[p + 1] == ' ')) break; std::string s; bool qu = t[p] == '"'; while (p < e && t[p] != ' ' && t[p] != '\t' && t[p] != '\r') if (t[p] == '"') { p++; while (p < e && t[p] != '"') s += t[p++]; p++; } else s += t[p++]; w.push_back(std::move(s)); q.push_back(qu); }
    if (w.empty()) continue; const char c = w[0].empty() ? 0 : w[0][0]; if (c == '[' && !q[0]) { std::string n = w[0].substr(1); if (!n.empty() && n.back() == ']') n.pop_back(); cur = &out[n]; continue; }
    if (!q[0] && ((c >= '0' && c <= '9') || c == '-' || c == '.' || c == '+')) { if (cur->empty()) continue; std::vector<double> r; for (auto &s : w) r.push_back(clamp(fileNum(s.c_str()), -1e4, 1e4)); cur->back().r.push_back(std::move(r)); continue; }
    Stmt s; s.k = std::move(w[0]); s.line = line; for (size_t k = 1; k < w.size(); k++) { const size_t g = w[k].find('='); if (!q[k] && g != std::string::npos && g > 0) s.o.push_back({w[k].substr(0, g), w[k].substr(g + 1)}); else s.a.push_back(std::move(w[k])); } cur->push_back(std::move(s));
  }
}
struct Field { const char *n; size_t off; };
#define X(n) {#n, offsetof(PropP, n)},
static const Field PF[] = {PROP_NUM};
#undef X
#define X(n) {#n, offsetof(JetP, n)},
static const Field JF[] = {JET_NUM};
#undef X
#define A(n) {#n, offsetof(ACType, n)}
static const Field AF[] = {A(S), A(b), A(c), A(AR), A(e), A(emptyMass), A(crew), A(fuelMax), A(fuel0), A(Ixx), A(Iyy), A(Izz), A(propD), A(propI), A(flapRate), A(hgt), A(rideY), A(ridePitch), A(penMax), A(penNl), A(fnMax), A(vnMax), A(gMax), A(gMin), A(vmax), A(vmo), A(ceil), A(wheelR), A(steerMax), A(steerHi), A(hullAgl), A(T0)};
#undef A
#define S_(n) {#n, offsetof(StartVals, n)}
static const Field SF[] = {S_(cruiseV), S_(cruisePit), S_(cruiseThr), S_(cruiseN1), S_(cruiseAlt), S_(airV), S_(airPit), S_(airThr), S_(airN1), S_(autoV), S_(finalV), S_(finalFlaps), S_(finalThr), S_(finalN1), S_(toFlaps), S_(vr), S_(finalPit), S_(autoPit), S_(jetTrim), S_(jetFinalTrim), S_(finalVs), S_(airTrim), S_(finalTrim)};
#undef S_
static const Field PN[] = {{"windows", 0}, {"windowrow", 1}, {"upperwindows", 2}, {"doors", 3}, {"doorz", 4}, {"doorz2", 5}, {"tailband", 6}, {"stripe", 7}, {"titlebox", 8}, {"regbox", 9}, {"cockpit", 10}, {"panes1", 11}, {"panes2", 12}, {"nose", 13}, {"seams", 14}, {"nacelle", 15}, {"emblem", 16}, {"emblem2", 17}, {"engine1", 18}, {"engine2", 19},
  {"hull1", 20}, {"hull2", 21}, {"hull3", 22}, {"hull4", 23}, {"hull5", 24}, {"hull6", 25}, {"hump1", 26}, {"hump2", 27}, {"hump3", 28}, {"belly1", 29}, {"belly2", 30}, {"wing1", 31}, {"wing2", 32}, {"wing3", 33}, {"wing4", 34}, {"tail1", 35}, {"tail2", 36}, {"tail3", 37}, {"fin1", 38}, {"fin2", 39}, {"sharklet", 40}, {"cowlz", 41}, {"cowlr", 42}, {"core", 43}, {"pylon", 44}, {"engfar", 45},
  {"propstripe", 46}, {"propreg", 47}, {"window1a", 48}, {"window1b", 49}, {"window2a", 50}, {"window2b", 51}, {"panelcolour", 52}, {"soot", 53}, {"plasticcolour", 55}, {"frontpane", 56}, {"rearpane", 57}, {"wingband", 58}, {"cabin", 59},
  {"skintop", 60}, {"skincamo", 61}, {"skinlow", 62}, {"skinnose", 63}, {"skinline", 64}, {"crosshull", 65}, {"crosswing", 66}, {"reghull", 67}, {"regwing", 68}, {"letters", 69}, {"mottle", 70}, {"skinlow2", 71}, {"finflag", 72}, {"joints", 73}, {"flame", 74},
  {"finish", 75}, {"heattint", 76}, {"liner", 77}, {"well", 78}, {"hubs", 79}, {"fabric", 80}, {"glasstint", 81}, {"finishmore", 102}, {"signal", 103}, {"windowgap1", 104}, {"windowgap2", 105},
  {"inside1", 82}, {"inside2", 83}, {"inside3", 84}, {"inside4", 85}, {"inside5", 86}, {"inside6", 87}, {"knobcolour", 88}, {"letterglow", 89}, {"letterlamp", 106}, {"floodlamp", 107}, {"screenlamp", 108}, {"logolight", 109},
  {"skinframes", 110}, {"skinrows", 111}, {"skinfairing", 112}, {"skinbutt1", 113}, {"skinbutt2", 114}, {"skinbutt3", 115}, {"skinlap1", 116}, {"skinlap2", 117}, {"skinlap3", 118}, {"skinlap4", 119}, {"skinlap5", 120}, {"skinlap6", 121}, {"skinlap7", 122}, {"skinlap8", 123}, {"skinlap9", 124}, {"skinlap10", 125}}; // place in the shader's list uG
template <int N> static bool put(const Field (&f)[N], void *base, const Stmt &s) { for (auto &q : f) if (s.k == q.n) { *(double *)((char *)base + q.off) = s.n(0); return true; } return false; }
static bool list(const Stmt &s, const char *k, double *o, int max, double scale = 1) { if (s.k != k) return false; for (int i = 0; i < max && i < int(s.a.size()); i++) o[i] = s.n(i) * scale; return true; }
// a cockpit window of an airliner from its corners. Rows 90 to 98 of uG: six corners each as angle from the nose around the middle of `cockpit` and height, clockwise seen from the right; rows 99 to 101: the direction the flat pane faces, 1
static bool cockpitPane(float *u, const Stmt &s) {
  const int k = s.k[4] - '1', n = int(s.a.size()) / 3; if (n < 3 || n > 6 || s.a.size() % 3) return false; std::vector<V3> p; for (int i = 0; i < n; i++) p.push_back({std::fabs(s.n(i * 3)), s.n(i * 3 + 1), s.n(i * 3 + 2)});
  V3 m{}; for (int i = 0; i < n; i++) m = m + V::cross(p[size_t(i)] - p[0], p[size_t((i + 1) % n)] - p[0]); if (m.x < 0) { m = m * -1.; std::reverse(p.begin(), p.end()); } const double l = std::sqrt(V::dot(m, m)); if (l < 1e-6) return false;
  float *v = u + 90 * 4 + k * 12, *w = u + 99 * 4 + k * 4; for (int i = 0; i < 6; i++) { const V3 &q = p[size_t(std::min(i, n - 1))]; v[i * 2] = float(std::atan2(q.x, u[10 * 4 + 1] - q.z)); v[i * 2 + 1] = float(q.y); } w[0] = float(m.x / l); w[1] = float(m.y / l); w[2] = float(m.z / l); w[3] = 1; return true;
}
static std::string readGuns(Guns &G, const Section &S) { // an error text or nothing
  G = {}; for (auto &s : S) {
    auto bad = [&](const std::string &m) { return "Zeile " + std::to_string(s.line) + ": " + m; }; auto pos = [](double v, double a, double b) { return v >= a && v <= b; };
    if (s.k == "sight") { G.sight.on = true; G.sight.p = v3(s); G.sight.w = s.n(3, .03); G.sight.h = s.n(4, .05); G.sight.tilt = s.n(5) * DEG; G.sight.ring = clamp(s.n(6, 50), 5, 200); if (s.a.size() > 9) G.sight.col = v3(s, 7); continue; } if (s.k == "aim") { G.aim = clamp(s.n(0, 400), 50, 3000); continue; }
    if (s.k == "cannon") { if (G.type.size() >= 4) return bad("Höchstens vier Arten von Kanonen"); G.type.push_back({}); G.type.back().name = s.a.empty() ? "Kanone" : s.a[0]; continue; } if (G.type.empty()) return bad("[guns] beginnt mit cannon"); GunType &g = G.type.back();
    if (s.k == "round") { g.cal = s.n(0) / 1000; g.mass = s.n(1); g.v0 = s.n(2); g.he = clamp(s.n(3), 0, 5); g.form = clamp(s.n(4, 1), .2, 5); if (!pos(g.cal, .005, .16) || !pos(g.mass, .003, 40) || !pos(g.v0, 100, 2500)) return bad("round braucht Kaliber in mm, Masse in kg und Geschwindigkeit in m/s"); }
    else if (s.k == "rate") { g.rpm = s.n(0); g.spool = clamp(s.n(1, .02), 0, 5); g.barrels = std::clamp(int(s.n(2, 1)), 1, 12); if (!pos(g.rpm, 10, 12000)) return bad("rate braucht Schuss in der Minute, 10 bis 12000"); } else if (s.k == "powder") { g.powder = clamp(s.n(0), 0, 20); g.flash = clamp(s.n(1, 1), 0, 5); g.smoke = clamp(s.n(2, 1), 0, 5); } else if (s.k == "spread") g.spread = clamp(s.n(0), 0, 50);
    else if (s.k == "tracer") { g.tracer = std::clamp(int(s.n(0)), 0, 100); g.burn = clamp(s.n(1, 2), 0, 20); if (s.a.size() > 4) g.glow = v3(s, 2); } else if (s.k == "cases") { g.cases = true; g.caseP = v3(s); g.caseV = v3(s, 3); }
    else if (s.k == "barrel") { if (G.barrel.size() >= size_t(MAXGUN)) return bad("Höchstens acht Rohre"); Barrel b; b.type = int(G.type.size()) - 1; b.p = v3(s); b.rounds = std::clamp(int(s.n(3, 100)), 0, 20000); const double az = s.n(4) * DEG, el = s.n(5) * DEG; b.d = {std::sin(az) * std::cos(el), std::sin(el), -std::cos(az) * std::cos(el)}; if (auto o = s.ov("out"); o.size() > 1) b.out = {o[0], o[1]}; b.phase = clamp(s.on("phase", 0), 0, 1); G.barrel.push_back(b); } else return bad("unbekannte Angabe " + s.k);
  } return {};
}
bool Plane::load(const std::string &t) {
  text = t; sec.clear(); parse(t, sec); auto bad = [&](const std::string &m) { err = m; return false; }; if (!sec.count("info")) return bad("Das ist keine Flugzeugdatei (Abschnitt [info] fehlt)");
  for (auto &s : sec["info"]) if (s.a.size()) { if (s.k == "id") id = s.a[0]; else if (s.k == "name") name = s.a[0]; else if (s.k == "type") jet = s.a[0] == "jet"; else if (s.k == "displays") disp = s.a[0]; else if (s.k == "flaps") droop = s.a[0] == "nose"; }
  if (id.empty() || name.empty()) return bad("In der Flugzeugdatei fehlen id oder name"); if (sec["physics"].empty() || sec["shape"].empty()) return bad("In der Flugzeugdatei fehlt [physics] oder [shape]"); if (disp != "analog" && disp != "airbus" && disp != "boeing" && !dials() && !small()) return bad("Unbekannte Anzeigen: " + disp);
  ac = {}; ac.id = keep(id); ac.name = keep(name); auto num = [&](const Stmt &s, double *o, int n, double k = 1) { for (int i = 0; i < n && i < int(s.a.size()); i++) o[i] = s.n(i) * k; };
  for (auto &s : sec["physics"]) {
    if (put(AF, &ac, s) || (jet ? put(JF, &jp, s) : put(PF, &pp, s))) continue;
    if (s.k == "flaps") { ac.nFlap = int(std::min(s.a.size(), size_t(8))); num(s, ac.flapStops, 8); } else if (s.k == "flapnames") for (size_t i = 0; i < 8; i++) ac.flapNames[i] = keep(i < s.a.size() ? s.a[i] : ""); else if (s.k == "vfe") num(s, ac.vfe, 8); else if (s.k == "steerV") num(s, ac.steerV, 2);
    else if (s.k == "wheel") { if (ac.nWheel >= 5) return bad("Höchstens fünf Fahrwerke"); Wheel &w = ac.wheels[ac.nWheel++]; w = {v3(s), s.n(3), s.n(4), false, false}; for (auto &a : s.a) { w.steer |= a == "steer"; w.brake |= a == "brake"; } }
    else if (s.k == "touch") { if (ac.nHull >= 12) return bad("Höchstens zwölf Berührungspunkte"); ac.hull[ac.nHull++] = {v3(s, 1), keep(s.a.empty() ? "" : s.a[0])}; }
    else if (jet && (list(s, "amax", jp.amax, 8) || list(s, "cls", jp.cls, 8) || list(s, "man", jp.man, 8) || list(s, "dcl", jp.dcl, 8) || list(s, "dcd", jp.dcd, 8) || list(s, "astall", jp.astall, 8) || list(s, "wave", jp.wave, 12) || list(s, "clm", jp.clm, 12) || list(s, "acm", jp.acm, 12) || list(s, "tdry", jp.tdry, 12) || list(s, "twet", jp.twet, 12) || list(s, "cg", jp.cg, 12) || list(s, "vmokt", jp.vmov, 8))) {} else if (jet && s.k == "mach") { jp.nMach = int(std::min(s.a.size(), size_t(12))); num(s, jp.mach, 12); } else if (jet && s.k == "vmoft") { jp.nVmo = int(std::min(s.a.size(), size_t(8))); num(s, jp.vmoh, 8); } else if (jet && s.k == "engines") { jp.nEng = std::clamp(int(s.n(0)), 1, 4); for (int i = 0; i < 4; i++) jp.k[i] = s.n(i + 1, 1); }
    else if (!jet && (list(s, "dcl", pp.dcl, 8) || list(s, "dcd", pp.dcd, 8) || list(s, "propct", pp.ct, 14) || list(s, "propcp", pp.cp, 14))) {} else if (!jet && s.k == "propj") { pp.nj = int(std::min(s.a.size(), size_t(14))); num(s, pp.jt, 14); }
    else return bad("Zeile " + std::to_string(s.line) + ": unbekannter Wert " + s.k);
  }
  if (!(ac.S > 0 && ac.b > 0 && ac.c > 0 && ac.emptyMass > 0 && ac.Ixx > 0 && ac.Iyy > 0 && ac.Izz > 0 && ac.wheelR > 0) || ac.nWheel < 3 || ac.nFlap < 1 || (jet ? !(jp.nEng > 0 && jp.ailk > 0 && jp.mref > 0 && jp.st > 0) : pp.nj < 2 || !(ac.propD > 0 && ac.propI > 0))) return bad("In [physics] fehlen wichtige Werte (Flügel, Masse, Trägheit, Fahrwerk oder Klappen)");
  if (jet && jp.nMach) for (int i = 0; i < jp.nMach; i++) if (!(jp.clm[i] > 0) || (i && !(jp.mach[i] > jp.mach[i - 1]))) return bad("[physics]: mach muss steigen, und clm braucht für jede Machzahl einen Wert über null"); if (jet && jp.law > 0 && !(jp.nzmax > 1 && jp.nzmin < 1 && jp.elerate > 0 && jp.xt < 0 && jp.elp >= 0)) return bad("[physics]: law braucht nzmax, nzmin, elerate und Entenflügel (xt unter null)");
  if (jet && jp.nVmo) for (int i = 0; i < jp.nVmo; i++) if (!(jp.vmov[i] > 0) || (i && !(jp.vmoh[i] > jp.vmoh[i - 1]))) return bad("[physics]: vmoft muss steigen, und vmokt braucht für jede Höhe einen Wert über null"); if (jet && jp.tdry[0] > 0) for (int i = 0; i < jp.nMach; i++) if (!(jp.tdry[i] > 0) || !(jp.twet[i] >= 0)) return bad("[physics]: tdry braucht für jede Machzahl einen Wert über null");
  if (!(ac.ceil > 0)) ac.ceil = jet ? 41000 : 14000; if (jet && !(jp.lapsen > 0)) jp.lapsen = .72; // not in older files
  flexLoad(flex, sec["flex"], ac.b, jet && jp.lift > 0 ? jp.wash * DEG * 1.13 * jp.lift / .5 : 0, ac.fuel0);
  for (auto &s : sec["start"]) put(SF, &start, s); PlaneLook &L = look; look = {}; int nBc = 0;
  for (auto &s : sec["lights"]) { if (s.k == "landing") L.ll = v3(s); else if (s.k == "landingwing") L.llw = v3(s); else if (s.k == "wingtip") L.nav = v3(s); else if (s.k == "tail") L.tail = v3(s); else if (s.k == "beacon" && nBc < 2) L.bcn[nBc++] = v3(s); else if (s.k == "power") L.I = s.n(0); else if (s.k == "strobe") L.strobe = s.a.empty() || s.a[0] != "none"; } L.nb = nBc;
  for (auto &s : sec["effects"]) { if (s.k == "exhaust") L.heat.push_back(v3(s)); else if (s.k == "contrail") L.con.push_back(v3(s)); else if (s.k == "flapvortex") L.vfl.push_back(v3(s)); else if (s.k == "tipvortex") L.vtp.push_back(v3(s)); else if (s.k == "smoke") L.smoke = v3(s); else if (s.k == "nozzle") L.nozzle = s.n(0); else if (s.k == "contrailwidth") L.conR = s.n(0); else if (s.k == "vortexspan") L.vtxB = s.n(0); }
  for (auto &s : sec["view"]) { if (s.k == "shadow") L.sh = s.n(0); else if (s.k == "near") L.nearZ = s.n(0); else if (s.k == "far") L.farZ = s.n(0); else if (s.k == "ambient") L.amb = s.n(0); else if (s.k == "scale") L.scale = s.n(0); else if (s.k == "size") L.size = s.n(0); else if (s.k == "debris") L.wreckK = s.n(0); }
  if (const std::string e = readGuns(guns, sec["guns"]); !e.empty()) return bad(e);
  for (auto &s : sec["sound"]) { if (s.k == "fan") snd.fan = s.n(0); else if (s.k == "buzz") snd.buzz = s.n(0); else if (s.k == "volume") snd.vol = s.n(0); else if (s.k == "low") snd.low = s.n(0); else if (s.k == "horn") snd.horn = s.n(0); else if (s.k == "cockpit") snd.cockpit = clamp(s.n(0), 0, 140); else if (s.k == "outside") snd.outside = clamp(s.n(0), 0, 160); else if (s.k == "wind") snd.wind = clamp(s.n(0), 0, 140); else if (s.k == "wall") snd.wall = clamp(s.n(0), 0, 60); else if (s.k == "front") snd.front = clamp(s.n(0), -10, 40); else if (s.k == "fans") snd.fans = clamp(s.n(0), 0, 100); else if (s.k == "rattle") snd.rattle = clamp(s.n(0), -40, 20); }
  for (int i : {4, 5}) for (int k = 0; k < 4; k++) L.u[i * 4 + k] = 1e4f; for (auto &s : sec["paint"]) { if (s.k == "colour") L.base = v3(s); else if (s.k == "colour2") L.base2 = v3(s); else if (s.k == "title") L.title = s.a.empty() ? "" : s.a[0]; else if (s.k == "registration") L.reg = s.a.empty() ? "" : s.a[0]; else if (s.k == "pane1" || s.k == "pane2" || s.k == "pane3") {} else { int i = -1; for (auto &q : PN) if (s.k == q.n) i = int(q.off); if (i < 0) return bad("Zeile " + std::to_string(s.line) + ": unbekannte Angabe " + s.k); for (int k = 0; k < 4 && k < int(s.a.size()); k++) L.u[i * 4 + k] = float(s.n(k)); } }
  for (auto &s : sec["paint"]) if ((s.k == "pane1" || s.k == "pane2" || s.k == "pane3") && !cockpitPane(L.u, s)) return bad("Zeile " + std::to_string(s.line) + ": " + s.k + " braucht drei bis sechs Punkte mit x y z");
  for (int k = 0; k < 3; k++) L.u[54 * 4 + k] = float(L.base2[k]); crash.clear(); rules.clear(); for (auto &s : sec["crash"]) {
    if (s.k == "radius") crashR = s.n(0); else if (s.k == "shatter") shatter = s.n(0); else if (s.k == "part" && s.a.size() > 1) { CrashPart p; p.k = s.a[0]; p.p = s.a[1] == "-" ? "" : s.a[1]; p.c = v3(s, 2); p.h = v3(s, 5); p.m = s.n(8); p.vn = s.n(9); p.fuel = s.on("fuel", 0); p.wear = s.on("wear", 0); for (auto &a : s.a) { p.eng |= a == "engine"; p.gear |= a == "gear"; } if (crash.size() >= 24) return bad("Höchstens 24 Bruchstücke"); crash.push_back(p); }
    else if (s.k == "take" && s.a.size()) { CrashRule r; r.to = s.a[0]; for (size_t i = 1; i < s.a.size(); i++) r.parts.push_back(s.a[i]); const char *ax[3] = {"x", "y", "z"}; for (int i = 0; i < 3; i++) { auto v = s.ov(ax[i]); r.lo[i] = v.size() > 0 ? v[0] : -1e9; r.hi[i] = v.size() > 1 ? v[1] : 1e9; } r.jag = s.on("jag", 0); rules.push_back(r); }
  }
  if (crash.empty()) return bad("In der Flugzeugdatei fehlt [crash]"); { bool ok = true; for (size_t i = 0; i < crash.size(); i++) if (!crash[i].p.empty()) { bool f = false; for (size_t k = 0; k < i; k++) f |= crash[k].k == crash[i].p; ok &= f; } if (!ok || !crash[0].p.empty()) return bad("[crash]: Teile müssen nach dem Teil stehen, an dem sie hängen"); } if (dials()) if (const std::string e = checkGauges(*this); !e.empty()) return bad(e); parsed = true; return true;
}
int builtins() { return int(std::size(plSize)); }
const Plane &builtin(int i) { if (PLANES.empty()) initPlanes(); return *PLANES[i]; }
int planeIndex(const Aircraft &a) { for (size_t i = 0; i < PLANES.size(); i++) if (PLANES[i].get() == a.pl) return int(i); return 0; }
std::string addPlane(const std::string &text, const std::string &file, int *index) {
  if (text.size() > 4 << 20) return "Die Datei ist zu groß für ein Flugzeug"; auto p = std::make_unique<Plane>(); p->file = file; if (!p->load(text)) return p->err; for (size_t i = 0; i < PLANES.size(); i++) if (!PLANES[i]->file.empty() && !file.empty() && PLANES[i]->file == file && PLANES[i]->text == text) { if (index) *index = int(i); return {}; }
  if (index) *index = int(PLANES.size()); PLANES.push_back(std::move(p)); return {}; // planes in use may point to an older version, so nothing is ever replaced or deleted while the game runs
}
void initPlanes() {
  if (!PLANES.empty()) return; std::vector<unsigned char> raw(PL_RAW + 1); unpack(plData, raw.data(), PL_RAW); size_t o = 0; for (unsigned n : plSize) { const std::string e = addPlane(std::string((const char *)raw.data() + o, n), ""); if (!e.empty()) { platLog(("built-in plane: " + e).c_str()); abort(); } o += n; }
}
