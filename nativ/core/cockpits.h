#pragma once
#include "models.h"
struct CockpitState { double integ = .75, flood = .5; int dome = 0, strobe = 1, beacon = 1, wing = 0, nav = 1, rto = 0, nose = 0, belts = 1, smoke = 1, ann = 0; std::string sd, ndMode = "ARC"; /* flight computer: page (empty: by itself), first line of a list, chosen point; until when a new heading is shown beside the route */ std::string page; int pageTop = 0, pageSel = -1; double presel = 0; double ndRange = NIL; bool fd = true, ls = true, terr = true, tocfg = false, mw = false, mc = false; double chr = 0, ll = 0, wip = 0, wipOn = -1, wipW = 4.8; /* wiper: phase of the stroke, seconds since switching on (below 0: parked), speed */ std::map<std::string, bool> nd{{"ndARPT", true}}; };
struct Plane; void buildCockpit(const Plane &p, Model &m, int quality);
