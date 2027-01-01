#pragma once
// OpenGL functions for systems whose GL library does not export them itself (Linux, later Windows). platGL() of the platform layer finds them; glLoad() has to run once the context is current.
#if defined(_WIN32) && !defined(APIENTRY)
#define APIENTRY __stdcall // otherwise glcorearb.h pulls windows.h with all its macros into the core
#endif
#include <GL/glcorearb.h>
#include "platform.h"
#define GL_FUNCS(X) \
  X(glActiveTexture, PFNGLACTIVETEXTUREPROC) X(glAttachShader, PFNGLATTACHSHADERPROC) X(glBindBuffer, PFNGLBINDBUFFERPROC) X(glBindBufferBase, PFNGLBINDBUFFERBASEPROC) X(glBindFramebuffer, PFNGLBINDFRAMEBUFFERPROC) \
  X(glBindRenderbuffer, PFNGLBINDRENDERBUFFERPROC) X(glBindTexture, PFNGLBINDTEXTUREPROC) X(glBindVertexArray, PFNGLBINDVERTEXARRAYPROC) X(glBlendEquation, PFNGLBLENDEQUATIONPROC) X(glBlendFunc, PFNGLBLENDFUNCPROC) \
  X(glBlendFuncSeparate, PFNGLBLENDFUNCSEPARATEPROC) X(glBlitFramebuffer, PFNGLBLITFRAMEBUFFERPROC) X(glBufferData, PFNGLBUFFERDATAPROC) X(glBufferSubData, PFNGLBUFFERSUBDATAPROC) X(glClear, PFNGLCLEARPROC) \
  X(glClearColor, PFNGLCLEARCOLORPROC) X(glClearDepth, PFNGLCLEARDEPTHPROC) X(glColorMask, PFNGLCOLORMASKPROC) X(glCompileShader, PFNGLCOMPILESHADERPROC) X(glCreateProgram, PFNGLCREATEPROGRAMPROC) \
  X(glCreateShader, PFNGLCREATESHADERPROC) X(glDeleteBuffers, PFNGLDELETEBUFFERSPROC) X(glDeleteFramebuffers, PFNGLDELETEFRAMEBUFFERSPROC) X(glDeleteRenderbuffers, PFNGLDELETERENDERBUFFERSPROC) \
  X(glDeleteShader, PFNGLDELETESHADERPROC) X(glDeleteTextures, PFNGLDELETETEXTURESPROC) X(glDeleteVertexArrays, PFNGLDELETEVERTEXARRAYSPROC) X(glDepthFunc, PFNGLDEPTHFUNCPROC) X(glDepthMask, PFNGLDEPTHMASKPROC) \
  X(glDisable, PFNGLDISABLEPROC) X(glDrawArrays, PFNGLDRAWARRAYSPROC) X(glDrawArraysInstanced, PFNGLDRAWARRAYSINSTANCEDPROC) X(glDrawBuffer, PFNGLDRAWBUFFERPROC) X(glDrawBuffers, PFNGLDRAWBUFFERSPROC) \
  X(glDrawElementsInstanced, PFNGLDRAWELEMENTSINSTANCEDPROC) X(glEnable, PFNGLENABLEPROC) X(glEnableVertexAttribArray, PFNGLENABLEVERTEXATTRIBARRAYPROC) X(glFinish, PFNGLFINISHPROC) \
  X(glFramebufferRenderbuffer, PFNGLFRAMEBUFFERRENDERBUFFERPROC) X(glFramebufferTexture2D, PFNGLFRAMEBUFFERTEXTURE2DPROC) X(glFramebufferTextureLayer, PFNGLFRAMEBUFFERTEXTURELAYERPROC) X(glGenBuffers, PFNGLGENBUFFERSPROC) \
  X(glGenFramebuffers, PFNGLGENFRAMEBUFFERSPROC) X(glGenRenderbuffers, PFNGLGENRENDERBUFFERSPROC) X(glGenTextures, PFNGLGENTEXTURESPROC) X(glGenVertexArrays, PFNGLGENVERTEXARRAYSPROC) X(glGenerateMipmap, PFNGLGENERATEMIPMAPPROC) \
  X(glGetActiveUniform, PFNGLGETACTIVEUNIFORMPROC) X(glGetError, PFNGLGETERRORPROC) X(glGetIntegerv, PFNGLGETINTEGERVPROC) X(glGetProgramInfoLog, PFNGLGETPROGRAMINFOLOGPROC) X(glGetProgramiv, PFNGLGETPROGRAMIVPROC) \
  X(glGetShaderInfoLog, PFNGLGETSHADERINFOLOGPROC) X(glGetString, PFNGLGETSTRINGPROC) X(glGetUniformBlockIndex, PFNGLGETUNIFORMBLOCKINDEXPROC) X(glGetUniformLocation, PFNGLGETUNIFORMLOCATIONPROC) \
  X(glLinkProgram, PFNGLLINKPROGRAMPROC) X(glPixelStorei, PFNGLPIXELSTOREIPROC) X(glPolygonOffset, PFNGLPOLYGONOFFSETPROC) X(glReadBuffer, PFNGLREADBUFFERPROC) X(glReadPixels, PFNGLREADPIXELSPROC) X(glGetBufferSubData, PFNGLGETBUFFERSUBDATAPROC) \
  X(glRenderbufferStorageMultisample, PFNGLRENDERBUFFERSTORAGEMULTISAMPLEPROC) X(glScissor, PFNGLSCISSORPROC) X(glShaderSource, PFNGLSHADERSOURCEPROC) X(glTexImage2D, PFNGLTEXIMAGE2DPROC) \
  X(glTexImage2DMultisample, PFNGLTEXIMAGE2DMULTISAMPLEPROC) X(glTexImage3D, PFNGLTEXIMAGE3DPROC) X(glTexSubImage3D, PFNGLTEXSUBIMAGE3DPROC) X(glTexParameterf, PFNGLTEXPARAMETERFPROC) X(glTexParameteri, PFNGLTEXPARAMETERIPROC) X(glTexSubImage2D, PFNGLTEXSUBIMAGE2DPROC) \
  X(glUniform1f, PFNGLUNIFORM1FPROC) X(glUniform1fv, PFNGLUNIFORM1FVPROC) X(glUniform1i, PFNGLUNIFORM1IPROC) X(glUniform2f, PFNGLUNIFORM2FPROC) X(glUniform2fv, PFNGLUNIFORM2FVPROC) X(glUniform3f, PFNGLUNIFORM3FPROC) \
  X(glUniform3fv, PFNGLUNIFORM3FVPROC) X(glUniform4f, PFNGLUNIFORM4FPROC) X(glUniform4fv, PFNGLUNIFORM4FVPROC) X(glUniformBlockBinding, PFNGLUNIFORMBLOCKBINDINGPROC) X(glUniformMatrix3fv, PFNGLUNIFORMMATRIX3FVPROC) \
  X(glUniformMatrix4fv, PFNGLUNIFORMMATRIX4FVPROC) X(glUseProgram, PFNGLUSEPROGRAMPROC) X(glVertexAttrib4f, PFNGLVERTEXATTRIB4FPROC) X(glVertexAttribDivisor, PFNGLVERTEXATTRIBDIVISORPROC) \
  X(glVertexAttribPointer, PFNGLVERTEXATTRIBPOINTERPROC) X(glViewport, PFNGLVIEWPORTPROC)
