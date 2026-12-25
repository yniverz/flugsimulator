#pragma once
// Own software 2D canvas with the browser's method names. Text comes from glyph outlines supplied by the platform.
#include "math.h"
#include <map>
#include <memory>
#include <string>
#include <vector>
using Col = uint32_t; // 0xRRGGBBAA
constexpr Col rgb(uint32_t c) { return c << 8 | 255; }
constexpr Col rgba(int r, int g, int b, double a) { return uint32_t(r) << 24 | uint32_t(g) << 16 | uint32_t(b) << 8 | uint32_t(a * 255 + .5); }
struct Canvas { int w = 0, h = 0; std::vector<uint8_t> px; /* RGBA, premultiplied */ Canvas() {} Canvas(int W, int H) { resize(W, H); } void resize(int W, int H) { w = W; h = H; px.assign(size_t(W) * H * 4, 0); } };
struct Grad { bool radial = false; double x0 = 0, y0 = 0, r0 = 0, x1 = 0, y1 = 0, r1 = 0; struct Stop { double t; Col c; }; std::vector<Stop> s; Grad &stop(double t, Col c) { s.push_back({t, c}); return *this; } };
inline Grad linGrad(double x0, double y0, double x1, double y1) { Grad g; g.x0 = x0; g.y0 = y0; g.x1 = x1; g.y1 = y1; return g; } inline Grad radGrad(double x0, double y0, double r0, double x1, double y1, double r1) { Grad g{true, x0, y0, r0, x1, y1, r1, {}}; return g; }
enum Face { F_HELV, F_UI, F_NUM }; enum Align { A_CENTER, A_LEFT, A_RIGHT }; enum Base { B_MIDDLE, B_ALPHA };
struct Glyph { double adv = 0; std::vector<std::vector<V2>> c; }; // contours as polylines, em units, y up
bool platGlyph(int face, int weight, uint32_t cp, Glyph &g); void platFontMetrics(int face, int weight, double &asc, double &desc);
struct ClipMask { int x0, y0, x1, y1; std::vector<uint8_t> a; };
struct Ctx2D {
  Canvas *c; struct State { double m[6] = {1, 0, 0, 1, 0, 0}; Col fill = 255, stroke = 255; std::shared_ptr<Grad> gfill; double lw = 1, alpha = 1; bool round = false; std::vector<double> dash; int face = F_HELV, weight = 400; double size = 10; Align al = A_LEFT; Base base = B_ALPHA; Col shadow = 0; double blur = 0, offY = 0; bool smoothing = true; float boost = 0; int cx0 = 0, cy0 = 0, cx1 = 0, cy1 = 0; std::shared_ptr<ClipMask> mask; } s;
  /* boost: light text on dark ground a little stronger, as browsers do */ explicit Ctx2D(Canvas &cv) : c(&cv) { s.cx1 = cv.w; s.cy1 = cv.h; }
  void save() { st.push_back(s); } void restore() { if (!st.empty()) { s = std::move(st.back()); st.pop_back(); } } void translate(double x, double y); void rotate(double a); void scale(double x, double y);
  void fillStyle(Col k) { s.fill = k; s.gfill = nullptr; } void fillStyle(const Grad &g) { s.gfill = std::make_shared<Grad>(g); } void strokeStyle(Col k) { s.stroke = k; } void lineWidth(double w) { s.lw = w; } void roundCaps(bool r) { s.round = r; } void setLineDash(std::vector<double> d) { s.dash = std::move(d); } void font(int face, int weight, double size) { s.face = face; s.weight = weight; s.size = size; }
  void beginPath() { p.clear(); } void moveTo(double x, double y); void lineTo(double x, double y); void quadraticCurveTo(double cx, double cy, double x, double y); void arc(double x, double y, double r, double a0, double a1); void ellipse(double x, double y, double rx, double ry, double a0, double a1); void rect(double x, double y, double w, double h); void roundRect(double x, double y, double w, double h, double r); void closePath();
  void fill(); void stroke(); void clip(); void fillRect(double x, double y, double w, double h); void strokeRect(double x, double y, double w, double h); void clearRect(int x, int y, int w, int h);
  void fillText(const std::string &t, double x, double y, double maxW = 0); void fastText(const std::string &t, double x, double y); /* upright text from stored letters, quarter-pixel steps */ void strokeText(const std::string &t, double x, double y); double measureText(const std::string &t) const;
  void drawImage(const Canvas &im, double dx, double dy) { drawImage(im, 0, 0, im.w, im.h, dx, dy, im.w, im.h); } void drawImage(const Canvas &im, double dx, double dy, double dw, double dh) { drawImage(im, 0, 0, im.w, im.h, dx, dy, dw, dh); } void drawImage(const Canvas &im, double sx, double sy, double sw, double sh, double dx, double dy, double dw, double dh);
  void shadowRect(double x, double y, double w, double h); // fillRect with a soft shadow, exact for rectangles
private:
  struct Sub { std::vector<V2> v; bool closed = false; }; std::vector<Sub> p; std::vector<State> st; V2 T(double x, double y) const { return {s.m[0] * x + s.m[2] * y + s.m[4], s.m[1] * x + s.m[3] * y + s.m[5]}; } double sc() const { return std::sqrt(std::fabs(s.m[0] * s.m[3] - s.m[1] * s.m[2])); } bool axis() const { return s.m[1] == 0 && s.m[2] == 0; } std::vector<Sub> textPath(const std::string &t, double x, double y, double maxW) const;
};
const Glyph &glyph(int face, int weight, uint32_t cp); uint32_t utf8(const char *&p); int utf8len(const std::string &s);
