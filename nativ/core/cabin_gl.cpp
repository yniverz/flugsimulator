#include "renderer.h"
#include "plane.h"
#include "cabinlight.h"
#include "bakecache.h"
#include <algorithm>
#include <cstring>
// The cockpit from the pilot's eye: a shadow map of its own, contact shadows, the light grid (cabinlight.cpp) and the glass. Shaders: cockpitLight() in tools/patches_planes.js
static void tex3(GLuint &t, int unit, const int *n, GLenum ifmt, GLenum fmt, const float *v) { if (!t) glGenTextures(1, &t); glActiveTexture(GLenum(GL_TEXTURE0 + unit)); glBindTexture(GL_TEXTURE_3D, t); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage3D(GL_TEXTURE_3D, 0, ifmt, n[0], n[1], n[2], 0, fmt, GL_FLOAT, v); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAX_LEVEL, 0); for (GLenum k : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, k, GL_LINEAR); for (GLenum k : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, k, GL_CLAMP_TO_EDGE); }
void Renderer::cabinParts(TypeGfx &o, Model &m) { // keeps the triangles of the cockpit until the light in it is worked out; the glass becomes parts of its own, called ~name
  bool own = false; for (auto &[k, mb] : m.parts) {
    const bool in = !o.cpu.count(k) && !seeThrough(k) && k != "disc"; const std::vector<float> &v = in ? mb.v : o.cpu[k]; if (!in && !o.cpu.count(k)) continue; std::vector<float> g; for (size_t i = 0; i + 27 <= v.size(); i += 27) if (int(v[i + 8] + .5f) == 61) g.insert(g.end(), v.begin() + i, v.begin() + i + 27); if (g.size()) { o.glassM["~" + k] = mesh(g); own |= in; } if (in) o.raw[k] = std::move(mb.v); }
  if (!own) if (auto it = o.p->sec.find("cockpit"); it != o.p->sec.end()) { MB g; for (auto &s : it->second) if (s.k == "pane" && s.a.size() >= 12) for (int sd : {1, -1}) { V3 c[4]; for (int i = 0; i < 4; i++) c[i] = {s.n(i * 3) * sd, s.n(i * 3 + 1), s.n(i * 3 + 2)}; g.quad(c[0], c[1], c[2], c[3], 61); } if (g.v.size()) o.glassM["~"] = mesh(g.v); } // the panes the rain runs over
}
// The light grid is worked out beside the game: at first a guess, then a rough one, then the final one, each fading into the next. On disk it is kept for the next start
static std::string gridText(const LightGrid &g) { std::string d; auto put = [&](const void *p, size_t n) { d.append(static_cast<const char *>(p), n); }; put(g.n, sizeof g.n); for (const V3 *v : {&g.lo, &g.mid, &g.lp[0], &g.lp[1], &g.lp[2]}) put(v, sizeof(V3)); for (const double *x : {&g.cell, &g.rad, &g.gain, &g.shield}) put(x, 8); d += g.strip ? '1' : '0'; for (auto *v : {&g.v, &g.lamp}) for (float x : *v) { const uint16_t h = halfOf(x); put(&h, 2); } return d; }
static bool gridOf(const std::string &d, LightGrid &g) {
  size_t at = 0; auto get = [&](void *p, size_t n) { if (at + n > d.size()) return false; memcpy(p, &d[at], n); at += n; return true; }; if (!get(g.n, sizeof g.n)) return false; for (V3 *v : {&g.lo, &g.mid, &g.lp[0], &g.lp[1], &g.lp[2]}) if (!get(v, sizeof(V3))) return false; for (double *x : {&g.cell, &g.rad, &g.gain, &g.shield}) if (!get(x, 8)) return false; char c = 0; if (!get(&c, 1)) return false; g.strip = c == '1'; for (int k : g.n) if (k < 1 || k > 1000) return false;
  const size_t N = size_t(g.n[0]) * size_t(g.n[1]) * size_t(g.n[2]) * 4; if (d.size() - at != N * 4) return false; for (auto *v : {&g.v, &g.lamp}) { v->resize(N); for (float &x : *v) { uint16_t h; get(&h, 2); x = floatOf(h); } } return true;
}
void Renderer::rawDone(TypeGfx &t) { const auto d = decks.find(t.p); if ((d != decks.end() && d->second.done) || !deckCan(*t.p)) t.raw.clear(); } // the flight deck seen from outside (deck_gl.cpp) needs the triangles of the cockpit too
struct CabinFade { LightGrid from, to; int has = 0; double k = 1, t = 0; };
static void gridShow(Cabin &C, const LightGrid &g) { tex3(C.vol, 14, g.n, GL_RGBA16F, GL_RGBA, g.v.data()); tex3(C.vol2, 13, g.n, GL_RGBA16F, GL_RGBA, g.lamp.data()); C.lo = g.lo; C.cell = g.cell; for (int k = 0; k < 3; k++) C.n[k] = g.n[k]; C.mid = g.mid; C.rad = g.rad; C.gain = g.gain; for (int k = 0; k < 3; k++) C.lp[k] = g.lp[k]; C.strip = g.strip; C.shield = g.shield; }
static LightGrid gridMix(const LightGrid &a, const LightGrid &b, double k) { LightGrid o = b; for (size_t i = 0; i < o.v.size(); i++) { o.v[i] = float(lerp(a.v[i], b.v[i], k)); o.lamp[i] = float(lerp(a.lamp[i], b.lamp[i], k)); } o.gain = lerp(a.gain, b.gain, k); o.shield = lerp(a.shield, b.shield, k); for (int i = 0; i < 3; i++) o.lp[i] = V::lerp(a.lp[i], b.lp[i], k); return o; }
void Renderer::cabinGrid(const std::vector<PartDraw> &ps, bool look) { // look: go on with it now, otherwise it is only prepared
  Cabin &C = ty->cab; if (C.ready) return; if (!C.job) {
    const BakeFile f = surfAll ? BakeFile{} : bakeFile(*ty->p, "cockpit", qi, full); std::string d; LightGrid g; if (bakeLoad(f, d) && gridOf(d, g)) { gridShow(C, g); C.ready = true; rawDone(*ty); return; }
    std::vector<CabinPart> l; for (auto &p : ps) if (auto i = ty->raw.find(p.k); i != ty->raw.end()) l.push_back({&i->second, p.m, true}); else if (auto j = ty->cpu.find(p.k); j != ty->cpu.end() && p.k != "prop") l.push_back({&j->second, p.m, false});
    C.job = cabinStart(ty->p->look.u, ty->eye, l, qi, ty->p->jet && !ty->p->small(), surfAll, [f](const LightGrid &r) { bakeSave(f, gridText(r)); }, ty->strip); rawDone(*ty); C.fade = std::make_shared<CabinFade>(); if (!surfAll) { C.fade->to = cabinGuess(*C.job); gridShow(C, C.fade->to); } }
  if (!look) return; CabinFade &F = *C.fade; const double dt = clamp(time - F.t, 0, .1); F.t = time; const int has = cabinHas(C.job, .006);
  if (has > F.has) { const LightGrid &g = cabinLight(*C.job, has < 2); if (surfAll) F.k = 1, F.to = g, gridShow(C, g); else { F.from = cabinOn(F.k < 1 ? gridMix(F.from, F.to, smooth(0, 1, F.k)) : F.to, g); F.to = g; F.k = 0; } F.has = has; }
  if (F.k < 1) { F.k = cabOn ? jsMin(F.k + dt, 1) : 1; if (F.k < 1) gridShow(C, gridMix(F.from, F.to, smooth(0, 1, F.k))); else gridShow(C, F.to); }
  if (F.has == 2 && F.k >= 1) { platLog(("cockpit light: " + std::to_string(int(F.to.ms)) + " ms, " + std::to_string(F.to.open) + " points").c_str()); C.ready = true; C.job = nullptr; C.fade = nullptr; }
}
void Renderer::bakeTick(const Scene &S, double dt) { // what is worked out beside the game: the light in the cockpit first when somebody sits in it, otherwise the shading outside
  Aircraft &ac = *S.ac; const bool in = S.inside && !S.wreck && !ac.hidden, first = !ty->cab.job && !ty->cab.ready; const int q0 = qi; surfaceTick(dt, R3::tmul(Q::mat(S.q), S.cam - S.pos), in && !surfAll && !ty->cab.ready);
  cabOn = false; if (!in && !surfAll && !ty->cab.ready && !S.wreck && !ac.hidden) { const auto b = bakes.find(ty->p); const bool idle = b == bakes.end() || !b->second || surfaceKnown(ty->p) > 0; if (first || idle) { qi = full ? qi : 0; cabinGrid(planeParts(*ac.pl, ac, true), idle); qi = q0; } }
}
void Renderer::cabinDraw(const std::vector<PartDraw> &ps, const Mat4 &model, int mode) { // depth only
  const Program &u = useProg(P_aci); uM(u["uModel"], model); glUniform1i(u["uPass"], mode); glUniform1f(u["uCurv"], 0); glUniform1f(u["uMode"], float(mode)); glUniform1f(u["uPush"], float(.12 / (2 * cabS.dep))); glUniform4fv(u["uG[0]"], NUG, ty->p->look.u); const GLint l = u["uPart"]; for (auto &p : ps) { if ((p.k == "prop" && rpm > (mode ? 300 : 450)) || seeThrough(p.k)) continue; auto g = ty->m.find(p.k); if (g == ty->m.end()) continue; uM(l, p.m); glBindVertexArray(g->second.vao); glDrawArrays(GL_TRIANGLES, 0, g->second.n); }
}
void Renderer::cabinShadow(const std::vector<PartDraw> &ps, const Mat4 &model, const V3 &aRel, const Mat3 &Ra) {
  cabinGrid(ps, true); Cabin &C = ty->cab; auto &I = cabS; if (!I.f) { glGenFramebuffers(1, &I.f); glBindFramebuffer(GL_FRAMEBUFFER, I.f); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, tCas, 0, 3); glDrawBuffer(GL_NONE); glReadBuffer(GL_NONE); } // the fourth layer of the cascades
  I.dep = jsMax(ty->p->look.sh * 1.7, C.rad * 2); I.m = shadowMat(lt.dir, aRel + R3::mul(Ra, C.mid), C.rad, I.dep); float o[16]; memcpy(o, F + 48, sizeof o); fset(F, 48, I.m); setUbo(F, 64); glBindFramebuffer(GL_FRAMEBUFFER, I.f); glViewport(0, 0, q.sh, q.sh); glClear(GL_DEPTH_BUFFER_BIT); glPolygonOffset(1.2f, 2); cabinDraw(ps, model, 1); memcpy(F + 48, o, sizeof o); setUbo(F, 64);
}
void Renderer::cabinDepth(const std::vector<PartDraw> &ps, const Mat4 &model, double tx, double ty_) { // depth of what the pilot sees, then the contact shadows; expects the projection of the cockpit in the frame data
  auto &I = cabS; if (!qi) return; if (I.w != w || I.h != h) { if (I.fd) { for (GLuint f : {I.fd, I.ao.f, I.ao2.f}) glDeleteFramebuffers(1, &f); for (GLuint t : {I.td, I.ao.t, I.ao2.t}) glDeleteTextures(1, &t); } I.w = w; I.h = h; I.td = mkTex(w, h, GL_DEPTH_COMPONENT24, {.filt = GL_NEAREST}).id; I.fd = mkFbo({}, I.td); for (Rgba *r : {&I.ao, &I.ao2}) { r->t = mkTex(w, h, r == &I.ao2 ? GL_RG16F : GL_R8).id; r->f = mkFbo({r->t}); r->w = w; r->h = h; } }
  glEnable(GL_DEPTH_TEST); glDepthMask(GL_TRUE); glBindFramebuffer(GL_FRAMEBUFFER, I.fd); glViewport(0, 0, w, h); glClear(GL_DEPTH_BUFFER_BIT); cabinDraw(ps, model, 0); glDisable(GL_DEPTH_TEST); const PlaneLook &k = ty->p->look; bindTex(13, I.td); { const Program &u = useProg(P_sao); u4(u["uQ"], tx, ty_, k.nearZ, k.farZ); fullPass(I.ao.f, w, h); } bindTex(14, I.ao.t); { const Program &u = useProg(P_saob); u4(u["uQ"], tx, ty_, k.nearZ, k.farZ); fullPass(I.ao2.f, w, h); } glEnable(GL_DEPTH_TEST);
}
void Renderer::cabinU(const Program &u, bool glass) { // uniforms of P_ac for the picture from the pilot's eye
  const Cabin &C = ty->cab; auto &I = cabS; if (!cabOn || !C.vol) { u4(u["uRm"], 0, 0, 0, 0); return; } bindTex(14, C.vol, GL_TEXTURE_3D); bindTex(13, C.vol2, GL_TEXTURE_3D); bindTex(22, qi ? I.ao2.t : 0); const double E = C.rad, tx = 2 * E / q.sh; uM(u["uShI"], I.m); // shadow edge: 3 to 4 mm close by, 9 mm half a metre and more behind (the sun is half a degree wide)
  glUniform1f(u["uOut"], 0); u4(u["uRm"], 1, tx * .9, (.0012 + tx * .4) / (2 * I.dep), qi ? 1 : 0); u4(u["uRm2"], jsMax(.003, tx * 1.6) / (2 * E), .0085 / (2 * E), .45 / (2 * I.dep), C.gain); u4(u["uVolO"], C.lo.x, C.lo.y, C.lo.z, C.cell); u4(u["uVolS"], C.n[0], C.n[1], C.n[2], glass ? 1 : 0); float l[20] = {}; if (ty->strip.size() > 3) for (int k = 0; k < 2; k++) { const V3 &e = ty->strip[size_t(k) + 2]; fset(l, 12 + k * 4, {e.x, e.y, e.z, 1}); } fset(l, 0, {C.lp[0].x, C.lp[0].y, C.lp[0].z, C.shield, C.lp[1].x, C.lp[1].y, C.lp[1].z, C.strip ? 1. : 0., C.lp[2].x, C.lp[2].y, C.lp[2].z, 0}); glUniform4fv(u["uLmp[0]"], 5, l);
}
void Renderer::cabinGlass(const std::vector<PartDraw> &ps, const Mat4 &model, double inV, double sunV) {
  if (!cabOn || ty->glassM.empty()) return; beginAc(model, 0, inV, ty->p->look.base, ty->p->look.amb, 0, sunV); cabinU(useProg(P_ac), true); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); glDepthMask(GL_FALSE); auto one = [&](const std::string &k, const Mat4 &m) { auto g = ty->glassM.find(k); if (g == ty->glassM.end()) return; uM(uPart, m); glBindVertexArray(g->second.vao); glDrawArrays(GL_TRIANGLES, 0, g->second.n); };
  for (auto &p : ps) one("~" + p.k, p.m); one("~", {}); glDepthMask(GL_TRUE); glDisable(GL_BLEND);
}
