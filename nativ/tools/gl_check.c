#define GL_SILENCE_DEPRECATION
#include <OpenGL/OpenGL.h>
#include <OpenGL/gl3.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
static char*rd(const char*p){FILE*f=fopen(p,"rb");fseek(f,0,2);long n=ftell(f);rewind(f);char*s=malloc(n+1);fread(s,1,n,f);s[n]=0;fclose(f);return s;}
static GLuint sh(GLenum t,const char*p,int*ok){char*s=rd(p);char*b=strchr(s,'\n');const char*src[2]={"#version 410 core\n",b+1};GLuint o=glCreateShader(t);glShaderSource(o,2,src,0);glCompileShader(o);GLint k;glGetShaderiv(o,GL_COMPILE_STATUS,&k);if(!k){char l[600];glGetShaderInfoLog(o,600,0,l);printf("FEHLER %s: %s\n",strrchr(p,'/')+1,l);*ok=0;}return o;}
int main(int c,char**v){CGLPixelFormatAttribute a[]={kCGLPFAOpenGLProfile,(CGLPixelFormatAttribute)kCGLOGLPVersion_GL4_Core,kCGLPFAAccelerated,0};CGLPixelFormatObj pf;GLint n;CGLError e=CGLChoosePixelFormat(a,&pf,&n);CGLContextObj x;if(e||!pf){printf("kein GL4 %d\n",e);return 1;}CGLCreateContext(pf,0,&x);CGLSetCurrentContext(x);printf("%s | %s | GLSL %s\n",glGetString(GL_RENDERER),glGetString(GL_VERSION),glGetString(GL_SHADING_LANGUAGE_VERSION));GLint q;glGetIntegerv(GL_MAX_TEXTURE_IMAGE_UNITS,&q);printf("Einheiten %d ",q);glGetIntegerv(GL_MAX_COMBINED_TEXTURE_IMAGE_UNITS,&q);printf("gesamt %d ",q);glGetIntegerv(GL_MAX_SAMPLES,&q);printf("MSAA %d ",q);glGetIntegerv(GL_MAX_TEXTURE_SIZE,&q);printf("Textur %d\n",q);
GLuint va;glGenVertexArrays(1,&va);glBindVertexArray(va);DIR*d=opendir(v[1]);struct dirent*f;int g=0,b=0;while((f=readdir(d))){char*t=strstr(f->d_name,".vert");if(!t)continue;*t=0;char p[900];int ok=1;snprintf(p,900,"%s/%s.vert",v[1],f->d_name);GLuint A=sh(GL_VERTEX_SHADER,p,&ok);snprintf(p,900,"%s/%s.frag",v[1],f->d_name);GLuint B=sh(GL_FRAGMENT_SHADER,p,&ok);if(ok){GLuint P=glCreateProgram();glAttachShader(P,A);glAttachShader(P,B);glLinkProgram(P);GLint k;glGetProgramiv(P,GL_LINK_STATUS,&k);if(!k){char l[600];glGetProgramInfoLog(P,600,0,l);printf("LINK %s: %s\n",f->d_name,l);ok=0;}}ok?g++:b++;}printf("Programme ok %d, fehlerhaft %d, GL-Fehler %d\n",g,b,glGetError());return 0;}
