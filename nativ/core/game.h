#pragma once
// Port of main.js: scenarios, input, cameras, main loop. All texts for the interface are kept here, ui.cpp draws them.
#include "net.h"
#include "update.h"
#include "crash.h"
#include "plane.h"
#include "platform.h"
#include "sound.h"
#include "trails.h"
#include "realworld.h"
#include <set>
struct ScenDef { const char *id, *n, *d, *dj; int ap; const char *kind; double d0; int only; V2 pos; double alt, hdg; bool smiley, cruise; }; // only: 0 both, 1 Cessna, 2 A320
constexpr int NSCEN = 9, NWX = 7; extern const ScenDef SCEN[NSCEN]; struct WxDef { const char *id, *n; SkyEnv e; double wind, turb; }; extern const WxDef WX[NWX]; extern const char *const CAMS[6];
struct Opt { int type = 0, scen = 0, wx = 1; double hour = 9.5, wind = 6, wdir = 100, turb = .15; int q = 1; bool hyper = true; int smk = 1; bool coord = true, trimA = true; double vol = .7; int fps = 0, ai = 2; bool tags = true, way = true, atc = false; std::string server, pilot, pass; std::string field; int rend = 0, rkind = 0, store = 0; /* start in the real world: airfield, end of its runways, how */ }; // fps: 0 free, 30, 60, 120; ai: planes of the computer, none to many
struct CamOut { V3 cam; Mat3 R; double fov = 1, dist = 1, zoomK = 1; bool hasFocus = false; V3 focus; bool tele = false, hasVel = false; V3 vel; };
struct FreeCam { bool on = false; V3 p, v; double yaw = 0, pit = 0, sp = 60, fov = 60, zt = 60, tz = 1; bool track = false; };
struct Spot { bool on = false; V3 p; const Sky *sky = nullptr; double t = 0, bad = 0, chk = 0, last = 1e9, d0 = 0, fov = 0; bool away = false; int tower = -1; };
struct Place { std::string n; V3 p, t; };
struct Tag { int id; double x, y, r; std::string t; }; // a plane in the picture: place on the screen, size, text; id 0 is the player's
struct Game {
  enum State { Load, Menu, Fly, Pause, Crash } state = Load; Opt opt; Renderer R; World *W = nullptr; std::unique_ptr<Aircraft> ac; std::unique_ptr<Autopilot> ap; std::unique_ptr<Wreck> wreck; std::vector<std::unique_ptr<Wreck>> wrecks; /* of other players */ std::shared_ptr<Sky> sky; CockpitState cp; Sound snd; std::set<std::string> keys; int cam = 0, qLoaded = 1; double look[2] = {}, zoom = 0; bool ll = false, mouseFly = false, hud = true, map = false, hold = false, smk = false, test = false; double mouse[2] = {}, acc = 0; struct { double p = 0, r = 0, y = 0; } inp; double fps = 60, raw = .016;
  // texts and panels for the interface
  std::string toastS; double toastT = 0; std::string cardT_, cardD; double cardT = 0; bool endOn = false, askOn = false; /* restart the flight? */ std::string endT, endMsg; bool menuOn = false, helpOn = false, resumeOn = false, qNote = false; std::string hot; double mx = 0, my = 0; std::string fcText; const char *mapScale = nullptr; double mapRange = 12; bool stallWarn = false, noRender = false; double trd = 0, lastI = NIL; NavFix navi;
  std::unique_ptr<AirTraffic> air; int foc = 0; /* plane the outside cameras look at: 0 the own one, otherwise a Bot */ std::vector<Tag> tags, allTags; /* allTags: also those behind parts of the cockpit */ double tagT = 0; int tagHot = -1; Bot *focus() const { return foc && air ? air->find(foc) : nullptr; } Aircraft &sub() const { if (Bot *b = focus()) return *b->a; if (Peer *p = peer()) return *p->a; return *ac; } Peer *peer() const { Peer *p = foc >= 1000 ? net.find(foc - 1000) : nullptr; return p && p->a && (!p->hidden() || (p->tr.s.crashed && net.now() < p->until)) ? p : nullptr; } /* 1000 + number: another player */
  Net net; bool online() const { return net.st == Net::On; } void netStart(); void netStop(const std::string &why); std::string netStatus() const; void setFocus(int id); void nextFocus(int dir); void pace();
  std::unique_ptr<RealWorld> rw; std::string fieldQ; bool waitGo = false; void enterReal(const std::string &id, const std::string &name, const std::string &credits); void leaveReal(); void inWorld(World *w); int realField() const; std::string realStatus() const; std::vector<int> findFields(const std::string &q, size_t most) const; StartState realStart(double &elev, bool menu = false) const; const ScenDef &scen() const; /* the world of a server with a map (real.cpp) */
  Ask ask; int atcSel = -1, atcAp = 0; /* selected airport, -1: the closest */ Slot::St atcSt = Slot::Given; int atcHad = 0; double atcOwnT = 0; const Slot *mySlot() const { if (air) for (auto &s : air->slots) if (s.who == (online() ? net.id : 0)) return &s; return nullptr; } void atcAsk(); void atcTick(double dt); std::string atcName(int id) const; std::string atcLine() const;
  void makeAir() { if (air) return; air = std::make_unique<AirTraffic>(*W); air->gone = [this](const Aircraft *a) { if (R.trails) R.trails->forget(a); }; }
  Update up; void upCheck(); void upLoad(); void upTick(); void upRestart(); // update.cpp
  FreeCam fc; int fcFrom = 0; CamOut view; V3 viewPos; Quat viewQ; bool hasView = false; double lift = 0;
  void init(void (*progress)(const char *, double)); void tick(double dt); void frame(double now); void event(const Event &e); void key(const Event &e); void press(const char *code); void save(); void startFlight(); void applyWeather(); void setType(int t); void pause(bool on); void showMenu(bool resume); void menuScene(); void setCam(int i); void toast(const std::string &s, double t = 3.5) { toastS = s; toastT = t; } void toMenu() { state = Pause; showMenu(false); } void go(); bool jet() const { return ac->jet(); } const Plane &pl() const { return *ac->pl; } bool cockpit() const { auto i = ac->pl->sec.find("cockpit"); return i != ac->pl->sec.end() && !i->second.empty(); } bool airbus() const { return ac->jet() && !ac->pl->jp.yoke; } void importPlane(const std::string &text, const std::string &file, bool keep); void loadPlanes(); void exportPlanes();
  void smoke(); void smiley(); void smokeCol(int i); std::string pick(double px, double py) const; bool act(const std::string &id, int dir, bool wheel); void fcGo(const V3 &p, const V3 &t); void fcPlane(); void fcTrack(); void fcHold(); void fcZoom(double k); std::vector<Place> places() const; double winW() const { return ::view.w / ::view.scale; } double winH() const { return ::view.h / ::view.scale; } void simulate(double dt);
  void drawPanels();
private:
  void netTick(double dt); void netMessage(const std::string &m); void netWorld(const std::vector<std::string> &f, size_t i, bool quiet, bool mine = false); void netInfo(); void netPlane(Peer &q); void netHit(int bot); void netCrash(Peer &q, double now); void others(double slow, double dt); bool airClear = false;
  double due = 0, waited = 0; int flights = 0; void findTags(double dt); int pickTag(double px, double py) const; std::string holdCourse(); void drawWay(double dt); std::vector<V3> way; int wayOf = 0; double wayT = 0, wayC = 0;
  std::map<int, int> calls; double mvT = 0, crashT = 0, idleT = 0, svT = 0, svW = 1, sv = 1, panT = 0, slow = 0, fast = 0, last = -1; int dropped = 0; LandEvt evt; double evtW = 0; bool wasAir = false, hasChase = false, hasOrb = false; Quat chaseQ; double orbH = 0, wdist = 1; Spot fly; double spW = NIL, zs = 0; int zsC = -1; double liftT = 0, liftW = 0; V3 head; bool drag = false, down = false; double dn[2] = {}; int fxN = 0; bool gpB = false; double hudT = 0;
  bool has(const char *k) const { return keys.count(k); } int ax(const char *a, const char *b) const { return int(has(a)) - int(has(b)); } StartState jetStart(const ScenDef &s) const; void input(double dt); void skyTick(); void callouts(); void crashTick(double dt); void landingCard(const LandEvt &e); std::string fcEnter(); CamOut fcCam(double dt, const V3 &pos), spotCam(double dt, const V3 &pos), camera(double dt, const V3 &pos, const Quat &q); double cloudBetween(const V3 &p, const V3 &t) const; Spot findSpot(const V3 &pos) const; bool fcFocus(const V3 &p, const V3 &F, V3 &out) const; void hudTrend();
};
const char *hotLabel(const std::string &id); std::string clockStr(double h); std::string deNum(double v, int dec); double modelScale(const Aircraft &a);
bool isFck(const std::string &c);
