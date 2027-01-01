#pragma once
// The map of the menu: pictures of the land for the graphics card and the way between metres and points of the window. The invented world is sketched once (mapgen.cpp), the real one comes from the overview and the tiles of the server, only those in view.
#include "gfx.h"
#include <map>
#include <string>
#include <vector>
struct RealWorld;
struct MapView {
  struct Pic { Tex t; double x0 = 0, z0 = 0, x1 = 0, z1 = 0; int lv = 0; double used = 0; }; struct At { double cx = 0, cz = 0, k = 0; }; // place in the middle, points for a metre
  double X = 0, Y = 0, W = 100, H = 100; At at; // where it lies in the window, in points
  void show(RealWorld *w); /* nullptr: the invented world. Every world keeps its own view */ void lost() { rw = nullptr; started = false; } // the world is gone
  bool update(double now); // brings at most one new picture, true if there is something new to see
  void draw(const std::function<void(const Pic &, double x0, double y0, double x1, double y1)> &f); // the pictures in view, coarse ones first
  double ground(double x, double z) const; // metres above the sea, coarse
  V2 toMap(double x, double y) const { return {at.cx + (x - X - W / 2) / at.k, at.cz + (y - Y - H / 2) / at.k}; } V2 toWin(double x, double z) const { return {X + W / 2 + (x - at.cx) * at.k, Y + H / 2 + (z - at.cz) * at.k}; } V2 toWin(const V2 &p) const { return toWin(p.x, p.y); }
  void fit(double x0, double z0, double x1, double z1, double edge = 60); void zoom(double f, double x, double y); void move(double dx, double dy); void go(double x, double z, double k = 0); bool ready() const { return at.k > 0; } bool loading() const { return waits; } V2 inside(double x, double z) const { return !at.k ? V2{x, z} : V2{clamp(x, lim[0], lim[2]), clamp(z, lim[1], lim[3])}; }
private:
  RealWorld *rw = nullptr; std::string id; bool started = false, waits = false, real = false; /* whose view `at` is */ At other; Pic base[2]; std::vector<float> h; int hn = 0; std::map<std::string, Pic> tiles; double lim[4] = {-40960, -40960, 40960, 40960}; void keep(); void paint(Pic &p, const Tex &height, const Tex &mat, double cell);
};
