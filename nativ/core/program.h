#pragma once
#include "gl.h"
#include "shaders.h"
#include <vector>
struct Uniform { std::string name; GLint loc; };
struct Program {
  GLuint p = 0, v = 0, f = 0; bool ok = false; int id = -1; std::vector<Uniform> u;
  GLint operator[](const char *n) const { for (auto &q : u) if (q.name == n) return q.loc; return -1; }
};
// Texture units of the real world. WebGL 2 promises only 32, and one unit holds a texture of each kind at the same time. So these share units whose other user has another kind (10 and 29: 3D, 25: cube, 30 and 31: array; 17 and 24: plain, the roads and their exact lines are arrays)
// and is never read by the same program; nobody has to bind anything again in between. Only U_OVM has a plain texture as a neighbour (uT2), which is bound right before it is used, always after the ground.
enum { U_FAR = 10, U_OVH = 25, U_MAT2 = 29, U_FARM = 30, U_FARM2 = 31, U_OVM = 28, U_ROAD = 17, U_LINE = 24 };
extern int shapeHalf; // 1: the map of the clouds has half as many points in each direction (low quality)
// Starts compiling (the driver may work in parallel); programReady() links, checks and assigns the fixed texture units.
void programStart(Program &o, int id);
bool programReady(Program &o, std::string *err = nullptr);
