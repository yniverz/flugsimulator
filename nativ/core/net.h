#pragma once
// Multiplayer. Every computer flies its own plane and sends its state 15 times a second; the server (server/server.js) passes it on. Everything here is independent of the system, the connection itself is platNet*.
#include "airtraffic.h"
#include "platform.h"
struct NState { // state of a plane as it is sent, 56 bytes
  uint32_t t = 0; V3 p, v, a, w; Quat q{0, 0, 0, 1}; double flap = 0, gear = 1, n1 = 20, rpm = 0, sb = 0, gsp = 0, rev = 0, ail = 0, ele = 0, rud = 0, steer = 0; int flaps = 0, smoke = 0; bool ground = false, engine = true, gone = false, down = true, ll = false, nav = true, beacon = true, strobe = true, smk = false, crashed = false;
  void put(std::string &o) const; bool get(const unsigned char *d, size_t n);
};
struct Meter { bool on = false; double t = 0; V3 v, a, w; Quat q; void read(const Aircraft &a, double now); }; // acceleration and rotation between two messages
struct Track { // where the plane of a message is now: carried on from its last state, corrections fade in smoothly
  NState s; bool on = false; V3 dp; Quat dq{0, 0, 0, 1}; double got = 0; void feed(const NState &n, double now); void step(Aircraft &a, World &W, double now, double dt) const; void fade(double dt); void place(double now, V3 &p, Quat &q, V3 &v) const;
};
struct Peer { int id = 0; std::string name, plane, pname, hash; bool jet = false; double size = 10; const Plane *pl = nullptr; bool real = false; std::unique_ptr<Aircraft> a; CockpitState cp; bool ll = false; Track tr; double sun = 1, sunT = 0, seeT = 0; bool see = true, apart = false; Ask ask; double until = 0; /* the cameras stay at its crash until then */ bool hidden() const { return !tr.on || tr.s.gone || !a; } };
struct Shared { int wx = 1; double hour = 10, wind = 6, wdir = 100, turb = .15; int ai = 2; bool operator==(const Shared &) const = default; };
struct Net {
  enum St { Off, Wait, On } st = Off; std::string url, name, pass, own, err; int id = 0, host = 0; std::vector<std::unique_ptr<Peer>> peers; Shared w; bool changed = false; double chT = 0;
  double offs = 0, best = 1e9; int syncs = 0; double syncT = 0, sendT = 0, aiT = 0, upT = 0, retryT = 0, retry = 2, hourT = NIL; bool opened = false, wasOn = false, goneSent = false; Meter meter; std::map<int, Meter> botM; std::map<int, Track> botT; std::map<int, std::vector<V3>> routes; int turn = 0; double atcT = 0;
  std::string upHash, upText; size_t upAt = 0; bool upOn = false; struct Down { std::string d; size_t n = 0; }; std::map<std::string, Down> downs; std::map<std::string, const Plane *> known; double now() const { return platNow() * 1000 + offs; } Peer *find(int i) const { for (auto &p : peers) if (p->id == i) return p.get(); return nullptr; } bool isHost() const { return st == On && host == id; }
};
std::string sha256(const std::string &s); std::string netUrl(std::string s); // completes an address as people type it
bool touching(const Aircraft &x, const Aircraft &y); // airtraffic.cpp
