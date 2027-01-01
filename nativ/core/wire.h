#pragma once
// The binary messages of multiplayer, used by the game and by the server (platform/server/traffic.cpp, compiled to server/traffic.wasm).
#include "airtraffic.h"
#include <cstring>
struct W_ { std::string &o; void u(uint64_t v, int n) { for (int i = 0; i < n; i++) o += char(v >> (8 * i)); } void i(double v, double k, int n) { const double m = n == 1 ? 127 : n == 2 ? 32767 : 2147483647.; u(uint64_t(int64_t(jsRound(clamp(v == v ? v * k : 0, -m, m)))), n); } void b(double v, double k) { u(uint64_t(jsRound(clamp(v == v ? v * k : 0, 0, 255))), 1); } };
struct R_ { const unsigned char *p, *e; bool ok = true; uint64_t u(int n) { if (e - p < n) { ok = false; return 0; } uint64_t v = 0; for (int i = 0; i < n; i++) v |= uint64_t(*p++) << (8 * i); return v; } double i(double k, int n) { const uint64_t v = u(n); return double(n == 1 ? int8_t(v) : n == 2 ? int16_t(v) : int32_t(v)) / k; } double b(double k) { return double(u(1)) / k; } double d() { const uint64_t v = u(8); double x; memcpy(&x, &v, 8); return x == x ? x : 0; } };
struct NState { // state of a plane as it is sent, 56 bytes
  uint32_t t = 0; V3 p, v, a, w; Quat q{0, 0, 0, 1}; double flap = 0, gear = 1, n1 = 20, rpm = 0, sb = 0, gsp = 0, rev = 0, ail = 0, ele = 0, rud = 0, steer = 0; int flaps = 0, smoke = 0; bool ground = false, engine = true, gone = false, down = true, ll = false, nav = true, beacon = true, strobe = true, smk = false, crashed = false;
  void put(std::string &o) const; bool get(const unsigned char *d, size_t n);
};
struct Meter { bool on = false; double t = 0; V3 v, a, w; Quat q; void read(const Aircraft &a, double now); }; // acceleration and rotation between two messages
struct Track { // where the plane of a message is now: carried on from its last state, corrections fade in smoothly
  NState s; bool on = false; V3 dp; Quat dq{0, 0, 0, 1}; double got = 0; void feed(const NState &n, double now); void step(Aircraft &a, World &W, double now, double dt) const; /* without the wheels: they come when the plane stands where it is drawn */ void wheels(Aircraft &a, const World &W, double dt) const; void fade(double dt); void place(double now, V3 &p, Quat &q, V3 &v) const;
};
void settle(Bot &b, double ground, double dt); // a plane of the computer near or on the ground that is seen here: touches down with its main wheels and sinks into its springs
NState stateOf(const Aircraft &a, const CockpitState &c, bool ll, const Meter &m, double now);
struct TrafficOut { std::map<int, Meter> m; int turn = 0; void put(std::string &o, const AirTraffic &air, double now, double cx, double cz); }; // message A: all planes of the computer; then in turn the way ahead of one of them, and the list of the tower
