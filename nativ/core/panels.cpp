#include "game.h"
#include "panels.h"
#include "plane.h"
// textures for the cockpits, lettering on hulls and runways
static std::map<const Plane *, std::unique_ptr<Panel>> PN; static World *PW;
static GLuint canvasTex(const Canvas &c) { Tex t = mkTex(c.w, c.h, GL_RGBA8, {.mip = true, .data = c.px.data()}); genMip(t); return t.id; }
static GLuint label(int w, int h, void (*f)(Ctx2D &, const Plane *), const Plane *p) { Canvas c(w, h); Ctx2D g(c); g.fillStyle(rgb(0)); g.fillRect(0, 0, w, h); g.fillStyle(rgb(0xffffff)); g.s.al = A_CENTER; g.s.base = B_MIDDLE; f(g, p); return canvasTex(c); }
void Renderer::panelTex(TypeGfx &t) {
  PW = world; const Plane &p = *t.p; auto &pn = PN[t.p]; if (p.disp == "airbus") pn = std::make_unique<GlassPanel>(*PW); else if (p.disp == "boeing") pn = std::make_unique<BoeingPanel>(*PW); else if (p.disp == "fighter") pn = std::make_unique<FighterPanel>(*PW); else if (p.dials()) pn = std::make_unique<DialPanel>(*PW); else pn = std::make_unique<Panel>(*PW); pn->pl = &p; pn->init(); t.tex = canvasTex(pn->full); if (t.artC.w) { t.art = canvasTex(t.artC); t.artC = Canvas(); }
  t.reg = p.jet ? label(1024, 256, [](Ctx2D &g, const Plane *p) { g.font(F_UI, 700, 118); g.fillText(p->look.title, 512, 68, 1010); g.font(F_HELV, 700, 104); g.fillText(p->look.reg, 256, 196, 490); }, &p) : label(512, 80, [](Ctx2D &g, const Plane *p) { g.font(F_HELV, 700, 78); g.fillText(p->look.reg, 256, 44, 490); }, &p);
}
void Renderer::initPanelTex() { PW = world;
  bindTex(5, dig = label(128, 1024, [](Ctx2D &g, const Plane *) { g.font(F_HELV, 700, 118); for (int i = 0; i < NAIR; i++) for (int e = 0; e < 2; e++) { g.save(); g.translate(64, (i * 2 + e) * 128 + 64); g.scale(1, -1); g.fillText(fmt("%02.0f", jsRound(wrap360(AIRPORTS[i].hdg + e * 180) / 10)), 0, 6, 120); g.restore(); } }, nullptr));
}
GLuint runwayLetters(const std::vector<std::string> &n) { // 16 lines: number, below it (closer to the threshold) L, R or C
  Canvas c(128, 2048); Ctx2D g(c); g.fillStyle(rgb(0)); g.fillRect(0, 0, 128, 2048); g.fillStyle(rgb(0xffffff)); g.s.al = A_CENTER; g.s.base = B_MIDDLE; for (size_t i = 0; i < n.size() && i < 16; i++) { const bool two = n[i].size() > 2; g.save(); g.translate(64, double(i) * 128 + 64); g.scale(1, -1); g.font(F_HELV, 700, two ? 74 : 118); g.fillText(n[i].substr(0, 2), 0, two ? -30 : 6, 120); if (two) g.fillText(n[i].substr(2), 0, 36, 120); g.restore(); } return canvasTex(c);
}
void Renderer::panelsFor(World *w) { PW = w; for (auto &[p, pn] : PN) { if (p->disp == "airbus") pn = std::make_unique<GlassPanel>(*w); else if (p->disp == "boeing") pn = std::make_unique<BoeingPanel>(*w); else if (p->disp == "fighter") pn = std::make_unique<FighterPanel>(*w); else if (p->dials()) pn = std::make_unique<DialPanel>(*w); else pn = std::make_unique<Panel>(*w); pn->pl = p; pn->init(); } } // the maps in the cockpits show another world from now on
const Canvas &panelCanvas(const Plane &q, int k) { Panel &p = *PN[&q]; return k == 0 ? p.dyn : k == 1 ? p.cmp : p.full; }
double panelMs[2];
void Game::drawPanels() {
  Aircraft &a = *ac; const bool j = jet(); PanelIn S; S.time = R.env.hour; S.navi = navi.r ? &navi : nullptr; S.fms = fms.r.p.size() > 1 && fms.kind() ? &fms : nullptr; S.nav = &nav; S.ap = ap.get(); S.stallWarn = stallWarn; S.ll = ll; S.cp = &cp; S.now = platNow() + 1e-3; S.range = mapRange; S.gun = pl().guns ? &gs : nullptr; if (!cam) S.head = head + V3{std::sin(look[0]) * -.05, 0, 0}; static Sound *sn; sn = &snd; S.chime = [](const char *k) { sn->chime(k); }; if (cam != 0) S.chime = [](const char *) {}; /* drawn once for the look from outside */ S.gpws = j && !a.onGround && a.agl < 150 && a.gearPos < .9 && a.vs < 0 && a.airTime > 40;
  Panel &p = *PN[a.pl]; const double t0 = platNow(); p.draw(a, S, 1 / 30.); panelMs[0] += (platNow() - t0) * 1000; panelMs[1]++; if (noRender) return; bindTex(11, R.type(*a.pl).tex); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, p.dyn.w, p.dyn.h, GL_RGBA, GL_UNSIGNED_BYTE, p.dyn.px.data()); if (p.cmpDirty) glTexSubImage2D(GL_TEXTURE_2D, 0, p.cmpX, p.cmpY, p.cmp.w, p.cmp.h, GL_RGBA, GL_UNSIGNED_BYTE, p.cmp.px.data()); glGenerateMipmap(GL_TEXTURE_2D);
}
