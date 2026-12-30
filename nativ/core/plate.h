#pragma once
#include "canvas.h"
#include "models.h"
// Airbus style stroke font, s: cap height in pixels
void stext(Ctx2D &g, const std::string &s, double x, double y, double h, Col c, Align al = A_CENTER, double w = .13);
inline Col screwLight = rgb(0xa9b8c1), screwDark = rgb(0x4a5a66); // heads of the screws, set by "screwcolour"
struct LampCell { int x, y; }; extern std::map<std::string, LampCell> LAMPS; // cells of 64 x 32 in the dynamic texture
struct Plate { // panel: painted graphics plus relief; coordinates in millimetres from the top left
  V3 o, u, d, n; double w = 0, h = 0, ax = 0, ay = 0, s = 1, k = 1; bool own = false; Ctx2D *g = nullptr; void init(const V3 &eye) { n = V::norm(V::cross(d, u)); if (V::dot(eye - o, n) < 0) n = n * -1; }
  V3 at(double x, double y, double z = 0) const { return V::mad(V::mad(o, u, x / 1000), d, y / 1000) + n * (z / 1000); } V2 uv(double x, double y) const { return own ? V2{x * 1.969 / 2048, y * 1.969 / 1024} : V2{(ax + x * s) / 4096, (ay + y * s) / 4096}; } V2 px(double x, double y) const { return {(ax + x * s) * k, (ay + y * s) * k}; } double q() const { return s * k; }
  using UV = V2 (*)(double, double, const double *); void face(MB &mb, double x, double y, double w, double h, double z, int m = 42, UV f = nullptr, const double *fa = nullptr) const; void block(MB &mb, double x, double y, double w, double h, double z0, double z1, int m, int top) const; void fill(double x, double y, double w, double h, Col c) const; void paint(double ph, Col c, bool edge) const; void t(const std::string &s, double x, double y, double h, Col c, Align al = A_CENTER, double w = .165) const; void ln(Col c, double w, const double *p, int n) const; void box(double x, double y, double w, double h, Col c, double lw) const; void circ(double x, double y, double r, Col f, Col st, double lw = .4) const; void arc(double x, double y, double r, double a0, double a1, Col c, double lw) const; void screw(double x, double y, double r) const; void shade(double x, double y, double w, double h, double b = 2.2) const;
  struct Pb { double x, y, w, h, z; std::string a, b, l, lamp; double ts, ls; Col ac, bc, rim, face; bool fr; }; void pb(MB &mb, const Pb &p) const; void lamp(MB &mb, const std::string &id, double x, double y, double w, double h, double z) const; void screen(MB &mb, double x, double y, double w, double h, double u0, double v0, double u1, double v1, double z) const; void cyl(MB &mb, double x, double y, double r0, double r1, double z0, double z1, int m, int seg, bool cap, double x1, double y1) const;
  void knob(MB &mb, double x, double y, double r, double z, double a, int m, int fl, double W, double L, int mark) const; void tog(MB &base, MB &mb, double x, double y, double pos, double L, double r, double wide, bool stick) const;
};
