#include "bakecache.h"
#include "platform.h"
#include "update.h"
#include <cstring>
static uint64_t sum(const std::string &s) { uint64_t h = 0xcbf29ce484222325ull; for (unsigned char c : s) h = (h ^ c) * 0x100000001b3ull; return h; }
BakeFile bakeFile(const Plane &p, const char *kind, int quality, bool full) {
  if (WEB) return {}; char k[80]; snprintf(k, sizeof k, "%016llx %d %d %d", (unsigned long long)sum(p.text), Update::own(), quality, int(full)); std::string n; for (char c : p.id) if (n.size() < 40) n += (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') ? c : '_'; return {"Berechnet/" + n + "-" + kind, k};
}
bool bakeLoad(const BakeFile &f, std::string &data) { // key, checksum, contents
  if (f.name.empty()) return false; const std::string s = platLoad(f.name.c_str()); const size_t h = f.key.size() + 1; if (s.size() < h + 8 || s.compare(0, f.key.size(), f.key) || s[h - 1] != '\n') return false; uint64_t c; memcpy(&c, &s[h], 8); data = s.substr(h + 8); return sum(data) == c;
}
void bakeSave(const BakeFile &f, const std::string &data) { if (f.name.empty()) return; const uint64_t c = sum(data); std::string s = f.key + "\n"; s.append(reinterpret_cast<const char *>(&c), 8); platSave(f.name.c_str(), s + data); }
uint16_t halfOf(float v) { uint32_t b; memcpy(&b, &v, 4); const uint32_t s = b >> 16 & 0x8000; const float a = v < 0 ? -v : v; if (!(a >= 6.1035e-5f)) return uint16_t(s | uint32_t(a * 16777216.f + .5f)); if (a >= 65504) return uint16_t(s | 0x7bff); b = (b & 0x7fffffff) + 0x1000; return uint16_t(s | ((b >> 13) - (112 << 10))); }
float floatOf(uint16_t h) { const uint32_t e = h >> 10 & 31, m = h & 1023; const float a = e ? 0.f : float(m) / 16777216.f; float r = a; if (e) { const uint32_t b = (e + 112) << 23 | m << 13; memcpy(&r, &b, 4); } return h & 0x8000 ? -r : r; }
