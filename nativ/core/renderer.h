#pragma once
#include "platform.h"
// Port of renderer.js. Textures, passes and uniforms have the same roles and units as in the original.
#include "gfx.h"
#include "mapgen.h"
#include "models.h"
#include "cockpits.h"
#include "world.h"
constexpr double EARTH2 = 12742e3; // twice the radius of the earth: the map is flat, the picture lowers everything by d * d / EARTH2, d along the ground from the camera (the same in the shaders)
inline V3 bent(const V3 &p, const V3 &cam) { const double x = p.x - cam.x, z = p.z - cam.z; return {p.x, p.y - (x * x + z * z) / EARTH2, p.z}; } // where the picture shows p
struct RealWorld; struct VecTile;
struct Quality { const char *name; int hi, N, env, envN, envS; double trees, treeN; int tn, fl, steps, cdiv; double scale, dpr; int msaa, sh; };
extern const Quality QUAL[3];
struct SkyEnv { double hour = 10, cover = .4, base = 1300, top = 2500, cirrus = .5, haze = 5e-6, hm = 1300, rain = 0, wet = 0, storm = 0; };
struct Lt { V3 sun, sunT, dir, col, au, ad, moon; double night = 0; bool moonlit = false; };
struct GMesh { GLuint vao = 0, buf = 0; int n = 0; };
struct Wreck; struct Trails; struct Plane;
struct Other { Aircraft *ac; V3 pos; Quat q; double sun; bool ll; const CockpitState *cp; }; // further planes in the picture
inline bool seeThrough(const std::string &part) { return !part.compare(0, 3, "flm") || !part.compare(0, 3, "hud"); } // flame of the reheat and picture of the head-up display: drawn on top, they only add light
struct Scene { std::vector<Other> others; V3 cam; Mat3 R; double fov = 1; V3 pos; Quat q; Aircraft *ac = nullptr; bool inside = false; CockpitState *cp = nullptr; Wreck *wreck = nullptr; std::vector<Wreck *> wrecks; /* of other players */ double ll = 0, sunVis = 1, camDist = 10, grey = 0; bool hyper = true, tele = false; double zoomK = 1; bool hasFocus = false; V3 focus; bool hasVel = false; V3 vel; };
struct Lamp { V3 w, c; double I, E; V3 d; double a, b; };
struct TypeGfx { const Plane *p = nullptr; std::string err; std::map<std::string, GMesh> m; std::map<std::string, std::vector<float>> cpu; std::vector<HotSpot> hot; V3 eye; GLuint tex = 0, art = 0, reg = 0; Canvas artC; };
struct CabinGfx { bool done = false, on = false; GMesh in, pane[2]; float cb[12] = {}; double z0 = 0, z1 = 0, y = 0, w = 0; }; // cabin behind the windows (cabin.cpp)
struct CabinDraw { const CabinGfx *c; const Plane *p; Mat4 m; double px, inside, curv, sun, env; };
struct Rgba { GLuint t = 0, f = 0; int w = 0, h = 0; };
struct Air { bool on = false; double beta = 0, sn = 0, L = 0, blur = 0, disp = 0, tilt[3] = {}, z[3] = {}; };
struct Renderer {
  Quality q; int qi = 1; MapGen map; World *world = nullptr; SkyEnv env; Lt lt; bool ltOn = false; int frame = 0, heatN = 0; double heatT = -1, time = 10, autoScale = 1, scNow = 1, exp = NIL, expT = 1, cx = 0, cz = 0, rpm = 0; bool reset = true; V3 lastCam; Mat4 lastVP; float F[168] = {}, G[168]; int w = 0, h = 0, outW = 0, outH = 0; GLuint outF = 0;
  std::map<const Plane *, TypeGfx> types; TypeGfx *ty = nullptr; TypeGfx &type(const Plane &p); /* builds a plane when it is needed for the first time */ std::map<std::string, GMesh> prM; Trails *trails = nullptr; void (*onThunder)(double) = nullptr; bool noHi = false;
  void init(int quality, void (*progress)(const char *, double)); void render(const Scene &S, double dt); void resize(); double sunVis(const V3 &p) const; double cloudN(double x, double z) const; double cloudAt(const V3 &p) const; /* density without the fine structure, 0 to 1 */ double rainAt(const V3 &p) const; /* rain falls only out of a cloud above */ bool noHeat = false, noWake = false, prof = false; std::map<std::string, double> profT; double profL = 0; void mark(const char *n) { if (!prof) return; glFinish(); const double t = platNow(); if (n) profT[n] += (t - profL) * 1000; profL = platNow(); } Tex ldr; GLuint fLdr = 0, msT = 0, msHi = 0; int msN = 1; GLuint msTex(int a, int b); void msAttach(GLuint t); void resolve(GLuint from, GLuint ms, GLuint to, int a, int b); /* ms: the picture in the framebuffer from */ double starExp() const; GLuint heat(const Scene &S, const Mat3 &Ra, const V3 &wind, double t, GLuint src); double nzR(double u, double v) const { return world->nzR(u, v); }
  GMesh mesh(const std::vector<float> &v); const Lt &light(double camY); void setFrustum(const Mat4 &vp); bool vis(double x0, double y0, double z0, double x1, double y1, double z1) const;
  // drawing helpers also used by crash, traffic and trails
  void drawAc(const std::vector<PartDraw> &ps, const Mat4 &model, int pass, double inside, const V3 &base, double ambIn, double curv, double sunV); void drawMesh(const GMesh &g, const Mat4 &model, const Mat4 &part, int pass, double inside, const V3 &base, double ambIn, double curv, double sunV); void beginAc(const Mat4 &model, int pass, double inside, const V3 &base, double ambIn, double curv, double sunV); GLint uPart = -1; void glass(bool on, int pass, double inside) { if (WEB && !pass && inside <= .5) (on ? glEnable : glDisable)(GL_SAMPLE_ALPHA_TO_COVERAGE); } /* windows cover one of four samples, natively the shader sees to that */
  GLuint ubo = 0; Rgba col, dep, ac_, cmp, tr, see, hi; GLuint fMS = 0, fRes = 0, fCl = 0, fHiD = 0, tCl = 0, tCd = 0; int cw = 0, chh = 0; Rgba hist[2], bloom[6], ray, eye[2]; float casV[4] = {}; GLuint tFl[2]; double envOn = 0, panelLight = 0; CockpitState cpS;
  // see-through windows (cabin.cpp): on while the picture is drawn, tangent of half the field of view, lines of the picture; the glass waits for the end of the picture
  bool winOn = false; double winT = 1, winH = 0; std::map<const Plane *, CabinGfx> cabins; std::vector<CabinDraw> glassQ; const CabinGfx &cabinOf(const Plane &p); double windowPx(const Mat4 &m, int pass, double inside); void windowsOpen(double px, int pass); const Program &cabinBegin(const CabinDraw &d); void drawCabin(const Mat4 &m, double px, int pass, double inside, double curv, double sunV); void drawPanes();
  static V3 eyeIn(const Mat4 &m) { V3 e; for (int i = 0; i < 3; i++) e[i] = -(m[i * 4] * m[12] + m[i * 4 + 1] * m[13] + m[i * 4 + 2] * m[14]); return e; } // the camera as the plane sees it
  // cars and lamps (traffic_gl.cpp)
  void initCars(); void updateCars(const V3 &cam, double night, double dt, const Scene &S); void drawCars(int pass, const float *cas); void drawBeams(); GLuint vLm = 0, vCl = 0, vFc = 0, bCl = 0; int nLm = 0, nCl = 0, nFc = 0; std::vector<float> dCl; float rsU[NROAD * 2], rbU[16] = {};
  bool bridgeSpots(V3 &arch, V3 &lng) const; void initTrails(); bool drawTrails(const Scene &S, const Rgba &h0); // trails.cpp
  std::map<int, bool> covered; /* tag: behind parts of the cockpit */ void probeCockpit(const std::vector<std::pair<int, V2>> &at); /* asks at some places of the picture (0 to 1, y up); the answer comes some pictures later, so nothing has to wait */ struct { GLuint b = 0; int age = 0; std::vector<int> id; } probe;
  // the real world of a server (real_gl.cpp)
  struct Land { Tex height, surf, mat, matB, far, farA, farB, ov, ovA; GLuint fSurf = 0, dig = 0, vL = 0, bL = 0; int nL = 0, oDyn = 0, nLm = 0, nFc = 0; World *world = nullptr; } land; /* what is not in use at the moment: the invented world, or nothing */ RealWorld *real() const; void enterReal(RealWorld *w); void leaveReal(); void realTick(); void realUni(const Program &u); int mipAge = 0; double bldR = 1; struct Clip { double S = 0; int cx = 1 << 30, cz = 0; bool on = false; std::vector<V4> todo; /* rectangles in metres that have to be painted again */ } clip[3]; GLuint tRoad = 0, fRoad[3] = {}; void paintRoads(const V3 &cam); void vecGl(VecTile &t); void vecFree(VecTile &t); void drawVec(int pass, const V3 &cam, double R, const Program &u); void drawLamps(const V3 &cam); GLuint gbF[2] = {}, gbN[2] = {}; int bnF[2] = {}, bnN[2] = {}; /* unit buildings: with all details, and only walls and roof */ GLuint dig = 0; void realLights(); void swapLand();
  void drawRoute(const std::vector<V3> &l, double t); /* a line in the finished picture, faint behind hills and houses */ GLuint rtP = 0, rtV = 0, rtB = 0; int rtN = 0;
  std::map<const Plane *, std::shared_ptr<struct SurfaceBake>> bakes; std::map<std::pair<const Plane *, std::string>, GLuint> surfBuf; bool surfAll = false; /* all at once, for the tests */ void surfaceTick(double dt); double surfaceKnown(const Plane *p) const; // surface.cpp
  void initCrash(); void drawWreck(Wreck &w, int pass, const V3 &cam, const V3 &base, double sunV); void drawParticles(Wreck &w, const V3 &cam, const Mat3 &R, double sunV, bool inside); // crash.cpp
  void initPanelTex(); void panelsFor(World *w); void panelTex(TypeGfx &t); // cockpit textures (panels.cpp)
private:
  struct Grid { GLuint vao, ib; int n, c = 0; std::vector<float> data; } g64, g32; struct TreeBuf { GLuint vao, ib; int per, c = 0; std::vector<float> data;  int rep = 1; } trA, trC, trS, trT; struct Bld { GLuint vao; int n, c; double x, z, r; }; std::vector<Bld> blds, blds2; GLuint vL, bL; int nL, oDyn; GLuint fTS, tTS, tSky, fSky, fSA, tSA, tCas; struct Cas { GLuint f; bool c = false, hasD = false; V3 p, d; double ext = 0; } cas[3];
  std::vector<GLuint> rtT, rtF, rtR; bool hasLt = false; double lkey[7]; V3 tsDir; bool hasTs = false; double fr[5][4]; double shE = 0, shB = 0; bool eyeOn = false; double bT = 3, flash = 0; struct Bolt { bool on = false, done = false; V3 p; double s = 0, t = 0, k[4], th, d; } bolt; std::vector<PartDraw> jet;
  struct Env3 { GLuint t, z; int n; double age = 1e9; int k = 0, last = 0; V3 P[6]; struct { GLuint a, b; Mat3 R; } f[6]; } env3; struct { float g = 0, P[18], l[32], c[24], d[32], e[8]; } envU; struct { GLuint f = 0, t, r; } hiT; struct { GLuint ta = 0, tb = 0, td = 0, f[2], va, vb; bool on = false; double c[4] = {}; std::vector<float> d; } wk; void initWake(); void drawWake(const Scene &S); void wakeU(const Program &u, const Scene &S, bool on); // wake.cpp
  struct HiBox { bool on = false; double c[2], s[2]; int w, h; double k, L, rad; };
  void initGeo(); void bakeFlora(int tile); void initAircraft(); void initShadow(); void initEnv(); void lightning(double dt, const V3 &cam); bool visBox(double x, double z, double s, double a, double b, const V3 &c) const; void terrain(const V3 &cam, double zk); void drawTerr(const V3 &cam, double zk); void treeSel(const V3 &cam, double R, int C = 0, const V3 *eye = nullptr); void drawTrees(int pass, const float *cas = nullptr); void drawBld(int pass, const V3 &cam, double R, const float *cas = nullptr);
  double nearTele(const V3 &cam, const Scene &S) const, nearFor(const V3 &cam, const Scene &S, double n0) const; HiBox hiBox(const Scene &S, const V3 &aRel, const Mat4 &VP) const; GLuint drawHi(const HiBox &B, const Scene &S, const Mat4 &VP, const std::vector<PartDraw> &ps, const Mat4 &model, double sunV, double refl, double curv);
  std::vector<Lamp> ownLights(const Scene &S, const Mat3 &Ra, bool inside) const; void drawEnv(const Scene &S); void drawGlow(const Mat4 &model, Aircraft &ac, bool inside, double sunV); void drawDisc(const Mat4 &model, const Aircraft &ac, double sunV); int drawOthers(const Scene &S, int pass, const V3 &from); /* pass 0 picture, 2 shadow, -1 propeller discs and lights; returns the number of lights */ void props(int pass, const V3 &cam); void setUbo(const float *f, int n); void blit(GLuint from, GLuint to, int w, int h, GLbitfield mask); void pointLights(bool dyn);
};
Mat4 shadowMat(const V3 &L, const V3 &c, double ext, double dep);
inline double lum(const V3 &c) { return c.x * .2126 + c.y * .7152 + c.z * .0722; }
void u3(GLint l, const V3 &v); void u4(GLint l, double a, double b, double c, double d); void uM(GLint l, const Mat4 &m);
