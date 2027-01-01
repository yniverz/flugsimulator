#pragma once
// Port of physics.js (Cessna 172, weather, autopilot) and a320.js (A320, fly-by-wire, autoflight).
#include "math.h"
#include "flex.h"
#include <cmath>
#include <memory>
#include <string>
#include <vector>
constexpr double NIL = __builtin_nan(""); inline bool nil(double x) { return x != x; } // JavaScript null/undefined for numbers
struct Wheel { V3 p; double k, c; bool steer, brake; };
struct HullPt { V3 p; const char *n; };
struct ACType {
  const char *id, *name; double S, b, c, AR, e, emptyMass, crew, fuelMax, fuel0, Ixx, Iyy, Izz, propD, propI; int nFlap; double flapStops[8]; const char *flapNames[8]; double flapRate, vfe[8];
  double hgt, rideY, ridePitch /* attitude at rest, planes with a tailwheel */, penMax, penNl, fnMax, vnMax, gMax, gMin, vmax, vmo, ceil /* certified or service ceiling in ft */, wheelR, steerMax, steerHi, steerV[2], hullAgl, T0; Wheel wheels[5]; int nWheel; HullPt hull[12]; int nHull;
};
// The numbers of a plane file. Every name here is a line in [physics]; core/plane.cpp fills them in.
#define PROP_NUM X(qmax) X(qidle) X(qstart) X(lift) X(stall) X(stallneg) X(inc) X(wash) X(flapspan) X(ailspan) X(ailk) X(aildeg) X(cd0) X(cdp) X(cdside) X(dragz) X(dragy) X(cmw) X(cmf) X(cyb) X(cma) X(cnb) X(clb) X(dampr) X(dampq) X(wx) X(wz) X(eleup) X(eledn) X(trimk) X(ruddeg) X(xt) X(st) X(it) X(tau) X(clt) X(epsk) X(epsl) X(xf) X(zf) X(sf) X(clf) X(tauf) X(ff) X(ffidle) X(rpmfly) X(rpmidle) X(hold) X(tear) X(drop) X(warn)
#define JET_NUM X(yoke) X(mref) X(gdot) X(toflap) X(landflap) X(st) X(xt) X(clt) X(tau) X(it) X(tz) X(xf) X(zf) X(sf) X(clf) X(tauf) X(eleup) X(eledn) X(elerate) X(ailk) X(aildamp) X(ailrate) X(rollrate) X(adverse) X(rudmax) X(rudv) X(tailstrike) X(geartime) X(sbfull) X(idle) X(idleair) X(idleapp) X(n1max) X(spool) X(ram) X(lapse1) X(lapse2) X(lapsen) X(thin) X(ff0) X(ff1) X(tsfc) X(tsfcm) X(thrustarm) X(revk) X(revn1) X(fanrate) X(lift) X(inc) X(wash) X(flapspan) X(cmw) X(cmf) X(wx) X(wz) X(geh) X(spl) X(sbl) X(sbd) X(spd) X(cd0) X(cdp) X(cdgear) X(mdd) X(mdk) X(cyb) X(cma) X(cnb) X(clb) X(clbl) X(dragz) X(dragy) X(dampr) X(dampq) X(epsk) X(epsl) X(vsel) X(mmo) X(vclimb) X(mcruise) X(vle) X(vlo) X(vrot) X(brakelo) X(brakemed) X(fuellow) X(flare) X(law) X(T0ab) X(abgate) X(abrate) X(tr) X(trdry) X(kab) X(kdry) X(tsfcab) X(elp) X(elz) X(cana) X(chute) X(nzmax) X(nzmin) X(vs) X(vort) X(cgrate) X(ablo) X(abhi) X(retard) X(gel) X(soft) X(pusher) X(tear) X(drop) X(warn)
#define X(n) n,
struct PropP { double PROP_NUM pad; double jt[14], ct[14], cp[14], dcl[8], dcd[8]; int nj; };
struct JetP { double JET_NUM pad; double amax[8], cls[8], man[8], dcl[8], dcd[8], astall[8]; int nEng; double k[4]; double mach[12], wave[12], clm[12], acm[12]; int nMach; /* supersonic planes: by Mach number extra drag, lift slope, how far the lift moves back */ double tdry[12], twet[12], cg[12]; /* thrust over pressure, gain with reheat, where pumps shift the centre of gravity to */ double vmoh[8], vmov[8]; int nVmo; /* limit speed in kt over height in ft */ };
#undef X
constexpr int MAXGUN = 8; struct GunState { // guns of a plane (core/guns.h): master switch, trigger, rounds left and the mechanism of every barrel
  bool armed = false, trig = false; /* pulled, and nothing locks the guns */ int left[MAXGUN] = {}, total = 0, fired = 0; /* rounds since the last loading */ double next[MAXGUN] = {}, spin[MAXGUN] = {}; /* share of a round until the next shot; how fast the mechanism runs, 0 to 1 */ double turn = 0, heat = 0, since = 99; /* angle of turning barrels; how hot they are, 0 to 1; seconds since the last shot */ double hurt = 0; V3 hurtP; /* damage by the fire of others, 1: lost; where, axes of the plane */ };
