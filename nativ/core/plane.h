#pragma once
// Planes as text files: the same loader reads the built-in planes and imported ones. The format is described in flugzeuge/FORMAT.md.
#include "physics.h"
#include "models.h"
#include <cstdlib>
#include <map>
inline double fileNum(const char *s) { const double v = atof(s); return v == v ? clamp(v, -1e12, 1e12) : 0; } // no infinities or not-a-numbers from files
struct Stmt { std::string k; std::vector<std::string> a; std::vector<std::pair<std::string, std::string>> o; std::vector<std::vector<double>> r; int line = 0; // keyword, arguments, options key=value, number rows below
  double n(size_t i, double d = 0) const { return i < a.size() ? fileNum(a[i].c_str()) : d; } const std::string *opt(const char *key) const { for (auto &p : o) if (p.first == key) return &p.second; return nullptr; } double on(const char *key, double d) const { auto s = opt(key); return s ? fileNum(s->c_str()) : d; } std::vector<double> ov(const char *key) const; };
using Section = std::vector<Stmt>;
constexpr int NUG = 126; // rows of numbers from [paint] for the shader
// everything the hull shader, lights, trails and sound need to know about a plane
struct PlaneLook {
  V3 base{.5, .5, .5}, base2{.8, .3, .02}, ll, llw /* lamps in the wing root, x of the right one; 0: none */, nav, tail, bcn[2]; int nb = 0; /* red beacons */ bool strobe = true; /* white flashes at the wing tips */ double sh = 24, nearZ = .04, farZ = 70, amb = .7, I = 3, scale = 3.7, size = 41, wreckK = 1; std::string title, reg, reg2; std::vector<V3> heat, con, vfl, vtp; V3 smoke; double nozzle = .5, conR = 1, vtxB = 26.8, land = 0;
  float u[NUG * 4] = {}; // numbers for the shader, see [paint]
};
struct PlaneSound { double fan = 2900, buzz = 82, vol = 1, low = 1, horn = 1; /* stall warning */ double cockpit = 0, outside = 0, wind = 0, wall = NIL, front = NIL, fans = 0, rattle = 0; /* real levels in dBA: engines at take-off power without reheat in the cockpit and outside (75 m from a jet, 18 m from a propeller), wind in the cockpit at 250 kt (propeller 100 kt); wall: how many dB the cockpit keeps out; front: how many dB the fan, loudest to the front, is below the jet, loudest to the rear; fans: air conditioning in the cockpit in dBA; rattle: dB more or less loose parts. 0: usual values */ };
// guns, section [guns]. A type of gun and the barrels of that type; what the numbers mean is in flugzeuge/FORMAT.md
struct GunType { std::string name; double cal = .02, mass = .1, v0 = 1000, he = 0, form = 1; /* round: m, kg, m/s, kg of explosive, drag against that of a usual shell */ double rpm = 1000, spool = .02, powder = .03, spread = 1, flash = 1, smoke = 1; int barrels = 1; /* more than one: they turn, one shot each */ int tracer = 0; double burn = 0; V3 glow{1, .35, .08}; bool cases = false; V3 caseP, caseV; /* spent cases leave here, as fast as this */ double area() const { return cal * cal * .785398; } double kick() const { return mass * v0 + powder * 1300; } /* momentum of one shot, N s: the shell, and the powder gas at about 1300 m/s */ };
struct Barrel { int type = 0, rounds = 100; V3 p, d{0, 0, -1}; V2 out; /* how far the hull pushes the smoke aside */ double phase = 0; };
struct Guns { std::vector<GunType> type; std::vector<Barrel> barrel; struct { bool on = false; V3 p; double w = 0, h = 0, tilt = 0, ring = 50; V3 col{1, .55, .12}; } sight; /* reflector sight: its glass, radius of the ring in mils */ double aim = 400; /* distance the sight is set for, m */ int rounds() const { int n = 0; for (auto &b : barrel) n += b.rounds; return n; } explicit operator bool() const { return !barrel.empty(); } };
struct StartVals { double cruiseV = 228, cruisePit = 2.2, cruiseThr = .72, cruiseN1 = 82, cruiseAlt = 34000, airV = 152, airPit = 2.4, airThr = .45, airN1 = 64, autoV = 128, finalV = 156, finalFlaps = 3, finalThr = .3, finalN1 = 50, toFlaps = 1, vr = 140, finalPit = 1.5, autoPit = 3, jetTrim = 0, jetFinalTrim = 0, finalVs = -4; double finTrim() const { return jetFinalTrim ? jetFinalTrim : jetTrim; } /* attitude and trim of a jet at the beginning of an approach */ double airTrim = -.17, finalTrim = -.02; /* propeller planes */ };
struct CrashPart { std::string k, p; V3 c, h; double m = 0, vn = 5, fuel = 0, wear = 0; bool eng = false, gear = false; };
struct CrashRule { std::string to; std::vector<std::string> parts; double lo[3], hi[3]; double jag = 0; }; // first match wins; x counts as |x|
struct Plane {
  std::string id, name, file /* empty: built in */, text, err; bool jet = false; std::string disp = "analog"; ACType ac{}; PropP pp{}; JetP jp{}; PlaneLook look; FlexP flex; Guns guns; PlaneSound snd; StartVals start; std::vector<CrashPart> crash; std::vector<CrashRule> rules; double crashR = 1.9, shatter = 26; std::vector<std::string> flapN;
  std::map<std::string, Section> sec; bool parsed = false, old = false; /* old: replaced by a newer version of the same file, or the plane of another player */ mutable std::string sha;
  bool droop = false; /* the flap lever moves nose and visor */ bool autobrake() const { return (disp == "airbus" || disp == "boeing") && jp.brakemed > 0; } /* the real plane has one: it brakes to a full stop, also when a take-off is broken off */ bool dials() const { return disp == "dials" || disp == "liner"; } /* round gauges from [gauges] */ bool small() const { return disp == "dials" || disp == "fighter"; } /* neither an airliner's cockpit nor its voices */ bool airbrake() const { return jp.sbl > 0 || jp.sbd > 0; }
  bool load(const std::string &t); // reads all numbers; shape and cockpit stay text until the plane is chosen
};
extern std::vector<std::unique_ptr<Plane>> PLANES; int planeIndex(const Aircraft &a); const Plane &builtin(int i); int builtins(); std::string checkGauges(const Plane &p); // gauges.cpp
void initPlanes(); std::string addPlane(const std::string &text, const std::string &file, int *index = nullptr); // returns an error text or nothing
Model buildPlane(const Plane &p, int quality); // models.cpp, cockpits.cpp
MB buildPilots(const Plane &p, std::string &err); // pilots.cpp: people in the seats, only seen from outside
std::vector<PartDraw> planeParts(const Plane &p, Aircraft &ac, bool inside);
// channels: named signals that move parts
struct Chan { static int find(const std::string &n); }; void channels(Aircraft &ac, double *c); constexpr int NCURVE = 32, NCHAN = 128; // curves a plane file may define; channels of the game and those curves behind them
struct Pane { V3 P, U, V, out; double w, h; }; struct Wiper { double u = 0, v = 0, sweep = 1.36, r0 = .17, r1 = .80; bool on = false; };
struct MoveOp { char t; V3 p, a; int ch; double k; }; struct Move { std::string part; std::vector<MoveOp> op; std::vector<MoveOp> cond; bool inside = false; };
struct Rig { std::map<std::string, Hinge> hinge; std::vector<Move> mv; struct Curve { int ch, to; std::vector<double> x, y; }; std::vector<Curve> cur; std::vector<Pane> pane; Wiper wip; std::map<std::string, std::pair<int, int>> lamps; bool ok = false; }; Rig &rigOf(const Plane &p);