#define X(n, t) inline t p_##n;
GL_FUNCS(X)
#undef X
inline bool glLoad() { bool ok = true; auto get = [&](auto &p, const char *n) { p = reinterpret_cast<std::remove_reference_t<decltype(p)>>(platGL(n)); if (!p) { platLog((std::string("OpenGL function missing: ") + n).c_str()); ok = false; } };
#define X(n, t) get(p_##n, #n);
  GL_FUNCS(X)
#undef X
  return ok; }
#define glActiveTexture p_glActiveTexture
#define glAttachShader p_glAttachShader
#define glBindBuffer p_glBindBuffer
#define glBindBufferBase p_glBindBufferBase
#define glBindFramebuffer p_glBindFramebuffer
#define glBindRenderbuffer p_glBindRenderbuffer
#define glBindTexture p_glBindTexture
#define glBindVertexArray p_glBindVertexArray
#define glBlendEquation p_glBlendEquation
#define glBlendFunc p_glBlendFunc
#define glBlendFuncSeparate p_glBlendFuncSeparate
#define glBlitFramebuffer p_glBlitFramebuffer
#define glBufferData p_glBufferData
#define glBufferSubData p_glBufferSubData
#define glClear p_glClear
#define glClearColor p_glClearColor
#define glClearDepth p_glClearDepth
#define glColorMask p_glColorMask
#define glCompileShader p_glCompileShader
#define glCreateProgram p_glCreateProgram
#define glCreateShader p_glCreateShader
#define glDeleteBuffers p_glDeleteBuffers
#define glDeleteFramebuffers p_glDeleteFramebuffers
#define glDeleteRenderbuffers p_glDeleteRenderbuffers
#define glDeleteShader p_glDeleteShader
#define glDeleteTextures p_glDeleteTextures
#define glDeleteVertexArrays p_glDeleteVertexArrays
#define glDepthFunc p_glDepthFunc
#define glDepthMask p_glDepthMask
#define glDisable p_glDisable
#define glDrawArrays p_glDrawArrays
#define glDrawArraysInstanced p_glDrawArraysInstanced
#define glDrawBuffer p_glDrawBuffer
#define glDrawBuffers p_glDrawBuffers
#define glDrawElementsInstanced p_glDrawElementsInstanced
#define glEnable p_glEnable
#define glEnableVertexAttribArray p_glEnableVertexAttribArray
#define glFinish p_glFinish
#define glFramebufferRenderbuffer p_glFramebufferRenderbuffer
#define glFramebufferTexture2D p_glFramebufferTexture2D
#define glFramebufferTextureLayer p_glFramebufferTextureLayer
#define glGenBuffers p_glGenBuffers
#define glGenFramebuffers p_glGenFramebuffers
#define glGenRenderbuffers p_glGenRenderbuffers
#define glGenTextures p_glGenTextures
#define glGenVertexArrays p_glGenVertexArrays
#define glGenerateMipmap p_glGenerateMipmap
#define glGetActiveUniform p_glGetActiveUniform
#define glGetError p_glGetError
#define glGetIntegerv p_glGetIntegerv
#define glGetProgramInfoLog p_glGetProgramInfoLog
#define glGetProgramiv p_glGetProgramiv
#define glGetShaderInfoLog p_glGetShaderInfoLog
#define glGetString p_glGetString
#define glGetUniformBlockIndex p_glGetUniformBlockIndex
#define glGetUniformLocation p_glGetUniformLocation
#define glLinkProgram p_glLinkProgram
#define glPixelStorei p_glPixelStorei
#define glPolygonOffset p_glPolygonOffset
#define glReadBuffer p_glReadBuffer
#define glReadPixels p_glReadPixels
#define glGetBufferSubData p_glGetBufferSubData
#define glRenderbufferStorageMultisample p_glRenderbufferStorageMultisample
#define glScissor p_glScissor
#define glShaderSource p_glShaderSource
#define glTexImage2D p_glTexImage2D
#define glTexImage2DMultisample p_glTexImage2DMultisample
#define glTexImage3D p_glTexImage3D
#define glTexSubImage3D p_glTexSubImage3D
#define glTexParameterf p_glTexParameterf
#define glTexParameteri p_glTexParameteri
#define glTexSubImage2D p_glTexSubImage2D
#define glUniform1f p_glUniform1f
#define glUniform1fv p_glUniform1fv
#define glUniform1i p_glUniform1i
#define glUniform2f p_glUniform2f
#define glUniform2fv p_glUniform2fv
#define glUniform3f p_glUniform3f
#define glUniform3fv p_glUniform3fv
#define glUniform4f p_glUniform4f
#define glUniform4fv p_glUniform4fv
#define glUniformBlockBinding p_glUniformBlockBinding
#define glUniformMatrix3fv p_glUniformMatrix3fv
#define glUniformMatrix4fv p_glUniformMatrix4fv
#define glUseProgram p_glUseProgram
#define glVertexAttrib4f p_glVertexAttrib4f
#define glVertexAttribDivisor p_glVertexAttribDivisor
#define glVertexAttribPointer p_glVertexAttribPointer
#define glViewport p_glViewport
