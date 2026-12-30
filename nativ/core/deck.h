#pragma once
#include "models.h"
// The flight deck as it is seen from outside through its windows: what deck.cpp works out of the triangles of a plane, once, when somebody comes close to it for the first time.
struct DeckMesh {
  std::vector<float> in /* the cockpit in one piece, large bodies first */, shell /* hull around it */, pane /* the part of the hull that has windows */; std::vector<std::pair<float, int>> lod; // size of a body in metres, corners up to here have at least that size
  V3 mid, c[6], n[6]; double rad = 0, w = 0, a[6] = {}, z0 = 0, z1 = 0; /* ball around the cockpit; panes: middle, outwards, area: 0 to 2 right, 3 to 5 left (propeller plane: 2 windscreen, 5 rear window); width of a window; from where to where the inside of the hull is not to be seen */
  double sx = 1, back = 0; // width of the cockpit (1 except in the Cessna, whose cabin is wider than its hull); the wall behind the pilots
  size_t all = 0, moved = 0, gone = 0; double most = 0, deep = 0; // triangles before; corners that stuck out of the hull, triangles left out because of that, how far the furthest corner stuck out; largest distance between skin and glass at the edge of a window
};
struct Plane; bool buildDeck(const Plane &p, const std::map<std::string, Mat4> &pose /* where the parts are */, const std::map<std::string, std::vector<float>> &in, const std::map<std::string, std::vector<float>> &out, double small, DeckMesh &D);
