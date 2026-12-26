#pragma once
#include "gl.h"
#include "math.h"
#include "program.h"
// Small OpenGL helpers, same roles as the helper methods of the original renderer.
struct Tex { GLuint id = 0; int w = 0, h = 0; explicit operator bool() const { return id; } };
struct TexOpt { GLenum filt = GL_LINEAR; bool mip = false; GLenum wrap = GL_CLAMP_TO_EDGE; const void *data = nullptr; };
void fmtOf(GLenum ifmt, GLenum &fmt, GLenum &type);
Tex mkTex(int w, int h, GLenum ifmt, const TexOpt &o = {});
void delTex(Tex &t);
GLuint mkFbo(std::initializer_list<GLuint> texs, GLuint depth = 0);
void bindTex(int unit, GLuint t, GLenum target = GL_TEXTURE_2D);
struct KeepTex { GLuint t[3]; int u[3]; KeepTex(int a, int b, int c); ~KeepTex(); }; // three texture units get back what they had; many are bound only once for the whole flight
void genMip(const Tex &t);
GLuint mkBuf(const void *data, size_t bytes, GLenum target = GL_ARRAY_BUFFER, GLenum usage = GL_STATIC_DRAW);
void fullPass(GLuint fbo, int w, int h);          // full-screen triangle
void fullPassHere();                                // the same into the current target
int view_w(); int view_h(); double view_scale();   // window size in pixels, pixels per point
void attr(int loc, int size, int stride, int off, int divisor = 0);
const Program &useProg(int id);                   // compiled on first use
void progsStart(); bool progsPoll(int i);
