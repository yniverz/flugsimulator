#include "program.h"
#include "platform.h"
#include <cstring>
static const struct { const char *n; int u; } UNITS[] = {{"uSky",0},{"uNoise",1},{"uHgt",2},{"uSurf",3},{"uMat",4},{"uDig",5},{"uTSh",6},{"uShTexA",7},{"uShTexS",8},{"uDepth",9},{"uN3",10},{"uPanel",11},{"uReg",12},{"uCur",13},{"uDist",14},{"uHist",15},{"uT",13},{"uB",14},{"uWorld",13},{"uCloud",14},{"uAcT",15},{"uS",13},{"uArt",17},{"uFl0",18},{"uFl1",19},{"uEye",20},{"uAvg",21},{"uRay",22},{"uBlk",23},{"uPath",24},{"uEnvC",25},{"uTr",26},{"uCd",27},{"uT2",28},{"uMS",29},{"uWkA",30},{"uWkB",31},{"uWkD",29},{"uFar",U_FAR},{"uOvH",U_OVH},{"uMat2",U_MAT2},{"uFarM",U_FARM},{"uFarM2",U_FARM2},{"uOvM",U_OVM},{"uRoad",U_ROAD},{"uLine",U_LINE},{"uGras",14},{"uVol",14},{"uVol2",13},{"uAO",22}};
int shapeHalf = 0;
static GLuint shader(GLenum t, int id) { std::string s = shaderText(id); const char *src[3] = {GLSL_HEAD, shapeHalf ? "#define SHQ 2.\n" : "#define SHQ 1.\n", s.c_str()}; GLuint o = glCreateShader(t); glShaderSource(o, 3, src, nullptr); glCompileShader(o); return o; }
void programStart(Program &o, int id) { o.id = id; o.p = glCreateProgram(); o.v = shader(GL_VERTEX_SHADER, progDefs[id].vs); o.f = shader(GL_FRAGMENT_SHADER, progDefs[id].fs); glAttachShader(o.p, o.v); glAttachShader(o.p, o.f); glLinkProgram(o.p); }
bool programReady(Program &o, std::string *err) {
  if (o.ok) return true; GLint k = 0; glGetProgramiv(o.p, GL_LINK_STATUS, &k);
  if (!k) { char l[3][700] = {}; glGetShaderInfoLog(o.v, 700, nullptr, l[0]); glGetShaderInfoLog(o.f, 700, nullptr, l[1]); glGetProgramInfoLog(o.p, 700, nullptr, l[2]); std::string e = std::string("Shader ") + progDefs[o.id].name + ": " + l[0] + l[1] + l[2]; if (!err) platFatal(e.c_str()); *err = e; return false; }
  glUseProgram(o.p); GLuint b = glGetUniformBlockIndex(o.p, "Frame"); if (b != GL_INVALID_INDEX) glUniformBlockBinding(o.p, b, 0);
  GLint n = 0; glGetProgramiv(o.p, GL_ACTIVE_UNIFORMS, &n);
  for (int i = 0; i < n; i++) {
    char nm[80]; GLint sz; GLenum ty; glGetActiveUniform(o.p, i, 80, nullptr, &sz, &ty, nm); GLint l = glGetUniformLocation(o.p, nm); if (l < 0) continue; o.u.push_back({nm, l});
    if (ty == GL_SAMPLER_2D || ty == GL_SAMPLER_3D || ty == GL_SAMPLER_2D_SHADOW || ty == GL_SAMPLER_2D_ARRAY_SHADOW || ty == GL_SAMPLER_2D_ARRAY || ty == GL_UNSIGNED_INT_SAMPLER_2D_ARRAY || ty == GL_SAMPLER_CUBE || ty == GL_SAMPLER_2D_MULTISAMPLE) { bool hit = false; for (auto &q : UNITS) if (!strcmp(q.n, nm)) { glUniform1i(l, q.u); hit = true; } if (!hit) { std::string e = std::string("Shader ") + progDefs[o.id].name + ": unbekannte Textur " + nm; if (!err) platFatal(e.c_str()); *err = e; return false; } }
  }
  glDeleteShader(o.v); glDeleteShader(o.f); return o.ok = true;
}
