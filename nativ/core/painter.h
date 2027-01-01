#pragma once
// How everything of the interface is drawn: colours, text, buttons, sliders. Used by ui.cpp (flight) and menu.cpp (menu).
#include "ui.h"
static constexpr int TAB_WATCH = 5; // number of the page of the menu, not its place
static constexpr Col TX = rgb(0xeef2f4), MUT = rgb(0xa9b6bf), ACC = rgb(0xff9d2e), DARK = rgb(0x201000), LINE = rgba(255, 255, 255, .14), PANEL = rgba(13, 21, 29, .86), SOFT = rgb(0xcdd7dd), GLASSY = rgba(8, 14, 20, .46);
inline std::string I(double v) { return fmt("%d", int(jsRound(v))); } inline std::string D3(double v) { return fmt("%03d", int(jsRound(v))); }
// ---------------------------------------------------------------- painter: absolute window coordinates in points, CSS text placement
struct Painter {
  Ctx2D g; double s; std::vector<UiHit> &hits; const std::string &hover, &focus; bool shadow = false;
  void font(double sz, int wt, int face) { g.font(face, wt, sz); } double wid(const std::string &t, double sz, int wt = 400, int face = F_UI) { font(sz, wt, face); return g.measureText(t); }
  // text in a line box of height lh whose top is y; align uses x as left, centre or right edge
  void txt(const std::string &t, double x, double y, double lh, double sz, int wt, Col c, Align al = A_LEFT, int face = F_UI) { double a, d; platFontMetrics(face, wt, a, d); base(t, x, y + (lh - (a + d) * sz) / 2 + a * sz, sz, wt, c, al, face); }
  void base(const std::string &t, double x, double y, double sz, int wt, Col c, Align al = A_LEFT, int face = F_UI) { font(sz, wt, face); g.save(); g.s.al = al; g.s.base = B_ALPHA; g.fillStyle(c); g.s.boost = (c >> 16 & 255) > 90 ? .55f : 0; if (shadow) { g.s.shadow = rgba(0, 0, 0, .75); g.s.blur = 3 * s; g.s.offY = s; g.fillText(t, x, snap(y)); } else g.fastText(t, x, snap(y)); g.restore(); }
  double snap(double v) const { return jsRound(v * s) / s; }
  void box(double x, double y, double w, double h, double r, Col c) { g.fillStyle(c); g.beginPath(); if (r > 0) g.roundRect(x, y, w, h, r); else g.rect(x, y, w, h); g.fill(); }
  void frame(double x, double y, double w, double h, double r, Col c, double lw = 1) { g.strokeStyle(c); g.lineWidth(lw); g.beginPath(); g.roundRect(x + lw / 2, y + lw / 2, w - lw, h - lw, jsMax(r - lw / 2, 0)); g.stroke(); }
  bool hot(const std::string &id) const { return hover == id; } void hit(const std::string &id, double x, double y, double w, double h) { hits.push_back({id, x, y, w, h}); if (focus == id && !id.empty()) frame(x - 4, y - 4, w + 8, h + 8, 8, ACC, 2); }
  std::vector<std::string> wrap(const std::string &t, double sz, int wt, double mw) { std::vector<std::string> o; std::string l; size_t i = 0; while (i < t.size()) { size_t e = t.find(' ', i); if (e == std::string::npos) e = t.size(); const std::string w = t.substr(i, e - i), n = l.empty() ? w : l + " " + w; if (!l.empty() && wid(n, sz, wt) > mw + .01) { o.push_back(l); l = w; } else l = n; i = e + 1; } if (!l.empty()) o.push_back(l); return o; }
  void button(const std::string &id, double x, double y, double w, double h, const std::string &t, bool pri) { if (pri) box(x, y, w, h, 6, hot(id) ? rgb(0xffb25a) : ACC); else { if (hot(id)) box(x, y, w, h, 6, rgba(255, 255, 255, .08)); frame(x, y, w, h, 6, LINE); } txt(t, x + w / 2, y + (h - 21.75) / 2, 21.75, 15, pri ? 600 : 400, pri ? DARK : TX, A_CENTER); hit(id, x, y, w, h); }
  double bw(const std::string &t, bool pri) { return pri ? wid(t, 15, 600) + 44 : wid(t, 15) + 38; }
  void slider(const std::string &id, double x, double cy, double w, double k) { const double tx = x + 8 + (w - 16) * clamp(k, 0, 1); hit(id, x, cy - 8, w, 16); box(x, cy - 4, w, 8, 4, rgb(0x858585)); box(x + .8, cy - 3.2, w - 1.6, 6.4, 3.2, rgb(0x3b3b3b)); g.save(); g.beginPath(); g.rect(x, cy - 5, tx - x, 10); g.clip(); box(x, cy - 4, w, 8, 4, ACC); g.restore(); g.fillStyle(hot(id) ? rgb(0xffb25a) : ACC); g.beginPath(); g.arc(tx, cy, 8, 0, 2 * PI); g.fill(); }
};
// signs of the maps and small helpers, menu.cpp
static constexpr Col RT = rgb(0xc2188f), RTD = rgb(0x7d0d5c), INK = rgb(0x22303a); // route, its edge, letters on the land
void clipped(Painter &p, double x, double y, double w, double h, const std::function<void()> &f); void halo(Painter &p, const std::string &t, double x, double y, double sz, int wt, Col c, Align al = A_LEFT, Col edge = rgba(255, 255, 255, .85)); void planeMark(Painter &p, double x, double y, double hdg, Col c, Col edge = rgb(0x5a2f00), double z = 1); void aidMark(Painter &p, const NavAid &a, double x, double y, Col c); std::string apLine(const ApInfo &a);
double seg(Painter &p, const std::string &id, double x, double y, double w, const std::vector<std::string> &t, int on, int perRow); // joined buttons in rows; returns the height
