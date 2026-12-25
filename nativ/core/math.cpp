#include "math.h"
namespace M4 {
Mat4 mul(const Mat4 &a, const Mat4 &b) { Mat4 o; for (int c = 0; c < 4; c++) for (int r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; }
Mat4 persp(double fovy, double asp, double n, double f) { double t = 1 / std::tan(fovy / 2); return {{t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0}}; }
Mat4 ortho(double w, double h, double n, double f) { return {{1 / w, 0, 0, 0, 0, 1 / h, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1}}; }
Mat4 fromR(const Mat3 &m, const V3 &t) { return {{m[0], m[3], m[6], 0, m[1], m[4], m[7], 0, m[2], m[5], m[8], 0, t.x, t.y, t.z, 1}}; }
Mat4 viewR(const Mat3 &m) { return {{m[0], m[1], m[2], 0, m[3], m[4], m[5], 0, m[6], m[7], m[8], 0, 0, 0, 0, 1}}; }
Mat4 trans(const V3 &t) { return {{1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, t.x, t.y, t.z, 1}}; }
Mat4 rot(const V3 &ax, double ang) { return fromR(Q::mat(Q::axis(V::norm(ax), ang))); }
Mat4 about(const V3 &p, const V3 &ax, double ang) { return mul(mul(trans(p), rot(ax, ang)), trans(-p)); }
Mat4 inv(const Mat4 &M) {
  double a = M[0], b = M[1], c = M[2], d = M[3], e = M[4], f = M[5], g = M[6], h = M[7], i = M[8], j = M[9], k = M[10], l = M[11], n = M[12], o = M[13], p = M[14], q = M[15];
  double A = a * f - b * e, B = a * g - c * e, C = a * h - d * e, D = b * g - c * f, E = b * h - d * f, F = c * h - d * g, G = i * o - j * n, H = i * p - k * n, I = i * q - l * n, J = j * p - k * o, K = j * q - l * o, L = k * q - l * p;
  double det = 1 / (A * L - B * K + C * J + D * I - E * H + F * G);
  return {{(f * L - g * K + h * J) * det, (c * K - b * L - d * J) * det, (o * F - p * E + q * D) * det, (k * E - j * F - l * D) * det,
    (g * I - e * L - h * H) * det, (a * L - c * I + d * H) * det, (p * C - n * F - q * B) * det, (i * F - k * C + l * B) * det,
    (e * K - f * I + h * G) * det, (b * I - a * K - d * G) * det, (n * E - o * C + q * A) * det, (j * C - i * E - l * A) * det,
    (f * H - e * J - g * G) * det, (a * J - b * H + c * G) * det, (o * B - n * D - p * A) * det, (i * D - j * B + k * A) * det}};
}
}
static Rng rnd(20261224);
double mathRandom() { return rnd(); }
