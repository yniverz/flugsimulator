#pragma once
#include "models.h"
#include <functional>
#include <memory>
// Light inside a cockpit: how much of the sky and of the ground reaches every place in it. Rays are sent from a grid of points through the built plane once,
// when somebody sits in it for the first time; the hull lets light through only where its windows are painted or cut (glazed()). FS_AC reads the result (uVol).
struct CabinPart { const std::vector<float> *v; Mat4 m; bool in; };
struct LightGrid { int n[3] = {}; V3 lo; double cell = 0; std::vector<float> v; /* 4 per point: mean brightness (open sky = 1), its slope along x y z */ V3 mid; double rad = 0; /* cockpit in a ball */ std::vector<float> lamp; /* 4 per point: dome light and light strip seen from there (0 to 1), weight (everything else is multiplied by it), 1 = outside */ V3 lp[3]; bool strip = false; double gain = 1, shield = 0; /* how far the eye opens; height of the glareshield */ size_t open = 0, tris = 0; double ms = 0; };
struct CabinJob; // light that is being worked out: on threads beside the game, in the browser a few milliseconds per picture
std::shared_ptr<CabinJob> cabinStart(const float *u, const V3 &eye, const std::vector<CabinPart> &parts, int quality, bool liner, bool wait, std::function<void(const LightGrid &)> then = nullptr, const std::vector<V3> &strip = {}); // wait: returns only when it is complete. Otherwise it begins with the first question for it. then: called on its thread at the end (not in the browser)
int cabinHas(const std::shared_ptr<CabinJob> &j, double secs); // 0 nothing yet, 1 a rough result, 2 all; secs: how long the browser may go on with it now
const LightGrid &cabinLight(const CabinJob &j, bool rough); // of the final one mid and rad are known from the beginning
LightGrid cabinGuess(const CabinJob &j); // what a cockpit looks like on average, until something is known
LightGrid cabinOn(const LightGrid &from, const LightGrid &to); // from, on the points of to
bool glazed(const float *u, int m, const V3 &p, const V3 &n, double margin); // window in the painted hull? The same rule as OPEN in tools/patches_planes.js. margin: metres that count as window around it, the frames in the cockpit give the exact edge
