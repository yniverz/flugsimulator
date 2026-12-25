#include "shaders.h"
#include "inflate.h"
#include <cstdint>
#include <cstring>
#include <vector>
static std::vector<unsigned char> raw; static std::vector<const char *> line;
static void unpack() {
  raw.resize(SH_RAW); if (inflateRaw(shData, SH_PACKED, raw.data(), SH_RAW) != SH_RAW) { raw.clear(); return; }
  const uint16_t *w = (const uint16_t *)raw.data(); int nl = w[0], ns = w[1], p = 2; for (int i = 0; i < ns; i++) p += 1 + w[p];
  const char *t = (const char *)(w + p); line.clear(); for (int i = 0; i <= nl; i++) { line.push_back(t); if (i < nl) t = strchr(t, '\n') + 1; }
}
std::string shaderText(int id) {
  if (raw.empty()) unpack(); if (raw.empty()) return {};
  const uint16_t *w = (const uint16_t *)raw.data(); int p = 2; uint16_t idx = 0; std::string s;
  for (int i = 0; i <= id; i++) { int n = w[p++]; for (int k = 0; k < n; k++) { idx += w[p++]; if (i == id) s.append(line[idx], line[idx + 1]); } }
  return s;
}
void shadersDone() { raw = {}; line = {}; }
