#include "renderer.h"
#include "plane.h"
#include "deck.h"
#include <algorithm>
#include <cstring>
#ifndef __EMSCRIPTEN__
#include <atomic>
#include <thread>
#endif
// The flight deck seen from outside: when it is drawn, in how much detail, its light and the glass. The mesh is worked out in deck.cpp, the shaders are in tools/patches_deck.js
static const char *const COCKPIT_LESS[] = {"prop", "disc"};
struct DeckJob { DeckMesh D; std::map<std::string, Mat4> pose; bool ok = false; double ms = 0;
#ifndef __EMSCRIPTEN__
  std::atomic<bool> ready{false}; std::thread t; ~DeckJob() { if (t.joinable()) t.join(); }
#else
  bool ready = false;
#endif
};
bool Renderer::deckCan(const Plane &p) { const float *u = p.look.u; return u[40] < -.01f || u[56 * 4 + 3] > .01f; } // it has painted cockpit windows
const DeckGfx &Renderer::deckOf(TypeGfx &t) { // worked out when somebody comes close to the plane for the first time, beside the pictures; until then the windows stay painted
  DeckGfx &d = decks[t.p]; if (d.done) return d; if (!d.job) { d.job = std::make_shared<DeckJob>(); DeckJob &j = *d.job; const auto ac = makeAircraft(*t.p); ac->gearPos = 1; for (auto &q : planeParts(*t.p, *ac, true)) j.pose[q.k] = q.m; ac->gearPos = 0; for (auto &q : planeParts(*t.p, *ac, true)) if (const auto i = j.pose.find(q.k); t.cpu.count(q.k) && i != j.pose.end() && memcmp(&i->second, &q.m, sizeof(Mat4))) j.pose.erase(i); /* doors of the gear are painted like the hull, but they are not part of it */ if (t.men.size()) { t.raw["pilots"] = std::move(t.men); t.men.clear(); j.pose["pilots"] = {}; } const Plane *p = t.p; const auto *raw = &t.raw, *cpu = &t.cpu; const double small = full ? .008 : .02; auto run = [&j, p, raw, cpu, small] { const double t0 = platNow(); j.ok = buildDeck(*p, j.pose, *raw, *cpu, small, j.D); j.ms = (platNow() - t0) * 1000; j.ready = true; };
#ifndef __EMSCRIPTEN__
    if (surfAll) run(); else j.t = std::thread(run);
#else
    run(); // no threads in the browser
#endif
  } if (!d.job->ready) return d; const auto job = std::move(d.job); d.job.reset(); const DeckMesh &D = job->D; d.done = true; if (t.cab.job || t.cab.ready) t.raw.clear(); if (!job->ok) return d;
  d.on = true; d.fade = surfAll ? 1 : 0; d.in = mesh(D.in); d.shell = mesh(D.shell); d.pane = mesh(D.pane); d.lod = D.lod; d.mid = D.mid; d.rad = D.rad; d.w = D.w; d.back = D.back + .12; d.mat = int(D.pane[8] + .5f); d.sx = D.sx; d.eye = {t.eye.x * D.sx, t.eye.y, t.eye.z};
  for (int i = 0; i < 6; i++) { fset(d.pc, i * 4, {D.c[i].x, D.c[i].y, D.c[i].z, D.a[i] > .02 ? D.a[i] : 0}); fset(d.pn, i * 4, {D.n[i].x, D.n[i].y, D.n[i].z, 0}); }
  platLog(fmt("flight deck from outside: %s, %d of %d triangles, width %.2f, %d corners outside the skin by up to %.3f m, %d triangles left out, glass up to %.3f m deep, %.0f ms", t.p->id.c_str(), int(D.in.size() / 27), int(D.all), D.sx, int(D.moved), D.most, int(D.gone), D.deep, job->ms).c_str()); return d;
}
void Renderer::deckTick(double dt) { for (auto &[p, d] : decks) if (d.on) d.fade = jsMin(d.fade + dt * 1.2, 1); } // the paint gives way to the glass within a second
// How wide a cockpit window is in the picture, in pixels; 0: draw it painted. The own plane from 12 pixels on, others from 30; with less detail 40 and 90
double Renderer::deckPx(const Mat4 &m, double inside, double tanH, double H) {
  if (inside > .5 || !deckOn || qi == 0 || !ty->p || !deckCan(*ty->p) || (ty->raw.empty() && !decks.count(ty->p))) return 0;  const V3 e = eyeIn(m); const double k = H / jsMax(tanH * 2, 1e-6), lim = deckFrom(inside); if (.9 / jsMax(V::len(e - ty->eye) - 1.5, .5) * k < lim) return 0; // too far away for any window: nothing has to be built for that
  const DeckGfx &d = deckOf(*ty); if (!d.on) return 0;
  { bool any = false; for (int i = 0; i < 6; i++) if (d.pc[i * 4 + 3] > 0) { const V3 q = e - V3{d.pc[i * 4], d.pc[i * 4 + 1], d.pc[i * 4 + 2]}; any |= V::dot(q, {d.pn[i * 4], d.pn[i * 4 + 1], d.pn[i * 4 + 2]}) > -.17 * V::len(q) - .5; } if (!any) return 0; } // from behind no window is seen
  { const V3 q = V3{m[0], m[1], m[2]} * d.mid.x + V3{m[4], m[5], m[6]} * d.mid.y + V3{m[8], m[9], m[10]} * d.mid.z + V3{m[12], m[13], m[14]}; const double r = d.rad; if (!vis(q.x - r, q.y - r, q.z - r, q.x + r, q.y + r, q.z + r)) return 0; }
  const double px = d.w / jsMax(V::len(e - d.mid) - d.rad * .5, .3) * k; return px < lim ? 0 : px;
}
double Renderer::deckFrom(double inside) const { return inside > -.5 ? full ? 12 : 40 : full ? 30 : 90; }
double Renderer::deckReal(const DeckGfx &d, double px, double inside) const { const double a = deckFrom(inside); return px > 0 ? smooth(a, a * 2, px) * d.fade : 0; }
void Renderer::deckOpen(double px, double inside, int pass) { const Program &u = useProg(pass ? P_acD : P_ac); if (pass && px > 0) glUniform4fv(u["uG[0]"], NUG, ty->p->look.u); u4(u["uDk"], px > 0 ? 1 : 0, msN, px > 0 ? deckReal(decks[ty->p], px, inside) : 0, px > 0 ? decks[ty->p].eye.y - 1.35 : 0); }
void Renderer::deckShadow(Aircraft &ac, const std::vector<PartDraw> &ps, const Mat4 &model, const V3 &aRel, const Mat3 &Ra, double px) { // the shadow map of the cockpit (layer 3 of the cascades, the pilot's view uses the same one), for the own plane close by
  deckSh = 0; deckNear = px >= 40; if (px > 0 && surfAll && deckGrid) cabinGrid(planeParts(*ty->p, ac, true), true); /* test pictures: as after a while in a flight */ if (px < 40 || lt.dir.y < -.05) return; const DeckGfx &D = deckOf(*ty); auto &I = cabS; if (!I.f) { glGenFramebuffers(1, &I.f); glBindFramebuffer(GL_FRAMEBUFFER, I.f); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, tCas, 0, 3); glDrawBuffer(GL_NONE); glReadBuffer(GL_NONE); }
  I.dep = jsMax(ty->p->look.sh * 1.7, D.rad * 2); I.m = shadowMat(lt.dir, aRel + R3::mul(Ra, D.mid), D.rad, I.dep); float o[16]; memcpy(o, F + 48, sizeof o); fset(F, 48, I.m); setUbo(F, 64); glBindFramebuffer(GL_FRAMEBUFFER, I.f); glViewport(0, 0, q.sh, q.sh); glClear(GL_DEPTH_BUFFER_BIT); glPolygonOffset(1.2f, 2);
  const Program &u = useProg(P_aci); uM(u["uModel"], model); glUniform1i(u["uPass"], 1); glUniform1f(u["uCurv"], 0); glUniform1f(u["uMode"], 1); glUniform1f(u["uPush"], 0); glUniform4fv(u["uG[0]"], NUG, ty->p->look.u); const GLint l = u["uPart"]; auto draw = [&](const GMesh &g, const Mat4 &m, int n) { uM(l, m); glBindVertexArray(g.vao); glDrawArrays(GL_TRIANGLES, 0, n); };
  draw(D.shell, {}, D.shell.n); draw(D.in, {}, deckCount(D, .02)); if (D.mat == 0) for (auto &p : ps) { /* a high wing keeps the sun off; the wings of airliners are far away */ if (seeThrough(p.k) || std::any_of(std::begin(COCKPIT_LESS), std::end(COCKPIT_LESS), [&](const char *c) { return p.k == c; })) continue; if (auto g = ty->m.find(p.k); g != ty->m.end()) draw(g->second, p.m, g->second.n); }
  memcpy(F + 48, o, sizeof o); setUbo(F, 64); deckSh = smooth(40, 80, px);
}
int Renderer::deckCount(const DeckGfx &d, double size) { int n = d.in.n; for (auto &[s, k] : d.lod) if (s < size) { n = k; break; } return n; }
void Renderer::drawDeck(const Mat4 &m, double px, int pass, double inside, double curv, double sunV) {
  const DeckGfx &d = deckOf(*ty); const Cabin &C = ty->cab; const bool own = inside > -.5, grid = own && C.vol; const PlaneLook &k = ty->p->look; auto common = [&](const Program &u, double push) { uM(u["uModel"], m); glUniform1f(u["uCurv"], float(curv)); glUniform1f(u["uAerial"], float(curv)); u4(u["uMv"], d.sx, 0, 0, push); u4(u["uAcP"], inside, sunV, panelLight * (own ? 1 : .5 * lt.night), 1); glUniform4fv(u["uG[0]"], NUG, k.u); u4(u["uDk"], 1, msN, deckReal(d, px, inside), d.eye.y - 1.35); glUniform4fv(u["uPc[0]"], 6, d.pc); glUniform4fv(u["uPn[0]"], 6, d.pn); };
  { const Program &u = useProg(P_dkg); common(u, .10); glUniform1i(u["uMd"], 0); glBindVertexArray(d.shell.vao); glDrawArrays(GL_TRIANGLES, 0, d.shell.n); }
  bindTex(11, ty->tex); if (ty->art) bindTex(17, ty->art); if (grid) { bindTex(14, C.vol, GL_TEXTURE_3D); bindTex(13, C.vol2, GL_TEXTURE_3D); } const Program &u = useProg(P_dko); common(u, .02); 
  { static const double DM[] = {0, .22, .75}; const double n = lt.night, e = 1 / jsMax(exp, .05); u4(u["uCk"], integK(k.u, own ? cpS.integ : .6) * lerp(.03, 1, n) * e, (own ? cpS.flood : .35) * n * .26 * e, DM[own ? cpS.dome : 0] * lerp(.25, 1, n) * e, 0); }
  const double sh = own ? deckSh : 0, E = d.rad, tx = 2 * E / q.sh; u4(u["uRm"], grid ? 1 : 0, sh, (.002 + tx * .5) / (2 * jsMax(cabS.dep, 1)), jsMax(.004, tx * 1.6) / (2 * E)); if (sh > 0) uM(u["uShI"], cabS.m); if (grid) u4(u["uVolO"], C.lo.x, C.lo.y, C.lo.z, C.cell); u4(u["uVolS"], jsMax(C.n[0], 1), jsMax(C.n[1], 1), jsMax(C.n[2], 1), d.mat); u4(u["uEy"], d.eye.x, d.eye.y, d.eye.z, grid ? C.shield : d.eye.y - .45); u3(u["uLp"], grid ? V3{C.lp[0].x * d.sx, C.lp[0].y, C.lp[0].z} : V3{0, d.eye.y + .45, d.eye.z + .5});
  { float l[24] = {}; if (ty->spot.size() > 2) { const std::vector<V3> &e = ty->spot; fset(l, 16, {e[0].x * d.sx, e[0].y, e[0].z, e[2].x, e[1].x, e[1].y, e[1].z, 1}); } const std::vector<V3> &s = ty->strip; auto put = [&](int i, V3 a, V3 b) { fset(l, i * 8, {a.x * d.sx, a.y, a.z, 1, b.x * d.sx, b.y, b.z, 1}); }; if (s.size() > 1) put(0, s[0], s[1]); else if (d.mat == 30) put(0, {-.95, d.eye.y - .37, d.eye.z - .38}, {.95, d.eye.y - .37, d.eye.z - .38}); if (s.size() > 3) put(1, s[2], s[3]); glUniform4fv(u["uFs[0]"], 6, l); } // like stripAt() in cabinlight.cpp
  const int n = deckCount(d, d.w / px * (full ? 1.5 : 3)); glBindVertexArray(d.in.vao); glDrawArrays(GL_TRIANGLES, 0, n); if (deckLog) platLog(fmt("deck %s pass %d: %.0f px, %d + %d triangles, grid %d, shadow %.2f", ty->p->id.c_str(), pass, px, n / 3, d.shell.n / 3, int(grid), sh).c_str());
  if (ownTy && ownTy != ty) { bindTex(11, ownTy->tex); if (ownTy->art) bindTex(17, ownTy->art); } if (!pass) deckQ.push_back({&d, ty->p, m, px, inside, curv, sunV, envOn});
}
void Renderer::drawDeckPanes() { // after everything behind the windows; for each plane the far side first
  if (deckQ.empty()) return; glEnable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); glDepthMask(GL_FALSE); const Program &u = useProg(P_dkg);
  for (auto &q : deckQ) { const DeckGfx &d = *q.d; uM(u["uModel"], q.m); glUniform1f(u["uCurv"], float(q.curv)); glUniform1f(u["uAerial"], float(q.curv)); u4(u["uMv"], 1, 0, 0, .004); u4(u["uAcP"], q.inside, q.sun, 0, 1); glUniform4fv(u["uG[0]"], NUG, q.p->look.u); u4(u["uDk"], 1, msN, deckReal(d, q.px, q.inside), d.eye.y - 1.35); glUniform4fv(u["uPc[0]"], 6, d.pc); glUniform4fv(u["uPn[0]"], 6, d.pn); u4(u["uGl"], 0, 0, 0, d.mat ? .72 : .88); u4(u["uEnvM"], q.env, envU.g, env3.n, 1); if (q.env) glUniform3fv(u["uEnvP[0]"], 6, envU.P); glBindVertexArray(d.pane.vao); for (int i : {2, 1}) { glUniform1i(u["uMd"], i); glDrawArrays(GL_TRIANGLES, 0, d.pane.n); } }
  glDepthMask(GL_TRUE); glDisable(GL_BLEND); deckQ.clear();
}
