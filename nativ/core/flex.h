#pragma once
// Wings that bend: section [flex] of a plane file (flugzeuge/FORMAT.md, handover/wing_flex.md). Only for the eye: nothing in the physics reads any of this.
#include "math.h"
#include <string>
#include <vector>
struct Aircraft; struct Stmt;
struct FlexP { // from the file. "Up" is the height of the wing tip against the shape in the file, m
  bool on = false; double x0 = 0, x1 = 1; /* bends from here to the tip */ double y0 = 0, ys = 0; /* line the sections turn around: height at the centre, slope */ double z1 = 1e9; /* from here back nothing bends: tailplane */ double sweep = 0, e0 = 0, es = 0; /* how much further out along the swept wing a point lies per m behind the elastic axis, and that axis: z at the centre, slope */
  double lift = 0, liftM = 1; /* the tip rises by this when the wings carry this mass at 1 g */ double own = 0; /* sinks by this under wing, engines and pylons at 1 g */ double fuel = 0, fuelM = 0, tanks = 1e9; /* sinks by this per ton of fuel in the wing; share this ton adds to the swinging mass; what both wings hold, kg */ double rest = 0, restKg = 0; /* up when parked with that much fuel in one wing */
  double hz = 1, damp = .03, air = .1; /* swings per second without fuel, damping, that of the air per 100 kg/(m2 s) of density times speed */ double ail = 0; /* where the ailerons lift, m from the centre */ double norm = 1; /* share of the strips of the wing in physics.cpp */
  struct Hang { V3 p; double nod = 0, hz = 3; std::vector<std::string> parts; }; std::vector<Hang> hang; /* engines: rigid, hung at p (right side) */ std::vector<std::string> still; /* parts that never move with the wing: gear */
};
struct FlexS { // state of one plane
  double q[2] = {}, v[2] = {}; /* left, right: tip against the unloaded wing, m, and its speed */ double up[2] = {}; /* against the shape in the file: what is drawn */ double nod[4][2] = {}, nodV[4][2] = {}; /* engines, degrees */
  double lift[2] = {}; /* load of the last step, 1: that of level flight with liftM */ double tank[2] = {__builtin_nan(""), __builtin_nan("")}; /* INPUT: kg of fuel in the left and right wing; not a number: worked out from the fuel on board */ bool set = false; V3 vel; double n = 1, p = 0, way = 0;
};
struct FlexTest { double nz = __builtin_nan(""), bend = __builtin_nan(""); bool off = false; }; extern FlexTest flexTest; // for test pictures: load factor or height of the tips held, no bending at all
double flexShape(double s), flexSlope(double s); // the bent line: height and its derivative at s = 0 (root) to 1 (tip), 1 at the tip
void flexLoad(FlexP &f, const std::vector<Stmt> &sec, double span, double twist, double fuel0); // twist: how much less a strip at the tip lifts than one at the centre, as share of the mean in cruise
double flexFuel(const Aircraft &ac, int side); // kg in one wing
void flexStep(Aircraft &ac, double dt, double rho, double roll); // own plane, after every step of the physics. roll: angular acceleration, right wing down
void flexFollow(Aircraft &ac, double dt); // planes that are only moved: load factor from their path
void flexSettle(Aircraft &ac, double nz); // at rest under this lift, 0: standing on the ground
V3 flexPoint(const FlexP &f, const double *up, const V3 &p); // where a point of the wing goes (axes of the plane)
bool flexHang(const FlexP &f, const FlexS &s, const std::string &part, Mat4 &m); // the way of an engine and what belongs to it
bool flexStill(const FlexP &f, const std::string &part);
void flexUni(const FlexP &f, const double *up, float *o); // 16 numbers for the shader (tools/patches_flex.js), which does the same as flexPoint
