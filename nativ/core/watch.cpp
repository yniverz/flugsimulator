#include "game.h"
#include <algorithm>
// Watching without a plane of one's own. The own Aircraft stays hidden and is not computed; it only marks the place that is looked at, so the map, the tower, the land that is loaded and the server know where the spectator is.
static double courseOf(const Quat &q) { const Mat3 R = Q::mat(q); return wrap360(std::atan2(-R[2], R[8]) / DEG); }
static std::string whereNow(bool ground, double y, double v) { return ground ? v > 1 ? "rollt" : "am Boden" : deNum(jsRound(y / FT / 50) * 50, 0) + " ft"; }
std::vector<Game::Seen> Game::watchList() const { // everybody on the server, also those who are not flying right now, then the planes of the computer; always in the same order
  std::vector<Seen> o; const bool menu = state == Menu, here = built && (!rw || (W == rw.get() && !menu)); // here: positions belong to the world that is loaded. In the menu the server of a real map tells about all planes, not only those around the last flight
  for (auto &p : net.peers) { const NState &s = p->tr.s; Seen q; q.id = 1000 + p->id; q.name = p->name; q.type = p->pname; q.here = p->tr.on && !s.gone && (menu || p->a); q.air = q.here && !s.ground; q.p = !menu && p->a ? p->a->pos : s.p; q.hdg = courseOf(!menu && p->a ? p->a->q : s.q); q.what = p->tr.on && s.crashed ? "abgestürzt" : q.here ? whereNow(s.ground, q.p.y, V::len(s.v)) : "nicht im Flug"; o.push_back(q); }
  std::stable_sort(o.begin(), o.end(), [](const Seen &a, const Seen &b) { return a.name < b.name; }); if (menu && !online()) return o; // alone the traffic begins with the flight
  if (air && here) { for (auto &b : air->b) if (!b->hidden()) o.push_back({b->id, b->own.empty() ? b->call() : b->own, b->pl->name, whereNow(b->a->onGround, b->a->pos.y, b->a->gs), true, !b->a->onGround, b->a->pos, b->a->hdg}); } else for (auto &[id, b] : net.sky) if (!b.s.gone) o.push_back({id, b.call, "", whereNow(b.s.ground, b.s.p.y, V::len(b.s.v)), true, !b.s.ground, b.s.p, courseOf(b.s.q)}); return o;
}
int Game::watchPick() const { // whom to look at: the chosen one, otherwise somebody the filter shows, players first, those in the air first
  int id = 0, best = 0; for (auto &q : watchList()) if (q.here && (q.id == wish || shows(q))) { const int v = 1 + (q.id == wish) * 4 + (q.id >= 1000) * 2 + q.air; if (v > best) { best = v; id = q.id; } } return id;
}
StartPlace Game::goPlace() const { // where the land has to be loaded: at the start, or at the plane that will be watched
  if (watch) if (const int id = watchPick()) for (auto &q : watchList()) if (q.id == id) return {{q.p.x, q.p.z}, q.p.y / FT, 0, !q.air};
  if (own()) return beginAt(flight().from, nav, pl()); const ScenDef &s = SCEN[opt.scen]; const Airport &a = AIRPORTS[s.ap]; if (std::string(s.kind) == "air") return {s.pos, s.alt / FT, s.hdg, false}; return {{a.x * 1000, a.z * 1000}, a.elev / FT, a.hdg, true};
}
void Game::startWatch() {
  if (!online()) wish = 0; const StartPlace s = goPlace(); const double g = jsMax(W->height(s.p.x, s.p.y), 0), h = s.hdg * DEG; snd.rest(false); flights = (flights + 1) & 1023; ask.kind = 0; atcSel = -1; if (air) { air->slots.clear(); air->board.clear(); } calls.clear(); wreck = nullptr; sky = nullptr; ap->sky = nullptr; smk = mouseFly = hold = false; idleT = trd = crashT = acc = 0; lastI = NIL; evt = {}; inp = {};
  Aircraft &a = *ac; a.reset({.pos = {s.p.x, g + 40, s.p.y}, .hdg = h, .park = true}); a.hidden = true; a.engineOn = false; a.Om = 0; for (double &x : a.n1) x = 0; a.cp = &cp; a.apRef = ap.get();
  state = Fly; foc = 0; cam = 4; fc = {}; fc.on = true; fcFrom = 1; fc.p = {s.p.x - std::sin(h) * 250 + std::cos(h) * 120, 0, s.p.y + std::cos(h) * 250 + std::sin(h) * 120}; fc.p.y = jsMax(jsMax(W->height(fc.p.x, fc.p.z), 0) + 45, s.ground ? 0 : s.alt * FT); fc.yaw = h; fc.pit = -.1; idle = true; stray = false; seekT = 0; waitT = online() ? 3 : 0; look[0] = look[1] = zoom = 0; hasView = hasChase = hasOrb = false; fly = {}; menuOn = endOn = askOn = false; cardT = 0; fms.clear(); ap->fms = nullptr; R.reset = true; R.trails->clear();
  if (!rw) makeAir(); if (online()) netInfo(); else if (air) air->start(opt.ai, test ? 7 : mathRandom() * 1e6); if (air) for (auto &b : air->b) R.type(*b->pl); snd.start(); save();
}
void Game::watchGo(int id) { // chosen by the user, in the list or with Tab
  const bool there = id < 1000 ? air && air->find(id) : net.find(id - 1000) && !net.find(id - 1000)->hidden(); if (!there) { if (const Peer *p = id < 1000 ? nullptr : net.find(id - 1000)) { wish = id; stray = idle = true; toast(p->name + " fliegt gerade nicht. Die Kamera wechselt dorthin, sobald der Flug beginnt", 4); } return; }
  if (cam == 4) { fc.on = hold = false; cam = fcFrom && fcFrom != 4 ? fcFrom : 1; } idle = false; if (foc == id) { look[0] = look[1] = zoom = 0; hasChase = hasOrb = false; fly = {}; R.reset = true; } else setFocus(id); wish = id; stray = false;
}
void Game::watchNext(int d) {
  std::vector<int> l; int i = -1; for (auto &q : watchList()) if (q.here && shows(q)) { if (q.id == foc) i = int(l.size()); l.push_back(q.id); } if (l.empty()) return toast(opt.show == 1 ? "Gerade fliegt kein anderer Spieler" : "Gerade ist niemand unterwegs", 2.5); const int n = int(l.size()); watchGo(l[size_t(i < 0 ? d > 0 ? 0 : n - 1 : (i + d + n) % n)]);
}
void Game::watchTick(double dt) { // instead of simulate()
  R.env.hour = std::fmod(R.env.hour + dt / 3600, 24); others(dt, dt); Aircraft &a = *ac; R.trails->step(dt, a, R.env, nullptr, false); waitT = jsMax(waitT - dt, 0); const bool lost = !seeing(); if (lost && foc) { foc = 0; seekT = 0; stray = true; if (wish < 1000) wish = 0; } if (!foc) fc.track = false;
  if ((cam != 4 || idle) && (!foc || stray) && (seekT -= dt) <= 0) { seekT = .5; const int id = watchPick(), w = wish; if (id && id != foc && (!foc || id == wish) && (id == wish || !wish || !waitT)) { watchGo(id); stray = w >= 1000 && id != w; wish = stray || id == w ? w : 0; idle = false; } }
  if (!foc && cam != 4) { fcEnter(); fcFrom = 1; cam = 4; idle = true; R.reset = true; toast("Niemand mehr zu sehen. Freie Kamera, bis wieder jemand fliegt", 4); }
  // the hidden plane goes along: with the one that is watched, or a little in front of the free camera
  if (seeing()) { const Aircraft &u = sub(); a.pos = u.pos; a.q = u.q; } else { a.pos = fc.p + V3{std::sin(fc.yaw) * 40, 0, -std::cos(fc.yaw) * 40}; a.q = Q::euler(fc.yaw, 0, 0); } a.prevPos = a.pos; a.prevQ = a.q; a.vel = {}; a.derive(); a.agl = a.pos.y - jsMax(W->height(a.pos.x, a.pos.z), 0);
}
bool Game::watchKey(const Event &e) { // true: done, or a key that only makes sense with a plane
  const std::string c = e.code; if (c == "KeyL") { listOn = !listOn; return true; } if (c == "Tab" && !(cam == 4 && foc)) { watchNext(e.shift ? -1 : 1); return true; } if (c == "KeyX") { if (cam == 4) fcPlane(); else look[0] = look[1] = zoom = 0; return true; } if (cam == 4 && isFck(c)) idle = false; if (cam == 4 && (isFck(c) || c == "Equal" || c == "Minus")) return false;
  if ((c == "Enter" || c == "NumpadEnter") && (e.shift || rw)) { toast(rw ? "Über der echten Welt gibt es noch keinen Tower" : "Einen Slot gibt es nur mit eigenem Flugzeug", 2.5); return true; } for (auto k : {"Enter", "NumpadEnter", "KeyC", "Digit0", "Digit1", "Digit2", "Digit3", "Digit4", "Tab", "KeyY", "KeyZ", "KeyN", "KeyU", "KeyT", "KeyJ"}) if (c == k) return false; return true;
}
