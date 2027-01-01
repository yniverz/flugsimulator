// Shapes of the clouds (tools/patches_clouds.js): a map of bases and tops, 128 km around the camera. From the big to the small: what the weather is like in a region, how the clouds are grouped there, then every single one as a heap of domes.
// It is drawn by the graphics card and travels with the wind. A new one is made when the camera has flown some kilometres or the wind has carried the clouds to another place; in slices, so that no picture takes noticeably longer.
// The program reads the middle half back for its own questions: is the plane in a cloud, does the sun shine on it, does it rain here.
#include "renderer.h"
#include <cstring>
static void uni(const Program &u, const char *n, double a, double b, double c, double d) { glUniform4f(u[n], float(a), float(b), float(c), float(d)); }
static void unit(int u, GLuint t) { bindTex(u, t); }
void Renderer::cloudTick(const V3 &cam, double dt) {
  CloudMap &c = shp; const SkyEnv &e = env; c.age += dt; cloudRead(false); if (!c.want || (!wx.on && (e.cover < .01 || e.storm > .5))) { c.on = false; c.step = -1; return; } // thunderstorms of the menu keep the old clouds for now
  const double px = cam.x - cx, pz = cam.z - cz, off = jsMax(std::fabs(px - c.ox - SHP / 2), std::fabs(pz - c.oz - SHP / 2)); /* place in the pattern, distance from the middle of the map */ const bool other = wx.on != c.upper || (!wx.on && (e.cover != c.was.cover || e.base != c.was.base || e.top != c.was.top || e.rain != c.was.rain)), first = !c.on || other || c.land != world || off > 20000; // all at once
  if (c.step < 0 || first) {
    const bool far = off > 3000, drift = hyp(cx - c.dx, cz - c.dz) > 400, news = wx.on && wx.n * 1000 + int(wx.fade * 20) != c.oldCells; if (!first && !far && !((drift || news) && c.age > 1)) return;
    if (!c.rec) { c.rec = mkTex(256, 128, GL_RGBA16F); c.fld = mkTex(512, 512, GL_RGBA16F); c.sh = mkTex(SHN, SHN, GL_RGBA16F); c.shm = mkTex(SHM, SHM, GL_RGBA16F); c.cpu = mkTex(SHR, SHR, GL_RGBA32F); c.f[0] = mkFbo({c.fld.id}); c.f[1] = mkFbo({c.sh.id}); c.f[2] = mkFbo({c.shm.id}); c.f[3] = mkFbo({c.cpu.id}); glGenBuffers(1, &c.pbo); }
    c.nx = std::floor((px - SHP / 2) / 500) * 500; c.nz = std::floor((pz - SHP / 2) / 500) * 500; c.dx = cx; c.dz = cz; c.was = e; c.age = 0; c.land = world; c.oldCells = wx.n * 1000 + int(wx.fade * 20); c.step = 0;
    if (wx.on) { wx.regions(c.in, c.bd); c.nlo = 1e9; c.nhi = 0; for (size_t i = 0; i < c.bd.size(); i += 2) if (c.bd[i] < 29000) { c.nlo = jsMin(c.nlo, c.bd[i]); c.nhi = jsMax(c.nhi, c.bd[i + 1]); } if (c.nhi <= 0) { c.nlo = 1000; c.nhi = 2000; } }
    else { const double v = clamp((e.cover - .18) / .74, 0, 1), s = e.rain > .1 ? 1 : std::pow(v, 2.3), kind = jsMax(smooth(.72, .94, s), 0); c.in.assign(256 * 128 * 4, 0); for (int i = 0; i < 256 * 128; i++) { float *q = &c.in[size_t(i) * 4]; q[0] = i % 256 < 128 ? float(s) : 0; q[1] = float(e.base); q[2] = float(kind > .5 ? e.top : lerp(e.base, e.top, .92)); q[3] = float(kind); } c.nlo = e.base - 120; c.nhi = e.base + (e.top - e.base) * 1.3 + 350; }
    unit(13, c.rec.id); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 256, 128, GL_RGBA, GL_FLOAT, c.in.data());
  }
  const double wl = hyp(wx.on ? wx.drift.mean(300).x : world->weather.mean(300).x, wx.on ? wx.drift.mean(300).z : world->weather.mean(300).z); const V3 wd = wl > .5 ? (wx.on ? wx.drift.mean(300) : world->weather.mean(300)) * (1 / wl) : V3{1, 0, 0}; static constexpr int BANDS = 12; glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST); bindTex(1, map.noise.id); bindTex(2, map.height.id);
  auto gen = [&](const Program &u, int md) { uni(u, "uA", c.nx, c.nz, SHP, 0); uni(u, "uO", c.dx, c.dz, wd.x, wd.z); uni(u, "uP", wx.on ? wx.x0 : 0, wx.on ? wx.z0 : 0, 1 / (wx.on ? wx.cell * WxMap::N : SHP), world->real ? 0 : 1); glUniform1f(u["uMd"], float(md)); };
  do { const int s = c.step++; // the steps: order, bands of the low clouds, the ones above, and all of it at once into the map that the pictures use
    if (s == 0) { const Program &u = useProg(P_cfld); gen(u, 0); unit(13, c.rec.id); fullPass(c.f[0], 512, 512); }
    else if (s <= BANDS) { const Program &u = useProg(P_cshp); gen(u, 0); unit(13, c.rec.id); unit(14, c.fld.id); glEnable(GL_SCISSOR_TEST); glScissor(0, (s - 1) * SHN / BANDS, SHN, s * SHN / BANDS - (s - 1) * SHN / BANDS); fullPass(c.f[1], SHN, SHN); glDisable(GL_SCISSOR_TEST); }
    else if (s == BANDS + 1) { if (wx.on) { const Program &u = useProg(P_cshp); gen(u, 1); unit(13, c.rec.id); unit(14, c.fld.id); fullPass(c.f[2], SHM, SHM); } }
    else {
      const Program &u = useProg(P_cfin); gen(u, 0); glBindFramebuffer(GL_FRAMEBUFFER, fSky); unit(13, c.sh.id); glViewport(1024, 0, SHN, SHN); fullPassHere(); if (wx.on) { unit(13, c.shm.id); glViewport(0, 1024, SHM, SHM); fullPassHere(); unit(16, tSky); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 256, 128, 128, GL_RGBA, GL_FLOAT, c.bd.data()); }
      gen(u, 1); unit(13, c.sh.id); unit(14, c.shm.id); fullPass(c.f[3], SHR, SHR); glBindFramebuffer(GL_READ_FRAMEBUFFER, c.f[3]); glBindBuffer(GL_PIXEL_PACK_BUFFER, c.pbo); glBufferData(GL_PIXEL_PACK_BUFFER, SHR * SHR * 16, nullptr, GL_STREAM_READ); glReadPixels(0, 0, SHR, SHR, GL_RGBA, GL_FLOAT, nullptr); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
      c.ox = c.nx; c.oz = c.nz; c.lo = c.nlo; c.hi = c.nhi; c.on = true; c.upper = wx.on; c.qx = c.nx + SHP / 4; c.qz = c.nz + SHP / 4; c.wait = 1; c.step = -1; if (first) cloudRead(true); }
  } while (first && c.step >= 0);
}
void Renderer::cloudRead(bool now) { // some pictures later, so that nothing has to wait for the graphics card
  CloudMap &c = shp; if (!c.wait || (!now && ++c.wait < 5)) return; c.wait = 0; c.px.resize(size_t(SHR) * SHR * 4); glBindBuffer(GL_PIXEL_PACK_BUFFER, c.pbo); glGetBufferSubData(GL_PIXEL_PACK_BUFFER, 0, GLsizeiptr(c.px.size() * 4), c.px.data()); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); c.rx = c.qx; c.rz = c.qz;
}
bool Renderer::shapeAt(double x, double z, double o[4]) const {
  const CloudMap &c = shp; if (c.px.empty()) return false; const double g = SHP / 2 / SHR, u = (x - cx - c.rx) / g - .5, v = (z - cz - c.rz) / g - .5; if (!(u >= 0 && v >= 0 && u < SHR - 1 && v < SHR - 1)) return false; const int i = int(u), j = int(v); const double a = u - i, b = v - j; const float *p = &c.px[size_t(j * SHR + i) * 4], *q = p + SHR * 4; for (int k = 0; k < 4; k++) o[k] = lerp(lerp(p[k], p[k + 4], a), lerp(q[k], q[k + 4], a), b); return true;
}
double Renderer::coverAt(double x, double z, int m) const { double o[4]; return shapeAt(x, z, o) ? smooth(30, 280, o[m * 2] - o[m * 2 + 1]) : 0; }
