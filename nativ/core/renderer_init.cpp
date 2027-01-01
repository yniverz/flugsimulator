#include "renderer.h"
#include "plane.h"
#include <algorithm>
#include <cstring>
const Quality QUAL[3] = {{"niedrig", 640, 2048, 192, 1, 1, 2400, 700, 20, 256, 30, 3, .7, 1, 2, 1024}, {"mittel", 1408, 4096, 384, 1, 4, 6000, 1500, 30, 512, 42, 2, .85, 1.5, 4, 2048}, {"hoch", 1792, 4096, 512, 1, 4, 9000, 2100, 32, 512, 60, 2, 1, 2, 4, 2048}};
void Renderer::init(int quality, void (*tick)(const char *, double), bool detail) {
  full = detail; qi = quality; shapeHalf = quality ? 0 : 1; q = QUAL[quality]; tick("Shader werden übersetzt …", .05); progsStart();
#ifndef __EMSCRIPTEN__ // always on in WebGL 2
  glEnable(GL_PROGRAM_POINT_SIZE); glEnable(GL_TEXTURE_CUBE_MAP_SEAMLESS);
#endif
  map.run(q.N, false, tick);
  { Tex t = mkTex(1024, 1024, GL_R8); tTS = t.id; fTS = mkFbo({tTS}); t = mkTex(3072 >> shapeHalf, 2048 >> shapeHalf, GL_RGBA16F); /* below the sky, above the weather map and its bounds, see tools/patches_weather.js; the rest is for the shapes of the clouds, see tools/patches_clouds.js */ tSky = t.id; fSky = mkFbo({tSky}); }
  tick("Städte und Flugplätze …", .65); world = new World(std::move(map.H), q.N, std::move(map.matPx), map.MN); world->nz = map.nz.data(); initGeo(); initCars(); tick("Bäume wachsen …", .72); bakeFlora(q.fl); tick("Flugzeug …", .78); initAircraft(); tick("Instrumente …", .86); initPanelTex(); initShadow(); initEnv(); initTrails(); initWake(); resize();
  for (int i = 0; i < P_terrR; i++) { progsPoll(i); if (i % 4 == 0) tick("Shader werden fertiggestellt …", .88 + i / double(P_terrR) * .1); } for (int i : {P_grass, P_gbake}) useProg(i);
  for (int k : {P_terr, P_tree, P_treeD}) { const Program &u = useProg(k); glUniform4fv(u["uRb[0]"], 4, rbU); glUniform2fv(u["uRs[0]"], NROAD, rsU); } { Tex t = mkTex(96, 96 * NTOWN, GL_RGBA8, {.filt = GL_NEAREST, .data = world->city.data()}); bindTex(23, t.id); }
  glGenBuffers(1, &ubo); glBindBuffer(GL_UNIFORM_BUFFER, ubo); glBufferData(GL_UNIFORM_BUFFER, 736, nullptr, GL_DYNAMIC_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, ubo); shadersDone(); tick("Fertig", 1);
}
static GLuint newVao() { GLuint v; glGenVertexArrays(1, &v); glBindVertexArray(v); return v; }
struct Box10 { // unit building: normalised position, normal, part, offset in metres = 10 numbers per vertex
  std::vector<double> v; struct E { double x, y, z, ox = 0, oy = 0, oz = 0; };
  void q(const E (&P)[4], const V3 &n, double p) { for (int k : {0, 1, 2, 0, 2, 3}) { const E &e = P[k]; v.insert(v.end(), {e.x, e.y, e.z, n.x, n.y, n.z, p, e.ox, e.oy, e.oz}); } }
  void bx(const V3 &c, const V3 &s, double part, double y0, double sl = 0) { auto C = [&](int i, int j, int k) { return E{c.x, c.y, c.z, i * s.x, j < 0 ? y0 : s.y, k * s.z + sl}; }; q({C(-1, -1, 1), C(1, -1, 1), C(1, 1, 1), C(-1, 1, 1)}, {0, 0, 1}, part); q({C(1, -1, -1), C(-1, -1, -1), C(-1, 1, -1), C(1, 1, -1)}, {0, 0, -1}, part); q({C(1, -1, 1), C(1, -1, -1), C(1, 1, -1), C(1, 1, 1)}, {1, 0, 0}, part); q({C(-1, -1, -1), C(-1, -1, 1), C(-1, 1, 1), C(-1, 1, -1)}, {-1, 0, 0}, part); q({C(-1, 1, 1), C(1, 1, 1), C(1, 1, -1), C(-1, 1, -1)}, {0, 1, 0}, part); }
};
std::vector<float> buildingMesh(bool gable, bool simple = false) { // simple: walls and roof without edges, chimneys and dormers, for the distance
  Box10 b; auto &v = b.v; const double h = .5; using E = Box10::E;
  b.q({{-h, -1, h}, {h, -1, h}, {h, 1, h}, {-h, 1, h}}, {0, 0, 1}, 0); b.q({{h, -1, -h}, {-h, -1, -h}, {-h, 1, -h}, {h, 1, -h}}, {0, 0, -1}, 0); b.q({{h, -1, h}, {h, -1, -h}, {h, 1, -h}, {h, 1, h}}, {1, 0, 0}, 0); b.q({{-h, -1, -h}, {-h, -1, h}, {-h, 1, h}, {-h, 1, -h}}, {-1, 0, 0}, 0);
  if (simple && gable) { for (int z : {1, -1}) { auto A = [&](int x) { return E{x * h, 1, z * h, x * .38, .12, z * .5}; }; auto K = [&](int x) { return E{x * h, 2, 0, x * .38, .12, 0}; }; if (z > 0) b.q({A(-1), A(1), K(1), K(-1)}, {0, .7, .7}, 1); else b.q({A(1), A(-1), K(-1), K(1)}, {0, .7, -.7}, 1); } for (int s : {-1, 1}) for (auto &e : {V3{s * h, 1, h}, V3{s * h, 1, -h}, V3{s * h, 2, 0}}) v.insert(v.end(), {e.x, e.y, e.z, double(s), 0, 0, 0, 0, 0, 0}); }
  else if (simple) b.q({{-h, 1, h}, {h, 1, h}, {h, 1, -h}, {-h, 1, -h}}, {0, 1, 0}, 1);
  else if (gable) {
    const double X = .38, Z = .5, T = .2;
    for (int z : {1, -1}) { auto A = [&](int x, double d) { return E{x * h, 1, z * h, x * X, .12 - d, z * Z}; }; auto K = [&](int x, double d) { return E{x * h, 2, 0, x * X, .12 - d, 0}; }; if (z > 0) b.q({A(-1, 0), A(1, 0), K(1, 0), K(-1, 0)}, {0, .7, z * .7}, 1); else b.q({A(1, 0), A(-1, 0), K(-1, 0), K(1, 0)}, {0, .7, z * .7}, 1); b.q({A(-1, T), A(1, T), A(1, 0), A(-1, 0)}, {0, 0, double(z)}, 1.2); b.q({A(-1, T), A(1, T), K(1, T), K(-1, T)}, {0, -.7, -z * .3}, 1.2); for (int x : {-1, 1}) b.q({A(x, T), K(x, T), K(x, 0), A(x, 0)}, {double(x), 0, 0}, 1.2); }
    for (int s : {-1, 1}) for (auto &e : {V3{s * h, 1, h}, V3{s * h, 1, -h}, V3{s * h, 2, 0}}) v.insert(v.end(), {e.x, e.y, e.z, double(s), 0, 0, 0, 0, 0, 0});
    b.bx({.24, 1.62, .19}, {.42, 1.5, .32}, 2, -.6); b.bx({-.31, 1.5, -.25}, {.32, 1.3, .32}, 2, -.6); for (double x : {-.24, .24}) for (int z : {1, -1}) b.bx({x, 1.46, z * .27}, {.68, .98, .95}, 3, -.9, z * .25);
  } else {
    const double Q = .32, U = .75; static const int c[4][2] = {{-1, 1}, {1, 1}, {1, -1}, {-1, -1}}; b.q({{-h, 1, h}, {h, 1, h}, {h, 1, -h}, {-h, 1, -h}}, {0, 1, 0}, 1);
    for (int i = 0; i < 4; i++) { const int *a = c[i], *d = c[(i + 1) % 4]; V3 n{(a[0] + d[0]) / 2., 0, (a[1] + d[1]) / 2.}; auto o = [&](const int *k, double y, double e) { return E{k[0] * h, 1, k[1] * h, -k[0] * e, y, -k[1] * e}; }; b.q({o(a, 0, 0), o(d, 0, 0), o(d, U, 0), o(a, U, 0)}, n, 1.4); b.q({o(a, 0, Q), o(d, 0, Q), o(d, U, Q), o(a, U, Q)}, {-n.x, 0, -n.z}, 1.4); b.q({o(a, U, 0), o(d, U, 0), o(d, U, Q), o(a, U, Q)}, {0, 1, 0}, 1.4); }
    b.bx({.22, 1, .12}, {2.1, 2.9, 1.7}, 4, 0); static const double A[4][5] = {{-.25, -.2, 1.3, 1.5, .9}, {-.12, -.2, 1.0, 1.1, .9}, {-.3, .24, .8, 1.9, .8}, {.05, -.32, .35, 2.4, .35}}; for (auto &a : A) b.bx({a[0], 1, a[1]}, {a[2], a[3], a[4]}, 4, 0);
  }
  // wind every triangle along its normal so that faces turned away drop out (otherwise the underside of the roof flickers through)
  auto at = [&](size_t o) { const double *a = &v[o], y = a[1], p = a[6]; double Y = y < 0 ? -3 : y <= 1 ? y * 6 : 6 + (y - 1) * 4; return V3{a[0] * 10 + a[7], p > .9 && p < 1.3 && y < 1.01 && a[9] != 0 ? 6 + a[8] - std::fabs(a[9]) * 4 / 5 : Y + a[8], a[2] * 10 + a[9]}; };
  for (size_t t = 0; t < v.size(); t += 30) { V3 a = at(t), p = at(t + 10), c = at(t + 20); if (V::dot(V::cross(p - a, c - a), {v[t + 3], v[t + 4], v[t + 5]}) < 0) for (int i = 0; i < 10; i++) std::swap(v[t + 10 + i], v[t + 20 + i]); }
  return {v.begin(), v.end()};
}
void Renderer::initGeo() {
  auto grid = [&](Grid &g, int n) { std::vector<float> v; std::vector<uint16_t> ix; for (int j = 0; j <= n; j++) for (int i = 0; i <= n; i++) { v.push_back(i); v.push_back(j); } for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { uint16_t a = j * (n + 1) + i, b = a + n + 1, a1 = a + 1, b1 = b + 1; if ((i + j) & 1) ix.insert(ix.end(), {a, b, a1, a1, b, b1}); else ix.insert(ix.end(), {a, b, b1, a, b1, a1}); } g.vao = newVao(); mkBuf(v.data(), v.size() * 4); attr(0, 2, 0, 0); mkBuf(ix.data(), ix.size() * 2, GL_ELEMENT_ARRAY_BUFFER); g.ib = mkBuf(nullptr, 24 * 2048, GL_ARRAY_BUFFER, GL_DYNAMIC_DRAW); attr(1, 4, 24, 0, 1); attr(2, 2, 24, 16, 1); g.n = int(ix.size()); g.data.resize(6 * 2048); }; grid(g64, 64); grid(g32, 32);
  auto tree = [&](TreeBuf &t, int per) { t.vao = newVao(); t.ib = mkBuf(nullptr, 16 * 8192, GL_ARRAY_BUFFER, GL_DYNAMIC_DRAW); t.rep = per > 1000 ? 2 : 1; /* a divisor of 1024 makes Apple's driver 20 times slower, so every tile is stored twice with 512 */ attr(1, 4, 0, 0, per / t.rep); t.per = per; t.data.resize(4 * 8192); }; const int n2 = q.tn * q.tn; tree(trA, n2); tree(trC, n2 / 4); tree(trS, n2); tree(trT, n2 / 4);
  auto mg = buildingMesh(true), mf = buildingMesh(false); GLuint gb = mkBuf(mg.data(), mg.size() * 4), fb = mkBuf(mf.data(), mf.size() * 4);
  for (auto &g : world->buildings) for (int k = 0; k < 2; k++) { BData &d = k ? g.flat : g.gable; if (!d.n) continue; GLuint va = newVao(); glBindBuffer(GL_ARRAY_BUFFER, k ? fb : gb); attr(0, 3, 40, 0); attr(1, 3, 40, 12); attr(4, 1, 40, 24); attr(5, 3, 40, 28); mkBuf(d.data.data(), d.data.size() * 4); attr(2, 4, 32, 0, 1); attr(3, 4, 32, 16, 1); blds.push_back({va, int((k ? mf : mg).size() / 10), d.n, g.x, g.z, g.r}); }
  // lights: fixed points, PAPI groups, 9 moving ones
  std::vector<float> all; auto add = [&](const Light &l) { for (double x : l.v) all.push_back(float(x)); }; for (auto &l : world->lights) add(l); nL = int(world->lights.size()); int o = nL; for (auto &p : world->papi) { p.o = o; for (auto &l : p.l) add(l); o += 4; } oDyn = o; all.resize(size_t(o + NLAMP + NLAMP * 16) * 8); vL = newVao(); bL = mkBuf(all.data(), all.size() * 4, GL_ARRAY_BUFFER, GL_DYNAMIC_DRAW); attr(0, 4, 32, 0); attr(1, 4, 32, 16); glBindVertexArray(0);
}
GMesh Renderer::mesh(const std::vector<float> &v) { GMesh g; g.vao = newVao(); g.buf = mkBuf(v.data(), v.size() * 4); attr(0, 3, 36, 0); attr(1, 3, 36, 12); attr(2, 2, 36, 24); attr(3, 1, 36, 32); glBindVertexArray(0); g.n = int(v.size() / 9); return g; }
void Renderer::bakeFlora(int tile) { // 8 species x 4 view heights; atlas 0: colour + coverage, 1: normal, shading, depth
  static const double EL[4] = {0, 26, 52, 84}; const int S = tile * 2, W = tile * 8, H = tile * 4; Tex a = mkTex(W, H, GL_RGBA8, {.mip = true}), b = mkTex(W, H, GL_RGBA8, {.mip = true}), t0 = mkTex(S, S, GL_RGBA8), t1 = mkTex(S, S, GL_RGBA8), d = mkTex(S, S, GL_DEPTH_COMPONENT24, {.filt = GL_NEAREST}); GLuint fa = mkFbo({a.id, b.id}), ft = mkFbo({t0.id, t1.id}, d.id);
  glBindFramebuffer(GL_FRAMEBUFFER, fa); glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT);
  for (int k = 0; k < 8; k++) {
    auto m = floraMesh(k, 11 + k * 7); GLuint va = newVao(), bf = mkBuf(m.data(), m.size() * 4); attr(0, 3, 52, 0); attr(1, 3, 52, 12); attr(2, 2, 52, 24); attr(3, 3, 52, 32); attr(4, 2, 52, 44);
    for (int e = 0; e < 4; e++) { const Program &u = useProg(P_flo); glUniform1f(u["uEl"], float(EL[e] * DEG)); glBindFramebuffer(GL_FRAMEBUFFER, ft); glViewport(0, 0, S, S); glEnable(GL_DEPTH_TEST); glDepthMask(GL_TRUE); glDepthFunc(GL_LEQUAL); glClearDepth(1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glBindVertexArray(va); glDrawArrays(GL_TRIANGLES, 0, int(m.size() / 13)); glDisable(GL_DEPTH_TEST); useProg(P_flod); bindTex(13, t0.id); bindTex(14, t1.id); glEnable(GL_SCISSOR_TEST); glScissor(k * tile, e * tile, tile, tile); glBindFramebuffer(GL_FRAMEBUFFER, fa); glViewport(k * tile, e * tile, tile, tile); fullPassHere(); glDisable(GL_SCISSOR_TEST); }
    glDeleteBuffers(1, &bf); glDeleteVertexArrays(1, &va);
  }
  bindTex(13, 0); bindTex(14, 0); for (auto &t : {a, b}) { genMip(t); glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAX_LOD, float(std::log2(tile) - 4)); } delTex(t0); delTex(t1); delTex(d); glDeleteFramebuffers(1, &ft); glDeleteFramebuffers(1, &fa); bindTex(18, a.id); bindTex(19, b.id);
}
TypeGfx &Renderer::type(const Plane &p) {
  TypeGfx &o = types[&p]; if (o.p) return o; o.p = &p; skinOut = true; fewSides = !full; Model m = buildPlane(p, qi); o.err = m.err; o.eye = m.eye; o.hot = m.hot; o.strip = m.strip; o.spot = m.spot; o.screens = m.screens; o.artC = std::move(m.art); if (MB men = buildPilots(p, o.err); men.v.size()) { if (deckCan(p)) o.men = std::move(men.v); else o.menM = mesh(men.v); }
  for (auto &[k, mb] : m.parts) { o.m[k] = mesh(mb.v); if (k != "disc" && !seeThrough(k) && std::find(m.skip.begin(), m.skip.end(), k) == m.skip.end()) o.cpu[k] = std::move(mb.v); } cabinParts(o, m); panelTex(o); return o;
}
void Renderer::initAircraft() { // the first two planes are also parked at the airports
  TypeGfx &c = type(builtin(0)); type(builtin(1)); Parts q; for (auto &[k, v] : c.cpu) q[k].v = v; Parts p = buildProps(q); for (auto &[k, mb] : p) prM[k] = mesh(mb.v); initCrash();
  Jet st(&builtin(1)); st.propAng = 1; st.gearPos = 1; st.comp[0] = .21; st.comp[1] = st.comp[2] = .28; jet = planeParts(*st.pl, st, false); ty = &c;
}
void Renderer::initShadow() {
  for (auto &e : eye) { Tex t = mkTex(1, 1, GL_RGBA16F, {.filt = GL_NEAREST}); e = {t.id, mkFbo({t.id}), 1, 1}; } const int S = q.sh; auto cmp = [](GLenum t) { glTexParameteri(t, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE); glTexParameteri(t, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL); };
  { Tex t = mkTex(S, S, GL_DEPTH_COMPONENT24); cmp(GL_TEXTURE_2D); tSA = t.id; bindTex(7, tSA); fSA = mkFbo({}, tSA); }
  glGenTextures(1, &tCas); bindTex(8, tCas, GL_TEXTURE_2D_ARRAY); const GLenum A = GL_TEXTURE_2D_ARRAY; glTexImage3D(A, 0, GL_DEPTH_COMPONENT24, S, S, 4, 0, GL_DEPTH_COMPONENT, GL_UNSIGNED_INT, nullptr); glTexParameteri(A, GL_TEXTURE_MAX_LEVEL, 0); for (GLenum k : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(A, k, GL_LINEAR); for (GLenum k : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(A, k, GL_CLAMP_TO_EDGE); cmp(A);
  for (int k = 0; k < 3; k++) { glGenFramebuffers(1, &cas[k].f); glBindFramebuffer(GL_FRAMEBUFFER, cas[k].f); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, tCas, 0, k); glDrawBuffer(GL_NONE); glReadBuffer(GL_NONE); }
}
void Renderer::initEnv() { // cube map around the aircraft for the reflections
  Env3 &E = env3; const int n = E.n = q.env; const GLenum C = GL_TEXTURE_CUBE_MAP; int lv = 1; while (n >> lv) lv++; glGenTextures(1, &E.t); bindTex(25, E.t, C); for (int l = 0; l < lv; l++) for (int i = 0; i < 6; i++) glTexImage2D(GL_TEXTURE_CUBE_MAP_POSITIVE_X + i, l, GL_RGBA16F, std::max(1, n >> l), std::max(1, n >> l), 0, GL_RGBA, GL_HALF_FLOAT, nullptr); glTexParameteri(C, GL_TEXTURE_MAX_LEVEL, lv - 1); glTexParameteri(C, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(C, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(C, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(C, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
  E.z = mkTex(n, n, GL_DEPTH_COMPONENT32F, {.filt = GL_NEAREST}).id; static const signed char ax[6][9] = {{0, 0, -1, 0, -1, 0, 1, 0, 0}, {0, 0, 1, 0, -1, 0, -1, 0, 0}, {1, 0, 0, 0, 0, 1, 0, 1, 0}, {1, 0, 0, 0, 0, -1, 0, -1, 0}, {1, 0, 0, 0, -1, 0, 0, 0, 1}, {-1, 0, 0, 0, -1, 0, 0, 0, -1}};
  for (int i = 0; i < 6; i++) { for (int d = 0; d < 2; d++) { GLuint f; glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_CUBE_MAP_POSITIVE_X + i, E.t, 0); if (!d) glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, E.z, 0); (d ? E.f[i].b : E.f[i].a) = f; } auto *a = ax[i]; E.f[i].R = {{double(a[0]), double(a[3]), -double(a[6]), double(a[1]), double(a[4]), -double(a[7]), double(a[2]), double(a[5]), -double(a[8])}}; } bindTex(25, 0, C);
}
#ifdef __EMSCRIPTEN__ // WebGL 2 has no textures with several samples per pixel, only renderbuffers
GLuint Renderer::msTex(int a, int b) { GLuint t; glGenRenderbuffers(1, &t); glBindRenderbuffer(GL_RENDERBUFFER, t); glRenderbufferStorageMultisample(GL_RENDERBUFFER, msN, GL_RGBA16F, a, b); return t; }
void Renderer::msAttach(GLuint t) { glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, t); }
#else
GLuint Renderer::msTex(int a, int b) { GLuint t; glGenTextures(1, &t); glActiveTexture(GL_TEXTURE29); glBindTexture(GL_TEXTURE_2D_MULTISAMPLE, t); glTexImage2DMultisample(GL_TEXTURE_2D_MULTISAMPLE, msN, GL_RGBA16F, a, b, GL_TRUE); return t; }
void Renderer::msAttach(GLuint t) { glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D_MULTISAMPLE, t, 0); }
#endif
void Renderer::resize() {
  const double dpr = std::min(view_scale(), q.dpr), css = view_scale(); outW = view_w(); outH = view_h(); const double s = q.scale * autoScale * dpr / css; const int W = std::max(64, int(jsRound(outW * s))), Hh = std::max(64, int(jsRound(outH * s))); scNow = autoScale; if (W == w && Hh == h) return; w = W; h = Hh;
  if (!rtT.empty()) { glDeleteTextures(int(rtT.size()), rtT.data()); glDeleteFramebuffers(int(rtF.size()), rtF.data()); glDeleteRenderbuffers(int(rtR.size()), rtR.data()); } rtT.clear(); rtF.clear(); rtR.clear();
  auto T = [&](int a, int b, GLenum f = GL_RGBA16F, GLenum fl = GL_LINEAR) { GLuint t = mkTex(a, b, f, {.filt = fl}).id; rtT.push_back(t); return t; }; auto Fb = [&](std::initializer_list<GLuint> t, GLuint d = 0) { GLuint f = mkFbo(t, d); rtF.push_back(f); return f; }; auto RT = [&](int a, int b) { GLuint t = T(a, b); return Rgba{t, Fb({t}), a, b}; };
  GLint sm = 0; glGetIntegerv(GL_MAX_SAMPLES, &sm); sm = std::min(sm, q.msaa); auto rb = [&](GLenum f) { GLuint r; glGenRenderbuffers(1, &r); glBindRenderbuffer(GL_RENDERBUFFER, r); glRenderbufferStorageMultisample(GL_RENDERBUFFER, sm, f, w, h); rtR.push_back(r); return r; }; msN = std::max(sm, 1); msT = msTex(w, h); (WEB ? rtR : rtT).push_back(msT); GLuint d = rb(GL_DEPTH_COMPONENT32F);
  glGenFramebuffers(1, &fMS); rtF.push_back(fMS); glBindFramebuffer(GL_FRAMEBUFFER, fMS); msAttach(msT); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, d);
  col.t = T(w, h); dep.t = T(w, h, GL_DEPTH_COMPONENT32F, GL_NEAREST); fRes = Fb({col.t}, dep.t); ac_ = RT(w, h); cmp = RT(w, h); tr = RT(w, h); see = RT(w, h); hi = RT(w, h); fHiD = Fb({hi.t}, dep.t);
  cw = (w + q.cdiv - 1) / q.cdiv; chh = (h + q.cdiv - 1) / q.cdiv; tCl = T(cw, chh); tCd = T(cw, chh); fCl = Fb({tCl, tCd}); for (auto &x : hist) x = RT(cw, chh); for (int i = 1; i <= 6; i++) bloom[i - 1] = RT(std::max(2, w >> i), std::max(2, h >> i)); ray = RT(std::max(2, w >> 2), std::max(2, h >> 2)); reset = true;
}
