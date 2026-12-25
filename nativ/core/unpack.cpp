#include "unpack.h"
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <vector>
// The steps of tools/pack.js backwards. Both must calculate exactly alike: whole numbers only.
namespace { using u32 = uint32_t; constexpr int NC = 10, BITS = 18, N = NC + 2; int16_t st[4096], sq[4096]; inline u32 H(u32 a, u32 b) { return (a ^ (b + 0x9E3779B9u) * 0x2545F491u) * 0x9E3779B1u; } inline int squash(int x) { return sq[std::clamp(x, -2047, 2047) + 2048]; } }
void unpack(const unsigned char *in, unsigned char *src, size_t len) {
  static const int16_t T[33] = {1, 2, 4, 6, 10, 17, 27, 45, 74, 120, 194, 311, 488, 747, 1102, 1546, 2048, 2550, 2994, 3349, 3608, 3785, 3902, 3976, 4022, 4051, 4069, 4079, 4086, 4090, 4092, 4094, 4095};
  for (int i = 0; i < 4096; i++) { const int d = i - 2048, w = d & 127, k = (d >> 7) + 16; sq[i] = int16_t((T[k] * (128 - w) + T[std::min(k + 1, 32)] * w + 64) >> 7); } int pi = 0; for (int x = -2047; x <= 2047; x++) { const int v = sq[x + 2048]; for (int i = pi; i <= v; i++) st[i] = int16_t(x); pi = v + 1; } for (int i = pi; i < 4096; i++) st[i] = 2047; int RT[256]; for (int i = 0; i < 256; i++) RT[i] = 131072 / (2 * i + 3);
  struct Cell { uint16_t p = 32768; uint16_t n = 0; }; std::vector<Cell> P(size_t(NC) << BITS); std::vector<int> W(256 * N, int(65536 * .28)), last(1 << 18, -1); std::vector<uint16_t> mp(128, 32768), ap[2]; for (auto &a : ap) { a.resize(65536 * 33); for (int i = 0; i < 33; i++) a[size_t(i)] = uint16_t(squash((i - 16) * 128) * 16); for (size_t i = 33; i < a.size(); i++) a[i] = a[i - 33]; }
  u32 lo = 0, hi = ~0u, cd = 0; for (int i = 0; i < 4; i++) cd = cd << 8 | *in++; u32 h[NC], key = 0, word = 0; int x[N], mptr = -1, mlen = 0, above = -1, start = 0; u32 field = 0; Cell *id[NC]; auto at = [&](int i) -> u32 { return i >= 0 ? src[i] : 0; };
  for (int i = 0; i < int(len); i++) {
    const u32 c1 = at(i - 1), o2 = c1 | at(i - 2) << 8, o3 = o2 | at(i - 3) << 16, o4 = o3 | at(i - 4) << 24, a0_ = above >= 0 ? at(above) : 0, up = above >= 0 ? a0_ | (above + 1 < i ? at(above + 1) : 0) << 8 : 0;
    h[0] = 0; h[1] = H(c1, 1); h[2] = H(o2, 2); h[3] = H(o3, 3); h[4] = H(o4, 4); h[5] = H(H(o4, 5), at(i - 5) | at(i - 6) << 8); h[6] = H(H(word, 6), field); h[7] = H(H(key, 7), field * 256 + c1); h[8] = H(H(up, 8), c1); h[9] = H(H(word, 9), a0_ | field << 8); const u32 h77 = H(o2, 77); u32 c0 = 1;
    for (int b = 7; b >= 0; b--) {
      for (int k = 0; k < NC; k++) { Cell *c = id[k] = &P[(size_t(k) << BITS) + (((h[k] + c0 * 0x3D4D51CBu) * 0x9E3779B1u) >> (32 - BITS))]; x[k] = c->n ? st[c->p >> 4] : 0; }
      int mi = -1; x[NC] = 0; if (mlen > 0) { const u32 e = src[mptr] | 256u; if (e >> (b + 1) == c0) { mi = std::min(mlen, 63) * 2 + int(e >> b & 1); x[NC] = st[mp[size_t(mi)] >> 4]; } else mlen = 0; } x[NC + 1] = 256;
      int *w = &W[c0 * N]; int64_t dot = 0; for (int k = 0; k < N; k++) dot += int64_t(x[k]) * w[k]; const int s = int(std::clamp<int64_t>(dot >> 16, -2047, 2047)), pr = squash(s), a = (s + 2048) * 32, q = a >> 12, f = a & 4095; uint16_t *t0 = &ap[0][(c0 | c1 << 8) * 33 + u32(q)], *t1 = &ap[1][((h77 + c0) & 65535) * 33 + u32(q)]; const int p = std::clamp((2 * pr + int((int64_t(t0[0]) * (4096 - f) + int64_t(t0[1]) * f) >> 16) + int((int64_t(t1[0]) * (4096 - f) + int64_t(t1[1]) * f) >> 16) + 2) >> 2, 1, 4095);
      const u32 r = hi - lo, mid = lo + (r >> 12) * u32(p) + (((r & 4095) * u32(p)) >> 12); const int y = cd <= mid; if (y) hi = mid; else lo = mid + 1; while (!((lo ^ hi) & 0xff000000)) { lo <<= 8; hi = hi << 8 | 255; cd = cd << 8 | *in++; }
      const int er = ((y << 12) - pr) * 6, t = y ? 65535 : 0; for (int k = 0; k < N; k++) w[k] += (x[k] * er + 32768) >> 16; for (int k = 0; k < NC; k++) { Cell &c = *id[k]; c.p = uint16_t(c.p + int((int64_t(t - c.p) * RT[c.n]) >> 16)); if (c.n < 250) c.n++; } if (mi >= 0) { uint16_t &m = mp[size_t(mi)]; m = uint16_t(m + ((t - m) >> 6)); } for (uint16_t *z : {t0, t1}) { z += f > 2047; *z = uint16_t(*z + ((t - *z) >> 6)); } c0 = c0 << 1 | u32(y);
    }
    const u32 ch = src[i] = (unsigned char)c0; if (ch == 10) { above = start; start = i + 1; field = 0; key = word = 0; } else if (ch == 32) { field++; word = 0; if (above >= 0) { while (above < start && src[above] != 32 && src[above] != 10) above++; if (src[above] == 32) above++; } } else { word = H(word, ch); if (!field) key = H(key, ch); if (above >= 0 && src[above] != 32 && src[above] != 10) above++; }
    if (mlen > 0 && src[mptr] == ch) { mptr++; if (mlen < 65535) mlen++; } else mlen = 0; if (i >= 5) { const u32 g = H(H(ch | u32(src[i - 1]) << 8 | u32(src[i - 2]) << 16, 11), src[i - 3] | u32(src[i - 4]) << 8 | u32(src[i - 5]) << 16) >> 14; if (!mlen && last[g] >= 0) { mptr = last[g]; while (mlen < 40 && mptr - mlen > 0 && src[mptr - 1 - mlen] == src[i - mlen]) mlen++; } last[g] = i + 1; }
  }
}
