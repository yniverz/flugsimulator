#pragma once
#include "canvas.h"
#include "cockpits.h"
#include "world.h"
struct Fms; struct NavData;
struct GunSight; struct PanelIn { const Fms *fms = nullptr; /* with a route, otherwise nullptr */ const NavData *nav = nullptr; double time = 0; const NavFix *navi = nullptr; Autopilot *ap = nullptr; bool stallWarn = false, ll = false, gpws = false; CockpitState *cp = nullptr; double now = 0, range = 12; const GunSight *gun = nullptr; /* guns armed */ V3 head; /* how far the head is from the eye point of the plane file, axes of the plane */ void (*chime)(const char *) = nullptr; };
struct Plane; struct RoutePt; std::string hhmm(double hours), levelText(double ft), pointName(const RoutePt &q);
struct NdStyle { Col line, active, point, next, limit, warn, top, aid; double lw = 2.4, size = 11.5, reach = 700; bool star = false, cstr = false, wpt = false, vor = false, ndb = false; }; void drawRoute(Ctx2D &g, const PanelIn &S, const Aircraft &ac, const std::function<V2(double, double)> &P, double heading, const NdStyle &st); // routemap.cpp
struct Panel { // Cessna: 2048 x 1024, the board uses the upper 896 px
  const Plane *pl = nullptr; World &W; Canvas full, dyn, cmp; int cmpX = 4, cmpY = 906; bool cmpDirty = true; explicit Panel(World &w) : W(w) {} virtual ~Panel() {} virtual void init(); virtual void draw(Aircraft &ac, const PanelIn &S, double dt); static const Canvas &map(World &w, double x = 0, double z = 0); /* the 82 km around this place, see World::picture */
protected:
  Canvas stat; double vsi = 0, tc = 0, oil = .5; void drawStatic(); void gps(Ctx2D &g, double x, double y, double w, double h, Aircraft &ac, const NavFix *n, double km, const PanelIn *S = nullptr);
};
struct TerrMap { V2 at{NIL, NIL}; /* its corner */ Canvas tcv; int tb0 = -99999, tb1 = 0; const Canvas &get(const World &W, const Aircraft &ac); }; // terrain relative to the flight altitude as a pattern of dots
struct BoeingPanel : Panel { using Panel::Panel; void init() override; void draw(Aircraft &ac, const PanelIn &S, double dt) override; struct Impl; std::shared_ptr<Impl> d; };
struct DialPanel : Panel { using Panel::Panel; void init() override; void draw(Aircraft &ac, const PanelIn &S, double dt) override; struct Impl; std::shared_ptr<Impl> d; }; // gauges.cpp: round gauges described in the plane file
struct FighterPanel : Panel { using Panel::Panel; void init() override; void draw(Aircraft &ac, const PanelIn &S, double dt) override; struct Impl; std::shared_ptr<Impl> d; }; // glassef.cpp: head-up display and three screens
struct GlassPanel : Panel { using Panel::Panel; void init() override; void draw(Aircraft &ac, const PanelIn &S, double dt) override; struct Impl; std::shared_ptr<Impl> d; };
void ptxt(Ctx2D &g, const std::string &s, double x, double y, double sz, Col c = rgb(0xf1f1ec), Align al = A_CENTER, int wt = 600);
