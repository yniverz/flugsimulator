// The planes of the computer on the multiplayer server: the same code as in the game (core/airtraffic.cpp), compiled to WebAssembly (make server -> ../server/traffic.wasm). ../server/traffic.js loads it into Node.
#include "../../core/wire.h"
#include "../../core/platform.h"
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#define OUT(n) extern "C" __attribute__((export_name(#n)))
void platLog(const char *m) { printf("%s\n", m); fflush(stdout); }
std::string checkGauges(const Plane &) { return {}; } // round gauges are only drawn in the game
extern "C" { void *__cxa_allocate_exception(size_t) { abort(); } void __cxa_throw(void *, void *, void *) { abort(); } } // there are no exceptions; the library only mentions them
namespace {
constexpr int CN = 512; int16_t grid[CN * CN]; uint8_t io[1 << 16];
struct Ground : World { // the real land in cells of 160 m with the highest point of each; the airports are exactly even
  Ground() : World(0) {}
  double height(double x, double z) const override { for (auto &a : AIRPORTS) { const double h = a.hdg * DEG, dx = x - a.x * 1000, dz = z - a.z * 1000; if (std::fabs(dx * std::sin(h) - dz * std::cos(h)) < a.hl * 1000 + 20 && std::fabs(dx * std::cos(h) + dz * std::sin(h)) < (a.hw > 20 ? 230 : 110)) return a.elev; } const int i = int(std::floor((x + W_HALF) / W_SIZE * CN)), j = int(std::floor((z + W_HALF) / W_SIZE * CN)); return i < 0 || j < 0 || i >= CN || j >= CN ? -20 : grid[size_t(j) * CN + size_t(i)]; }
};
struct Player { int id = 0; std::unique_ptr<Aircraft> a; Track t; Ask ask; int type = -1; };
struct Server { Ground W; AirTraffic air{W}; TrafficOut out; std::vector<Player> p; double cx = 0, cz = 0, ask = 0; std::string msg; }; Server *S;
}
OUT(memory_io) uint8_t *memory_io() { return io; } OUT(memory_grid) int16_t *memory_grid() { return grid; }
OUT(begin) void begin() { S = new Server; }
OUT(world) void world(double wind, double dir, double turb, int level, double seed) { Weather &w = S->W.weather; w.speed = wind; w.dir = dir; w.turb = turb; if (S->air.level != level || S->air.b.empty()) { S->air.start(level, seed); S->out.m.clear(); } }
OUT(player) void player(int id, int type, int n, double now) { // the state a player has sent, in io; the last byte is what is wanted from the tower
  Player *q = nullptr; for (auto &p : S->p) if (p.id == id) q = &p; if (!q) { S->p.emplace_back(); q = &S->p.back(); q->id = id; } type = std::clamp(type, 0, 2); if (q->type != type) { q->type = type; q->a = makeAircraft(builtin(type)); q->a->init(&S->W); q->a->hidden = true; } NState s; if (n < 56 || !s.get(io, size_t(n))) return; q->t.feed(s, now); if (n > 56) { const int k = io[56]; q->ask = {id, k & 3, std::min(k >> 2 & 3, NAIR - 1), k >> 4}; }
}
OUT(leave) void leave(int id) { std::erase_if(S->p, [&](const Player &p) { return p.id == id; }); }
OUT(hit) void hit(int id) { if (Bot *b = S->air.find(id)) S->air.lose(*b); }
OUT(step) void step(double dt, double now) { // seconds since the last call, time of the server in milliseconds
  std::vector<const Aircraft *> l; std::vector<Ask> asks; S->air.ids.clear(); for (auto &p : S->p) if (p.t.on && now - p.t.got < 5000) { p.t.fade(dt); p.t.step(*p.a, S->W, now, dt); if (p.a->hidden) continue; l.push_back(p.a.get()); S->air.ids.push_back(p.id); asks.push_back(p.ask); }
  S->air.step(dt, l); const V3 w = S->W.weather.mean(300); S->cx += w.x * dt * 1.6; S->cz += w.z * dt * 1.6; if ((S->ask -= dt) <= 0) { S->ask = .5; S->air.tower(asks); }
}
OUT(message) int message(double now) { S->out.put(S->msg, S->air, now, S->cx, S->cz); const size_t n = std::min(S->msg.size(), sizeof io); memcpy(io, S->msg.data(), n); return int(n); } // message A, in io
