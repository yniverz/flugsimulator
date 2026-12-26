#include "gfx.h"
#include "platform.h"
#include <algorithm>
int view_w() { return view.w; } int view_h() { return view.h; } double view_scale() { return view.scale; }
static Program P[P_COUNT]; static GLuint vaoE;
void progsStart() { for (int i = 0; i < P_terrR; i++) if (P[i].id < 0) programStart(P[i], i); } // those of the real world only when they are needed
bool progsPoll(int i) { return programReady(P[i]); }
const Program &useProg(int id) { if (P[id].id < 0) programStart(P[id], id); programReady(P[id]); glUseProgram(P[id].p); return P[id]; }
void fmtOf(GLenum f, GLenum &fmt, GLenum &type) {
  switch (f) {
    case GL_R32F: fmt = GL_RED; type = GL_FLOAT; break; case GL_R16F: fmt = GL_RED; type = GL_HALF_FLOAT; break; case GL_RG16F: fmt = GL_RG; type = GL_HALF_FLOAT; break; case GL_RGBA16F: fmt = GL_RGBA; type = GL_HALF_FLOAT; break; case GL_RGBA32F: fmt = GL_RGBA; type = GL_FLOAT; break; case GL_R11F_G11F_B10F: fmt = GL_RGB; type = GL_HALF_FLOAT; break;
    case GL_R8: fmt = GL_RED; type = GL_UNSIGNED_BYTE; break; case GL_RG8: fmt = GL_RG; type = GL_UNSIGNED_BYTE; break; case GL_DEPTH_COMPONENT16: case GL_DEPTH_COMPONENT24: fmt = GL_DEPTH_COMPONENT; type = GL_UNSIGNED_INT; break; case GL_DEPTH_COMPONENT32F: fmt = GL_DEPTH_COMPONENT; type = GL_FLOAT; break; default: fmt = GL_RGBA; type = GL_UNSIGNED_BYTE;
  }
}
Tex mkTex(int w, int h, GLenum ifmt, const TexOpt &o) {
  Tex t; t.w = w; t.h = h; glGenTextures(1, &t.id); glActiveTexture(GL_TEXTURE16); glBindTexture(GL_TEXTURE_2D, t.id); GLenum f, ty; fmtOf(ifmt, f, ty); int n = 1; if (o.mip) while (std::max(w, h) >> n) n++; glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
  for (int i = 0; i < n; i++) glTexImage2D(GL_TEXTURE_2D, i, ifmt, std::max(1, w >> i), std::max(1, h >> i), 0, f, ty, i ? nullptr : o.data);
  glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_BASE_LEVEL, 0); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, n - 1); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, o.filt); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, o.mip ? GL_LINEAR_MIPMAP_LINEAR : o.filt); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, o.wrap); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, o.wrap);
  if (o.mip) glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAX_ANISOTROPY_EXT, 8); return t;
}
void delTex(Tex &t) { if (t.id) glDeleteTextures(1, &t.id); t = {}; }
GLuint mkFbo(std::initializer_list<GLuint> texs, GLuint depth) { GLuint f; glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); GLenum b[8]; int n = 0; for (GLuint t : texs) { b[n] = GL_COLOR_ATTACHMENT0 + n; glFramebufferTexture2D(GL_FRAMEBUFFER, b[n++], GL_TEXTURE_2D, t, 0); } if (depth) glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, depth, 0); if (n) glDrawBuffers(n, b); else { glDrawBuffer(GL_NONE); glReadBuffer(GL_NONE); } return f; }
void bindTex(int unit, GLuint t, GLenum target) { glActiveTexture(GL_TEXTURE0 + unit); glBindTexture(target, t); }
KeepTex::KeepTex(int a, int b, int c) : u{a, b, c} { for (int i = 0; i < 3; i++) { GLint v = 0; glActiveTexture(GLenum(GL_TEXTURE0 + u[i])); glGetIntegerv(GL_TEXTURE_BINDING_2D, &v); t[i] = GLuint(v); } }
KeepTex::~KeepTex() { for (int i = 0; i < 3; i++) bindTex(u[i], t[i]); }
void genMip(const Tex &t) { bindTex(16, t.id); glGenerateMipmap(GL_TEXTURE_2D); }
GLuint mkBuf(const void *d, size_t n, GLenum target, GLenum usage) { GLuint b; glGenBuffers(1, &b); glBindBuffer(target, b); glBufferData(target, n, d, usage); return b; }
void fullPassHere() { if (!vaoE) glGenVertexArrays(1, &vaoE); glBindVertexArray(vaoE); glDrawArrays(GL_TRIANGLES, 0, 3); }
void fullPass(GLuint f, int w, int h) { glBindFramebuffer(GL_FRAMEBUFFER, f); glViewport(0, 0, w, h); fullPassHere(); }
void attr(int l, int n, int stride, int off, int div) { glEnableVertexAttribArray(l); glVertexAttribPointer(l, n, GL_FLOAT, GL_FALSE, stride, (const void *)(intptr_t)off); if (div) glVertexAttribDivisor(l, div); }
