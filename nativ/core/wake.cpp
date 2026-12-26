#include "trails.h"
#include "gfx.h"
#include "plane.h"
#include <algorithm>
// What an aircraft leaves behind in a cloud. The wing pushes air down; the sheet of vortices behind it rolls up into two that turn against each other and sink together: between them the
// air goes down, outside it goes up and round, so the cloud gets a trench with a curl on both sides. The strength follows from the weight: G = m g n / (rho V b0), b0 = pi/4 b for an elliptical
// lift, and they sink at w0 = G / (2 pi b0). Measured in b0 and b0/w0 this flow is the same for every aircraft. So it is computed once, as a table that says for each place of the wake and
// each age where the air came from, and the cloud shader reads the cloud there. After some minutes the clouds' own turbulence has filled it in.
static constexpr int NX = 60, NY = 160, NT_ = 128; static constexpr double TM = 4.5; // table: 3 to the side, -2 to 6 upwards (it sinks along with the vortices), age up to TM
static constexpr int TD = 29; // place of the table. Browsers promise only 32; 29 is also uMS, but of another kind and never in the same shader
static constexpr int SZ = 512; static constexpr double HS[2] = {900, 7200}; // map
static double tau(double a) { return TM * (1 - std::exp(-a / TM)); } // the vortices get weaker
static std::vector<float> table() {
  constexpr int N = 16; const float d2 = .07f * .07f, hs = .63662f; float x[N], y[N], g[N]; for (int i = 0; i < N; i++) { const double a = PI / 2 * i / N, b = PI / 2 * (i + 1) / N; x[i] = hs * float(std::sin((a + b) / 2)); y[i] = 0; g[i] = float(std::cos(a) - std::cos(b)); } // one half of the sheet, the other one is its mirror image
  auto vel = [&](const float *X, const float *Y, float px, float py, float &u, float &v) { float su = 0, sv = 0; for (int i = 0; i < N; i++) { const float dy = py - Y[i], a = px - X[i], b = px + X[i], ka = g[i] / (a * a + dy * dy + d2), kb = g[i] / (b * b + dy * dy + d2); su += dy * (kb - ka); sv += a * ka - b * kb; } u = su; v = sv; };
  std::vector<float> A(size_t(NX + 1) * NY * 2, 0.f), B = A, out(size_t(NX) * NY * NT_ * 2, 0.f); const float h = 3.f / NX, hy = 8.f / NY; auto at = [&](float u, float v, int c) { // cubic between the points
    float r = 0; const float fx = u / h - .5f, fy = (v + 2) / hy - .5f; const int i = int(std::floor(fx)), j = int(std::floor(fy)); const float a = fx - i, b = fy - j; auto W = [](float t, float *w) { w[0] = t * (-.5f + t * (1 - .5f * t)); w[1] = 1 + t * t * (-2.5f + 1.5f * t); w[2] = t * (.5f + t * (2 - 1.5f * t)); w[3] = t * t * (-.5f + .5f * t); }; float wx[4], wy[4]; W(a, wx); W(b, wy);
    for (int m = 0; m < 4; m++) for (int n = 0; n < 4; n++) { int I = i + n - 1; const int J = std::clamp(j + m - 1, 0, NY - 1); float s = 1; if (I < 0) { I = -1 - I; if (!c) s = -1; } if (I >= NX) continue; r += wx[n] * wy[m] * s * A[size_t(J * (NX + 1) + I) * 2 + size_t(c)]; } return r; };
  double T = 0; std::vector<float> px, py; for (int k = 1; k < NT_; k++) { const double T1 = TM * sq(double(k) / (NT_ - 1)); const int n = std::max(2, int(std::ceil((T1 - T) / (T < .5 ? .012 : .03)))); const float dt = float((T1 - T) / n); std::vector<float> hx, hv; // way of the vortices, then back along it from every place
    for (int s = 0; s < n; s++) { float u[N], v[N], mx[N], my[N]; for (int i = 0; i < N; i++) vel(x, y, x[i], y[i], u[i], v[i]); for (int i = 0; i < N; i++) { mx[i] = x[i] + u[i] * dt / 2; my[i] = y[i] + v[i] * dt / 2; } hx.insert(hx.end(), mx, mx + N); hv.insert(hv.end(), my, my + N); for (int i = 0; i < N; i++) vel(mx, my, mx[i], my[i], u[i], v[i]); for (int i = 0; i < N; i++) { x[i] += u[i] * dt; y[i] += v[i] * dt; } }
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { const float X = (i + .5f) * h, Y = (j + .5f) * hy - 2 - float(T1); float a = X, b = Y; for (int s = n - 1; s >= 0; s--) { const float *mx = &hx[size_t(s * N)], *my = &hv[size_t(s * N)]; float u, v; vel(mx, my, a, b, u, v); vel(mx, my, a - u * dt / 2, b - v * dt / 2, u, v); a -= u * dt; b -= v * dt; } // Y counts from the flight path, the table from the sinking frame
      for (int c = 0; c < 2; c++) B[size_t(j * (NX + 1) + i) * 2 + size_t(c)] = (c ? b - Y : a - X) + at(a, b + float(T), c); }
    A.swap(B); T = T1; for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { const double yy = (j + .5) * hy - 2, e = 1 - smooth(.35, 1, hyp((i + .5) * h / 2.95, yy < 0 ? yy / 2 : jsMax(yy - T1, 0) / jsMin(1.6, 5.95 - T1))); /* fades out round the wake, wide and without straight sides (wkStep in the shader has the same shape): a narrow fade at the edge of the table showed as a square in the cloud */ for (int c = 0; c < 2; c++) out[size_t((k * NY + j) * NX + i) * 2 + size_t(c)] = float(A[size_t(j * (NX + 1) + i) * 2 + size_t(c)] * e); } }
  return out;
}
void Trails::wake(double dt, Aircraft &ac, const SkyEnv &e) {
  const double y = ac.pos.y; const bool on = e.cover > .01 && !ac.hidden && ac.crashed.empty() && !ac.onGround && ac.tas > 15 && std::fabs(ac.pitch) < 50 && y > e.base - 200 && y < e.top + 300; TNode n; if (on) {
    const Mat3 R = Q::mat(ac.q); double l = hyp(R[0], R[6]); if (!l) l = 1; const double b0 = PI / 4 * ac.K().b, V = ac.tas, G = ac.mass() * 9.81 * clamp(ac.G, 0, 4) / (isa(y).rho * V * b0); // circulation
    n.t = t; n.p = ac.pos; n.rt = {R[0] / l, R[6] / l}; n.v = V; n.s = cur->s; n.k = 3; n.r = b0; n.wd = G / (2 * PI * b0 * b0); n.sup = clamp(ac.roll, -80, 80) * DEG; n.sg = ac.jet() ? .8 : .2; n.c = {drift.x, 0, drift.y}; n.L = clamp(9 / jsMax(n.wd, .01), 40, 260) / (1 + W.weather.turb); }
  put(9, dt, .2, on ? &n : nullptr, &ac);
}
void Renderer::initWake() {
  bool fine = true; /* some browsers cannot smooth 32 bit textures */
#ifdef __EMSCRIPTEN__
  fine = emscripten_webgl_enable_extension(emscripten_webgl_get_current_context(), "OES_texture_float_linear");
#endif
  auto &K = wk; const auto t = table(); glGenTextures(1, &K.td); bindTex(TD, K.td, GL_TEXTURE_3D); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glTexImage3D(GL_TEXTURE_3D, 0, GL_RG16F, NX, NY, NT_, 0, GL_RG, GL_FLOAT, t.data()); GLuint *const x[2] = {&K.ta, &K.tb}; const GLenum A = GL_TEXTURE_2D_ARRAY; for (int i = 0; i < 2; i++) { glGenTextures(1, x[i]); bindTex(30 + i, *x[i], A); glTexImage3D(A, 0, i || !fine ? GL_RGBA16F : GL_RGBA32F, SZ, SZ, 2, 0, GL_RGBA, GL_FLOAT, nullptr); }
    for (int i = 0; i < 3; i++) { const GLenum q = i < 2 ? A : GL_TEXTURE_3D; glActiveTexture(GL_TEXTURE0 + (i < 2 ? 30 + i : TD)); glTexParameteri(q, GL_TEXTURE_MAX_LEVEL, 0); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(q, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(q, p, GL_CLAMP_TO_EDGE); }
    for (int l = 0; l < 2; l++) { glGenFramebuffers(1, &K.f[l]); glBindFramebuffer(GL_FRAMEBUFFER, K.f[l]); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, K.ta, 0, l); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT1, K.tb, 0, l); const GLenum b[2] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT1}; glDrawBuffers(2, b); }
    glGenVertexArrays(1, &K.va); glBindVertexArray(K.va); K.vb = mkBuf(nullptr, 4, GL_ARRAY_BUFFER, GL_DYNAMIC_DRAW); attr(0, 2, 40, 0); attr(1, 4, 40, 8); attr(2, 4, 40, 24); glBindVertexArray(0);
}
void Renderer::drawWake(const Scene &S) { // the wakes seen from above, near (900 m) and far (7 km)
  auto &K = wk; K.on = false; if (!trails || noWake) return; trails->drift = {cx, cz}; bool any = false; for (auto &c : trails->ch) if (c->key == 9 && c->N.size() > 0) any = true; if (!any) return; 
  const V3 cam = S.cam; const double now = trails->t; const Program &u = useProg(P_wake); glBindVertexArray(K.va); glBindBuffer(GL_ARRAY_BUFFER, K.vb); glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND);
  for (int l = 0; l < 2; l++) {
    const double tx = 2 * HS[l] / SZ, ox = jsRound(cam.x / tx) * tx - cam.x, oz = jsRound(cam.z / tx) * tx - cam.z; K.c[l * 2] = ox; K.c[l * 2 + 1] = oz; K.d.clear(); struct P { double x, z, y, w, te, b, rx, rz, bank, k; }; static std::vector<TNode> tmp;
    for (auto &cp : trails->ch) { if (cp->key != 9) continue; tmp = cp->N; if (const Aircraft *a = cp->ac; cp->on && a && !a->hidden) { V3 p = a->pos; Quat q = a->q; if (a == S.ac) { p = S.pos; q = S.q; } else for (auto &o : S.others) if (o.ac == a) { p = o.pos; q = o.q; } TNode e = tmp.back(); const Mat3 R = Q::mat(q); double L = hyp(R[0], R[6]); if (!L) L = 1; e.t = now; e.p = p; e.rt = {R[0] / L, R[6] / L}; e.c = {cx, 0, cz}; tmp.push_back(e); }
      auto mk = [&](const TNode &n) { const double a = jsMax(now - n.t, 0), te = tau(a * n.wd); return P{n.p.x + cx - n.c.x - cam.x, n.p.z + cz - n.c.z - cam.z, n.p.y - cam.y, (3.1 + te * std::fabs(std::sin(n.sup))) * n.r + 1.6 * tx, te, n.r, n.rt.x * (1 + n.sg), n.rt.y * (1 + n.sg), n.sup, smooth(0, .15, a) * (1 - smooth(n.L * .55, n.L, a))}; };
      for (size_t i = 0; i + 1 < tmp.size(); i++) { const P a = mk(tmp[i]), b = mk(tmp[i + 1]); if ((a.k <= 0 && b.k <= 0) || jsMax(std::fabs(a.x), std::fabs(a.z)) > HS[l] * 1.5) continue; auto v = [&](const P &p, double s) { const double m = 1 / hyp(p.rx, p.rz) * s * p.w; for (double x : {p.x + p.rx * m, p.z + p.rz * m, p.y, s * p.w, p.te, p.b, p.rx, p.rz, p.bank, p.k}) K.d.push_back(float(x)); }; v(a, -1); v(a, 1); v(b, -1); v(b, -1); v(a, 1); v(b, 1); } }
    glBindFramebuffer(GL_FRAMEBUFFER, K.f[l]); glViewport(0, 0, SZ, SZ); glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT); if (K.d.empty()) continue; K.on = true; glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(K.d.size() * 4), K.d.data(), GL_DYNAMIC_DRAW); u4(u["uQ"], ox, oz, HS[l], 0); glDrawArrays(GL_TRIANGLES, 0, int(K.d.size() / 10));
  }
  bindTex(30, K.ta, GL_TEXTURE_2D_ARRAY); bindTex(31, K.tb, GL_TEXTURE_2D_ARRAY); bindTex(TD, K.td, GL_TEXTURE_3D);
}
void Renderer::wakeU(const Program &u, const Scene &S, bool on) { // for the cloud functions in the shaders: wakes, and the aircraft that the clouds do not stop at
  u4(u["uWk"], 900, 7200, on && wk.on ? 1 : 0, 0); u4(u["uWkO"], wk.c[0], wk.c[1], wk.c[2], wk.c[3]); struct C { double L; V3 r; double s; }; std::vector<C> l; auto add = [&](const Aircraft &a, const V3 &p) { const V3 r = p - S.cam; if (S.cam.y > env.base && p.y < env.base - 60) return; /* far below the clouds the ground stops them just as well */ l.push_back({V::len(r), r, a.pl->look.size * .62}); };
  if (on) { if (!S.inside && !S.wreck && !S.ac->hidden) add(*S.ac, S.pos); for (auto &o : S.others) if (!o.ac->hidden) add(*o.ac, o.pos); } std::sort(l.begin(), l.end(), [](const C &a, const C &b) { return a.L < b.L; }); const int n = std::min(int(l.size()), 8); float f[32] = {}; for (int i = 0; i < n; i++) { f[i * 4] = float(l[size_t(i)].r.x); f[i * 4 + 1] = float(l[size_t(i)].r.y); f[i * 4 + 2] = float(l[size_t(i)].r.z); f[i * 4 + 3] = float(l[size_t(i)].s); } glUniform4fv(u["uPl[0]"], 8, f); glUniform1i(u["uPln"], n);
}
