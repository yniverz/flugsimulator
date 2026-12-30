#include "game.h"
#include <algorithm>
// From the menu into the air and back: the world is built when the first flight begins, the start is worked out from the flight that was planned (flightplan.h)
static const ScenDef OWN[4] = {{"rwy", "Startbahn", "", nullptr, 0, "rwy", 0, 0}, {"park", "Parkposition", "", nullptr, 0, "park", 0, 0}, {"final", "Endanflug", "", nullptr, 0, "final", 0, 0}, {"air", "In der Luft", "", nullptr, 0, "air", 0, 0}}; // in the order of Begin::Kind
const ScenDef &Game::scen() const { return own() ? OWN[std::clamp(flight().from.kind, 0, 3)] : SCEN[opt.scen]; }
// ---------------------------------------------------------------- the menu: nothing here draws or moves a world
void Game::newNav() { // the airfields of the world that is chosen; a start that does not exist there becomes the first airfield
  navN = rw ? rw->news : 0; fms.to = nullptr; const std::string had = fms.dest; nav = rw ? navReal(*rw) : navNord(); if (rw) nav.aids = realAids; if (!had.empty()) fms.to = nav.find(had); /* the list is a new one */ Begin &b = flight().from; if (b.kind == Begin::Air || nav.ap.empty()) return; const ApInfo *a = nav.find(b.field); if (!a) { b = {}; b.field = nav.ap[0].id; return; } b.end = std::clamp(b.end, 0, a->ends() - 1); if (navN > 1 || !rw) if (b.stand >= int(a->stand.size())) b.stand = -1; /* stands arrive after the airfields */
}
void Game::menuTick(double dt) {
  if (rw) { if (navN != rw->news) newNav(); if (waitGo) { const StartPlace s = goPlace(); const V3 p{s.p.x, s.alt * FT, s.p.y}; rw->hurry = true; rw->tick(p, p, dt); if (!noRender) R.realTick(); /* to the graphics card at once, not all of it in the first picture */ if (rw->failed()) { waitGo = false; toast("Das Gelände lässt sich nicht laden", 5); } else if (rw->readyAt(p.x, p.z)) startFlight(); } else rw->poll(dt); }
  netTick(dt); upTick(); if (toastT > 0) toastT -= dt;
}
void Game::airStart(double x, double z, bool cruise) { // high enough above the land around, towards the open side of nothing in particular: the course stays
  Begin &b = flight().from; const Perf p = perfOf(pl()); double top = 0; for (int i = 0; i < 24; i++) for (double r : {0., 3000., 7000., 12000.}) top = jsMax(top, (W && (!rw || W == rw.get()) ? W->height(x + std::sin(i * PI / 12) * r, z - std::cos(i * PI / 12) * r) : mapv.ground(x + std::sin(i * PI / 12) * r, z - std::cos(i * PI / 12) * r)) / FT);
  b.kind = Begin::Air; b.x = x; b.z = z; b.alt = jsMin(cruise && p.cruiseAlt > 0 ? p.cruiseAlt : jsMax(p.airAlt, std::ceil((top + (jet() ? 3000 : 1200)) / 500) * 500), p.ceil); opt.scen = -1;
}
void Game::storeFlights() { if (test) return; std::vector<Flight> l{fl[0], fl[1]}; l.insert(l.end(), saved.begin(), saved.end()); platSave("fluege.txt", saveFlights(l)); }
void Game::saveFlight(const std::string &n) { Flight f = flight(); f.name = n; for (auto &q : saved) if (q.name == n && q.real == f.real) { q = f; storeFlights(); return; } saved.push_back(f); storeFlights(); }
// ---------------------------------------------------------------- into the air
void Game::build(void (*progress)(const char *, double)) { // takes a moment and stays for all further flights
  loadDue = false; if (built) return; state = Load; qLoaded = opt.q; dLoaded = opt.detail; R.init(opt.q, progress, opt.detail); W = R.world; built = true; ac->init(W); if (const std::string &e = R.type(pl()).err; !e.empty()) toast(e, 12); applyWeather(); meet(); state = Menu;
}
void Game::meet() { for (auto &p : net.peers) netPlane(*p); if (online() && !rw) { makeAir(); air->start(net.w.ai, mathRandom() * 1e6); net.botT.clear(); net.routes.clear(); for (auto &b : air->b) R.type(*b->pl); } } // the others and the planes of the computer, when the connection was there before the world
void Game::go() { // the button "Flug starten"
  if (!built) { loadDue = true; return; } storeFlights(); if (rw && W != rw.get()) { rw->build(R.map.N); R.enterReal(rw.get()); inWorld(rw.get()); } if (state == Menu) { cam = 0; zoom = 0; } applyWeather(); startFlight();
}
bool Game::realWait() { // a flight over the real world begins only when the land around its start is here, until then the menu shows how far it is
  if (!rw) return false; const StartPlace s = goPlace(); if (rw->landed && !rw->ov.empty() && rw->readyAt(s.p.x, s.p.y)) { waitGo = false; return false; } if (state != Menu) toMenu(); waitGo = true; return true;
}
void Game::toMenu() { // the flight is over. The world stays in memory, but rests
  if (state == Menu) return; opt.hour = jsRound(R.env.hour * 4) / 4; if (opt.hour >= 24) opt.hour = 0; if (online()) net.hourT = opt.hour; state = Menu; if (rw) net.sky.clear(); menuOn = resumeOn = endOn = askOn = hold = smk = false; map = 0; foc = 0; ask.kind = 0; wreck = nullptr; wrecks.clear(); sky = nullptr; ap->sky = nullptr; fly = {}; fc.on = false; cam = 0; zoom = 0; hasView = false; keys.clear(); cardT = toastT = 0; hot.clear(); tags.clear(); ac->hidden = true; fms.clear(); ap->fms = nullptr; if (R.trails) R.trails->clear(); snd.rest(true); save();
}
static V3 along(const ApEnd &e, double u, double v, double y) { const double h = e.hdg * DEG; return {e.p.x + std::sin(h) * u + std::cos(h) * v, y, e.p.y - std::cos(h) * u + std::sin(h) * v}; }
void holdSpeed(Autopilot &P, double tas, double y) { // as indicated speed, high up as Mach number. Autopilot::hold cannot be used right after a start: the airspeed indicator still shows the true speed then
  P.mach = y > 29000 * FT; P.sel = P.selM = NIL; (P.mach ? P.selM : P.sel) = P.mach ? jsRound(tas / sound(y) * 100) / 100 : jsRound(casOf(tas, y) / KT);
}
static void settle(const Plane &p, StartState &o) { // flies on alone in still air until attitude, power and trim fit the height and the speed, so the real flight begins calmly
  auto a = makeAircraft(p); CockpitState c; std::unique_ptr<Autopilot> P; if (p.jet) P = std::make_unique<AutoflightA>(); else P = std::make_unique<Autopilot>(); a->init(&NOLAND); a->cp = &c; a->apRef = P.get(); StartState s = o; s.pos = {0, o.pos.y, 0}; s.hdg = 0; a->reset(s); P->engage(*a); P->alt = o.pos.y / FT; if (p.jet) holdSpeed(*P, o.speed, o.pos.y);
  const double want = casOf(o.speed, o.pos.y); double k = o.throttle; for (int i = 0; i < 240 * 60 && a->crashed.empty(); i++) { if (!p.jet) { const double e = want - a->ias; k = clamp(k + e * .03 / 240, 0, 1); a->ctl.throttle = clamp(k + e * .06, 0, 1); a->ctl.trim = clamp(a->ctl.trim + a->ctl.pitch * .25 / 240, -1, 1); } P->tick(*a, 1 / 240.); a->step(1 / 240.); }
  if (!a->crashed.empty() || std::fabs(a->pos.y - o.pos.y) > 60 || std::fabs(a->roll) > 5) return; o.pitch = a->pitch * DEG; o.throttle = a->ctl.throttle; if (a->tas < o.speed) o.speed = a->tas; /* as fast as it can fly up there */ if (p.jet) { o.n1 = a->n1[0]; if (p.start.jetTrim) o.trim = a->ctl.trim; } else { o.trim = a->ctl.trim; o.rpm = a->rpm(); }
}
StartState Game::plannedStart(double &elev) {
  const Begin &b = flight().from; const ACType &K = ac->K(); const StartVals &q = pl().start; const bool j = jet(); const StartPlace s = beginAt(b, nav, pl()); const ApInfo *a = b.kind == Begin::Air ? nullptr : nav.find(b.field); StartState o; o.hdg = s.hdg * DEG; elev = a ? a->elev : 0;
  if (!a) { // in the air: height, course and speed as chosen, but never inside a hill
    const double lo = jsMax(W->height(s.p.x, s.p.y), 0), least = lo + (j ? 300 : 120); double y = s.alt * FT; if (y < least) { y = std::ceil(least / FT / 100) * 100 * FT; toast("Dort ist der Boden höher, du beginnst auf " + deNum(y / FT, 0) + " ft", 5); }
    elev = lo; o.pos = {s.p.x, y, s.p.y}; o.speed = tasFrom(fitSpeed(pl(), b.kt, y / FT) * KT, y); o.gear = !j; o.pitch = q.airPit * DEG; o.throttle = q.airThr; if (j) { o.n1 = q.airN1; o.trim = q.jetTrim; } else { o.trim = q.airTrim; o.rpm = 2330; } settle(pl(), o); return o; }
  const ApRunway &r = a->runway(b.end); const ApEnd &e = a->end(b.end), &f = r.e[!(b.end & 1)]; elev = e.elev;
  if (b.kind == Begin::Rwy) { const double u = jsMin(j ? 62 : 45, r.len * .08); o.pos = along(e, u, 0, lerp(e.elev, f.elev, u / r.len) + K.rideY); o.flaps = j ? int(q.toFlaps) : 1; o.park = true; return o; }
  if (b.kind == Begin::Park) { // the chosen stand, or a free one of the right size, otherwise beside the end of the runway
    const double z = pl().look.size; const int need = z > 60 ? 2 : j ? 1 : 0; const V3 side = along(e, 40, r.w / 2 + 48, 0); V2 at{side.x, side.z}; double hd = e.hdg - 90; int best = 99; auto busy = [&](const ApStand &t) { for (auto &p : net.peers) if (!p->hidden() && hyp(p->a->pos.x - t.p.x, p->a->pos.z - t.p.y) < 45) return true; if (air) for (auto &t2 : air->b) if (!t2->hidden() && hyp(t2->a->pos.x - t.p.x, t2->a->pos.z - t.p.y) < 40) return true; if (rw) for (auto &[id, o] : net.sky) if (!o.s.gone && hyp(o.s.p.x - t.p.x, o.s.p.z - t.p.y) < 40) return true; return false; };
    const ApStand *t = b.stand >= 0 && b.stand < int(a->stand.size()) ? &a->stand[size_t(b.stand)] : nullptr; if (t && busy(*t)) { t = nullptr; toast("Dieser Platz ist gerade besetzt, du stehst auf einem anderen", 5); } if (!t) for (auto &x : a->stand) if (x.size >= need && x.size - need < best && !busy(x)) { best = x.size - need; t = &x; }
    if (t) { at = t->p; hd = t->hdg; } o.pos = {at.x, jsMax(W->height(at.x, at.y), 0) + K.rideY, at.y}; o.hdg = hd * DEG; o.park = true; return o; }
  // on the final: no closer to the ground than the slope allows, in the mountains it begins later
  const double h = e.hdg * DEG; const V3 m = W->weather.mean(300); const double hw = -(m.x * std::sin(h) - m.z * std::cos(h)), d0 = (b.nm > 0 ? b.nm : perfOf(pl()).nm) * 1852; double d = d0; auto y = [&](double u) { return e.elev + (u + 290) * std::tan(3 * DEG) + (j ? K.hgt : 2); };
  auto clear = [&](double u1) { for (double u = 1500; u <= u1; u += 300) { const V3 p = along(e, -u, 0, 0); if (W->height(p.x, p.z) + 60 > y(u)) return false; } return true; }; while (d > 2200 && !clear(d)) d -= 400; if (d < d0 - 900) toast("Weiter draußen liegen Berge, der Anflug beginnt " + deNum(d / 1852, 1) + " NM vor der Piste", 5);
  o.pos = along(e, e.disp - d, 0, y(d)); o.speed = j ? q.finalV * KT * 1.03 - hw * .9 : q.finalV * KT - hw * .9; o.pitch = j ? q.finalPit * DEG : 0; o.throttle = q.finalThr; o.flaps = int(q.finalFlaps); if (j) { o.trim = q.finTrim(); o.vs = q.finalVs; o.n1 = q.finalN1; } else { o.trim = q.finalTrim; o.rpm = 1900; o.vs = -1.9; } return o;
}
std::string Game::legText() const { // the point that comes next, for the map
  if (fms.r.p.size() < 2) return {}; if (fms.ended) return fms.dest.empty() ? "Route zu Ende" : "Ziel erreicht"; const RoutePt &q = fms.next(); const V2 at{ac->pos.x, ac->pos.z}; const double d = hyp(q.p.x - at.x, q.p.y - at.y), t = ac->gs > 15 ? d / ac->gs : -1; const int s = int(jsRound(t)); std::string o = q.n + "  ·  " + fmt("%03d", int(jsRound(courseTo(at, q.p))) % 360) + "°  ·  " + deNum(d / 1852, 1) + " NM"; if (t >= 0 && t < 36000) o += "  ·  " + (s < 3600 ? fmt("%d:%02d", s / 60, s % 60) : fmt("%d:%02d h", s / 3600, s / 60 % 60)); return o + "  ·  " + deNum(jsRound(q.alt / 100) * 100, 0) + " ft";
}
