#include "inflate.h"
#include <cstdint>
namespace {
struct Bits {
  const unsigned char *p, *e; uint32_t b = 0; int n = 0; bool bad = false;
  int get(int k) { while (n < k) { if (p == e) { bad = true; return 0; } b |= uint32_t(*p++) << n; n += 8; } int r = b & ((1u << k) - 1); b >>= k; n -= k; return r; }
};
struct Huff {
  uint16_t cnt[16], sym[288];
  void build(const uint8_t *l, int n) { for (auto &c : cnt) c = 0; for (int i = 0; i < n; i++) cnt[l[i]]++; cnt[0] = 0; uint16_t o[16]; o[1] = 0; for (int i = 1; i < 15; i++) o[i + 1] = o[i] + cnt[i]; for (int i = 0; i < n; i++) if (l[i]) sym[o[l[i]]++] = i; }
  int dec(Bits &b) const { int code = 0, first = 0, idx = 0; for (int l = 1; l < 16; l++) { code |= b.get(1); int c = cnt[l]; if (code - c < first) return sym[idx + code - first]; idx += c; first = (first + c) << 1; code <<= 1; if (b.bad) return -1; } return -1; }
};
}
size_t inflateRaw(const unsigned char *in, size_t n, unsigned char *out, size_t cap) {
  static const uint16_t LB[] = {3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258}, DB[] = {1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577};
  static const uint8_t LX[] = {0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0}, DX[] = {0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13}, ORD[] = {16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15};
  Bits b{in, in + n}; size_t o = 0; int last;
  do {
    last = b.get(1); int type = b.get(2); if (b.bad) return 0;
    if (type == 0) { b.b = 0; b.n = 0; if (b.e - b.p < 4) return 0; size_t len = b.p[0] | b.p[1] << 8; b.p += 4; if (size_t(b.e - b.p) < len || o + len > cap) return 0; while (len--) out[o++] = *b.p++; continue; }
    if (type == 3) return 0;
    uint8_t l[320]; Huff hl, hd;
    if (type == 1) { int i = 0; for (; i < 144; i++) l[i] = 8; for (; i < 256; i++) l[i] = 9; for (; i < 280; i++) l[i] = 7; for (; i < 288; i++) l[i] = 8; hl.build(l, 288); for (i = 0; i < 30; i++) l[i] = 5; hd.build(l, 30); }
    else {
      int nl = b.get(5) + 257, nd = b.get(5) + 1, nc = b.get(4) + 4; if (nl > 286 || nd > 30) return 0; for (int i = 0; i < 19; i++) l[ORD[i]] = i < nc ? b.get(3) : 0; Huff hc; hc.build(l, 19);
      for (int i = 0; i < nl + nd;) { int s = hc.dec(b); if (s < 0) return 0; if (s < 16) l[i++] = s; else { int v = 0, r; if (s == 16) { if (!i) return 0; v = l[i - 1]; r = 3 + b.get(2); } else r = s == 17 ? 3 + b.get(3) : 11 + b.get(7); if (i + r > nl + nd) return 0; while (r--) l[i++] = v; } }
      hl.build(l, nl); hd.build(l + nl, nd);
    }
    for (;;) { int s = hl.dec(b); if (s < 0 || b.bad) return 0; if (s < 256) { if (o >= cap) return 0; out[o++] = s; } else if (s == 256) break; else { s -= 257; if (s > 28) return 0; size_t len = LB[s] + b.get(LX[s]); int d = hd.dec(b); if (d < 0 || d > 29) return 0; size_t dist = DB[d] + b.get(DX[d]); if (dist > o || o + len > cap) return 0; while (len--) { out[o] = out[o - dist]; o++; } } }
  } while (!last);
  return o;
}
