#pragma once
#include "gl.h"
#include "shaders.h"
#include <vector>
struct Uniform { std::string name; GLint loc; };
struct Program {
  GLuint p = 0, v = 0, f = 0; bool ok = false; int id = -1; std::vector<Uniform> u;
  GLint operator[](const char *n) const { for (auto &q : u) if (q.name == n) return q.loc; return -1; }
};
// Starts compiling (the driver may work in parallel); programReady() links, checks and assigns the fixed texture units.
void programStart(Program &o, int id);
bool programReady(Program &o, std::string *err = nullptr);
