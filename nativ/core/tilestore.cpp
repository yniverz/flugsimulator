#include "tilestore.h"
#include "platform.h"
#include <cstdlib>
TileStore tileStore; static const char *const LIST = "Karte/liste.txt"; static std::string nameOf(const std::string &k) { return "Karte/" + k; }
void TileStore::load() { // one line per file, the one used last comes first
  if (read) return; read = true; const std::string s = platLoad(LIST); for (size_t i = 0; i < s.size();) { size_t e = s.find('\n', i); if (e == std::string::npos) e = s.size(); const size_t b = s.find(' ', i); if (b != std::string::npos && b < e) { const std::string k = s.substr(i, b - i); const size_t n = size_t(strtoull(s.c_str() + b, nullptr, 10)); if (!k.empty() && k.find_first_not_of("0123456789abcdefghijklmnopqrstuvwxyz_-") == std::string::npos && !f.count(k) && n && n < 64u << 20) { order.push_back(k); f[k] = {n, --order.end()}; used += n; } } i = e + 1; }
}
void TileStore::save() { if (!changed) return; changed = false; std::string s; for (auto &k : order) s += k + " " + std::to_string(f[k].n) + "\n"; platSave(LIST, s); }
void TileStore::drop(const std::string &k) { auto i = f.find(k); if (i == f.end()) return; used -= i->second.n; order.erase(i->second.at); f.erase(i); platDelete(nameOf(k).c_str()); changed = true; }
void TileStore::clear() { load(); while (!order.empty()) drop(std::string(order.back())); save(); }
void TileStore::set(size_t n) { limit = n; load(); if (!n) return clear(); while (used > limit && !order.empty()) drop(std::string(order.back())); save(); }
bool TileStore::get(const std::string &k, std::string &d) { if (!limit) return false; load(); auto i = f.find(k); if (i == f.end()) return false; d = platLoad(nameOf(k).c_str()); if (d.size() != i->second.n) { drop(k); return false; } order.splice(order.begin(), order, i->second.at); changed = true; return true; }
void TileStore::put(const std::string &k, const std::string &d) { if (!limit || d.empty() || d.size() > limit) return; load(); drop(k); while (used + d.size() > limit && !order.empty()) drop(std::string(order.back())); platSave(nameOf(k).c_str(), d); order.push_front(k); f[k] = {d.size(), order.begin()}; used += d.size(); changed = true; }
