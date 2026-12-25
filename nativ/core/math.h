#pragma once
// Port of math.js. Everything in double, same order of operations as the original.
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <functional>
constexpr double PI = 3.141592653589793, DEG = PI / 180, KT = 0.514444, FT = 0.3048;
inline double clamp(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
inline double lerp(double a, double b, double t) { return a + (b - a) * t; }
inline double smooth(double a, double b, double x) { double t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
inline double wrapPi(double a) { a = std::fmod(a + PI, 2 * PI); if (a < 0) a += 2 * PI; return a - PI; }
inline double wrap360(double d) { return std::fmod(std::fmod(d, 360) + 360, 360); }
// JavaScript semantics
inline double jsRound(double x) { return std::floor(x + .5); }
inline double jsMin(double a, double b) { return a < b ? a : b; }
inline double jsMax(double a, double b) { return a > b ? a : b; }
inline double sgn(double x) { return x > 0 ? 1 : x < 0 ? -1 : 0; }
inline double sq(double x) { return x * x; }
inline double hyp(double a, double b) { return std::sqrt(a * a + b * b); }
inline double hyp(double a, double b, double c) { return std::sqrt(a * a + b * b + c * c); }
template <int N> double table(const double (&xs)[N], const double (&ys)[N], double x) {
  if (x <= xs[0]) return ys[0];
  for (int i = 1; i < N; i++) if (x <= xs[i]) return lerp(ys[i - 1], ys[i], (x - xs[i - 1]) / (xs[i] - xs[i - 1]));
  return ys[N - 1];
}
struct Rng { // seeded generator (mulberry32), identical numbers to the original
  int32_t s = 0; Rng() {} explicit Rng(double seed) : s(int32_t(int64_t(seed))) {}
  double operator()() { s = int32_t(uint32_t(s) + 0x6D2B79F5u); uint32_t u = s, t = (u ^ u >> 15) * (1u | u); t = (t + (t ^ t >> 7) * (61u | t)) ^ t; return (t ^ t >> 14) / 4294967296.; }
};
double mathRandom(); // stands in for Math.random(): not reproducible in the original either

// Element access by comparison: indexing past a struct member is undefined behaviour and gets miscompiled.
struct V2 { double x = 0, y = 0; double &operator[](int i) { return i ? y : x; } double operator[](int i) const { return i ? y : x; } };
struct V3 {
  double x = 0, y = 0, z = 0; double &operator[](int i) { return i == 0 ? x : i == 1 ? y : z; } double operator[](int i) const { return i == 0 ? x : i == 1 ? y : z; }
  V3 operator+(const V3 &b) const { return {x + b.x, y + b.y, z + b.z}; } V3 operator-(const V3 &b) const { return {x - b.x, y - b.y, z - b.z}; } V3 operator*(double s) const { return {x * s, y * s, z * s}; } V3 operator-() const { return {-x, -y, -z}; }
  V3 &operator+=(const V3 &b) { x += b.x; y += b.y; z += b.z; return *this; }
};
struct V4 { double x = 0, y = 0, z = 0, w = 0; double &operator[](int i) { return i == 0 ? x : i == 1 ? y : i == 2 ? z : w; } double operator[](int i) const { return i == 0 ? x : i == 1 ? y : i == 2 ? z : w; } };
namespace V {
inline V3 add(const V3 &a, const V3 &b) { return a + b; } inline V3 sub(const V3 &a, const V3 &b) { return a - b; } inline V3 mul(const V3 &a, double s) { return a * s; }
inline V3 mad(const V3 &a, const V3 &b, double s) { return {a.x + b.x * s, a.y + b.y * s, a.z + b.z * s}; }
inline double dot(const V3 &a, const V3 &b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(const V3 &a, const V3 &b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline double len(const V3 &a) { return hyp(a.x, a.y, a.z); }
inline V3 norm(const V3 &a) { double l = len(a); if (!l) l = 1; return {a.x / l, a.y / l, a.z / l}; }
inline V3 lerp(const V3 &a, const V3 &b, double t) { return {::lerp(a.x, b.x, t), ::lerp(a.y, b.y, t), ::lerp(a.z, b.z, t)}; }
}
struct Mat3 { double m[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1}; double operator[](int i) const { return m[i]; } double &operator[](int i) { return m[i]; } V3 col(int c) const { return {m[c], m[3 + c], m[6 + c]}; } }; // rows
using Quat = V4; // x,y,z,w, model -> world
namespace Q {
inline Quat mul(const Quat &a, const Quat &b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
inline Quat axis(const V3 &ax, double ang) { double s = std::sin(ang / 2); return {ax.x * s, ax.y * s, ax.z * s, std::cos(ang / 2)}; }
inline Quat norm(const Quat &q) { double l = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w); return {q.x / l, q.y / l, q.z / l, q.w / l}; }
inline Mat3 mat(const Quat &q) { double x = q.x, y = q.y, z = q.z, w = q.w; return {{1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)}}; }
inline Quat nlerp(const Quat &a, const Quat &b, double t) { double s = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w < 0 ? -1 : 1; return norm({::lerp(a.x, b.x * s, t), ::lerp(a.y, b.y * s, t), ::lerp(a.z, b.z * s, t), ::lerp(a.w, b.w * s, t)}); }
// heading (0 = north = -z, clockwise), pitch, bank (right positive)
inline Quat euler(double hdg, double pitch, double roll) { return mul(mul(axis({0, 1, 0}, -hdg), axis({1, 0, 0}, pitch)), axis({0, 0, 1}, -roll)); }
}
namespace R3 {
inline V3 mul(const Mat3 &m, const V3 &v) { return {m[0] * v.x + m[1] * v.y + m[2] * v.z, m[3] * v.x + m[4] * v.y + m[5] * v.z, m[6] * v.x + m[7] * v.y + m[8] * v.z}; }
inline V3 tmul(const Mat3 &m, const V3 &v) { return {m[0] * v.x + m[3] * v.y + m[6] * v.z, m[1] * v.x + m[4] * v.y + m[7] * v.z, m[2] * v.x + m[5] * v.y + m[8] * v.z}; }
}
struct Mat4 { double m[16] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1}; double operator[](int i) const { return m[i]; } double &operator[](int i) { return m[i]; } }; // columns
namespace M4 {
inline Mat4 ident() { return {}; }
Mat4 mul(const Mat4 &a, const Mat4 &b);
Mat4 inv(const Mat4 &m);
Mat4 persp(double fovy, double asp, double n, double f);
Mat4 ortho(double w, double h, double n, double f);
Mat4 fromR(const Mat3 &m, const V3 &t = {});
Mat4 viewR(const Mat3 &m); // transposed (world -> camera)
Mat4 trans(const V3 &t);
Mat4 rot(const V3 &ax, double ang);
Mat4 about(const V3 &p, const V3 &ax, double ang);
}
