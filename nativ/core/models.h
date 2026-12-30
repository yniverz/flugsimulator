#pragma once
// Port of aircraft.js, a320model.js and the tree meshes of flora.js.
#include "canvas.h"
#include "physics.h"
#include <array>
#include <map>
using Ring = std::vector<V3>;
struct LoftOpt { bool cap0 = false, cap1 = false, closed = true; double crease = 0.45; };
inline bool fewSides = false; // set by the renderer: knobs and cushions of the cockpits with half as many sides. Only bodies that are closed by themselves, so no gap can open
inline bool skinOut = false; // set by the renderer: normals of the outer skins point outwards and are marked with u = -9 (the original has them either way round, the self test compares that)
struct MB { // mesh builder: position, normal, uv, material = 9 floats per vertex
  std::vector<float> v;
  void vtx(const V3 &p, const V3 &n, double u, double w, double m) { float f[9] = {float(p.x), float(p.y), float(p.z), float(n.x), float(n.y), float(n.z), float(u), float(w), float(m)}; v.insert(v.end(), f, f + 9); }
  MB &tri(const V3 &a, const V3 &b, const V3 &c, double m); MB &tri3(const V3 *p, const V3 *n, double m, const V2 *uv = nullptr);
  MB &quad(const V3 &a, const V3 &b, const V3 &c, const V3 &d, double m, const V2 *uv = nullptr);
  MB &loft(const std::vector<Ring> &rings, double m, const LoftOpt &o = {});
  MB &tube(const std::vector<V3> &pts, const std::vector<double> &rad, double m, int seg = 8, double asp = 1, bool caps = true);
  MB &tube(const std::vector<V3> &pts, double rad, double m, int seg = 8, double asp = 1, bool caps = true) { return tube(pts, std::vector<double>(pts.size(), rad), m, seg, asp, caps); }
  MB &box(const V3 &c, const V3 &s, double m, const Quat *rot = nullptr); MB &wheel(const V3 &c, double r, double w, double m = 5); MB &rbox(const V3 &c, const V3 &s, double m, double r = .3, const Quat *rot = nullptr, int N = 36); MB &sq(const V3 *p, double m, const V2 *uv, const V3 &n0, const V3 &n1);
  template <class F> MB &add(const MB &o, F f) { for (size_t i = 0; i < o.v.size(); i += 9) { const float *q = &o.v[i]; V3 a{q[0], q[1], q[2]}, n{q[3], q[4], q[5]}, p = f(a), e = f(a + n * .01); vtx(p, V::norm(e - p), q[6], q[7], q[8]); } return *this; }
};
struct Sec { V3 p; double c, t, m = 0, tw = 0; };
double naca(double t, double x); double camber(double m, double x); Ring foilRing(const Sec &s, double c0, double c1, bool vertical = false, double nose = 0); MB &surf(MB &mb, const std::vector<Sec> &secs, double c0, double c1, double m, bool vert = false, double nose = 0);
struct Hinge { V3 p, ax; };
using Parts = std::map<std::string, MB>;
struct HotSpot { std::string id; V3 p; double r; }; struct Model { Parts parts; V3 eye; std::vector<HotSpot> hot; std::vector<V3> strip, /* ends of the flood light strips */ spot, /* lamp over the aisle stand: place, direction, cosine of its half angle */ screens; /* row of displays: from, to, where they face, strength */ Canvas art; std::vector<std::string> skip; std::string err; }; // skip: cockpit parts that do not break off in a crash
Parts buildProps(const Parts &c172);
struct PartDraw { std::string k; Mat4 m; bool bends = false; double up[2] = {}; /* follows the bent wings (flex.h): height of the tips */ };
struct GearSeq { double sw, dm; }; GearSeq gearSeq(double g);
std::vector<float> floraMesh(int kind, int seed); // 13 floats per vertex
