#pragma once
#ifdef __APPLE__
#define GL_SILENCE_DEPRECATION
#include <OpenGL/gl3.h>
#include <OpenGL/gl3ext.h>
inline bool glLoad() { return true; }
#elif defined(__EMSCRIPTEN__) // the browser: WebGL 2, that is OpenGL ES 3.0. What it lacks is replaced here or at the few places that ask for __EMSCRIPTEN__ (shaders: GL_ES)
#include <GLES3/gl3.h>
#include <webgl/webgl2.h>
#include <emscripten/html5.h>
inline bool glLoad() { return true; }
#define GL_SAMPLER_2D_MULTISAMPLE 0x9108
inline void glClearDepth(double d) { glClearDepthf(float(d)); }
inline void glDrawBuffer(GLenum b) { glDrawBuffers(1, &b); }
#else
#include "gl_load.h"
#endif
#ifdef __EMSCRIPTEN__
#define GLSL_HEAD "#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp samplerCube;precision highp sampler3D;precision highp sampler2DArray;\n"
#else
#define GLSL_HEAD "#version 410 core\n"
#endif
#ifndef GL_TEXTURE_MAX_ANISOTROPY_EXT
#define GL_TEXTURE_MAX_ANISOTROPY_EXT 0x84FE
#endif
