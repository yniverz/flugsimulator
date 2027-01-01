#include "game.h"
#include "wire.h"
#include <algorithm>
// The guns in the game: trigger and safety, who can be hit, what a hit does, and the shots of other players. The guns themselves are in guns.cpp
static std::string roundsText(const Aircraft &a) { return std::to_string(a.gun.total) + " Schuss"; }
void Game::gunStart() { if (!guns || &guns->W != W) guns = std::make_unique<GunFire>(*W); guns->clear(); guns->most = R.qi ? 2200 : 1100; GunFire::load(*ac); gs = {}; gunKey = false; lean = loadT = 0; owed.clear(); if (air) for (auto &b : air->b) b->a->gun = {}, b->shot = false; }
void Game::trigger(bool shift) {
  Aircraft &a = *ac; if (!a.pl->guns || state != Fly || watch) return; const std::string &n = a.pl->guns.type[size_t(a.pl->guns.barrel[0].type)].name; if (shift) { gunKey = false; a.gun.armed = !a.gun.armed; snd.chime("click"); toast(a.gun.armed ? n + " scharf, " + roundsText(a) + (a.onGround ? ". Feuern geht erst in der Luft mit eingefahrenem Fahrwerk" : ". Leertaste feuert") : n + " gesichert", 2.5); return; }
  if (a.onGround) return; /* the key brakes there */ gunKey = false; if (const char *w = GunFire::lock(a)) return toast(w, 2.5); if (!a.gun.total) { snd.chime("click"); return toast("Munition verschossen. Nachgeladen wird am Boden mit gesetzter Parkbremse", 3); } gunKey = true;
}
std::vector<GunTarget> Game::gunTargets() { std::vector<GunTarget> o; if (!watch && !ac->hidden) o.push_back({0, ac.get()}); if (air) for (auto &b : air->b) if (!b->hidden() && !b->shot) o.push_back({b->id, b->a.get()}); for (auto &p : net.peers) if (!p->hidden()) o.push_back({1000 + p->id, p->a.get()}); return o; }
void Game::gunTick(double dt, bool own) { // once per picture, after everybody has moved
  if (!guns || dt <= 0) return; Aircraft &a = *ac; guns->onHit = [this](int id, double kJ, const V3 &at, const Shell &s) { gunHit(id, kJ, at, s); };
  if (air) for (auto &b : air->b) if (b->shot) { b->shotT += dt; if (b->ph == Bot::Away || (b->ph != Bot::Lost && b->shotT > 8)) { b->shot = false; b->a->gun = {}; } else b->a->hidden = true; } // the falling plane of the traffic is not drawn, its wreck is
  for (auto &p : net.peers) p->fireT = p->fire ? 0 : p->fireT + dt; if (online() && air) for (auto &b : air->b) { if (b->ph != Bot::Lost) b->fell = false; else if (!b->fell && !b->shot && !b->a->hidden) { b->fell = true; for (auto &p : net.peers) if (p->a && p->fireT < 4 && V::len(p->a->pos - b->a->pos) < 5000) { breakUp(*b); break; } } } // shot down by another player
  for (auto &p : net.peers) if (p->a && !p->hidden() && p->a->pl->guns) { GunState &g = p->a->gun; const auto &B = p->a->pl->guns.barrel; for (size_t i = 0; i < B.size(); i++) g.left[i] = std::max(B[i].rounds, 1000); g.total = 1000; guns->run(*p->a, dt, 1000 + p->id, p->fire, false, p->tracers); } const auto T = gunTargets(); guns->step(dt, T); for (auto &t : T) if (t.a->gun.hurt > 0) guns->hurtSmoke(*t.a, dt);
  if (!own || !a.pl->guns) return; guns->sight(gs, a, T, dt); lean += ((a.gun.armed && !a.onGround && a.gearPos < .02) - lean) * (1 - std::exp(-dt / .22));
  if (a.onGround && a.gs < .5 && a.ctl.park && (a.gun.total < a.pl->guns.rounds() || a.gun.hurt > 0)) { if ((loadT += dt) > 6) { const bool m = a.gun.armed; GunFire::load(a); a.gun.armed = m; loadT = 0; toast("Munition aufgefüllt, " + roundsText(a), 3); } } else loadT = 0; if (gunKey && !a.gun.total) gunKey = false;
}
void Game::gunHit(int id, double kJ, const V3 &at, const Shell &) {
  if (id >= 1000) { if (Peer *p = net.find(id - 1000); p && opt.fight && p->fight) owed[p->id] += kJ; return; } /* what it does to them is worked out by the one who flies the plane, and only when both have agreed */ Bot *b = air ? air->find(id) : nullptr; if (!b) return; GunState &g = b->a->gun; g.hurt += kJ / GunFire::tough(*b->a); g.hurtP = at; if (g.hurt >= 1) shotDown(*b);
}
void Game::shotDown(Bot &b) {
  if (b.shot) return; if (online()) netHit(b.id); breakUp(b); if (!online()) air->lose(b); toast(b.name() + " abgeschossen", 4);
}
void Game::breakUp(Bot &b) { // it flies on as a wreck
  Aircraft &a = *b.a; a.impact = {"Strukturversagen", a.pos, a.q, a.vel, a.om}; if (wrecks.size() >= 6) wrecks.erase(wrecks.begin()); wrecks.push_back(std::make_unique<Wreck>(a, *W, R)); wrecks.back()->P.max = 600; b.shot = true; b.shotT = 0; a.hidden = true;
}
void Game::gunnedBy(int id, double kJ) { // told by the player who fired
  Peer *p = net.find(id); Aircraft &a = *ac; if (!p || !opt.fight || !p->fight || !p->a || watch || a.hidden || !a.crashed.empty() || (state != Fly && state != Pause) || V::len(p->a->pos - a.pos) > 6000) return; GunState &g = a.gun; const bool first = g.hurt <= 0; g.hurt += kJ / GunFire::tough(a); if (first) g.hurtP = {0, 0, a.pl->look.size * .15}; if (g.hurt >= 1) a.crash("Abgeschossen von " + p->name + ". Strukturversagen."); else toast("Treffer von " + p->name + ", Schaden " + std::to_string(int(g.hurt * 100)) + " %", 2);
}
void Game::gunNet(double dt) { if ((owedT -= dt) > 0) return; owedT = .1; for (auto &[id, kJ] : owed) if (kJ >= 12) { const int n = std::clamp(int(jsRound(kJ / 25)), 1, 240); std::string o = "K"; W_ w{o}; w.u(uint64_t(15 + n), 1); w.u(uint64_t(id), 2); platNetSend(o); } owed.clear(); }
void Game::gunShake(Mat3 &R, double k) const { // every shot is a blow against the airframe and the seat
  const GunState &g = ac->gun; if (!ac->pl->guns || g.since > .16) return; double J = 0; for (auto &b : ac->pl->guns.barrel) J = jsMax(J, ac->pl->guns.type[size_t(b.type)].kick()); const double s = .0011 * k * clamp(J / 300, .2, 2.5) * std::sqrt(clamp(9000 / ac->mass(), .3, 3)) * std::exp(-g.since / .05); const Mat3 m = Q::mat(Q::norm({rnd(s), rnd(s * .5), rnd(s * .7), 1})), A = R; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) R[i * 3 + j] = A[i * 3] * m[j] + A[i * 3 + 1] * m[3 + j] + A[i * 3 + 2] * m[6 + j];
}
