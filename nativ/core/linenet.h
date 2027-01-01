#pragma once
#include "realworld.h"
// Roads, railways, taxiways and the edges of paved areas of one tile as exact shapes for the graphics card. The ground looks up its cell of 10 m and measures the distance to every shape in it, so edges and
// markings are sharp at any distance, curves are round and dashes follow the road. A picture painted from above cannot do that: half a metre per point is wider than every line on a road.
// Layout, four numbers per texel, LNW texels per row: LNC x LNC cells (first entry | entries << 20 | aprons and car parks at the cell's own point << 28, two bits each), then the entries (number of the piece, bit 31: another way begins, bit 30: edge of an area),
// then the pieces, two texels each: x0 z0 x1 z1 | half width, class (+ 256: one way), metres from the start of the way, a number between 0 and 1 for the looks of the way.
constexpr int LNW = 1024, LNC = 512; constexpr double LNS = 10; // cells of 10 m
enum { L_APRON = 20, L_PARK = 21, L_HOLD = 22 }; // classes beyond those of server/map/vector.py: edges of areas, holding positions in front of a runway
constexpr float LN_RX = .371f, LN_RZ = .437f; // the cell's own point, as a share of its size: no straight line in the data hits it exactly
struct LineNet { // made in steps, so that no picture has to wait for it
  struct P { double x, z; }; struct Chain { std::vector<P> p; double hw; int cls, rank; float look; bool one = false; }; struct Piece { P a, b; size_t c; double run; int id; };
  int x = 1 << 30, z = 0, at = 0, rows = 0, base = 0; /* base: texel of the first piece; rows 0: does not fit */ std::vector<uint32_t> d; bool step(const RealWorld &W, const VecTile *t, int most);
private:
  std::vector<Chain> C; std::vector<Piece> L; std::vector<uint32_t> cnt; std::vector<uint8_t> in; void areas(const RealWorld &W, const VecTile &t);
};
void areaEdges(VecTile &t); // fills t.edge