struct Plane;
struct Isa { double T, p, rho; }; Isa isa(double h); double sound(double h); /* speed of sound */ double casOf(double tas, double h), tasFrom(double cas, double h); /* true speed <-> what the airspeed indicator shows, all in m/s */
struct Weather {
  double dir = 250, speed = 0, turb = 0, wet = 0; /* water on the runways, 0 to 1 */ V3 g; double rg = 0, gust = 0; Rng r{7}; int nl = 0; double lh[6] = {}; V3 lv[6]; /* real weather: the wind at some heights above the ground instead of speed and direction (wxmap.h) */
  struct InCloud { double w = 0, sig = 0, L = 200, b = 11; } cl; /* where the plane is: rising or sinking air in and around clouds (m/s), strength of the turbulence in them (m/s), size of its eddies and span of the plane (m); set by the game (Game::cloudAir), nobody else knows clouds */ V3 gc, gd; double wc = 0, rc = 0; Rng rcl{11}; void still() { cl = {}; gc = gd = {}; wc = rc = 0; }
  double gauss(); V3 mean(double agl) const; V3 step(double dt, double agl, double tas, double slopeLift);
};
struct Aircraft; struct Runway; struct NavFix { double sc, d, along, loc, gs; const Runway *r = nullptr; };
struct Env { // what the physics needs to know about the world
  Weather weather; virtual ~Env() {}
  virtual double height(double x, double z) const = 0; virtual V2 slope(double x, double z) const = 0; virtual double canopy(double, double) const { return 0; } virtual bool water(double, double) const { return false; } /* lakes and rivers above sea level */
  virtual bool onPavement(double, double) const = 0, nearObstacle(double, double) const = 0, obstacle(double, double, double) const = 0; virtual NavFix nav(const Aircraft &, bool) const { return {}; }
};
struct Ctl { double pitch = 0, roll = 0, yaw = 0, throttle = 0, trim = 0; int flaps = 0; double brake = 0; bool park = false; double steer = 0, abr = 0, rev = 0; };
struct StartState { V3 pos{0, 100, 0}; double hdg = 0, speed = 0, pitch = 0, throttle = 0; int flaps = 0; double trim = 0, rpm = 0; bool park = false; double vs = 0; bool gear = true; double n1 = 0; };
struct LandEvt { bool on = false; double sink, x, z, ias, pitch, roll, t; int bounces; explicit operator bool() const { return on; } };
struct Impact { std::string msg; V3 pos; Quat q; V3 vel, om; };
struct Apc { bool on = false; double phi = 0, gam = 0, k = .55, qc = NIL, push = .45; /* how firmly the autopilot may push down */ double p = 0; /* rate at which the wanted bank changes, rad/s */ };
struct AfSpeeds { double vls, vs, aprot, amax, gdot, vfe, man; };
struct Flow { double u, v, w, p, q, r, rho, Vt, qb, agl; };
struct Load { double X, Y, Z, L, M, N; void add(double fx, double fy, double fz, double x, double y, double z) { X += fx; Y += fy; Z += fz; L += y * fz - z * fy; M += z * fx - x * fz; N += x * fy - y * fx; } };
struct Autopilot; struct CockpitState;
struct Aircraft { // propeller plane; Jet derives from it. All fields live here so that displays and sound can use one type.
  Env *env = nullptr; Ctl ctl; bool engineOn = true, gearDown = true; double fuel = 90, gearPos = 1;
  V3 pos, prevPos, vel, om; Quat q, prevQ; Mat3 R; double flapPos = 0, starter = 0, Om = 0, eps = 0; std::string crashed; double comp[5] = {}, wheelW[5] = {}, wheelA[5] = {}; double airTime = 0; LandEvt landing, landEvt; int gnd = 0;
  double stall = 0, G = 1, ay = 0, gSm = 1, aySm = 0, propAng = 0, power = 0, thrust = 0, scrape = 0, tas = 0, ias = 0, alpha = 0, beta = 0; bool onGround = false; double skid = 0, maxG = 1, squeal = 0; struct { double ail = 0, ele = 0, rud = 0; } surf; V3 accB{0, 9.81, 0}, wind; double t = 0, agl = 0, CL = 0;
  double hdg = 0, pitch = 0, roll = 0, vs = 0, gs = 0, trk = 0, trk0 = 0; Impact impact; bool hidden = false; V3 tint{-1, 0, 0}; double surfP = 0; /* computer planes: main colour (x < 0: as in the plane file), attitude of the last step */ CockpitState *cp = nullptr; Autopilot *apRef = nullptr;
  double ab = 0; /* reheat, 0 to 1 */ bool chuteOn = false; double buffet = 0; /* shaking by the torn-off flow, 0 to 1 */ double cgx = NIL; /* fuel pumped aft: how far the centre of gravity has moved back, m */ double vmo() const; /* limit speed at this height in kt */
  // jets
  const Plane *pl; double n1[4] = {20, 20, 20, 20}, rev = 0, revT = 0, sb = 0, sbPos = 0, gsp = 0; int abrk = 1; bool abrkOn = false, gspArm = false; double trimI = 0, fbI = 0, gRef = NIL, phRef = NIL, thRef = NIL; Apc apc; bool floor = false, protA = false, flareLaw = false; double dIas = 0 /* for the trend arrow of the displays */, ip = NIL, slip = 0 /* sideslip without the quick gusts, for the yaw damper */, ff = 0, egt = 400, abP = 0, rI = 0, relT = 0, air = 0, tla = NIL, ndR = 20;
  GunState gun; FlexS flex; // bent wings, only for the eye
  explicit Aircraft(const Plane *p = nullptr); virtual ~Aircraft() {}
  void init(Env *e) { env = e; fuel = K().fuel0; gearPos = 1; reset({}); }
  const ACType &K() const; bool jet() const; virtual double rpm() const { return Om * 30 / PI; } double mass() const { return K().emptyMass + K().crew + fuel; }
  virtual void reset(const StartState &o); void step(double dt); void derive();
  double aWarn() const; /* angle of attack at which the stall warning begins */ double torn() const; /* share of the wing with torn-off flow beyond what is harmless */ double wander(int side) const; /* the flow never tears off at the same angle on both sides, and the difference changes all the time: -1 to 1 */
  virtual double aMax() const { return 0; } virtual AfSpeeds speeds() const { return {}; }
  void crash(const std::string &msg);
protected:
  virtual Load forces(double dt, const Flow &f); void touch(double sink);
};
struct Jet : Aircraft {
  explicit Jet(const Plane *p = nullptr); double rpm() const override { return (n1[0] + n1[1]) / 2; }
  void reset(const StartState &o) override; double aMax() const override; AfSpeeds speeds() const override;
protected:
  Load forces(double dt, const Flow &f) override; void control(double dt, double V, double qb, double p, double q, double r, double nzB); void fighter(double dt, double V, double qb, double p, double q, double r, double nzB); double pitchPower(double qb, double M) const; double aeroM = 0, machN = 0; // moment of the air without the control surfaces
};
std::unique_ptr<Aircraft> makeAircraft(const Plane &p);
struct Skywriter { virtual ~Skywriter() {} virtual bool step(Aircraft &ac, double dt) = 0; }; // smiley autopilot, trails.cpp
struct Navigator { // the flight computer that knows the route (fms.cpp). The autopilot asks it 240 times a second
  virtual ~Navigator() {} virtual bool steer(const Aircraft &ac, double most, double &bank) = 0; /* bank for the route, at most this much; false: there is no way to follow */ virtual bool height(const Aircraft &ac, double window, double &goal, double &vs, const char *&what) = 0; /* window: height set by the pilot, never flown through. goal in ft, vs in m/s (NIL: as fast as usual) */ virtual double speed(const Aircraft &ac, double kt) const = 0; /* chosen by the computer, kt: without a route */ virtual bool slow() const = 0; /* the approach has begun */ virtual const Runway *landing() const = 0; /* the runway of the plan, when it has an ILS */
};
struct Autopilot { // Cessna: heading and altitude hold. The A320 fields live here too.
  Navigator *fms = nullptr; bool nav = false, vnav = false; /* follow the route; its heights as well. Both can be chosen on the ground already */ bool fd = false; /* the bars show the way although the pilot flies */ const char *what = ""; /* what the computer does with the height at the moment */ bool lost = false; /* the route has just ended */ int thr = 0; /* airliners: 1 climb thrust and -1 idle, the pitch holds the speed; 0 the autothrust holds it */ double tot = 0; /* climb and acceleration together, m/s */ bool on = false; double hdg = 0, alt = 1000, i = 0, up = NIL, dn = NIL; /* highest rate of climb and descent in ft/min chosen by the pilot, NIL: as the autopilot likes */ double rate(const Aircraft &ac, bool climb) const; void limit(const Aircraft &ac, bool climb, int dir); void resume(Aircraft &ac); /* on, with the values that are set; engage() takes the present ones */ void athr(Aircraft &ac, bool on); /* the same for the autothrust */ std::shared_ptr<Skywriter> sky;
  bool ath = false; double sel = NIL, selM = NIL; bool mach = false; /* above about 29,000 ft speeds are selected as Mach number */ bool managed() const { return nil(sel) && nil(selM); } void bump(const Aircraft &ac, int dir, int step); void hold(const Aircraft &ac); std::string appr, lat, ver; double phi = 0, gam = 0; const Runway *rw = nullptr;
  virtual ~Autopilot() {}
  virtual void tick(Aircraft &ac, double dt) { if (on) { if (ac.onGround) on = false; else step(ac, dt); } } virtual void engage(Aircraft &ac); virtual void step(Aircraft &ac, double dt);
  virtual void setAth(Aircraft &, bool) {} virtual double target(const Aircraft &) const { return 0; } virtual std::string arm(Aircraft &, Env &) { return {}; }
};
struct AutoflightA : Autopilot {
  V3 wf; double spd = NIL, acc = 0, known = 0; /* wind without the gusts, speed through that air (m/s, as indicated) and its change; for how long the wind is known, s */ double lev = 0, phR = 0, gamR = 0; /* how fast lever, bank and path are moving */ bool closing = false; /* the levers are on their way to idle for the landing */ double goal0 = NIL, lc = NIL; /* small change of height: this rate of climb or descent is enough, m/s */ void sense(const Aircraft &ac, double dt);
  AutoflightA() { alt = 3000; }
  void tick(Aircraft &ac, double dt) override; void engage(Aircraft &ac) override; void step(Aircraft &ac, double dt) override; void setAth(Aircraft &ac, bool on) override; double target(const Aircraft &ac) const override; std::string arm(Aircraft &ac, Env &env) override;
  struct Geo { double al, cr, he, te; }; Geo geo(const Aircraft &ac) const;
};
double machIas(const Aircraft &ac, double M), machOf(const Aircraft &ac, double kt), tasOf(const Aircraft &ac, double kt); // Mach number <-> indicated speed in knots at this height
inline double autoRudder(const Aircraft &ac) { return clamp(ac.beta * 3.2 + ac.surf.ail * 0.12, -1, 1); }
double vmoAt(const Plane &p, double ft); // limit speed of a jet at this height in kt
std::string fmt(const char *f, ...);
