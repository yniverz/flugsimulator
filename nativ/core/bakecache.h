#pragma once
#include "plane.h"
// What was worked out for a plane (cockpit light, shading outside) on disk, so that it is there at once from the second start on. One file per plane and kind in the folder of the settings, "Berechnet/"; the next one replaces it. Not in the browser.
struct BakeFile { std::string name, key; }; // empty name: no cache
BakeFile bakeFile(const Plane &p, const char *kind, int quality, bool full); // the key holds the text of the plane, the settings and the version of the program
bool bakeLoad(const BakeFile &f, std::string &data); void bakeSave(const BakeFile &f, const std::string &data); // both may be called on any thread
uint16_t halfOf(float v); float floatOf(uint16_t h); // numbers with 16 bits, as the graphics card keeps them anyway
