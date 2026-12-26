#include "mapview.h"
#include "mapgen.h"
#include "platform.h"
#include "realworld.h"
#include <algorithm>
// Colours of the flight radar's map (server/tools/make_map.js): height, forest, fields, houses, water, light from the north west
static const char *VS = GLSL_HEAD "void main(){gl_Position=vec4(vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.),0,1);}";
static const char *FS = GLSL_HEAD R"(uniform highp sampler2D uH;uniform sampler2D uM;uniform float uC,uK,uW;uniform vec2 uZ;out vec4 o;
#define uN ivec2(uZ)
float H(ivec2 c){return texelFetch(uH,c,0).r;}
vec3 land(float h){const vec3 L[7]=vec3[7](vec3(226,232,210),vec3(222,229,202),vec3(224,222,194),vec3(213,202,176),vec3(203,194,180),vec3(226,224,222),vec3(250,250,251));const float A[7]=float[7](0.,150.,500.,1000.,1700.,2300.,3000.);vec3 c=L[0];for(int i=1;i<7;i++)c=mix(c,L[i],clamp((h-A[i-1])/(A[i]-A[i-1]),0.,1.));return c;}
void main(){ivec2 c=ivec2(gl_FragCoord.xy),a=max(c-1,ivec2(0)),b=min(c+1,uN-1);float h=H(c);vec4 m=texture(uM,(vec2(c)+.5)/vec2(uN));vec2 g=vec2(H(ivec2(b.x,c.y))-H(ivec2(a.x,c.y)),H(ivec2(c.x,b.y))-H(ivec2(c.x,a.y)))/(vec2(b-a)*uC)*uK;
vec3 sea=mix(vec3(170,205,224),vec3(138,180,206),sqrt(clamp(-h/110.,0.,1.))),k=land(h);k=mix(k,vec3(178,203,158),m.r*.8);k=mix(k,vec3(236,229,190),m.g*.25);k=mix(k,vec3(214,196,186),m.b);
float s=((g.x+g.y)*.55+.9)/sqrt(dot(g,g)+1.)/.9;k*=1.+clamp((s-1.)*.55,-.42,.16);k=mix(k,sea,max(smoothstep(1.,-1.,h)*(1.-uW),uW*max(smoothstep(.35,.65,m.a),step(h,.2))));o=vec4(k/255.,1);})";
void MapView::paint(Pic &p, const Tex &ht, const Tex &mt, double cell) {
  const KeepTex keep(13, 14, 16); static GLuint prog = 0; if (!prog) { prog = glCreateProgram(); for (int i = 0; i < 2; i++) { const GLuint s = glCreateShader(i ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); glShaderSource(s, 1, i ? &FS : &VS, nullptr); glCompileShader(s); glAttachShader(prog, s); } glLinkProgram(prog); GLint ok = 0; glGetProgramiv(prog, GL_LINK_STATUS, &ok); if (!ok) { char b[800] = ""; glGetProgramInfoLog(prog, 800, nullptr, b); platFatal(b); } }
  auto u = [&](const char *n) { return glGetUniformLocation(prog, n); }; p.t = mkTex(ht.w, ht.h, GL_RGBA8, {.mip = true}); GLuint f = mkFbo({p.t.id}); glUseProgram(prog); bindTex(13, ht.id); bindTex(14, mt.id); glUniform1i(u("uH"), 13); glUniform1i(u("uM"), 14); glUniform1f(u("uC"), float(cell)); glUniform1f(u("uK"), cell > 300 ? 5.f : cell > 100 ? 2.5f : 1.f); glUniform1f(u("uW"), rw ? 1.f : 0.f); glUniform2f(u("uZ"), float(ht.w), float(ht.h));
  glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST); fullPass(f, ht.w, ht.h); glDeleteFramebuffers(1, &f); genMip(p.t);
}
void MapView::show(RealWorld *w) {
  if (started && w == rw && (!w || w->id == id)) return; if ((w != nullptr) != real) { std::swap(at, other); real = w; } if (w && w->id != id) { delTex(base[1].t); for (auto &[k, p] : tiles) delTex(p.t); tiles.clear(); at = {}; id = w->id; } rw = w; started = true; waits = false;
  if (!w) { lim[0] = lim[1] = -W_HALF; lim[2] = lim[3] = W_HALF; if (!base[0].t) { constexpr int n = 2048; Tex a, b; std::vector<float> H; mapSketch(n, a, b, H); base[0] = {{}, -W_HALF - 20, -W_HALF - 20, W_HALF - 20, W_HALF - 20}; paint(base[0], a, b, W_SIZE / n); delTex(a); delTex(b); hn = n / 2; h.resize(size_t(hn) * hn); for (int j = 0; j < hn; j++) for (int i = 0; i < hn; i++) h[size_t(j) * hn + i] = H[size_t(j) * 2 * n + i * 2]; } if (!at.k) fit(-36000, -30000, 24000, 30000, 0); }
}
double MapView::ground(double x, double z) const {
  if (rw) return rw->height(x, z); if (!hn) return 0; const double c = W_SIZE / hn, u = clamp((x + W_HALF) / c, 0, hn - 1.001), v = clamp((z + W_HALF) / c, 0, hn - 1.001); const int i = int(u), j = int(v); const float *p = &h[size_t(j) * hn + i]; return lerp(lerp(p[0], p[1], u - i), lerp(p[hn], p[hn + 1], u - i), v - j);
}
void MapView::keep() { // neither lost in the empty space around the map nor closer than makes sense
  if (!at.k) return; const double w = lim[2] - lim[0], d = lim[3] - lim[1]; at.k = clamp(at.k, jsMin(W / w, H / d) * .7, 1.5); at.cx = clamp(at.cx, lim[0], lim[2]); at.cz = clamp(at.cz, lim[1], lim[3]);
}
void MapView::fit(double x0, double z0, double x1, double z1, double e) { const double w = jsMax(x1 - x0, 6000), d = jsMax(z1 - z0, 6000); at = {(x0 + x1) / 2, (z0 + z1) / 2, jsMin(jsMax(W - 2 * e, 80) / w, jsMax(H - 2 * e, 80) / d)}; keep(); }
void MapView::zoom(double f, double x, double y) { const V2 p = toMap(x, y); at.k *= f; keep(); const V2 q = toMap(x, y); at.cx += p.x - q.x; at.cz += p.y - q.y; keep(); }
void MapView::move(double dx, double dy) { at.cx -= dx / at.k; at.cz -= dy / at.k; keep(); }
void MapView::go(double x, double z, double k) { at.cx = x; at.cz = z; if (k > 0) at.k = k; keep(); }
bool MapView::update(double now) {
  if (!rw) return false; waits = false; if (rw->ov.empty() || !rw->landed) { waits = !rw->failed(); return false; }
  if (!base[1].t) { const int w = rw->ovW, d = rw->ovH_; Tex a = mkTex(w, d, GL_R32F, {.filt = GL_NEAREST, .data = rw->ov.data()}), b = mkTex(w, d, GL_RGBA8, {.data = rw->ovA.data()}); base[1] = {{}, rw->ovX - 320, rw->ovZ - 320, rw->ovX - 320 + w * 640., rw->ovZ - 320 + d * 640.}; paint(base[1], a, b, 640); delTex(a); delTex(b); return true; }
  if (!at.k) { double b[4] = {1e9, 1e9, -1e9, -1e9}; for (auto &f : rw->fields) { b[0] = jsMin(b[0], f.x); b[1] = jsMin(b[1], f.z); b[2] = jsMax(b[2], f.x); b[3] = jsMax(b[3], f.z); } if (rw->fields.empty()) { b[0] = base[1].x0; b[1] = base[1].z0; b[2] = base[1].x1; b[3] = base[1].z1; } lim[0] = b[0] - 80000; lim[1] = b[1] - 80000; lim[2] = b[2] + 80000; lim[3] = b[3] + 80000; fit(b[0], b[1], b[2], b[3]); return true; }
  const double mpp = 1 / at.k; const V2 a = toMap(X, Y), b = toMap(X + W, Y + H); for (int lv = 0; lv < 2; lv++) { // 0: 160 m, 1: 20 m from point to point
    if (mpp > (lv ? 45 : 360)) break; const double T = lv ? 10240 : 81920; std::vector<std::pair<double, std::string>> miss; for (int z = int(std::floor(a.y / T)); z <= int(std::floor(b.y / T)); z++) for (int x = int(std::floor(a.x / T)); x <= int(std::floor(b.x / T)); x++) {
      const std::string k = std::string(lv ? "n_" : "f_") + std::to_string(x) + "_" + std::to_string(z); if (auto i = tiles.find(k); i != tiles.end()) { i->second.used = now; continue; } if (!rw->missing(k)) miss.push_back({hyp((x + .5) * T - at.cx, (z + .5) * T - at.cz), k}); }
    std::sort(miss.begin(), miss.end()); for (auto &[d, k] : miss) { const std::string *s = rw->tileFor(k); waits = true; if (!s) continue; std::vector<float> H; std::vector<uint8_t> A; Pic p; int x = 0, z = 0; sscanf(k.c_str() + 2, "%d_%d", &x, &z); p.x0 = x * T - T / 1024; p.z0 = z * T - T / 1024; /* a point lies in the middle of its square */ p.x1 = p.x0 + T; p.z1 = p.z0 + T; p.lv = lv + 1; p.used = now; if (RealWorld::unpack(*s, lv ? 'n' : 'f', H, A)) { Tex u = mkTex(512, 512, GL_R32F, {.filt = GL_NEAREST, .data = H.data()}), v = mkTex(512, 512, GL_RGBA8, {.data = A.data()}); paint(p, u, v, T / 512); delTex(u); delTex(v); } tiles[k] = p; // a damaged tile stays empty
      while (tiles.size() > 120) { auto o = tiles.begin(); for (auto i = tiles.begin(); i != tiles.end(); ++i) if (i->second.used < o->second.used) o = i; if (o->second.used >= now) break; delTex(o->second.t); tiles.erase(o); } return true; }
  } return false;
}
void MapView::draw(const std::function<void(const Pic &, double, double, double, double)> &f) {
  if (!at.k) return; auto one = [&](const Pic &p) { const V2 a = toWin(p.x0, p.z0), b = toWin(p.x1, p.z1); if (p.t && a.x < X + W && b.x > X && a.y < Y + H && b.y > Y) f(p, a.x, a.y, b.x, b.y); }; one(base[rw ? 1 : 0]); if (rw) for (int lv = 1; lv < 3; lv++) if (lv == 1 || at.k > 1 / 90.) for (auto &[k, p] : tiles) if (p.lv == lv) one(p);
}
