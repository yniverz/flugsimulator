#pragma once
// Multiplayer. Every computer flies its own plane and sends its state 15 times a second; the server (server/server.js) passes it on and flies the planes of the computer itself. Everything here is independent of the system, the connection itself is platNet*.
#include "wire.h"
#include "platform.h"
#include "flightplan.h"
#include <algorithm>
struct PeerPlan { std::string from, to, rwy; double cruise = 0; size_t leg = 1; std::vector<RoutePt> p; bool on() const { return p.size() > 1; } double left(const Aircraft &a) const { if (!on()) return 0; const size_t k = std::min(leg, p.size() - 1); return hyp(p[k].p.x - a.pos.x, p[k].p.y - a.pos.z) + p.back().run - p[k].run; } }; // what a player wants to fly
struct Peer { PeerPlan plan; int id = 0; std::string name, plane, pname, hash; bool jet = false; double size = 10; const Plane *pl = nullptr; bool real = false; std::unique_ptr<Aircraft> a; CockpitState cp; bool ll = false; Track tr; double sun = 1, sunT = 0, seeT = 0; bool see = true, apart = false, fresh = false /* has begun a flight that was not known when the own one began */; Ask ask; bool fire = false, fight = false; double fireT = 99; /* seconds since the last shot */ /* pulls the trigger; can be shot down */ double until = 0; /* the cameras stay at its crash until then */ bool hidden() const { return !tr.on || tr.s.gone || !a; } };
struct Shared { int wx = 1; double hour = 10, wind = 6, wdir = 100, turb = .15; int ai = 2; bool operator==(const Shared &) const = default; };
struct Net {
  enum St { Off, Wait, On } st = Off; std::string url, name, pass, own, err; int id = 0; std::vector<std::unique_ptr<Peer>> peers; Shared w; bool changed = false; double chT = 0;
  double offs = 0, best = 1e9; int syncs = 0; double syncT = 0, sendT = 0, upT = 0, retryT = 0, retry = 2, hourT = NIL; bool opened = false, wasOn = false, goneSent = false; Meter meter; std::map<int, Track> botT; struct Far { std::string call; NState s; }; std::map<int, Far> sky; /* planes of the computer as long as there is no world for them, for the list in the menu */ std::map<int, std::vector<V3>> routes; int clock = -1; double sun[3] = {}; /* 1: real time of the server, nobody can change it, and the sun of today (latitude, declination, noon); 0: free although the weather is real; -1: the server says nothing */ double atcT = 0, wxT = 0, wxX = NIL, wxZ = NIL; std::string planS; int planV = -1; double planT = 0, planW = 0; /* the plan as it was sent */
  std::string upHash, upText; size_t upAt = 0; bool upOn = false; struct Down { std::string d; size_t n = 0; }; std::map<std::string, Down> downs; std::map<std::string, const Plane *> known; double wall() const { return platNow() * 1000 + offs; }
  // The time of the picture. It goes on by what the own plane is moved, and what it is off from the clock of the server fades in slowly: at 250 m/s every millisecond that differs between two pictures lets the others jump by 25 cm
  double clk = 0; double now() const { return clk; } void tick(double dt) { clk += dt * 1000; const double e = wall() - clk; clk += std::fabs(e) > 100 /* the game stood still for a moment: at once */ ? e : e * (1 - std::exp(-dt / (syncs < 8 ? .2 : 1.5)) /* the first answers of the server are still rough */); } Peer *find(int i) const { for (auto &p : peers) if (p->id == i) return p.get(); return nullptr; }
};
std::string sha256(const std::string &s); std::string netUrl(std::string s); // completes an address as people type it
bool touching(const Aircraft &x, const Aircraft &y); // airtraffic.cpp
