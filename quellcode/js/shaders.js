'use strict';
// ============================================================================ GLSL
const GL_HEAD = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler3D; precision highp sampler2DShadow; precision highp sampler2DArrayShadow;
#define PI 3.14159265
#define SIZE 81920.
#define HALF 40960.
`;
const GL_NOISE = `
uvec2 pcg2(uvec2 v){ v=v*1664525u+1013904223u; v.x+=v.y*1664525u; v.y+=v.x*1664525u; v^=v>>16u; v.x+=v.y*1664525u; v.y+=v.x*1664525u; v^=v>>16u; return v; }
uvec3 pcg3(uvec3 v){ v=v*1664525u+1013904223u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; v^=v>>16u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; return v; }
vec2 hash2(ivec2 p){ return vec2(pcg2(uvec2(p)))/4294967295.; }
vec3 hash3(ivec3 p){ return vec3(pcg3(uvec3(p)))/4294967295.; }
vec3 noised(vec2 x){ ivec2 i=ivec2(floor(x)); vec2 f=fract(x);
  vec2 u=f*f*f*(f*(f*6.-15.)+10.), du=30.*f*f*(f*(f-2.)+1.);
  vec2 ga=hash2(i)*2.-1., gb=hash2(i+ivec2(1,0))*2.-1., gc=hash2(i+ivec2(0,1))*2.-1., gd=hash2(i+ivec2(1,1))*2.-1.;
  float a=dot(ga,f), b=dot(gb,f-vec2(1,0)), c=dot(gc,f-vec2(0,1)), d=dot(gd,f-vec2(1,1));
  return vec3(a+u.x*(b-a)+u.y*(c-a)+u.x*u.y*(a-b-c+d), ga+u.x*(gb-ga)+u.y*(gc-ga)+u.x*u.y*(ga-gb-gc+gd)+du*(u.yx*(a-b-c+d)+vec2(b,c)-a)); }
float fbm(vec2 p,int o){ float s=0.,a=.5; for(int i=0;i<o;i++){ s+=a*noised(p).x; p=mat2(1.6,1.2,-1.2,1.6)*p+7.3; a*=.5; } return s*1.4; }
`;
const GL_FRAME = `
layout(std140) uniform Frame { mat4 uVP,uPrevVP,uInvVP,uShA,uShS;
 vec4 uCam,uSun,uLight,uLightCol,uAmbUp,uAmbDn,uHaze,uCloudP,uRes,uLLPos,uLLDir,uMisc,uDelta,uFire,uScorch,uGouge,uCrash; vec4 uCas[3]; vec4 uWx,uWx2; };
#define uTime uCam.w
#define uNight uSun.w
`;
// Atmosphäre: Himmel-LUT-Zugriff, Luftperspektive, Wolkenschatten
const GL_ATMO = `
uniform sampler2D uSky, uNoise;
vec2 skyUV(vec3 d){ float el=asin(clamp(d.y,-1.,1.)); vec2 a=normalize(d.xz+vec2(1e-6,0)), s=normalize(uSun.xz+vec2(1e-6,0));
  float az=acos(clamp(dot(a,s),-1.,1.)); float v=sign(el)*sqrt(abs(el)/(PI*.5));
  return vec2(mix(.5/256.,1.-.5/256.,az/PI), .5+.5*v*(1.-1./128.)); }
vec3 skyCol(vec3 d){ vec3 c=textureLod(uSky,skyUV(d),0.).rgb; float ov=smoothstep(.75,1.,uHaze.z); if(ov>0.){ float l=dot(c,vec3(.25,.6,.15)); c=mix(c,l*vec3(.94,1.,1.07),ov*.88)*(1.-.45*uWx.w-.12*uWx.x); } return c; }
float odInt(float y0,float y1,float d,float H){ y0=max(y0,-50.); y1=max(y1,-50.); float dy=(y1-y0)/H; float e0=exp(-y0/H); return abs(dy)<1e-3? d*e0 : d*(e0-exp(-y1/H))/dy; }
vec3 aerialT(vec3 rel){ float d=length(rel); float y1=uCam.y+rel.y+dot(rel.xz,rel.xz)/12742e3;
  return exp(-(vec3(5.8e-6,13.5e-6,33.1e-6)*odInt(uCam.y,y1,d,8000.)+uHaze.x*1.1*odInt(uCam.y,y1,d,uHaze.y))); }
vec3 aerial(vec3 c,vec3 rel){ vec3 T=aerialT(rel); vec3 d=normalize(rel); d.y=max(d.y,-.015)+.012; return c*T+skyCol(normalize(d))*(1.-T); }
float cloudCov(vec2 p){ p-=uCloudP.zw; float a=textureLod(uNoise,p/46000.,0.).r, b=textureLod(uNoise,p/14500.+.37,0.).r;
  float n=a*.55+b*.45, th=mix(.80,.22,uHaze.z); return smoothstep(th,th+.17,n)*step(.01,uHaze.z); }
float cloudShadow(vec3 w){ vec2 p=w.xz+uLight.xz/max(uLight.y,.1)*max(uCloudP.x+250.-w.y,0.); return mix(1.,.10,smoothstep(.12,.75,cloudCov(p))*smoothstep(uCloudP.y,uCloudP.x,w.y)); }
`;
const GL_LIT = `
uniform sampler2DShadow uShTexA; uniform sampler2DArrayShadow uShTexS; uniform sampler2D uTSh;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shA(vec3 rel,float r){ vec4 q=uShA*vec4(rel,1.); vec3 c=q.xyz*.5+.5; if(any(greaterThan(abs(c.xy-.5),vec2(.5)))) return 1.;
  c.z=min(c.z,.9999)-.0006; float s=0.; float a0=ign(gl_FragCoord.xy)*6.283;
  for(int i=0;i<12;i++){ float a=a0+float(i)*2.39996, k=sqrt((float(i)+.5)/12.)*r; s+=textureLod(uShTexA,vec3(c.xy+vec2(cos(a),sin(a))*k,c.z),0.); } return s/12.; }
float shS(vec3 rel){ if(uShS[3][3]<.5) return 1.; vec3 q=mat3(uShS)*rel; float j=ign(gl_FragCoord.xy), a0=j*6.283;
  for(int k=0;k<3;k++){ vec4 C=uCas[k]; if(C.w<=0.) continue; vec2 c=(q.xy+C.xy)*C.w; float m=max(abs(c.x),abs(c.y)); if(m>(k<2?.90+.08*j:.99)) continue; float tx=2./(C.w*2048.), dep=2.2/C.w+400.; float z=(q.z+C.z-.10-tx*1.1)/dep*.5+.5; c=c*.5+.5; float s=0.; float r=(k==0?1.5:1.25)/2048.; for(int i=0;i<6;i++){ float a=a0+float(i)*2.39996, l=sqrt((float(i)+.5)/6.)*r; s+=texture(uShTexS,vec4(c+vec2(cos(a),sin(a))*l,float(k),z)); } s/=6.; return k==2?mix(s,1.,smoothstep(.80,.98,m)):s; }
  return 1.; }
vec3 fireL(vec3 rel,vec3 N){ if(uFire.w<=0.) return vec3(0); vec3 d=uFire.xyz-rel; float l2=dot(d,d),R=uCrash.z; return vec3(1.,.46,.13)*uFire.w*max(dot(N,d/sqrt(l2+.01))*.75+.25,0.)/(l2/(R*R)+1.); }
vec3 landing(vec3 rel,vec3 N){ vec3 fi=fireL(rel,N); if(uLLPos.w<=0.) return fi; vec3 d=rel-uLLPos.xyz; float l=length(d); d/=l; float c=dot(d,uLLDir.xyz);
  return fi+vec3(1.,.93,.8)*uLLPos.w*smoothstep(.93,.99,c)*max(dot(N,-d),0.05)*min(1.,60./(l*l+4.))*.6*exp(-l/500.); }
float ggx(vec3 N,vec3 V,vec3 L,float r){ vec3 H=normalize(V+L); float a=r*r,a2=a*a,nh=max(dot(N,H),0.),nl=max(dot(N,L),0.),nv=max(dot(N,V),1e-3); float d=nh*nh*(a2-1.)+1.; float k=a*.5;
  return a2/(PI*d*d)*nl*.25/((nl*(1.-k)+k)*(nv*(1.-k)+k)); }
vec3 amb(vec3 N){ return mix(uAmbDn.rgb,uAmbUp.rgb,N.y*.5+.5); }
`;
const VS_FULL = GL_HEAD + `out vec2 vUV; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vUV=p*.5+.5; gl_Position=vec4(p,1.,1.); }`;

// ---------------------------------------------------------------- Generatoren
const FS_NOISE2D = GL_HEAD + GL_NOISE + `in vec2 vUV; out vec4 o;
ivec2 wr(ivec2 p,int n){ return ((p%n)+n)%n; }
float pn(vec2 x,int n){ ivec2 i=ivec2(floor(x)); vec2 f=fract(x),u=f*f*f*(f*(f*6.-15.)+10.);
  #define G(a) dot(hash2(wr(i+a,n)+n*17)*2.-1.,f-vec2(a))
  return mix(mix(G(ivec2(0,0)),G(ivec2(1,0)),u.x),mix(G(ivec2(0,1)),G(ivec2(1,1)),u.x),u.y); }
float pf(vec2 u,int n,int oc){ float s=0.,a=.5; for(int k=0;k<oc;k++){ s+=a*pn(u*float(n),n); n*=2; a*=.5; } return s; }
float wo(vec2 x,int n){ ivec2 i=ivec2(floor(x)); vec2 f=fract(x); float d=9.; for(int a=-1;a<2;a++) for(int b=-1;b<2;b++){ vec2 q=vec2(a,b)+hash2(wr(i+ivec2(a,b),n)+n*7)-f; d=min(d,dot(q,q)); } return 1.-min(sqrt(d),1.); }
float df(vec2 u){ float s=0.,a=.5; int n=6; for(int k=0;k<6;k++){ s+=a*pn(u*float(n)+float(k)*0.,n); n*=2; a*=.5; } return s; }
void main(){ float e=1./512.; float d0=df(vUV),dx=df(vUV+vec2(e,0))-d0,dy=df(vUV+vec2(0,e))-d0;
  o=vec4(clamp(.5+pf(vUV,4,6)*1.15,0.,1.), wo(vUV*32.,32)*.65+wo(vUV*64.,64)*.35, .5+dx*8., .5+dy*8.); }`;
const FS_NOISE3D = GL_HEAD + GL_NOISE + `in vec2 vUV; uniform float uZ; out vec4 o;
ivec3 wr(ivec3 p,int n){ return ((p%n)+n)%n; }
float pn(vec3 x,int n){ ivec3 i=ivec3(floor(x)); vec3 f=fract(x),u=f*f*f*(f*(f*6.-15.)+10.); float r=0.;
  for(int k=0;k<8;k++){ ivec3 c=ivec3(k&1,(k>>1)&1,k>>2); vec3 w=mix(1.-u,u,vec3(c)); r+=w.x*w.y*w.z*dot(hash3(wr(i+c,n)+n*31)*2.-1.,f-vec3(c)); } return r; }
float wo(vec3 x,int n){ ivec3 i=ivec3(floor(x)); vec3 f=fract(x); float d=9.; for(int a=-1;a<2;a++) for(int b=-1;b<2;b++) for(int c=-1;c<2;c++){ ivec3 g=ivec3(a,b,c); vec3 q=vec3(g)+hash3(wr(i+g,n)+n*13)-f; d=min(d,dot(q,q)); } return 1.-min(sqrt(d),1.); }
void main(){ vec3 p=vec3(vUV,uZ); float P=pn(p*4.,4)*.6+pn(p*8.,8)*.3+pn(p*16.,16)*.15; P=clamp(P*.9+.55,0.,1.);
  float w1=wo(p*5.,5)*.6+wo(p*10.,10)*.28+wo(p*20.,20)*.12; float w2=wo(p*8.,8)*.55+wo(p*16.,16)*.3+wo(p*28.,28)*.15;
  o=vec4(clamp(mix(w1,1.,P*.62)*1.35-.42,0.,1.),w2,P,1.); }`;

// Weltlayout (km) wird aus world.js eingesetzt
const GEN_U = `uniform float uCell; uniform int uN;`;
const FS_BASE = L => GL_HEAD + GL_NOISE + GEN_U + `in vec2 vUV; out vec4 o;
${L}
float seg(vec2 p,vec2 a,vec2 b,out float t){ vec2 q=p-a,d=b-a; t=clamp(dot(q,d)/dot(d,d),0.,1.); return length(q-d*t); }
void main(){ vec2 p=(gl_FragCoord.xy-.5)*uCell/1000.-40.96;
  vec2 w=p+vec2(noised(p*.10+3.1).x,noised(p*.10+17.7).x)*3.2+vec2(noised(p*.31+5.).x,noised(p*.31+9.).x)*.9;
  float r=length((w-vec2(1.5,0))*vec2(1.,1.08)); float cont=1.-r/28.5+.34*fbm(p*.075+2.,3)+.08*fbm(p*.4+8.,3);
  for(int i=0;i<4;i++){ float d=length(w-ISL[i].xy)/ISL[i].z; cont=max(cont,.42*(1.-d)+.10*fbm(p*.5+float(i)*9.,4)); }
  float h=cont*340.;
  if(cont>0.){ float in1=smoothstep(.02,.5,cont); h=min(h,24.+90.*cont); h+=in1*(pow(clamp(fbm(p*.33+20.,4)*.9+.5,0.,1.),1.6)*210.+60.*cont); }
  vec2 mq=(w-vec2(9.5,-6.5))/vec2(16.5,13.5); float M=smoothstep(1.08,.15,length(mq))*smoothstep(0.,.2,cont);
  float n1=1.-abs(noised(w*.105+31.).x*1.9), n2=1.-abs(noised(w*.23+11.).x*1.8), n3=noised(w*.5+3.).x*.5+.5;
  float rid=clamp(n1*.55+n2*n1*.40+n3*.16,0.,1.2); h+=M*(130.+2450.*pow(rid,2.5)*mix(.55,1.,M));
  { float r3=1.-abs(noised(w*.42+41.).x*2.1), r4=1.-abs(noised(w*.88+13.).x*2.1); r3*=r3; r4*=r4; h+=M*smoothstep(.15,.6,rid)*(640.*(r3-.55)+300.*r3*(r4-.5)); }
  float m2=smoothstep(1.,.2,length((w-vec2(-7.,-15.))/vec2(9.,7.)))*smoothstep(.0,.25,cont); h+=m2*(520.*pow(clamp(n2,0.,1.),2.)+60.);
  // Fjord
  { float t; vec2 q=p+vec2(noised(p*.45).x,noised(p*.45+4.).x)*1.1; float d=min(seg(q,FJ[0],FJ[1],t),seg(q,FJ[1],FJ[2],t)); h=mix(min(h,-45.),h,smoothstep(.45,2.3,d)); }
  h=max(h,-160.); o=vec4(h,0,0,1); }`;
const FS_ERODE = L => GL_HEAD + GL_NOISE + GEN_U + `in vec2 vUV; out vec4 o; uniform sampler2D uB;
${L}
float seg(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)); }
float B(ivec2 c){ return texelFetch(uB,clamp(c,ivec2(0),ivec2(uN-1)),0).r; }
vec3 gully(vec2 p,vec2 dir){ ivec2 ip=ivec2(floor(p)); vec2 fp=fract(p); vec3 va=vec3(0); float wt=0.;
  for(int i=-1;i<=2;i++) for(int j=-1;j<=2;j++){ vec2 g=vec2(i,j), h=hash2(ip+ivec2(i,j))*.5; vec2 pp=fp-g+h; float w=exp(-dot(pp,pp)*2.); float m=dot(pp,dir)*6.28318; va+=vec3(cos(m),-sin(m)*dir)*w; wt+=w; } return va/wt; }
float smin(float a,float b,float k){ float h=clamp(.5+.5*(b-a)/k,0.,1.); return mix(b,a,h)-k*h*(1.-h); }
void main(){ ivec2 c=ivec2(gl_FragCoord.xy); vec2 p=(gl_FragCoord.xy-.5)*uCell/1000.-40.96; float h=B(c); int e=int(60./uCell);
  vec2 g=vec2(B(c+ivec2(e,0))-B(c-ivec2(e,0)),B(c+ivec2(0,e))-B(c-ivec2(0,e)))/(2.*float(e)*uCell);
  float land=smoothstep(2.,60.,h); vec2 gg=g; float f=1.05, amp=.17, sum=0.;
  for(int i=0;i<6;i++){ float s=length(gg); vec2 dir=vec2(gg.y,-gg.x)/max(s,1e-4)*smoothstep(0.,.10,s); vec3 q=gully(p*f+float(i)*3.7,dir); float a=amp*min(s,1.05)*1000./f; sum+=a*(q.x-.35*float(i==0)); gg+=q.yz*6.28318*a*f/1000.*.75; f*=1.93; amp*=.86; }
  h+=sum*land; h+=land*(fbm(p*5.,4)*7.+fbm(p*22.,2)*2.2*smoothstep(.1,.5,length(g)));
  // Trasse der Landstraßen: geglättete Höhe ohne Rinnen, weiche Böschung
  { vec2 wm=p*1000.,wp=rwarp(wm); float ds=1e4,s; for(int i=0;i<NR;i++) ds=min(ds,roadD(wm,wp,i,s)); if(ds<130.){ float a=0.,w=0.; for(int i=-4;i<=4;i++) for(int j=-4;j<=4;j++){ float k=exp(-float(i*i+j*j)*.09); a+=B(c+ivec2(i,j)*max(1,int(55./uCell)))*k; w+=k; } h=mix(a/w,h,smoothstep(16.,130.,ds)); } }
  // Flussbett bis zum Meer
  { vec2 q=p+vec2(noised(p*.55+2.).x,noised(p*.55+7.).x)*.9; float d=1e3; for(int i=0;i<RN-1;i++) d=min(d,seg(q,RIV[i],RIV[i+1])); h=smin(h,-7.+max(d-.085,0.)*62.+max(d-1.,0.)*90.,10.); }
  // Flugplätze und Orte einebnen
  for(int i=0;i<NA;i++){ vec2 d=p-AP[i].xy; float a=AP[i].z; vec2 q=vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a)))); float el=AP[i].w;
    float far=length(max(abs(q)-vec2(AQ[i].x+5.2,.30),0.)); h=smin(h,el+4.+max(far-.1,0.)*AQ[i].z+far*far*85.,18.);
    float nr=length(max(abs(q)-vec2(AQ[i].x+.22,AQ[i].y),0.)); h=mix(el,h,smoothstep(0.,AQ[i].w,nr)); }
  for(int i=0;i<NT;i++){ if(TW[i].w<-1.) continue; float d=length(p-TW[i].xy)/TW[i].z; float tgt=TW[i].w+(h-TW[i].w)*.12; if(h>-2.||i==0) h=mix(tgt,h,smoothstep(.85,1.6,d)); }
  { vec2 q=p+vec2(noised(p*.55+2.).x,noised(p*.55+7.).x)*.9; float d=1e3; for(int i=0;i<RN-1;i++) d=min(d,seg(q,RIV[i],RIV[i+1])); float k=1.; for(int i=0;i<NA;i++) k*=smoothstep(.5,1.2,length(p-AP[i].xy)); h=mix(h,min(h,-7.+max(d-.085,0.)*160.),k); }
  o=vec4(h,0,0,1); }`;
const FS_SURF = GL_HEAD + `in vec2 vUV; out vec4 o; uniform sampler2D uB; uniform float uCell; uniform int uN;
float B(ivec2 c){ return texelFetch(uB,clamp(c,ivec2(0),ivec2(uN-1)),0).r; }
void main(){ ivec2 c=ivec2(gl_FragCoord.xy); float h=B(c); vec2 g=vec2(B(c+ivec2(1,0))-B(c-ivec2(1,0)),B(c+ivec2(0,1))-B(c-ivec2(0,1)))/(2.*uCell);
  float s=0.; for(int i=0;i<16;i++){ float a=float(i)*2.4, r=40.+float(i)*26.; ivec2 q=ivec2(vec2(cos(a),sin(a))*r/uCell); s+=clamp((B(c+q)-h)/r*.9,-.3,1.); } 
  o=vec4(g,h,clamp(1.05-s/16.*1.5,.25,1.)); }`;
const FS_MAT = L => GL_HEAD + GL_NOISE + `in vec2 vUV; out vec4 o; uniform sampler2D uS;
${L}
void main(){ vec2 p=vUV*81.92-40.96; vec4 s=texture(uS,vUV); float h=s.z, sl=length(s.xy);
  float town=0.; for(int i=0;i<NT;i++){ vec2 wm=p*1000.; if(length(wm-TW[i].xy*1000.)>TW[i].z*1400.) continue; vec2 b=TX[i].yz; town=max(town,step(townF((floor(townQ(wm,i)/b)+.5)*b,i),.93)); } town*=smoothstep(1.,3.,h);
  float ap=0.,af=0.,az=0.; for(int i=0;i<NA;i++){ vec2 d=p-AP[i].xy; float a=AP[i].z; vec2 q=vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a)))); float bg=step(20.,RW[i].x), yM=RW[i].x+RW[i].z+RW[i].y+AS[i].y*2.; vec2 b=vec2(abs(q.x)*1000.-AQ[i].x*1000.-mix(70.,260.,bg),max(-q.y*1000.-RW[i].x-mix(35.,110.,bg),q.y*1000.-yM-mix(20.,70.,bg))); ap=max(ap,smoothstep(75.,28.,max(b.x,b.y))); az=max(az,smoothstep(-20.,-60.,max(b.x,b.y)));
    b=abs(q)-vec2(AQ[i].x+.45,AQ[i].y+.05); af=max(af,smoothstep(.09,.0,max(b.x,b.y))); b=abs(q)-vec2(AQ[i].x+1.3,.13); af=max(af,smoothstep(.09,.0,max(b.x,b.y))); }
  float hi=smoothstep(180.,420.,h); float n=fbm(p*.75+40.,4)*.9+.5+fbm(p*3.,3)*.35;
  float fo=smoothstep(mix(.62,.40,hi)-smoothstep(.12,.35,sl)*.28,mix(.70,.50,hi)-smoothstep(.12,.35,sl)*.28,n);
  fo*=smoothstep(3.,8.,h)*smoothstep(1720.,1480.,h+fbm(p*2.,3)*260.)*smoothstep(1.15,.8,sl)*(1.-town)*(1.-af);
  float fi=smoothstep(3.,9.,h)*smoothstep(430.,330.,h)*smoothstep(.24,.13,sl)*(1.-town)*(1.-az);
  o=vec4(fo,fi,town,ap); }`;
const FS_TSH = GL_HEAD + `in vec2 vUV; out vec4 o; uniform sampler2D uS; uniform vec3 uL;
void main(){ float h=textureLod(uS,vUV,0.).z; h=max(h,0.); vec2 d=uL.xz/SIZE; float t=60.,s=1.; float k=1./max(length(uL.xz),.05);
  for(int i=0;i<90;i++){ vec3 q=vec3(vUV+d*t,h+uL.y*t); if(q.z>3100.||s<=0.) break; float hh=textureLod(uS,q.xy,0.).z; s=min(s,.5+(q.z-hh)/(t*.014+6.)); t+=max(30.,t*.055); }
  float v=clamp(s,0.,1.); o=vec4(v,0,0,1); }`;

// ---------------------------------------------------------------- Himmel-LUT (Einfachstreuung + Mehrfachstreu-Näherung)
const FS_SKYLUT = GL_HEAD + `in vec2 vUV; out vec4 o; uniform vec4 uP; uniform vec3 uS; // uP: Kamerahöhe, betaM, HM, nacht
const float RE=6371e3; const vec3 bR=vec3(5.8e-6,13.5e-6,33.1e-6), bO=vec3(.65e-6,1.88e-6,.085e-6);
float hAt(float h0,float mu,float t){ return h0+t*mu+t*t*(1.-mu*mu)/(2.*(RE+h0)); }
vec3 dens(float h){ h=max(h,0.); return vec3(exp(-h/8000.),exp(-h/uP.z),max(0.,1.-abs(h-25e3)/15e3)); }
vec3 ext(vec3 d){ return bR*d.x+uP.y*1.1*d.y+bO*d.z; }
vec3 Tsun(float h,float mu){ float y=h; float b=-(RE+h)*mu; float hmin=mu<0.? (RE+h)*sqrt(1.-mu*mu)-RE : h; float vis=smoothstep(-6000.,1500.,hmin); if(vis<=0.) return vec3(0);
  float L=-(RE+h)*mu+sqrt(max((RE+h)*(RE+h)*(mu*mu-1.)+6471e3*6471e3,0.)); vec3 od=vec3(0); float dt; float prev=0.; for(int i=1;i<=10;i++){ float t=L*pow(float(i)/10.,2.); dt=t-prev; float tm=(t+prev)*.5; float hh=sqrt((RE+h)*(RE+h)+tm*tm+2.*(RE+h)*tm*mu)-RE; od+=dens(hh)*dt; prev=t; } return exp(-ext(od))*vis; }
void main(){ float az=(vUV.x-.5/256.)/(1.-1./256.)*PI; float v=(vUV.y*2.-1.)/(1.-1./128.); float el=sign(v)*v*v*PI*.5; el=clamp(el,-1.5707,1.5707);
  vec3 d=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az)); vec3 s=vec3(length(uS.xz),uS.y,0.); float h0=max(uP.x,2.), r0=RE+h0, mu=d.y;
  float disc=r0*r0*(mu*mu-1.)+RE*RE; bool gr=mu<0.&&disc>0.; float L=gr? -r0*mu-sqrt(disc) : -r0*mu+sqrt(r0*r0*(mu*mu-1.)+6471e3*6471e3);
  if(gr) L=max(-h0/min(mu,-1e-4)*1.,0.)<L? L:L;
  float c=dot(d,s); float pR=.0596831*(1.+c*c); float g=.78; float pM=.1193662*(1.-g*g)*(1.+c*c)/((2.+g*g)*pow(1.+g*g-2.*g*c,1.5));
  vec3 sum=vec3(0),T=vec3(1); float prev=0.; const int NS=28;
  for(int i=1;i<=NS;i++){ float t=L*pow(float(i)/float(NS),2.); float dt=t-prev, tm=(t+prev)*.5; prev=t; float h=sqrt(r0*r0+tm*tm+2.*r0*tm*mu)-RE; float sm=((r0)*s.y+tm*c)/(RE+h);
    vec3 de=dens(h); vec3 ex=ext(de); vec3 ts=Tsun(max(h,1.),sm); vec3 sR=bR*de.x; float sM=uP.y*de.y;
    vec3 ms=(ts*.75+Tsun(max(h,8000.),max(sm,.02))*smoothstep(-.12,.12,sm)*.35)*(sR+sM*.8)*.062;
    vec3 S=ts*(sR*pR+sM*pM)+ms; vec3 e=exp(-ex*dt); sum+=T*(S-S*e)/max(ex,1e-9); T*=e; }
  if(gr) sum+=T*Tsun(1.,max(s.y,0.))*max(s.y,0.)*vec3(.02,.03,.04);
  vec3 col=sum*20.; col+=vec3(.00016,.00021,.00034)*(.6+.8*exp(-abs(el)*5.))*uP.w; o=vec4(min(col,vec3(200.)),1); }`;

// ---------------------------------------------------------------- Gelände
const VS_TERR = GL_HEAD + GL_FRAME + `layout(location=0) in vec2 aG; layout(location=1) in vec4 aN; layout(location=2) in vec2 aR; // aN: x,z,size,cells  aR: morph start,end
uniform highp sampler2D uHgt; uniform float uCell; uniform int uN; uniform int uPass; out vec3 vRel; out vec2 vW;
float H(vec2 w){ vec2 t=(w+HALF)/uCell; vec2 f=fract(t); ivec2 i=ivec2(floor(t)), m=ivec2(uN-1); 
  float a=texelFetch(uHgt,clamp(i,ivec2(0),m),0).r,b=texelFetch(uHgt,clamp(i+ivec2(1,0),ivec2(0),m),0).r,c=texelFetch(uHgt,clamp(i+ivec2(0,1),ivec2(0),m),0).r,d=texelFetch(uHgt,clamp(i+ivec2(1,1),ivec2(0),m),0).r;
  return mix(mix(a,b,f.x),mix(c,d,f.x),f.y); }
void main(){ float cs=aN.z/aN.w; vec2 w=aN.xy+aG*cs; float y=max(H(w),0.); float d=length(vec3(w.x,y,w.y)-uCam.xyz); float k=clamp((d-aR.x)/(aR.y-aR.x),0.,1.);
  vec2 odd=fract(aG*.5)*2.; w-=odd*cs*k; if(k>0.) y=max(H(w),0.);
  vec3 rel=vec3(w.x,y,w.y)-uCam.xyz; vW=w; vRel=rel; rel.y-=dot(rel.xz,rel.xz)/12742e3; gl_Position=uVP*vec4(rel,1.); }`;
const FS_TERR = L => GL_HEAD + GL_NOISE + GL_FRAME + GL_ATMO + GL_LIT + `in vec3 vRel; in vec2 vW; layout(location=0) out vec4 o;
uniform sampler2D uSurf,uMat,uDig; uniform float uCell; uniform int uN; uniform float uTreeR; uniform float uShBlur;
${L}
#define NRB 4
uniform vec4 uRb[NRB]; uniform vec2 uRs[NR]; uniform sampler2D uBlk;
vec4 BK(ivec2 p,int t){ return any(greaterThan(p,ivec2(47)))||any(lessThan(p,ivec2(-48)))?vec4(0):texelFetch(uBlk,ivec2(p.x+48,p.y+48+t*96),0); }
float kl(float v){ return floor(v*3.1875+.5); }
float hwS(float c){ return c>2.5?7.6:c>1.5?5.2:3.7; }
vec3 lampC(float c,float sod){ return c>2.5?vec3(1.,.86,.64)*1.45:c>1.5?vec3(1.,.74,.44)*1.1:sod>.5?vec3(1.,.53,.19)*.85:vec3(1.,.80,.55)*.6; }
const vec3 cAsph=vec3(.058,.058,.060);
float sat(float x){ return clamp(x,0.,1.); }
vec2 gX,gY;
vec4 tn(vec2 w,float sc,vec2 of){ vec2 p=w/sc; float k=noised(p*.62+sc).x*9.+20., i=floor(k), f=k-i; vec2 oa=fract(sin(vec2(3.7,7.3)*i+sc)*vec2(413.7,271.3)), ob=fract(sin(vec2(3.7,7.3)*(i+1.)+sc)*vec2(413.7,271.3)); vec4 a=textureGrad(uNoise,p+of+oa,gX/sc,gY/sc), b=textureGrad(uNoise,p+of+ob,gX/sc,gY/sc); return mix(a,b,smoothstep(.2,.8,f-.35*(a.r-b.r))); }
vec4 tn(vec2 w,float sc){ return tn(w,sc,vec2(0)); }
float box(vec2 p,vec2 b,float fp){ vec2 q=abs(p)-b; return sat(.5-max(q.x,q.y)/fp); }
float line(float x,float w,float fp){ return sat(.5-(abs(x)-w)/fp)*min(1.,2.*w/fp+.15); }
vec3 fieldCol(vec2 w,float fp,bool full,out float hedge,out float road){
  vec2 q=(w+vec2(textureLod(uNoise,w/2600.,0.).r,textureLod(uNoise,w/2600.+.4,0.).r)*260.)/880.; ivec2 ic=ivec2(floor(q)); vec2 f=fract(q); float d1=9.,d2=9.; ivec2 id=ic,id2=ic; vec2 r1=vec2(0),r2=vec2(0);
  for(int a=-1;a<2;a++) for(int b=-1;b<2;b++){ ivec2 c=ivec2(a,b); vec2 r=vec2(c)+.15+.7*hash2(ic+c)-f; float d=dot(r,r); if(d<d1){ d2=d1;r2=r1;id2=id;d1=d;r1=r;id=ic+c; } else if(d<d2){ d2=d;r2=r;id2=ic+c; } }
  float eb=dot(.5*(r1+r2),normalize(r2-r1+1e-5))*880.; hedge=0.; road=0.; if(eb<4.+fp*2.&&hash2(id+id2+313).x>.22){ float g1=textureLod(uMat,(w+r1*880.+HALF)/SIZE,0.).g, g2=textureLod(uMat,(w+r2*880.+HALF)/SIZE,0.).g; if(g1+g2>.7) road=sat(.5+(2.5-eb)/max(fp,.5))*min(1.,5./fp)*(1.-.75*sat(.5+(.42-eb)/fp)); } if(!full) return vec3(0); vec2 hh=hash2(id+77); float an=atan(r1.y-r2.y+1e-4,r1.x-r2.x)*step(hh.x,-1.)+hh.x*3.1416, ca=cos(an), sa=sin(an); vec2 l=vec2(ca*w.x-sa*w.y,sa*w.x+ca*w.y); vec2 cs=vec2(mix(70.,210.,hh.y),mix(230.,560.,fract(hh.y*7.3)));
  float row=floor(l.y/cs.y); l.x+=fract(sin(row*12.9)*437.)*cs.x; vec2 cc=floor(l/cs), fc=fract(l/cs); vec2 k=hash2(ivec2(cc)*3+id*131); vec2 e=min(fc,1.-fc)*cs; float ed=min(min(e.x,e.y),eb);
  vec3 c; float t=k.x; if(t<.30) c=vec3(.050,.080,.022); else if(t<.50) c=vec3(.074,.098,.030); else if(t<.64) c=vec3(.205,.160,.076); else if(t<.74) c=vec3(.155,.138,.062); else if(t<.77) c=vec3(.150,.138,.040); else if(t<.87) c=vec3(.108,.076,.050); else c=vec3(.060,.092,.026);
  c*=.8+.4*k.y; vec2 fv=hash2(ivec2(cc)*7+id*53+11); float wo=fbm(w/85.+k*9.,2), wm=fbm(w/48.+fv*30.,3); float lx=l.x+wo*mix(1.,7.,fv.x); float rp=mix(2.4,5.2,fv.y); float rw=.5+.5*sin(lx*6.2832/rp); c*=1.+(rw-.5)*mix(.03,.26,fv.x)*sat(.55+1.6*wm)*sat(1.25-fp/(rp*.22)); float ts=mix(18.,36.,fv.y); float tr=abs(mod(lx,ts)-ts*.5); c*=1.-.26*step(.35,fv.x)*sat(1.-abs(tr-1.1)/.5)*sat(1.-fp/1.6)*sat(.7+1.2*wm); { float lg=fbm(vec2(lx/mix(16.,45.,fv.x),l.y/mix(150.,420.,fv.y))+fv*50.,3)*sat(1.5-fp/16.); float bl=fbm(w/mix(90.,190.,fv.y)+fv*20.+lg,3); c*=clamp(1.+.55*lg+.75*bl,.5,1.6); c=mix(c,c*vec3(1.22,1.03,.76),smoothstep(.05,.40,bl+lg*.5)*.7); c=mix(c,c*vec3(.78,.96,.84),smoothstep(.05,.40,-bl)*.6); } 
  { float v1=tn(w,420.).r,v2=tn(w,67.,k).r; c*=.68+.50*v1+.24*v2; c=mix(c,c*vec3(1.16,1.02,.80),smoothstep(.5,.75,v2)*.5); c=mix(c,vec3(.066,.086,.028),sat((2.2-ed)/max(fp,1.)+.3)*min(1.,5./fp)); }
  hedge=sat(-min(min(e.x,e.y)-3.4,abs(eb-7.2)-1.7)/max(fp,1.))*step(4.6,eb)*step(.55,k.y+.25*hh.x)*min(1.,7./fp); return c; }
void airport(int i,vec2 w,float fp,inout vec3 alb,inout float rough,inout vec3 em,inout float grassy){
  vec2 d=w-AP[i].xy*1000.; float a=AP[i].z; vec2 q=vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a)))); float hl=AQ[i].x*1000., hw=RW[i].x; float big0=step(20.,hw); float yM=hw+RW[i].z+RW[i].y+AS[i].y*2.; vec2 fe=vec2(abs(q.x)-hl-mix(70.,260.,big0),max(-q.y-hw-mix(35.,110.,big0),q.y-yM-mix(20.,70.,big0))); float fd=max(fe.x,fe.y); if(fd>30.) return; float inz=sat(.5-fd/fp); float rough0=rough; vec3 alb0=alb;
  float big=step(20.,hw); float n=tn(w,61.).r, n2=tn(w,7.3).r;
  float mow=.5+.5*sign(sin(q.y*.21)); grassy=1.; alb=mix(vec3(.060,.086,.026),vec3(.076,.101,.032),mow*sat(1.-fp/8.)*.7)*(.62+.45*n+.30*tn(w,330.).r); alb=mix(alb,vec3(.125,.115,.058),smoothstep(.52,.8,tn(w,140.).r)*.45); { float tr=sat(.5+(2.1-abs(fd+5.5))/fp)*min(1.,4.2/fp); alb=mix(alb,vec3(.175,.160,.130)*(.75+.5*n2),tr*.9); alb=mix(alb,vec3(.10,.105,.10),sat(.5+(.16-abs(fd))/fp)*min(1.,.5/fp)); alb=mix(alb0,alb,inz); }
  float tw=RW[i].y, ty=hw+RW[i].z; float pave=0., yel=0.;
  float tb=box(q-vec2(0,ty),vec2(hl,tw),fp); pave=max(pave,tb); yel=max(yel,line(q.y-ty,.12,fp)*box(q-vec2(0,ty),vec2(hl,tw),fp));
  for(int k=0;k<4;k++){ float cx=(k==0?-hl+9.:k==1?hl-9.:k==2?-hl*.33:hl*.33); vec2 c=vec2(cx,(ty+hw)*.5); pave=max(pave,box(q-c,vec2(tw,(ty-hw)*.5+3.),fp)); yel=max(yel,line(q.x-cx,.12,fp)*box(q-c,vec2(tw,(ty-hw)*.5),fp));
    float hy=hw+RW[i].z*.5; float hs=box(q-vec2(cx,hy),vec2(tw,.55),fp)*step(.4,fract((q.y-hy)*1.8)); yel=max(yel,hs*sat(1.5-fp)); }
  vec2 ac=vec2(RW[i].w,ty+tw+AS[i].y-2.); float apr=box(q-ac,AS[i],fp); pave=max(pave,apr);
  vec3 pc=mix(cAsph*1.5,vec3(.20,.195,.185),apr*big)*(.82+.3*n+.12*n2); if(apr>0.){ vec2 j=abs(fract(q/7.5)-.5)*7.5; pc*=1.-.25*sat((.06-3.75+max(j.x,j.y))/max(fp,.05)+1.)*sat(1.-fp*2.)*big; 
     vec2 pq=q-ac; float pk=line(mod(pq.x,26.)-13.,.12,fp)*box(pq-vec2(0,AS[i].y*.35),vec2(AS[i].x-10.,AS[i].y*.45),fp); yel=max(yel,pk*apr); }
  alb=mix(alb,pc,pave); alb=mix(alb,vec3(.55,.36,.02),yel*pave*.9); rough=mix(rough,.75,pave); grassy*=1.-pave;
  // Piste
  float rw=box(q,vec2(hl,hw),fp); if(rw>0.){ vec3 c=cAsph*(.85+.5*n+.18*n2); float sgn=q.x<0.?1.:-1.; float u=hl-abs(q.x); float v=q.y*sgn; // v: rechts aus Anflugsicht
    float rub=exp(-pow((u-330.*mix(.45,1.,big))/170.,2.))*(exp(-pow((abs(q.y)-3.2)/1.7,2.))); c*=1.-.62*rub*(.6+.6*n2);
    c*=1.-.12*sat(1.-abs(fract(q.y/ (hw*.5))-.5)*hw*.5/max(fp,.12)*3.)*sat(1.-fp*3.);
    float m=line(q.y,.24*mix(.7,1.,big),fp)*step(fract(q.x/50.),.6)*step(95.,u);
    if(big>.5) m=max(m,line(abs(q.y)-hw+1.4,.45,fp));
    float st=box(vec2(u-21.,0),vec2(15.,hw-2.2),fp)*sat(.5-(abs(mod(abs(q.y)-1.6,3.6)-1.8)-.9)/fp)*step(1.6,abs(q.y)); m=max(m,st);
    float ay=mix(180.,320.,big); m=max(m,box(vec2(u-ay,abs(q.y)-hw*.36),vec2(mix(12.,24.,big),mix(1.2,3.,big)),fp));
    if(big>.5) for(int k=0;k<3;k++){ float uu=150.+float(k)*(k==0?0.:225.); if(k<2||true) m=max(m,box(vec2(u-(k==0?170.:k==1?500.:650.),abs(q.y)-8.-float(2-k)*1.3),vec2(11.,k==2?.9:2.4),fp)); }
    vec2 dq=vec2(v/ (hw*.62)+.5,(u-44.)/mix(9.,14.,big)); if(all(greaterThan(dq,vec2(0)))&&all(lessThan(dq,vec2(1)))){ float idx=float(i*2)+(q.x<0.?0.:1.); m=max(m,textureLod(uDig,vec2(dq.x,(idx+dq.y)/8.),max(log2(fp*9.),0.)).r); }
    c=mix(c,vec3(.62)*(.75+.3*n2),m*(.88-.35*rub)); alb=mix(alb,c,rw); rough=mix(rough,.7,rw); grassy*=1.-rw; }
}
void main(){ float dist=length(vRel); vec3 vd=vRel/dist; vec2 w=vW; vec2 uv=(w+HALF)/SIZE+.5/float(uN); float fp=max(length(fwidth(w))*.75,.01); gX=dFdx(w); gY=dFdy(w);
  vec4 s=texture(uSurf,uv); vec4 m=texture(uMat,uv); bool outside=any(greaterThan(abs(w),vec2(HALF-60.))); if(outside) s=vec4(0,0,-160,1); float h=s.z;
  vec3 wp=vec3(w.x,max(h,0.),w.y); vec4 nA=tn(w,23.), nW=texture(uNoise,w/190.), nB=tn(w,190.), nC=tn(w,1700.); float nd=sat(1.-dist/2600.);
  vec3 L=uLight.xyz; float ts=outside?1.:texture(uTSh,uv).r; float cs=cloudShadow(wp); float sun=cs*ts; vec3 em=vec3(0);
  vec3 col; float wl=h+(nA.r-.5)*.25*nd;
  float shade=sun*shS(vRel)*shA(vRel,uShBlur);
  if(wl<0.){ // ---- Wasser
    float dep=-h; float T=uTime; vec2 wd=normalize(uMisc.xy+vec2(.01,0)); float wsp=length(uMisc.xy); float am=(.045+.012*wsp)*mix(.12,1.,smoothstep(0.,.22,-vd.y));
    vec2 g=vec2(0); g+=(texture(uNoise,w/9.+wd*T*.10).ba-.5)*sat(1.5-dist/500.); g+=(texture(uNoise,w.yx/31.-wd.yx*T*.055).ab-.5)*sat(1.4-dist/2500.); g+=(tn(w,140.,wd*T*.022).ba-.5)*sat(1.3-dist/12000.)*1.1; g+=(tn(w,900.,vec2(T*.004)).ba-.5)*.6;
    vec3 N=normalize(vec3(-g.x*am*4.,1.,-g.y*am*4.)); vec3 V=-vd; N=normalize(N+V*max(0.,.06-dot(N,V))); vec3 R=reflect(vd,N); R.y=abs(R.y)+.01; R=normalize(R); float nv=max(dot(N,V),0.); float F=.02+.98*pow(1.-nv,5.)*.82;
    float ov=smoothstep(.1,.9,cloudCov(w+R.xz/max(R.y,.12)*uCloudP.x)); vec3 sk=mix(skyCol(R),uAmbUp.rgb*1.1,ov*.8*step(.01,uHaze.z));
    vec3 deep=vec3(.006,.026,.036), shal=vec3(.045,.125,.115); vec3 bed=vec3(.30,.27,.18)*exp(-dep*vec3(.55,.22,.18)); vec3 body=mix(deep,shal,exp(-dep*.09))+bed*exp(-dep*.3); 
    vec3 lit=uLightCol.rgb*max(L.y,0.)*shade/PI+uAmbUp.rgb; col=body*lit*(1.-F)+sk*F; float ro=mix(.13,.30,sat(dist/9000.))+.004*wsp; col+=uLightCol.rgb*shade*ggx(N,V,L,ro)*mix(.02,1.,pow(1.-max(dot(normalize(V+L),V),0.),5.));
    float fo=smoothstep(1.3,.0,dep+sin(T*.55+nB.r*22.)*.35)*smoothstep(.42,.62,nA.g+.2*nB.r); fo+=smoothstep(.70,.82,texture(uNoise,w/55.+wd*T*.03).g*.8+.25*nB.r)*smoothstep(6.,14.,wsp)*sat(1.4-dist/3000.)*.6; col=mix(col,vec3(.75)*lit,sat(fo)*sat(1.3-fp*.25));
    col+=landing(vRel,vec3(0,1,0))*.02+fireL(vRel,vec3(0,1,0))*.05;
  } else { // ---- Land
    float sl=length(s.xy); vec3 N=normalize(vec3(-s.x,1.,-s.y)); float rough=.95, grassy=1.; vec2 bg0=nA.ba-.5;
    vec3 grass=mix(vec3(.054,.080,.023),vec3(.108,.112,.042),nB.r)*(.72+.56*nC.r); grass=mix(grass,vec3(.13,.12,.055),smoothstep(900.,1700.,h)*.75); vec3 alb=grass*(.72+.56*nA.r);
    float hedge=0.,road=0.,pvd=0.; { bool ff=m.g>.02; if(ff||(h<430.&&h>3.&&sl<.42&&m.a<.3&&m.b<.9)){ vec3 fc=fieldCol(w,fp,ff,hedge,road); if(ff){ fc*=.86+.28*nA.r; alb=mix(alb,fc,smoothstep(.35,.65,m.g+(nB.r-.5)*.3)); alb=mix(alb,vec3(.022,.042,.013),hedge*step(.5,m.g)); } } }
    // Wald
    float fe=m.r+(nW.r-.5)*.55+(nA.r-.5)*.15; float fo=smoothstep(.46,.54,fe); if(fo>0.){ float cr=tn(w,210.).g; float far=smoothstep(uTreeR*.55,uTreeR,dist); vec3 fcol=mix(vec3(.021,.036,.012),vec3(.036,.052,.016),nC.r*.6+nB.g*.5); fcol=mix(fcol,vec3(.013,.024,.013),smoothstep(250.,900.,h)); fcol*=mix(.55,mix(1.,.35+1.35*cr,sat(1.6-fp/14.)),far); alb=mix(alb,fcol,fo);
      vec2 cg=tn(w,150.).ba-.5; N=normalize(N+vec3(cg.x,0,cg.y)*.9*fo*far*sat(1.5-fp/20.)); }
    // Fels, Schnee, Strand
    float str=texture(uNoise,vec2(h/90.+nB.r*.4,(w.x+w.y)/2600.)).r; float rk=smoothstep(.62,.95,sl+(nB.r-.5)*.5+(nA.r-.5)*.25+smoothstep(1300.,2300.,h)*.25); vec3 rock=mix(vec3(.13,.12,.11),vec3(.27,.25,.225),str)*(.6+.8*nA.r)*(.8+.4*nB.g); 
    vec2 bg=(nA.ba-.5)*nd+(nB.ba-.5)*1.2; N=normalize(N-vec3(bg.x,0,bg.y)*mix(.18,1.15,rk)*mix(1.,.3,fo)); alb=mix(alb,rock,rk);
    float sn=smoothstep(1750.,2150.,h+(nC.r-.5)*700.+(nB.r-.5)*260.-sl*330.+N.z*-90.); alb=mix(alb,vec3(.80,.84,.90)*(.93+.12*nA.r),sn*(1.-rk*.55)); rough=mix(rough,.6,sn);
    float bea=smoothstep(3.6,1.6,h+(nB.r-.5)*2.5)*smoothstep(.5,.25,sl)*(1.-m.a)*(1.-m.b); alb=mix(alb,mix(vec3(.42,.36,.25),vec3(.20,.165,.11),smoothstep(.7,.0,h))*(.85+.3*nA.r),bea);
    // Feldwege: enden an Kreuzungen, Straßen oder am Zaun, nicht im Nichts
    road*=step(3.2,h)*step(m.a,.3)*step(sl,.42); alb=mix(alb,vec3(.205,.178,.138)*(.75+.5*nA.r),road*.92); grassy*=1.-road;
    // Landstraßen
    vec3 rdA=vec3(0); float rdW=0.; vec2 rwp=rwarp(w); for(int i=0;i<NR;i++){ float sl0; float ds=roadD(w,rwp,i,sl0); if(ds>9.+fp*2.||sl0<uRs[i].x||sl0>uRs[i].y) continue;
      alb=mix(alb,vec3(.105,.100,.075)*(.7+.6*nA.r),sat(.5+(6.6-ds)/fp)*(1.-m.a)*.7); float r=sat(.5+(5.2-ds)/fp)*min(1.,10./fp)*(1.-m.a)*step(2.2,h); if(r>0.){ vec3 as=vec3(.082,.082,.086)*(.80+.28*nB.r+.16*nA.g); as*=1.-.13*exp(-pow((abs(ds-2.3)-.85)/.35,2.))*sat(1.-fp); alb=mix(alb,as,r); float ln=max(sat(.5+(.075-abs(ds-4.75))/fp),sat(.5+(.075-ds)/fp)*step(.5,fract(sl0/12.))); alb=mix(alb,vec3(.58),ln*sat(1.2-fp*1.6)*r*.9); N=normalize(mix(N,normalize(vec3(-s.x,1.,-s.y)),r*.9)); pvd=max(pvd,r); if(r>rdW){ rdW=r; rdA=alb; } } }
    for(int i=0;i<NRB;i++){ if(uRb[i].z<.5) continue; float r=sat(.5+(12.5-distance(w,uRb[i].xy))/fp); alb=mix(alb,vec3(.082,.082,.086)*(.85+.3*nA.r),r); pvd=max(pvd,r); }
    // Orte: Straßennetz und Flächennutzung stehen Block für Block im Stadtplan uBlk
    for(int i=0;i<NT;i++){ vec2 d=w-TW[i].xy*1000.; if(length(d)>TW[i].z*1450.) continue; vec2 b=TX[i].yz,q=townQ(w,i); ivec2 id=ivec2(floor(q/b)),l=ivec2(floor(q/b+.5)); vec4 B0=BK(id,i),Bl=BK(l,i); int ty=int(B0.r*12.75+.5); float ex=kl(BK(ivec2(l.x,id.y),i).g),ey=kl(BK(ivec2(id.x,l.y),i).b),n1=kl(Bl.g),n2=kl(BK(l-ivec2(0,1),i).g),n3=kl(Bl.b),n4=kl(BK(l-ivec2(1,0),i).b),mx=max(max(n1,n2),max(n3,n4)); if(ty==0&&mx+ex+ey<.5) continue;
      vec2 qa=townQ(w+vec2(1,0),i)-q,qb=townQ(w+vec2(0,1),i)-q,g=max(vec2(length(vec2(qa.x,qb.x)),length(vec2(qa.y,qb.y))),.3),cm=abs(q-vec2(l)*b)/g; float sx=ex>.5?cm.x-hwS(ex):1e3,sy=ey>.5?cm.y-hwS(ey):1e3,sn=mx>.5?length(cm)-hwS(mx):1e3,sd=min(min(sx,sy),sn); if(ty==0&&sd>2.6+fp) continue; bool xs=sx<sy; float kc=max(xs?ex:ey,.5),al=xs?q.y/g.y:q.x/g.x,oc=xs?cm.y:cm.x,ac=xs?cm.x:cm.y; float dg=step(.5,n1)+step(.5,n2)+step(.5,n3)+step(.5,n4),ohw=xs?hwS(max(n3,n4))*step(.5,n3+n4):hwS(max(n1,n2))*step(.5,n1+n2); if(dg<2.5) ohw=0.; float hsh=hash2(id+i*7).x,det=sat(1.4-fp);
      if(ty>0){ vec2 fq=fract(q/b),mm=(fq-.5)*b/g; vec3 lawn=vec3(.060,.083,.027)*(.55+.9*nB.r)*(.75+.5*nA.r),gd=lawn; float tx=mix(1.,.70+.6*tn(w,3.1).r,det);
        if(ty==1){ gd=mix(lawn,vec3(.105,.105,.062),.35*nC.r+.2*hsh); vec2 e=min(fq,1.-fq)*b/g; float se=min(e.x,e.y),a0=(e.x<e.y?q.y/g.y:q.x/g.x)+hsh*9.; float hd=max(sat(.5+(.6-abs(fract(a0/(17.+9.*hsh))-.5)*(17.+9.*hsh))/fp)*step(9.,se)*step(.25,fract(a0*.013+hsh*3.)),sat(.5+(.6-abs(mm.y+(hsh-.5)*14.))/fp))*min(1.,1.3/fp); gd=mix(gd,vec3(.028,.044,.015),hd*.85); float dv=al+hsh*9.; float dr=sat(.5+(1.4-abs(fract(dv/(19.+8.*hsh)+.31)-.5)*(19.+8.*hsh))/fp)*step(sd,8.5)*step(2.,sd)*step(.35,fract(floor(dv/(19.+8.*hsh)+.31)*.618+hsh))*min(1.,2.8/fp); gd=mix(gd,vec3(.17,.165,.155),dr*.8); }
        else if(ty==2){ gd=mix(vec3(.150,.146,.138),lawn,smoothstep(.40,.60,tn(w,41.).r+.35*(hsh-.4))); }
        else if(ty==3){ vec2 t=abs(fract(q/4.)-.5); gd=vec3(.205,.200,.190)*(1.-.16*step(.47,max(t.x,t.y))*sat(1.-fp*2.)); gd=mix(gd,lawn,step(.72,hash2(ivec2(floor(q/18.))).x)); }
        else if(ty==4){ vec2 u=w+vec2(sin(w.y/31.)*13.,sin(w.x/37.)*15.); float p1=min(abs(mod(u.x+u.y*.35,74.)-37.),abs(mod(u.y-u.x*.28,92.)-46.)); gd=mix(lawn*1.05,vec3(.115,.115,.060),smoothstep(.55,.75,nB.r)*.5); gd=mix(gd,vec3(.235,.205,.160),sat(.5+(1.5-p1)/fp)*min(1.,3./fp)); }
        else if(ty==5){ vec2 z=b.x/g.x>b.y/g.y?mm:mm.yx,a=abs(z); float str=step(.5,fract(z.x/11.)); vec3 pg=mix(vec3(.050,.098,.026),vec3(.062,.115,.032),str); float in2=sat(.5-max(a.x-50.,a.y-31.)/fp); gd=mix(lawn,pg,in2); float ln=max(sat(.5+(.07-abs(max(a.x-48.,a.y-29.)))/fp),max(sat(.5+(.07-a.x)/fp)*step(a.y,29.),sat(.5+(.07-abs(length(z)-9.15))/fp))); vec2 bx2=vec2(abs(a.x-48.+8.2)-8.2,a.y-16.); ln=max(ln,sat(.5+(.07-abs(max(bx2.x,bx2.y)))/fp)*step(a.x,48.)); gd=mix(gd,vec3(.62),ln*step(max(a.x-48.2,a.y-29.2),0.)*sat(1.5-fp*1.4)); if(hsh>.5){ float rt=length(max(a-vec2(34.,14.),0.))+min(max(a.x-34.,a.y-14.),0.); gd=mix(gd,vec3(.215,.060,.036)*(.9+.2*nA.r),sat(.5+(3.4-abs(rt-22.))/fp)*(1.-in2)); } tx=1.; }
        else if(ty==6){ gd=mix(vec3(.165,.160,.150),vec3(.105,.103,.100),smoothstep(.35,.65,tn(w,37.).r))*(.8+.35*nA.g); gd=mix(gd,lawn,smoothstep(.62,.70,nB.r)); }
        else if(ty==7){ gd=vec3(.088,.088,.092)*(.85+.3*nA.r); float rr=mod(q.y/g.y,16.); float st=step(abs(rr-8.),5.2)*sat(.5+(.06-abs(fract(q.x/g.x/2.6)-.5)*2.6)/fp); gd=mix(gd,vec3(.52),max(st,sat(.5+(.06-abs(rr-8.))/fp))*sat(1.3-fp*1.6)*.85); tx=1.; }
        else if(ty==8){ gd=mix(vec3(.185,.170,.148),vec3(.215,.205,.188),nB.g)*(.82+.30*tn(w,1.9).g); }
        else if(ty==9){ float p1=min(abs(mod(q.x+sin(q.y/19.)*4.,38.)-19.),abs(mod(q.y,34.)-17.)); gd=mix(lawn,vec3(.200,.195,.185),sat(.5+(1.1-p1)/fp)*min(1.,2.2/fp)); }
        else { vec2 t=abs(fract((q+q.yx*vec2(1,-1))/3.6)-.5); gd=mix(vec3(.275,.255,.225),vec3(.215,.200,.180),step(.40,max(t.x,t.y))*det); }
        alb=gd*tx; if(ty==3||ty>5&&ty!=9){ pvd=max(pvd,.9); } else if(ty==2) pvd=max(pvd,.4); grassy=1.; if(rdW>0.) alb=mix(alb,rdA,rdW); }
      float st=sat(.5-sd/fp)*min(1.,2.*hwS(kc)/fp),pv=sat(.5+(2.1-sd)/fp)*min(1.,(2.*hwS(kc)+4.)/fp); vec2 pt=abs(fract(q/1.2)-.5); alb=mix(alb,vec3(.235,.230,.220)*(.85+.3*nA.r)*(1.-.2*step(.47,max(pt.x,pt.y))*sat(1.-fp*9.)),pv*.92); alb=mix(alb,vec3(.36,.355,.345),sat(.5+(.10-abs(sd-.08))/fp)*sat(1.-fp*1.5)); alb=mix(alb,mix(vec3(.088,.086,.084),vec3(.068,.068,.072),step(1.5,kc))*(.82+.30*nB.r+.14*nA.g),st);
      if(kc>1.5&&max(ex,ey)>.5){ float fr=step(ohw+2.6,oc); float mk=kc>2.5?max(sat(.5+(.07-abs(ac-.16))/fp),sat(.5+(.07-abs(ac-4.0))/fp)*step(.55,fract(al/9.))):sat(.5+(.07-ac)/fp)*step(.5,fract(al/9.)); mk*=fr; mk=max(mk,step(1.,ohw)*sat(.5+(1.3-abs(oc-ohw-1.7))/fp)*step(ac,hwS(kc)-.5)*step(.5,fract(ac/1.05+.25))*step(.35,hash2(l*7+i*3).x)*sat(1.4-fp*1.5)); alb=mix(alb,vec3(.56),mk*sat(1.2-fp)*st); }
      N=normalize(mix(N,normalize(vec3(-s.x,1.,-s.y)),max(pv,.7*step(.5,float(ty))))); pvd=max(pvd,pv); grassy*=1.-pv;
      if(uNight>.01){ float far=smoothstep(6.,24.,fp); vec3 e=vec3(0); if(ex>.5){ float S=ex>2.5?30.:ex>1.5?38.:50.,lp=abs(fract(q.y/S)-.5)*S/g.y; e+=lampC(ex,BK(ivec2(l.x,id.y),i).a)*mix(exp(-(lp*lp+cm.x*cm.x)/(ex>2.5?150.:ex>1.5?88.:58.)),.03,far); } if(ey>.5){ float S=ey>2.5?30.:ey>1.5?38.:50.,lp=abs(fract(q.x/S)-.5)*S/g.x; e+=lampC(ey,BK(ivec2(id.x,l.y),i).a)*mix(exp(-(lp*lp+cm.y*cm.y)/(ey>2.5?150.:ey>1.5?88.:58.)),.03,far); } em+=alb*uNight*(e*.46+vec3(1.,.62,.32)*(ty==3||ty==8||ty==10?.014:ty==4?.0006:.004)*step(.5,float(ty))); } break; }
    grassy*=1.-pvd;
    if(m.a>.01) for(int i=0;i<NA;i++) airport(i,w,fp,alb,rough,em,grassy);
    // Brandfleck und Schleifspur
    if(uScorch.w>0.){ float sc=uScorch.w*smoothstep(1.,.35,length(w-uScorch.xy)/uScorch.z+(nA.r-.5)*.55+(nB.r-.5)*.5); alb=mix(alb,vec3(.011,.010,.009),sc*.93); grassy*=1.-sc; }
    if(uCrash.y>0.){ vec2 q=w-uGouge.xy,e=uGouge.zw-uGouge.xy; float t=clamp(dot(q,e)/max(dot(e,e),.01),0.,1.); float ds=length(q-e*t); float gg=uCrash.y*smoothstep(uCrash.x*1.25,uCrash.x*.7,ds+(nA.r-.5)*uCrash.x*1.3+(texture(uNoise,w/5.).r-.5)*uCrash.x*.5); alb=mix(alb,vec3(.085,.056,.034)*(.6+.8*nA.g),gg*.9); grassy*=1.-gg; }
    // Grasstruktur in Bodennähe
    if(dist<220.&&grassy>.1){ float g1=tn(w,1.7).r,g2=tn(w,.55).r; alb*=mix(1.,.55+.55*g1+.38*g2,grassy*sat(1.-dist/220.)); }
    float wet=uWx.y; if(wet>0.){ float pav=1.-grassy; alb*=mix(1.,mix(.72,.48,max(pav*step(.01,m.a),pvd)),wet); }
    { float gw=grassy*(1.-rk)*(1.-sn)*(1.-fo)*(1.-bea)*(1.-.35*smoothstep(.35,.65,m.g))*(1.-.6*m.b); if(gw>.02){ float q1=fbm(w/1350.+3.,3), q2=fbm(w/230.+q1*1.4,4)*sat(1.7-fp/70.), q3=fbm(w/34.+q2*1.5+9.,3)*sat(1.4-fp/11.); float br=1.+.55*q1+.60*q2+.42*q3; vec3 g2=alb*clamp(br,.45,1.7); float dry=smoothstep(.02,.42,q2*.8+q1*.7+q3*.35), lush=smoothstep(.04,.42,-q2*.9-q1*.5+q3*.25); g2*=mix(vec3(1),vec3(1.30,1.06,.78),dry*.75); g2*=mix(vec3(1),vec3(.74,.98,.80),lush*.75); alb=mix(alb,g2,gw); } }
    if(dist<2500.&&grassy>.1){ float m1=tn(w,11.).r,m2=tn(w,4.1).g; float gk=grassy*sat(1.3-dist/1900.)*(1.-smoothstep(.5,.8,sl)); alb*=mix(1.,.58+.52*m1+.42*m2,gk); alb=mix(alb,alb*vec3(1.35,1.10,.75),smoothstep(.52,.72,m1)*gk*.55); }
    float ao=s.w; float nl=max(dot(N,L),0.); float ds=mix(1.,.55,m.r*(1.-smoothstep(.0,uTreeR,dist)));
    col=alb*(uLightCol.rgb*nl*shade*mix(1.,ds,.6)/PI+amb(N)*ao*mix(1.-.4*uMisc.w,1.,shA(vRel,.028))); if(rough<.8) col+=uLightCol.rgb*shade*ggx(N,-vd,L,rough)*.04;
    if(wet>0.&&dist<9000.){ float pav=max((1.-grassy)*step(.01,m.a),pvd), pud=smoothstep(.48,.70,tn(w,29.).r+.22*(nA.r-.5)); vec2 rp=(texture(uNoise,w/1.3+uTime*vec2(.9,.7)).ba-.5)*uWx.x*sat(1.-fp*3.); vec3 WN=normalize(vec3(rp.x*.10,1.,rp.y*.10)+vec3(bg0.x,0.,bg0.y)*.06*(1.-pud)); vec3 R=reflect(vd,WN); R.y=abs(R.y)+.01; float F=.02+.98*pow(1.-max(dot(WN,-vd),0.),5.); vec3 sk=mix(skyCol(normalize(R)),uAmbUp.rgb*1.05,.85*step(.6,uHaze.z)); col+=sk*F*wet*mix(.10*(1.-smoothstep(.3,.8,sl)),mix(.40,.80,pud),pav); }
    col+=alb*landing(vRel,N)*(1.-.35*wet*(1.-grassy))+em;
  }
  o=vec4(min(aerial(col,vRel),vec3(60.)),1.); }`;

// ---------------------------------------------------------------- Himmel
const FS_SKY = L => GL_HEAD + GL_NOISE + GL_FRAME + GL_ATMO + L + `in vec2 vUV; layout(location=0) out vec4 o; uniform vec3 uSunT; uniform vec3 uMoon;
void main(){ vec4 q=uInvVP*vec4(vUV*2.-1.,.5,1.); vec3 d=normalize(q.xyz/q.w); vec3 c=skyCol(d); float cs=dot(d,uSun.xyz);
  float dip=-sqrt(2.*max(uCam.y,2.)/6371e3); float up=smoothstep(dip-.001,dip+.002,d.y);
  // Zirren
  if(uHaze.w>.01&&d.y>.01){ float t=max(9000.-uCam.y,8000.)/(d.y+.02); /* der Schleier bleibt immer weit über der Kamera, sonst rast er im Reiseflug vorbei */ vec2 p=uCam.xz+d.xz*t; p-=uCloudP.zw*1.5; float w=texture(uNoise,p/90000.).r; vec2 pp=mat2(.83,.55,-.55,.83)*p; float n=texture(uNoise,pp*vec2(1./26000.,1./95000.)+w*.25).r*.6+texture(uNoise,pp*vec2(1./7000.,1./30000.)+w*.6).r*.4; float a=smoothstep(.50,.86,n*(.55+.65*w)+.13)*uHaze.w*smoothstep(.01,.16,d.y)*mix(1.,.55,smoothstep(5000.,10000.,uCam.y)); vec3 cl=uLightCol.rgb*(.05+.35*pow(max(cs,0.),12.)+.05*pow(max(cs,0.),2.))+uAmbUp.rgb*.7; c=mix(c,cl,a*.65); }
  float sd=acos(clamp(cs,-1.,1.)); float disc=smoothstep(.00485,.0044,sd); c+=uSunT*disc*900.*up*(1.-.5*pow(sd/.0047,2.)); c+=uSunT*(.13*exp(-sd*13.)+1.6*exp(-sd*62.)+9.*exp(-sd*260.))*up*(1.-smoothstep(.5,.95,uHaze.z));
  if(uNight>.01){ for(int i=0;i<NT;i++){ vec3 t=vec3(TW[i].x*1000.,-300.,TW[i].y*1000.)-uCam.xyz; float l=length(t); float an=acos(clamp(dot(normalize(vec3(t.x,0.,t.z)),normalize(vec3(d.x,0.,d.z)+1e-5)),-1.,1.)); float wd=atan(TW[i].z*2600.,l)+.10; c+=vec3(1.,.56,.26)*uNight*TW[i].z*TW[i].z*.000045*exp(-pow(an/wd,2.))*exp(-max(d.y,0.)*mix(9.,3.,wd))*min(1.,9000./l)*(1.+uHaze.x*3e4); } vec3 a=abs(d); vec2 st=a.y>max(a.x,a.z)?d.xz/a.y:a.x>a.z?d.yz/a.x+7.:d.xy/a.z+19.; st*=130.; ivec2 id=ivec2(floor(st)); vec2 r=hash2(id), r2=hash2(id+501); vec2 f=fract(st)-.2-.6*r2; float mag=pow(r.x,90.)*1.5; float tw=.75+.25*sin(uTime*(3.+r2.x*5.)+r.y*40.); c+=mix(vec3(1.,.8,.6),vec3(.7,.85,1.),r.y)*mag*exp(-dot(f,f)*230.)*.15*uNight*up*tw*smoothstep(-.02,.25,d.y);
    float md=acos(clamp(dot(d,uMoon),-1.,1.)); float mo=smoothstep(.0052,.0047,md); vec2 mp=vec2(dot(d,normalize(cross(uMoon,vec3(0,1,0)))),d.y-uMoon.y)*60.; c=mix(c,vec3(.55,.53,.48)*(.55+.75*texture(uNoise,mp).r),mo*up*uNight); c+=vec3(.012,.013,.016)*exp(-md*22.)*uNight; }
  if(uWx.z>.001){ vec2 b=normalize(uWx2.xz), dh=normalize(d.xz+1e-5); float D=length(uWx2.xz); float x=(dh.x*b.y-dh.y*b.x)*D, y=uCam.y+d.y/max(length(d.xz),.05)*D; if(dot(b,dh)>0.&&y<uCloudP.x+400.&&y>-50.){ float sd=uWx2.w*37.; float o1=(texture(uNoise,vec2(y/2600.+sd,sd)).r-.5)*900.+(texture(uNoise,vec2(y/420.+sd,.3+sd)).r-.5)*170.; float k=max(1.,D*.0011); float g=exp(-abs(x-o1)/(k*1.6))*40.+exp(-abs(x-o1)/(k*16.))*2.; float o2=o1+max(0.,uCloudP.x*.62-y)*.55+(texture(uNoise,vec2(y/300.+sd,.7)).r-.5)*150.; g+=step(y,uCloudP.x*.62)*step(uCloudP.x*.12,y)*(exp(-abs(x-o2)/k)*12.); c+=vec3(.75,.82,1.)*g*uWx.z*aerialT(vec3(dh.x*D,y-uCam.y,dh.y*D)); } c+=vec3(.6,.7,1.)*uWx.z*.05*exp(-acos(clamp(dot(b,dh),-1.,1.))*1.4); }
  o=vec4(min(c,vec3(400.)),1.); }`;

// ---------------------------------------------------------------- Volumetrische Wolken
const FS_CLOUD = L => GL_HEAD + GL_FRAME + GL_ATMO + L + `in vec2 vUV; layout(location=0) out vec4 o; layout(location=1) out vec4 oD; uniform sampler2D uDepth; uniform sampler3D uN3; uniform int uSteps;
const float R2=12742e3;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float dens(vec3 p,float alt,bool fine){ float h=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x); if(uHaze.z>.7&&h>0.&&h<.5){ vec2 w=p.xz-uCloudP.zw; h-=(textureLod(uNoise,w/7300.,0.).r*.20+textureLod(uNoise,w/2100.,0.).g*.07)*smoothstep(.7,1.,uHaze.z)*(1.-h*2.)*900./(uCloudP.y-uCloudP.x); } if(h<=0.||h>=1.) return 0.; float c=cloudCov(p.xz); if(c<.01) return 0.;
  float prof=smoothstep(0.,.07,h)*smoothstep(1.,.25,h/(.30+.70*c)); vec3 q=p-vec3(uCloudP.z,0,uCloudP.w); float n=textureLod(uN3,vec3(q.x,q.y*1.25,q.z)/4300.,0.).r; float d=c*prof*1.12-(1.-n)*.95; if(d<=0.) return 0.;
  if(fine){ float e=textureLod(uN3,q/760.+vec3(0,-uTime*.004,0),0.).g; float e2=textureLod(uN3,q/215.,0.).g; d-=(1.-(e*.7+e2*.3))*.30*mix(1.,.35,smoothstep(0.,.35,d))*mix(1.25,.8,h); } return clamp(d*4.2,0.,1.); }
float altAt(float dy,float t,float hz){ return uCam.y+dy*t+hz*hz*t*t/R2; }
// Schnitt mit Kugelschale (stabil, relativ zur Kamerahöhe)
vec2 shell(float dy,float hz,float H){ float a=hz*hz/R2, b=dy, c=uCam.y-H; float D=b*b-4.*a*c; if(D<0.) return vec2(-1.); D=sqrt(D); float q=-.5*(b+(b>=0.?D:-D)); float t1=q/max(a,1e-12), t2=c/(abs(q)<1e-9?1e-9:q); return vec2(min(t1,t2),max(t1,t2)); }
float hg(float c,float g){ return .0795775*(1.-g*g)/pow(1.+g*g-2.*g*c,1.5); }
void main(){ o=vec4(0,0,0,1); oD=vec4(1e5); if(uHaze.z<.01) return; vec4 q=uInvVP*vec4(vUV*2.-1.,.5,1.); vec3 d=normalize(q.xyz/q.w); float z=textureLod(uDepth,vUV,0.).r; float tmax=70000.;
  if(z<1.){ vec4 w=uInvVP*vec4(vUV*2.-1.,z*2.-1.,1.); tmax=min(tmax,length(w.xyz/w.w)); }
  float hz=length(d.xz); vec2 sb=shell(d.y,hz,uCloudP.x), st=shell(d.y,hz,uCloudP.y); float t0,t1; float y=uCam.y;
  if(y<uCloudP.x){ t0=sb.y; t1=st.y; if(d.y<0.&&sb.y<0.) return; } else if(y>uCloudP.y){ if(st.y<=0.||st.x<0.&&st.y<0.) return; t0=st.x; t1=sb.x>0.?sb.x:st.y; if(t0<0.) return; } else { t0=0.; t1=sb.x>0.?sb.x:st.y; if(sb.x<0.&&sb.y>0.&&d.y<0.) t1=sb.y; }
  t0=max(t0,0.); t1=min(t1,tmax); if(t1<=t0) return; t1=min(t1,t0+26000.);
  float cs=dot(d,uLight.xyz); float p0=mix(hg(cs,.72),hg(cs,-.18),.38), p1=mix(hg(cs,.36),hg(cs,-.09),.45), p2=.0795775; vec3 E=uLightCol.rgb; float sg=.030;
  float N=float(uSteps); float jit=fract(ign(gl_FragCoord.xy)+uAmbDn.w*.61803399); float base=clamp((t1-t0)/N,18.,170.); float t=t0+base*1.7*(1.+t0/22000.)*jit; vec3 S=vec3(0); float T=1., ta=0., tw=0.;
  for(int i=0;i<uSteps*2;i++){ if(t>t1||T<.015) break; vec3 p=uCam.xyz+d*t; float alt=altAt(d.y,t,hz); float dt=base*(1.+t/22000.); float de=dens(p,alt,t<26000.);
    if(de<=0.){ t+=dt*1.7; continue; }
    float od=0.; float sl=24., tl=0.; for(int k=0;k<5;k++){ tl+=sl; vec3 lp=p+uLight.xyz*tl; od+=dens(lp,alt+uLight.y*tl,k<2)*sl; sl*=2.05; } od*=sg;
    float hh=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x); vec3 Li=E*(exp(-od)*p0+.55*exp(-od*.33)*p1+.42*exp(-od*.09)*p2*1.7)*3.1*(1.-.45*exp(-de*7.)); Li+=(1.-.45*uWx.w-.25*uWx.x)*mix(uAmbDn.rgb*1.1+uAmbUp.rgb*mix(.28,.50,smoothstep(.7,1.,uHaze.z)),uAmbUp.rgb*1.15,smoothstep(0.,.9,hh)); if(uNight>.01) for(int i=0;i<NT;i++){ vec2 q2=p.xz-TW[i].xy*1000.; float rr=TW[i].z*1000.; Li+=vec3(1.,.55,.25)*uNight*.0020*exp(-dot(q2,q2)/(rr*rr*2.6+1e6))*min(1.,rr/1500.)*exp(-hh*3.); } if(uWx.z>.001) Li+=vec3(.75,.82,1.)*uWx.z*mix(.9,.16,uNight)*exp(-length(p.xz-uCam.xz-uWx2.xz)/2400.);
    if(uHaze.z>.7){ vec2 cw=p.xz-uCloudP.zw; float cn=textureLod(uNoise,cw/6100.+.13,0.).r*.65+textureLod(uNoise,cw/1700.+.5,0.).r*.35; Li*=mix(1.,mix(.40,1.55,smoothstep(.30,.68,cn)),smoothstep(.7,1.,uHaze.z)*(.55+.45*uWx.w)*(1.-hh)); }
    float ex=de*sg; float Ts=exp(-ex*dt); S+=T*Li*(1.-Ts); ta+=t*T*(1.-Ts); tw+=T*(1.-Ts); T*=Ts; t+=dt; }
  if(tw<=0.001) return; float tm=ta/tw; vec3 rel=d*tm; vec3 A=aerialT(rel); vec3 ad=normalize(vec3(d.x,max(d.y,0.)+.01,d.z)); S=S*A+skyCol(ad)*(1.-A)*(1.-T); float fd=smoothstep(62000.,38000.,tm); S*=fd; T=mix(1.,T,fd); T=max(0.,(T-.015)/.985); o=vec4(S,T); oD=vec4(tm); }`;
const FS_CTAA = GL_HEAD + GL_FRAME + `in vec2 vUV; out vec4 o; uniform sampler2D uCur,uDist,uHist; uniform float uReset;
void main(){ vec4 c=texture(uCur,vUV); float t=texture(uDist,vUV).r; vec2 e=1./vec2(textureSize(uCur,0)); vec4 m1=vec4(0),m2=vec4(0); for(int a=-1;a<2;a++) for(int b=-1;b<2;b++){ vec4 v=texture(uCur,vUV+vec2(a,b)*e); m1+=v; m2+=v*v; t=min(t,texture(uDist,vUV+vec2(a,b)*e).r); } m1/=9.; vec4 sd=sqrt(max(m2/9.-m1*m1,0.));
  vec4 q=uInvVP*vec4(vUV*2.-1.,.5,1.); vec3 rel=normalize(q.xyz/q.w)*min(t,60000.)+uDelta.xyz; vec4 pc=uPrevVP*vec4(rel,1.); vec2 pu=pc.xy/pc.w*.5+.5;
  if(uReset>.5||pc.w<0.||any(lessThan(pu,vec2(0)))||any(greaterThan(pu,vec2(1)))){ o=m1; return; } vec4 h=clamp(texture(uHist,pu),m1-sd*1.5,m1+sd*1.5); o=mix(h,c,.09); }`;
const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + `uniform vec4 uVe; in vec2 vUV; out vec4 o; uniform sampler2D uWorld,uCloud,uDepth,uAcT,uTr; uniform float uAc,uMB,uTrOn; uniform vec4 uRn;
vec3 h3(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.xxy+q.yzz)*q.zyx); }
float rain(vec3 d){ vec3 A=normalize(uRn.xyz), X=normalize(cross(A,abs(A.y)>.9?vec3(1,0,0):vec3(0,1,0))), Y=cross(A,X); float ca=dot(d,A), sa=sqrt(max(1.-ca*ca,1e-5)), ph=atan(dot(d,Y),dot(d,X))/6.28318+.5; float s=0.; for(int k=0;k<4;k++){ float r=2.4+float(k*k)*2.1, n=95.+float(k)*120., L=.20+uRn.w*.011; float z=ca/sa*r/L; vec2 g=vec2(ph*n,z+uTime*uRn.w/L); g.y+=h3(vec2(floor(g.x),float(k)*7.)).x*17.; vec2 id=floor(g),f=fract(g); vec3 h=h3(id+float(k)*31.); float w=.018; float px=n/6.28318/uRes.y*1.1/max(sa,.05); w=max(w,px); float ln=smoothstep(w,0.,abs(f.x-.15-.7*h.x))*smoothstep(0.,.3,f.y)*smoothstep(1.,.5,f.y); s+=ln*step(h.y,.85*uWx.x)*(.018/w)*(.35+.65*h.z)*smoothstep(.02,.16,sa)*(1.-float(k)*.16); } return s; }
vec2 drops(vec2 uv,float sp){ vec2 a=vec2(uRes.x/uRes.y,1.), o=vec2(0); vec2 c=vec2(.5,.35), rd=normalize((uv-c)*a+1e-4); for(int k=0;k<3;k++){ float n=k==0?16.:k==1?30.:52.; vec2 q=uv*a; float mv=k==0?1.:0.; q-=mix(vec2(0.,-1.),rd,sp)*mv*uTime*.02*sp; vec2 g=q*n,id=floor(g),f=fract(g)-.5; vec3 h=h3(id+float(k)*57.); float life=fract(uTime*(.10+.12*h.z)*(1.+sp)+h.x*7.); vec3 h2=h3(id+floor(uTime*(.10+.12*h.z)*(1.+sp)+h.x*7.)*3.7+float(k)*11.); vec2 p=f-(h2.xy-.5)*.55; p*=mix(vec2(1.),vec2(1.,.75),h2.z); float r=.05+.20*h2.z; float l=length(p)/r; if(l<1.&&h2.x<.35+.5*uWx.x) o+=p/r*sqrt(1.-l*.99)*l*(1.-life*life)*.075/sqrt(n)*(1.+2.*h2.y)*2.6; } return o; }
float lz(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }
void main(){ vec2 U=vUV; vec4 a=vec4(0); if(uAc>.5){ a=texture(uAcT,vUV); if(uWx.x>.01&&a.a<.5) U=clamp(vUV-drops(vUV,clamp(uRn.w/60.,0.,1.)),0.,1.); } vec3 c=texture(uWorld,U).rgb; if(uMB>0.&&uAc>.5&&a.a<.98){ float z0=textureLod(uDepth,U,0.).r; if(z0<1.){ vec4 w=uInvVP*vec4(U*2.-1.,z0*2.-1.,1.); vec3 rl=w.xyz/w.w; vec4 p1=uVP*vec4(rl+uDelta.xyz,1.); vec2 v=(p1.xy/max(p1.w,.1)*.5+.5-U)*uMB; float l=length(v); v*=min(1.,.030/max(l,1e-5)); if(l>.0012){ c=vec3(0); for(int i=0;i<8;i++) c+=texture(uWorld,U+v*((float(i)+.5)/8.-.5)).rgb; c/=8.; } } }
  if(uVe.x>0.){ float z=textureLod(uDepth,U,0.).r; if(z<1.){ vec4 q=uInvVP*vec4(U*2.-1.,z*2.-1.,1.); vec3 rl=q.xyz/q.w; vec3 d=normalize(rl); float T=exp(-uVe.x*odInt(0.,rl.y,length(rl),uVe.y)); c=mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),c,T); } } /* Dunst vor fernen Zielen */
  if(uHaze.z>.01){ vec2 cs=vec2(textureSize(uCloud,0)); vec2 p=U*cs-.5; ivec2 i=ivec2(floor(p)); vec2 f=fract(p); float z=lz(textureLod(uDepth,U,0.).r); vec4 s=vec4(0); float wt=0.;
  for(int k=0;k<4;k++){ ivec2 g=ivec2(k&1,k>>1); vec2 w2=mix(1.-f,f,vec2(g)); ivec2 q=clamp(i+g,ivec2(0),ivec2(cs)-1); float z2=lz(textureLod(uDepth,(vec2(q)+.5)/cs,0.).r); float w=w2.x*w2.y*(1e-3+exp(-abs(z2-z)/(z*.08+20.)))+1e-6; s+=texelFetch(uCloud,q,0)*w; wt+=w; } s/=wt; c=c*s.a+s.rgb; }
  if(uTrOn>.5){ vec4 t=texture(uTr,U); if(t.a>2e-4){ vec3 tc=t.rgb/t.a; if(uVe.x>0.){ vec4 q=uInvVP*vec4(U*2.-1.,.5,1.); vec3 d=normalize(q.xyz/q.w); tc=mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),tc,uVe.z); } c=mix(tc,c,exp(-t.a)); } }
  if(uWx.x>.01){ vec4 q=uInvVP*vec4(vUV*2.-1.,.5,1.); float r=rain(normalize(q.xyz/q.w)); c=mix(c,uAmbUp.rgb*1.5+uLightCol.rgb*.01,min(r*.24,.42)); }
  if(uAc>.5) c=c*(1.-a.a)+a.rgb; o=vec4(max(c,vec3(0)),1.); }`;
// Fernes Flugzeug aus dem fein gerasterten Einzelbild einsetzen: weich gefiltert und in Bildhelligkeit gemittelt, damit helle Kanten nicht treppen
const FS_HI = GL_HEAD + GL_FRAME + `in vec2 vUV; out vec4 o; uniform sampler2D uWorld,uT2,uDepth; uniform vec4 uBx,uHs; // Ausschnitt: Mitte, Maßstab | Bildanteil der Kachel, Entfernung, Belichtung
void main(){ vec3 b=texelFetch(uWorld,ivec2(gl_FragCoord.xy),0).rgb; o=vec4(b,1.); vec2 n=vUV*2.-1., q=(n-uBx.xy)*uBx.zw; if(any(greaterThan(abs(q),vec2(1.)))) return; float z=texelFetch(uDepth,ivec2(gl_FragCoord.xy),0).r; if(z<1.){ vec4 w=uInvVP*vec4(n,z*2.-1.,1.); if(length(w.xyz/w.w)<uHs.z) return; }
  vec2 px=2./uRes.xy*uBx.zw*.5*uHs.xy, u=(q*.5+.5)*uHs.xy; float e=uHs.w; vec3 c=vec3(0); float ws=0.,al=0.; for(int i=-3;i<=3;i++) for(int j=-3;j<=3;j++){ vec2 f=vec2(i,j)*.36; float w=max(0.,1.-abs(f.x)/1.2)*max(0.,1.-abs(f.y)/1.2); vec4 s=textureLod(uT2,clamp(u+f*px,vec2(0),uHs.xy),0.); vec3 v=s.rgb+b*(1.-s.a); float L=max(v.r,max(v.g,v.b))*e; c+=v/(1.+L)*w; ws+=w; al+=s.a*w; }
  if(al<=0.) return; c/=ws; float L=max(c.r,max(c.g,c.b))*e; o=vec4(c/max(1.-L,.004),1.); }`;
const FS_DOWN = GL_HEAD + `in vec2 vUV; out vec4 o; uniform sampler2D uT; uniform float uFirst;
void main(){ vec2 e=1./vec2(textureSize(uT,0)); vec3 s=vec3(0); float w=0.; for(int a=0;a<4;a++){ vec2 q=vec2(a&1,a>>1)*2.-1.; vec3 c=min(texture(uT,vUV+q*e).rgb,vec3(120.)); float k=uFirst>.5?1./(1.+max(c.r,max(c.g,c.b))*.1):1.; s+=c*k; w+=k; } o=vec4(s/w,1); }`;
const FS_UP = GL_HEAD + `in vec2 vUV; out vec4 o; uniform sampler2D uT; void main(){ vec2 e=1./vec2(textureSize(uT,0)); vec3 s=texture(uT,vUV).rgb*4.; for(int a=-1;a<2;a++) for(int b=-1;b<2;b++) if(a!=0||b!=0) s+=texture(uT,vUV+vec2(a,b)*e).rgb*(abs(a)+abs(b)==1?2.:1.); o=vec4(s/16.*.62,1); }`;
// ---------------------------------------------------------------- Hyperrealistisch: Auge, Lichtstrahlen, Blendung
// Auge (1x1): r = sichtbarer Anteil der Sonnenscheibe, g = Anpassung der Belichtung
const FS_EYE = GL_HEAD + `out vec4 o; uniform sampler2D uDepth,uCloud,uAcT,uEye,uAvg; uniform vec4 uE,uE2; uniform vec3 uE3; // uE: Sonne uv, Rand, dt  uE2: innen, Belichtung, Nacht, Neustart  uE3: Wolken?, Seitenverhältnis, Sonne frei
void main(){ float v=0.; if(uE.z>0.){ for(int i=0;i<28;i++){ float a=float(i)*2.39996, r=sqrt((float(i)+.5)/28.)*.011; vec2 u=clamp(uE.xy+vec2(cos(a)/uE3.y,sin(a))*r,.003,.997); float s=step(1.,textureLod(uDepth,u,0.).r); if(uE3.x>.5) s*=textureLod(uCloud,u,0.).a; if(uE2.x>.5) s*=1.-textureLod(uAcT,u,0.).a; v+=s; } v=v/28.*uE.z; }
  float l=0.,w=0.; for(int i=0;i<7;i++) for(int j=0;j<7;j++){ vec2 u=(vec2(i,j)+.5)/7.; vec3 c=textureLod(uAvg,u,0.).rgb; float y=clamp(dot(c,vec3(.25,.65,.1))*uE2.y,.004,5.), k=exp(-dot(u-.5,u-.5)*5.); l+=log(y)*k; w+=k; } float m=clamp(pow(.30/exp(l/w),.42),.62,1.75); m=mix(m,clamp(m,.90,1.15),uE2.z); if(!(m>0.)) m=1.;
  vec2 p=texelFetch(uEye,ivec2(0),0).rg; if(!(v>=0.)) v=0.; if(uE2.w>.5||!(p.g>0.)||!(p.r>=0.)) p=vec2(v,m); o=vec4(mix(p.r,v,1.-exp(-uE.w*14.)),mix(p.g,m,1.-exp(-uE.w*(m<p.g?3.2:1.3))),0.,1.); }`;
const FS_RAY = GL_HEAD + `in vec2 vUV; out vec4 o; uniform sampler2D uT; uniform vec4 uE; uniform vec2 uE2; // Sonne uv, Stärke, Belichtung; Seitenverhältnis
void main(){ vec2 d=uE.xy-vUV; float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); vec3 s=vec3(0); float w=1.,W=0.; for(int i=0;i<44;i++){ vec2 u=vUV+d*(float(i)+n)/44.; if(all(greaterThan(u,vec2(.002)))&&all(lessThan(u,vec2(.998)))){ vec3 c=min(textureLod(uT,u,0.).rgb*uE.w,vec3(7.)); vec2 q=(u-uE.xy)*vec2(uE2.x,1.); s+=c*smoothstep(1.6,5.,dot(c,vec3(.3,.6,.1)))*exp(-length(q)*4.5)*w; } W+=w; w*=.985; } o=vec4(s/W*uE.z,1.); }`;
const FS_FINAL = H => GL_HEAD + (H ? '#define HYP\n' : '') + `in vec2 vUV; out vec4 o; uniform sampler2D uT,uB; uniform vec4 uF; // Belichtung, Greyout, Zeit, Vignette
#ifdef HYP
uniform sampler2D uEye,uRay,uAcT,uNoise; uniform vec3 uSv; uniform vec4 uSC,uPr; uniform mat3 uHd; // Sonne im Blickraum, Farbe+Stärke, tan-Halbwinkel/innen/Zeit, Blick -> Flugzeug
vec3 glare(float vis,float ck){ vec2 nd=vUV*2.-1., asp=vec2(uPr.x/uPr.y,1.); vec3 pd=normalize(vec3(nd*uPr.xy,-1.)); float th=acos(clamp(dot(pd,uSv),-1.,1.)); vec2 sp=uSv.xy/max(-uSv.z,.05)/uPr.xy; vec2 q=(nd-sp)*asp; float r=length(q), an=atan(q.y,q.x); vec3 W=uSC.rgb, H=mix(W,vec3(1.),.45);
  vec3 g=H*12.*exp(-th*14.5)*mix(1.,.50,ck)+(W*2.0*exp(-th*5.4)+W*W*.17*exp(-th*2.))*mix(1.,.30,ck);
  float st=pow(abs(cos(an*3.+.35)),90.)*1.1+pow(abs(cos(an*7.+1.1)),40.)*.45; float fi=texture(uNoise,vec2(an*.477,.37)).r; st+=smoothstep(.45,.85,fi)*.9; g+=H*st*exp(-r*4.4)*1.9*mix(1.,.40,ck);
  // Linsenreflexe entlang der Achse Sonne - Bildmitte
  const vec4 G[8]=vec4[8](vec4(.55,.055,.9,0.),vec4(.82,.11,.35,1.),vec4(1.25,.035,1.1,2.),vec4(1.42,.20,.22,3.),vec4(1.62,.07,.6,4.),vec4(1.95,.33,.16,5.),vec4(2.25,.12,.42,1.),vec4(2.6,.52,.10,3.)); const vec3 GC[6]=vec3[6](vec3(1.,.55,.20),vec3(.35,1.,.55),vec3(.45,.65,1.),vec3(1.,.72,.30),vec3(.80,.40,1.),vec3(.30,.85,1.)); vec3 fl=vec3(0);
  for(int i=0;i<8;i++){ vec2 e=(nd-sp*(1.-G[i].x))*asp; float c0=.866,s0=.5; e=mat2(c0,s0,-s0,c0)*e; vec2 h=abs(e); float dh=max(h.x*.866+h.y*.5,h.y); vec3 rr=G[i].y*vec3(1.035,1.,.965); vec3 d=smoothstep(rr,rr*.90,vec3(mix(dh,length(e),.45))); fl+=d*(.40+.60*smoothstep(G[i].y*.45,G[i].y,dh))*GC[int(G[i].w)]*G[i].z; }
  vec3 ring=exp(-pow((vec3(r)-vec3(.90,.865,.83))/.028,vec3(2.)))*(.35+.65*texture(uNoise,vec2(an*.318,.71)).r); g+=(fl*.105+ring*.075)*mix(vec3(1.),W,.5)*mix(1.,.6,ck);
  // Kratzer, Schlieren und Staub auf der Frontscheibe
  if(uPr.z>.5&&ck<.9){ vec3 a=uHd*pd, b=uHd*uSv; vec2 u=a.xy/max(-a.z,.15), s=b.xy/max(-b.z,.15), k=u-s; float kr=length(k), ka=atan(k.y,k.x); float sc=smoothstep(.60,.86,texture(uNoise,vec2(kr*9.,ka*.95)+u*.35).g)*smoothstep(.35,.7,texture(uNoise,u*3.1).r); float du=smoothstep(.80,.93,texture(uNoise,u*2.7).g)*.8+smoothstep(.55,.78,texture(uNoise,u*.8+.3).r)*.30+smoothstep(.45,.75,texture(uNoise,vec2(u.x*.6+u.y*.25,u.y*.13)).r)*.22; g+=mix(H,W,.5)*(sc*1.1*exp(-kr*5.)+du*.36*exp(-kr*2.6))*(1.-ck); }
  return g*vis; }
#endif
vec3 aces(vec3 v){ v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v; vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.); }
void main(){ vec2 px=1./vec2(textureSize(uT,0)); vec3 c=texture(uT,vUV).rgb;
#ifdef HYP
  vec2 cq=vUV-.5; cq*=dot(cq,cq)*.0065; c.r=texture(uT,vUV+cq).r; c.b=texture(uT,vUV-cq).b;
#endif
  vec3 n=(texture(uT,vUV+vec2(px.x,0)).rgb+texture(uT,vUV-vec2(px.x,0)).rgb+texture(uT,vUV+vec2(0,px.y)).rgb+texture(uT,vUV-vec2(0,px.y)).rgb)*.25;
  vec3 mn=min(c,n),mx=max(c,n); c=clamp(c+(c-n)*.22,mn*.8,mx*1.2); 
#ifdef HYP
  vec2 ey=texelFetch(uEye,ivec2(0),0).rg; float vis=ey.r*uSC.w, ck=uPr.z*texture(uAcT,vUV).a; c=mix(c,texture(uB,vUV).rgb,.095); c*=uF.x*ey.g*mix(1.,.58,vis); { float t2=acos(clamp(dot(normalize(vec3((vUV*2.-1.)*uPr.xy,-1.)),uSv),-1.,1.)); c*=mix(vec3(1.),uSC.rgb*1.12,.75*uSC.w*exp(-t2*1.6)*(1.-ck)); vec2 rt=1./vec2(textureSize(uRay,0)); vec3 ry=vec3(0); for(int i=0;i<16;i++) ry+=texture(uRay,vUV+(vec2(i&3,i>>2)-1.5)*rt).rgb; c+=ry/16.*uSC.rgb*mix(1.,.45,ck); } if(vis>.002) c+=glare(vis,ck);
#else
  c=mix(c,texture(uB,vUV).rgb,.055); c*=uF.x;
#endif
  c=aces(c); c=pow(c,vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.22); c=max(mix(vec3(dot(c,vec3(.3,.59,.11))),c,1.16),0.); float r=length((vUV-.5)*vec2(1.1,.9)); c*=1.-uF.w*smoothstep(.35,.85,r); float l=dot(c,vec3(.3,.6,.1)); c=mix(c,vec3(l)*.7,uF.y)*(1.-uF.y*smoothstep(.1,.6,r)); 
  c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23))+uF.z)*43758.5)-.5)/255.;
#ifdef HYP
  c+=(fract(sin(dot(gl_FragCoord.xy,vec2(39.35,11.14))+uF.z*7.)*24634.6)-.5)*.022*(1.-l*.7);
#endif
  o=vec4(c,1); }`;

// ---------------------------------------------------------------- Bäume (rein im Vertex-Shader platziert)
const VS_TREE = L => GL_HEAD + GL_NOISE + GL_FRAME + L + `uniform vec4 uRb[4]; uniform sampler2D uBlk; layout(location=1) in vec4 aT; // aT: x,z,size,n
uniform highp sampler2D uHgt; uniform sampler2D uMat; uniform sampler2D uNoise; uniform float uCell; uniform int uN, uPass, uPer, uStr; uniform float uTreeR,uTreeN; uniform vec4 uCasV; out vec3 vRel; out vec2 vUV; flat out vec3 vRt,vUp,vTo,vC; flat out vec3 vSp; flat out float vHt;
float lane(vec2 w,out float hs){ vec2 q=(w+vec2(textureLod(uNoise,w/2600.,0.).r,textureLod(uNoise,w/2600.+.4,0.).r)*260.)/880.; ivec2 ic=ivec2(floor(q)); vec2 f=fract(q); float d1=9.,d2=9.; ivec2 i1=ic,i2=ic; vec2 r1=vec2(0),r2=vec2(0); for(int a=-1;a<2;a++) for(int b=-1;b<2;b++){ ivec2 c=ivec2(a,b); vec2 r=vec2(c)+.15+.7*hash2(ic+c)-f; float d=dot(r,r); if(d<d1){ d2=d1;r2=r1;i2=i1;d1=d;r1=r;i1=ic+c; } else if(d<d2){ d2=d;r2=r;i2=ic+c; } } hs=hash2(i1+i2+991).x; return dot(.5*(r1+r2),normalize(r2-r1+1e-5))*880.; }
float H(vec2 w){ vec2 t=(w+HALF)/uCell; vec2 f=fract(t); ivec2 i=ivec2(floor(t)); return mix(mix(texelFetch(uHgt,i,0).r,texelFetch(uHgt,i+ivec2(1,0),0).r,f.x),mix(texelFetch(uHgt,i+ivec2(0,1),0).r,texelFetch(uHgt,i+ivec2(1,1),0).r,f.x),f.y); }
void main(){ gl_Position=vec4(2,2,2,1); vRel=vec3(0);vUV=vec2(0);vRt=vUp=vTo=vC=vec3(0);vSp=vec3(0);vHt=1.; int n=int(aT.w); int k=gl_InstanceID%uPer; ivec2 c=ivec2(k%(n/uStr),k/(n/uStr))*uStr; ivec2 gid=ivec2(floor(aT.xy/aT.z+.5))*n+c; vec2 r=hash2(gid), r2=hash2(gid+9001); vec2 w=aT.xy+(vec2(c)+.05+.9*r)*aT.z/aT.w;
  if(any(greaterThan(abs(w),vec2(HALF-100.)))) return; vec2 uv=(w+HALF)/SIZE+.5/float(uN); vec4 m=textureLod(uMat,uv,0.); float nb=textureLod(uNoise,w/190.,0.).r; float fe=m.r+(nb-.5)*.55; float lone=(m.b>.5?.95:m.g>.5?.010+.05*smoothstep(.56,.72,nb):.03)*400./(aT.w*aT.w); bool fo=fe>.47; bool ed=!fo&&fe>.40; bool ln=false; if(!fo&&!ed&&m.g>.5&&m.a<.01&&r2.x<.62&&r2.x>lone){ float hs,e=lane(w,hs); ln=hs>.42&&abs(e-13.)<mix(3.,6.,hs); ed=ln&&fract(r2.x*41.)<.60; } if(!fo&&!ed&&!ln&&(r2.x>lone||m.a>.01)) return; if(ed&&m.a>.01) return; float h=H(w); if(h<1.5) return;
  { float s; vec2 wp=rwarp(w); for(int i=0;i<NR;i++) if(roadD(w,wp,i,s)<(ed?8.5:11.)) return; for(int i=0;i<4;i++) if(uRb[i].z>.5&&distance(w,uRb[i].xy)<15.) return; if(m.b>.02) for(int i=0;i<NT;i++){ if(length(w-TW[i].xy*1000.)>TW[i].z*1450.) continue; vec2 b=TX[i].yz,q=townQ(w,i),f=abs(fract(q/b+.5)-.5)*b; ivec2 id=ivec2(floor(q/b)); if(any(greaterThan(abs(id),ivec2(47)))) break; int ty=int(texelFetch(uBlk,ivec2(id.x+48,id.y+48+i*96),0).r*12.75+.5); if(ty==0){ if(min(f.x,f.y)<9.) return; break; } if(min(f.x,f.y)<(ty==4?11.:9.6)) return; float k=ty==1?.34:ty==2?.13:ty==3?.07:ty==4?(nb>.47?1.:.35):ty==9?.42:ty==8?.05:.04; if(!fo&&r2.x>lone*k) return; if(ty==5||ty==10||ty==7) { if(min(f.x,f.y)>14.) return; } break; } }
  bool main_=((c.x|c.y)&1)==0; float d=distance(vec3(w.x,h,w.y),uCam.xyz); float sc=(1.-smoothstep(uTreeR*.80,uTreeR,d))*step(uCrash.w,d); float fk=smoothstep(uTreeN*.72,uTreeN*.96,d); sc*=main_?1.+.62*fk:1.-fk; if(sc<=0.02) return;
  float con=smoothstep(-.12,.12,smoothstep(150.,900.,h)-.45+(r2.y-.5)*.9+(textureLod(uNoise,w/800.,0.).r-.5)*.8); bool co=con>.5&&m.b<.5; float r3=fract(r.x*17.31+r2.x*5.7), r4=fract(r.y*23.7+r2.y*3.3);
  float sp,ht; if(co){ sp=r3<.42?4.:r3<.82?5.:6.; ht=mix(11.,30.,r4)*(.72+.56*nb); } else { sp=r3<.30?0.:r3<.62?1.:r3<.86?2.:3.; ht=mix(9.,22.,r4)*(.78+.44*nb); } if(ed){ sp=7.; ht=mix(2.5,7.,r4); } else if(!fo) ht*=.72; ht*=mix(1.,.40,smoothstep(1250.,1700.,h)); ht*=sc; vHt=ht;
  vec3 ctr=vec3(w.x,h-.25+ht*.5,w.y)-uCam.xyz; vec3 to=uPass==1?uLight.xyz:normalize(-ctr); vec3 rt=normalize(vec3(to.z+1e-4,0.,-to.x)), up=cross(to,rt); vec2 q=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);
  float el=clamp(asin(clamp(to.y,-1.,1.))*57.2958,0.,84.); float row=el<26.?el/26.:el<52.?1.+(el-26.)/26.:2.+(el-52.)/32.; row=min(row,2.999); float fl=r.x>.5?1.:-1.; vSp=vec3(sp,row,fl); vUV=vec2(q.x*fl,q.y)*.5+.5; vRt=rt; vUp=up; vTo=to;
  float wf=(.88+.24*r2.y)*(sp>3.5&&sp<5.5?1.22:1.); float sway=sin(uTime*1.7+w.x*.05+w.y*.07)*.0015*length(uMisc.xy)*(q.y*.5+.5)*ht; vec3 rel=ctr+rt*(q.x*.62*ht*wf+sway)+up*q.y*.62*ht; vRel=rel; vC=mix(vec3(.80,.86,.78),vec3(1.20,1.12,1.0),r2.x)*mix(.9,1.12,nb); if(!co&&r4>.93) vC*=vec3(1.25,1.,.7);
  if(uPass==1){ vec3 q3=mat3(uShS)*rel+uCasV.xyz; gl_Position=vec4(q3.xy*uCasV.w,q3.z/(2.2/uCasV.w+400.),1.); return; } rel.y-=dot(rel.xz,rel.xz)/12742e3; gl_Position=uVP*vec4(rel,1.); }`;
const GL_FLOS = `uniform sampler2D uFl0,uFl1; flat in vec3 vSp; in vec2 vUV;
vec4 flo(sampler2D t){ vec2 u=clamp(vUV,.004,.996); float r=floor(vSp.y),f=smoothstep(.25,.75,vSp.y-r); vec4 a=texture(t,(vec2(vSp.x,r)+u)/vec2(8.,4.)), b=texture(t,(vec2(vSp.x,r+1.)+u)/vec2(8.,4.)); return mix(a,b,f); }`;
const FS_TREED = GL_HEAD + GL_FLOS + `void main(){ if(flo(uFl0).a<.42) discard; }`;
const FS_TREE = GL_HEAD + GL_FRAME + GL_ATMO + GL_LIT + GL_FLOS + `in vec3 vRel; flat in vec3 vRt,vUp,vTo,vC; flat in float vHt; layout(location=0) out vec4 o;
void main(){ vec4 a=flo(uFl0); vec2 ts=vec2(textureSize(uFl0,0))*fwidth(vUV)/vec2(8.,4.); float lod=max(0.,log2(max(ts.x,ts.y))); float al=a.a*(1.+lod*.22); al=lod<2.5?clamp((al-.5)/max(fwidth(al),.02)+.5,0.,1.):clamp(al*1.25-.12,0.,1.); if(al<.03) discard; vec4 b=flo(uFl1)/max(a.a,.01); vec3 alb=a.rgb/max(a.a,.01); alb*=alb; alb=alb/2.2*vC*1.22;
  vec2 nx=(b.rg*2.-1.)*vec2(vSp.z,1.); vec3 N=normalize(vRt*nx.x+vUp*nx.y+vTo*sqrt(max(1.-dot(nx,nx),.02))); float ao=b.b; vec3 pos=vRel+vTo*(b.a-.5)*1.4*vHt; vec3 w=pos+uCam.xyz;
  float sh=cloudShadow(w)*texture(uTSh,(w.xz+HALF)/SIZE).r*shS(pos+uLight.xyz*.9)*shA(vRel,.01); float nl=dot(N,uLight.xyz); float wr=max(nl*.80+.20,0.)*mix(ao,1.,.30); vec3 vd=normalize(vRel); float tr=pow(max(dot(vd,uLight.xyz),0.),3.)*.50*ao; 
  vec3 c=alb*(uLightCol.rgb*(wr+tr*vec3(1.2,1.25,.45))*sh/PI+amb(N)*ao*ao*1.05)+alb*landing(vRel,N)*ao; o=vec4(aerial(c,vRel),al); }`;
const FS_NONE = GL_HEAD + `void main(){}`;
const FS_ACD = GL_HEAD + `in vec3 vL; flat in float vM; uniform float uIn; void main(){ if(uIn>.5&&vM<.5&&vL.z>-1.03&&vL.z<2.3) discard; if(uIn>.5&&vM>29.5&&vM<30.5&&vL.z<-12.4) discard; if((vM>19.5&&vM<21.5)||(vM>5.5&&vM<6.5)) discard; }`;

// ---------------------------------------------------------------- Gebäude
const VS_BLD = GL_HEAD + GL_FRAME + `layout(location=0) in vec3 aP; layout(location=1) in vec3 aNr; layout(location=2) in vec4 aI; layout(location=3) in vec4 aS; layout(location=4) in float aPart; layout(location=5) in vec3 aO; uniform int uPass; uniform vec4 uCasV; out vec3 vRel,vN,vL,vLN,vO; flat out vec4 vS; flat out float vP;
void main(){ float sd=fract(aS.w), ty=floor(aS.w); vS=aS; vP=aPart; vO=aO; vRel=vN=vL=vLN=vec3(0); bool off=(aPart>2.5&&aPart<3.5&&(ty>.5||fract(sd*31.)<.45||aS.x<10.))||(aPart>1.5&&aPart<2.5&&(ty>.5||fract(sd*17.)<.12))||(aPart>3.5&&(ty>1.5||aS.x<13.||aS.z<12.)); if(off){ gl_Position=vec4(2,2,2,1); return; }
  float c=cos(aI.w),s=sin(aI.w), rh=min(aS.x,aS.z)*(ty>1.5?.22:.40); vec3 p=aP*vec3(aS.x,1.,aS.z); p.y=aP.y<0.?-3.:aP.y<=1.?aP.y*aS.y:aS.y+(aP.y-1.)*rh; float lift=p.y; p+=aO; if(aPart>.9&&aPart<1.3&&aP.y<1.01&&aO.z!=0.) p.y=aS.y+aO.y-abs(aO.z)*rh/(aS.z*.5); vL=p; vec3 n=aNr; if(aPart==1.&&aNr.z!=0.&&aNr.y>.1) n=normalize(vec3(0.,aS.z*.5,sign(aNr.z)*rh)); vLN=n; vN=vec3(c*n.x-s*n.z,n.y,s*n.x+c*n.z); vec3 rel=vec3(c*p.x-s*p.z,p.y,s*p.x+c*p.z)+(aI.xyz-uCam.xyz); vRel=rel;
  if(uPass==1){ vec3 q3=mat3(uShS)*rel+uCasV.xyz; gl_Position=vec4(q3.xy*uCasV.w,q3.z/(2.2/uCasV.w+400.),1.); return; } rel.y-=dot(rel.xz,rel.xz)/12742e3; gl_Position=uVP*vec4(rel,1.); }`;
const FS_BLD = GL_HEAD + GL_NOISE + GL_FRAME + GL_ATMO + GL_LIT + `in vec3 vRel,vN,vL,vLN,vO; flat in vec4 vS; flat in float vP; layout(location=0) out vec4 o;
float sat(float x){ return clamp(x,0.,1.); }
float bx(vec2 p,vec2 b,float fp){ vec2 q=abs(p)-b; return sat(.5-max(q.x,q.y)/fp); }
void main(){ vec3 N=normalize(vN), LN=normalize(vLN); float sd=fract(vS.w), ty=floor(vS.w); int part=int(vP+.5); vec3 a; vec3 em=vec3(0); float gl=0.,ro=.9,rec=1.; vec3 w=vRel+uCam.xyz; float fp=max(length(fwidth(vL))*.7,.004); bool xw=abs(LN.x)>.6; float u=xw?vL.z:vL.x, y=vL.y; vec2 wuv=vec2(u+(xw?37.:0.),y)+sd*91.;
  float n=texture(uNoise,wuv/9.).r, n2=texture(uNoise,wuv/1.9).g, n3=texture(uNoise,vec2(wuv.x/2.3,wuv.y/31.)).r; float k1=fract(sd*7.13), k2=fract(sd*13.7), k3=fract(sd*23.1);
  vec3 wall=k1<.34?vec3(.66,.63,.57):k1<.52?vec3(.62,.54,.38):k1<.66?vec3(.55,.55,.54):k1<.76?vec3(.58,.46,.38):k1<.86?vec3(.46,.50,.48):vec3(.33,.165,.115); bool brick=k1>=.86;
  vec3 roof=k2<.40?vec3(.225,.092,.056):k2<.62?vec3(.155,.072,.052):k2<.86?vec3(.070,.071,.078):vec3(.115,.088,.068);
  if(part==1&&ty<1.5||part==3&&LN.y>.3){ if(LN.y>.2||part==3){ float sl=xw?1.:length(vec2(vL.z,vL.y)); float se=sqrt(1.+pow(LN.z/max(LN.y,.1),2.)); vec2 t=ty<.5?vec2(vL.x/.26,abs(vL.z)*se/.36):vec2(0); float rw=floor(t.y); t.x+=.5*mod(rw,2.); vec2 id=floor(t), f=fract(t); float dt=sat(1.4-fp/.12); float hs=hash2(ivec2(id)+int(sd*999.)).x;
        a=ty<.5?roof:mix(vec3(.17,.165,.155),vec3(.30,.29,.27),k3); if(ty<.5){ a*=mix(1.,.72+.5*hs,dt)*mix(1.,.62+.38*smoothstep(0.,.25,f.y),dt); N=normalize(N+(vec3(f.x-.5,0,0)*.5)*dt); a*=.78+.44*n; a=mix(a,vec3(.075,.085,.045),smoothstep(.62,.86,n*.6+n2*.4)*.45); } else { a*=.65+.7*n; a*=1.-.35*smoothstep(.6,.8,texture(uNoise,vL.xz/17.).r); } ro=.75; }
    else a=mix(wall*.55,vec3(.24,.17,.12),step(.4,k3)); }
  else if(part==2){ a=mix(vec3(.30,.14,.10),vec3(.42,.40,.37),step(.5,k3))*(.7+.5*n2); if(LN.y>.5) a*=.25; }
  else if(part==4){ a=vec3(.46,.47,.48)*(.75+.4*n); if(LN.y<.5) a*=.75+.25*step(.35,fract(y*6.)); }
  else if(part==3){ a=xw?roof*.75*(.8+.4*n2):wall*.9; if(!xw){ float wd=bx(vO.xy-vec2(0.,.28),vec2(.42,.46),fp), fr=bx(vO.xy-vec2(0.,.28),vec2(.50,.54),fp)-wd; a=mix(a,vec3(.60,.59,.56),fr); a=mix(a,vec3(.03,.038,.045),wd); a=mix(a,vec3(.5),wd*sat(.5+(.025-abs(vO.x))/fp)); gl=wd*.9; em=vec3(1.,.62,.28)*wd*step(.7,k1)*.05*uNight; } }
  else if(ty>1.5){ if(ty>2.5){ a=mix(vec3(.17,.080,.050),vec3(.16,.115,.075),step(.5,k3))*(.65+.6*n3); a*=1.-.35*sat((.03-abs(fract(u/.22)-.5)*.22)/fp+.5)*sat(1.-fp*5.); if(part==1) a=mix(vec3(.17,.10,.07),vec3(.20,.20,.20),step(.5,k2))*(.7+.6*n); } else { a=mix(vec3(.52,.54,.56),vec3(.30,.36,.42),k1); if(part==1) a=vec3(.36,.38,.40)*(.8+.4*n); ro=.5; float rb=abs(fract((part==1?vL.x:u)/.45)-.5)*2.; a*=1.-.22*smoothstep(.35,.0,rb)*sat(1.3-fp*4.); a*=.8+.35*n3; }
    if(part==0&&xw){ float dw=vS.z*.36, dh=vS.y*.82; float d=bx(vec2(u,y-dh*.5),vec2(dw,dh*.5),fp); vec3 dc=ty>2.5?vec3(.10,.055,.04):vec3(.42,.45,.48); dc*=1.-.3*sat((.05-abs(fract(u/(dw*.5))-.5)*dw*.5)/fp+.5); a=mix(a,dc*(.8+.3*n),d); } }
  else { // Fassade
    bool glas=ty>.5&&k2>.55; bool shop=vS.y>8.5; a=ty<.5?wall:mix(vec3(.47,.46,.44),vec3(.38,.33,.28),k1); if(brick&&ty<.5){ vec2 q=vec2(u/.24,y/.078); q.x+=.5*mod(floor(q.y),2.); float mo=sat(1.-min(fract(q.x)*.24,fract(q.y)*.078)/.012); a=mix(a*(.75+.5*hash2(ivec2(floor(q))).x),vec3(.42,.39,.35),mo*.7*sat(1.-fp*14.)); }
    a*=.82+.26*n+.10*n2; a*=mix(1.,.72+.5*n3,.55); a*=mix(.62,1.,smoothstep(-.1,1.1+n*.8,y));
    float fh=ty<.5?2.85:3.5, wl=xw?vS.z:vS.x, nc=max(1.,floor(wl/(ty<.5?2.9:3.3))), fw=wl/nc; vec2 q=vec2(u/fw+nc*.5,y/fh); vec2 f=fract(q)-.5; f*=vec2(fw,fh); ivec2 id=ivec2(floor(q)); float r=hash2(id+ivec2(int(sd*9999.),int(ty)*77+(LN.x+LN.z>0.?31:0)+(xw?17:0))).x; bool gf=id.y==0; float top=step(y,vS.y-.45)*step(0.,y);
    if(glas){ vec2 e=abs(f)-vec2(fw,fh)*.5; float fr=sat(.5+(max(e.x,e.y)+.07)/fp); gl=1.-fr*.9; vec3 gc=mix(vec3(.030,.045,.055),vec3(.055,.060,.055),k3); a=mix(gc,vec3(.22,.23,.24),fr*sat(1.3-fp*2.)); a=mix(a,vec3(.12,.13,.14),sat(.5+(abs(f.y+fh*.5)-fh+.55)/fp)*.7); ro=.08; em=vec3(.9,.92,1.)*step(.68,r)*gl*.030*uNight*top; }
    else { vec2 ws=ty<.5?vec2(.52,.68):vec2(.95,.88); vec2 c0=f-vec2(0.,.12); bool door=ty<.5&&gf&&!shop&&!xw&&id.x==int(nc*.5); bool sf=gf&&shop; if(door){ ws=vec2(.52,1.05); c0=f+vec2(0.,.30); } if(sf){ ws=vec2(fw*.42,1.12); c0=f+vec2(0.,.18); } bool none=xw&&ty<.5&&!shop&&r<.45||y>vS.y+.05&&abs(u)>wl*.16||(y>vS.y-.6&&y<=vS.y); if(none) ws=vec2(-1.);
      float wi=none?0.:bx(c0,ws,fp), fr=none?0.:bx(c0,ws+vec2(.11),fp)-wi; float far=smoothstep(.45,1.3,fp); a=mix(a,mix(vec3(.62,.61,.58),a*.7,step(.6,k3)),fr*(1.-far)); if(!none&&!door&&!sf){ float si=bx(c0+vec2(0.,ws.y+.13),vec2(ws.x+.17,.05),fp); a=mix(a,vec3(.55,.53,.50),si*(1.-far)); a*=1.-.30*bx(c0+vec2(0.,ws.y+.27),vec2(ws.x+.15,.08),fp*1.5)*(1.-far); }
      if(ty<.5&&k3>.45&&!none&&!door&&!sf){ float sh=bx(vec2(abs(c0.x)-ws.x*1.52,c0.y),vec2(ws.x*.44,ws.y),fp); vec3 sc=k3>.8?vec3(.06,.13,.09):k3>.62?vec3(.10,.14,.20):vec3(.20,.10,.06); a=mix(a,sc*(.7+.5*step(.4,fract(c0.y*9.))),sh); }
      if(door) a=mix(a,mix(vec3(.16,.075,.04),vec3(.06,.10,.13),step(.5,k2)),wi); else { vec3 gc=vec3(.022,.028,.034); float cur=smoothstep(ws.x*.35,ws.x*.95,abs(c0.x))*step(r,.7); gc=mix(gc,vec3(.30,.29,.27),cur*.55*(sf?0.:1.)); float mu=max(sat(.5+(.035-abs(c0.x))/fp),sat(.5+(.03-abs(c0.y-ws.y*.35))/fp)); gc=mix(gc,vec3(.55),mu*(ty<.5&&!sf?1.:.3)*(1.-far)); gc*=1.-.65*smoothstep(ws.y-.28,ws.y,c0.y)*(1.-far); a=mix(a,gc,wi); gl=wi*(1.-mu*.8); ro=.1;
        vec3 lc=mix(vec3(1.,.60,.25),vec3(1.,.80,.52),fract(r*37.)); lc=mix(lc,vec3(.75,.88,1.),step(.90,fract(r*53.))); em=lc*step(sf?.35:.66,r)*wi*(1.-mu*.8)*(.4+fract(r*17.))*(sf?.075:.055)*uNight*mix(1.,.30,smoothstep(.8,2.6,fp)); }
      if(sf){ float aw=bx(vec2(0.,f.y-1.18),vec2(fw*.46,.22),fp); vec3 ac=fract(k3*float(id.x+3)*3.7)<.4?vec3(.32,.05,.04):fract(k3*float(id.x+3)*3.7)<.7?vec3(.05,.16,.12):vec3(.40,.36,.28); a=mix(a,ac,aw*step(.3,r)); }
      float bd=sat(.5+(.09-abs(y-vS.y+.16))/fp); a=mix(a,a*1.25,bd*.6); } }
  float sh=cloudShadow(w)*texture(uTSh,(w.xz+HALF)/SIZE).r*shS(vRel+N*.25)*shA(vRel,.01); float ao=mix(.42,1.,sat(y/7.))*mix(1.,.72,sat(1.-abs(y-vS.y)*1.6)*step(abs(LN.y),.3)*(ty<.5?1.:0.)); vec3 vd=normalize(vRel); vec3 L=uLight.xyz; vec3 c=a*(uLightCol.rgb*max(dot(N,L),0.)*sh/PI+amb(N)*ao)+a*landing(vRel,N);
  if(gl>.01){ vec2 b2=texture(uNoise,wuv/13.).ba-.5; vec3 GN=normalize(N+vec3(b2.x,b2.y,-b2.x)*.045); vec3 R=reflect(vd,GN); float F=.045+.9*pow(1.-max(dot(-vd,GN),0.),5.); vec3 e=mix(uAmbDn.rgb,mix(skyCol(normalize(vec3(R.x,max(R.y,.02),R.z))),uAmbUp.rgb*1.1,uHaze.z*.7),smoothstep(-.06,.06,R.y)); c+=e*F*gl*2.0+uLightCol.rgb*sh*ggx(GN,-vd,L,.09)*F*gl; } else if(uWx.y>0.) c+=uAmbUp.rgb*uWx.y*max(N.y,0.)*.12*pow(1.-max(dot(-vd,N),0.),3.);
  if(uNight>.01&&ty<1.5) em+=a*vec3(1.,.55,.22)*uNight*.010*exp(-max(y,0.)*.30); o=vec4(aerial(c+em,vRel),1.); }`;

// ---------------------------------------------------------------- Lichtpunkte (Piste, Anflug, PAPI, Flugzeug)
const VS_LGT = GL_HEAD + GL_FRAME + GL_ATMO + `layout(location=0) in vec4 aP; layout(location=1) in vec4 aC; layout(location=2) in vec4 aD; uniform sampler2D uPath; out vec3 vC; // aP.w: Typ/PAPI-Winkel, aC.a: Stärke, aD: Fahrstrecke, bei Autos: Fahrtrichtung
void main(){ vec3 rel=aP.xyz-uCam.xyz, cd=aD.xyz; float fw=1.; if(aP.w<-45.){ if(uNight<.02){ gl_Position=vec4(2,2,2,1); gl_PointSize=1.; vC=vec3(0); return; } float s=mod(aP.y+uTime*aC.x,aC.y),u=s/40.; int i=int(u),r=int(aP.x+.5); vec3 a=texelFetch(uPath,ivec2(i,r),0).xyz,b=texelFetch(uPath,ivec2(i+1,r),0).xyz; rel=mix(a,b,fract(u))-uCam.xyz; cd=b-a+vec3(1e-4,0,0); fw=smoothstep(0.,90.,s)*smoothstep(0.,90.,aC.y-s)*smoothstep(3700.+900.*aC.z,3900.+900.*aC.z,aD.w>.5?length(rel.xz-aD.xz):length(rel))*2.; if(fw<=0.){ gl_Position=vec4(2,2,2,1); gl_PointSize=1.; vC=vec3(0); return; } } float d=length(rel); vec3 c=aC.rgb; float I=aC.a; if(aP.w<-20.){ if(uNight<.02){ gl_Position=vec4(2,2,2,1); gl_PointSize=1.; vC=vec3(0); return; } if(aP.w<-35.){ float f=dot(normalize(cd),-rel/d); if(aP.w<-45.){ c=f>0.?vec3(1.,.93,.80):vec3(1.,.05,.02); I=fw*(f>0.?(.5+5.*pow(f,10.))*.58*smoothstep(-.05,.12,f):.34*smoothstep(-.05,.12,-f)); } else if(aC.g>.5){ c=vec3(1.,.93,.80); I=aC.a*(.5+5.*pow(max(f,0.),10.))*.58*smoothstep(-.05,.12,f); } else { c=vec3(1.,.05,.02); I=.34*aC.a*smoothstep(-.05,.12,-f); } } I*=uNight; } if(aP.w>0.){ float an=atan(uCam.y-aP.y,length(rel.xz))*57.2958; c=mix(vec3(1.,.04,.02),vec3(1.,.95,.85),smoothstep(aP.w-.03,aP.w+.03,an)); }
  else if(aP.w<0.&&aP.w>-10.){ float ph=fract(uTime*2.+aP.w*.1); I*=ph<.06?6.:0.; }
  vec3 r2=rel; r2.y-=dot(rel.xz,rel.xz)/12742e3; gl_Position=uVP*vec4(r2,1.); { vec4 q=uVP*vec4(r2*(1.-min(.02,1.2/d+.0025)),1.); gl_Position.z=q.z/max(q.w,1e-3)*gl_Position.w; } float px=uRes.y; float sz=(aP.w<-35.?.34:.45)*px/d; float s=clamp(sz,aP.w<-20.?1.7:2.6,px*.016); if(aP.w<-20.) { float h=fract(sin(dot(floor(aP.xz),vec2(12.99,78.23)))*4375.5); I*=mix(1.,h*h*h*4.5,smoothstep(1200.,6000.,d)*step(-35.,aP.w))*(min(1.,900./d)*.4+.6*min(1.,14000./d)); } gl_PointSize=s; float fl=min(1.,(sz*sz)/(s*s)*60.+.0); float day=mix(.55,1.,uNight); vC=c*I*day*min(1.,1400./d)*(aP.w<-20.?1.:min(1.,9000./d))*mix(fl,1.,.35)*aerialT(rel)*min(1.,3.+uNight*4.)*(1.-uDelta.w); }`;
const FS_LGT = GL_HEAD + `in vec3 vC; layout(location=0) out vec4 o; void main(){ vec2 p=gl_PointCoord*2.-1.; float r=dot(p,p); if(r>1.) discard; float a=exp(-r*3.5)*(1.-r); o=vec4(vC*a*1.6,0.); }`;

// ---------------------------------------------------------------- Flugzeug / Cockpit / Objekte
const VS_AC = GL_HEAD + GL_FRAME + `layout(location=0) in vec3 aP; layout(location=1) in vec3 aNr; layout(location=2) in vec2 aUV; layout(location=3) in float aM; uniform mat4 uModel; uniform mat4 uPart; uniform int uPass; uniform vec4 uCasV; uniform float uCurv; out vec3 vRel,vN,vL; out vec2 vUV; flat out float vM;
void main(){ vec4 l=uPart*vec4(aP,1.); vec4 w=uModel*l; vL=l.xyz; vRel=w.xyz; vN=mat3(uModel)*mat3(uPart)*aNr; vUV=aUV; vM=aM; vec3 r=w.xyz; if(uPass==1) gl_Position=uShA*vec4(r,1.); else if(uPass==2){ vec3 q3=mat3(uShS)*r+uCasV.xyz; gl_Position=vec4(q3.xy*uCasV.w,q3.z/(2.2/uCasV.w+400.),1.); } else { r.y-=uCurv*dot(r.xz,r.xz)/12742e3; gl_Position=uVP*vec4(r,1.); } }`;
const FS_AC = GL_HEAD + GL_FRAME + GL_ATMO + GL_LIT + `in vec3 vRel,vN,vL; in vec2 vUV; flat in float vM; layout(location=0) out vec4 o; uniform sampler2D uPanel,uReg,uArt; uniform vec4 uCk; uniform vec4 uAcP; // innen?, Sonnensicht, Instrumentenlicht, Umgebungsabdunklung innen
uniform vec3 uBase; uniform float uAerial; uniform mat4 uModel;
float poly(vec2 p,vec2 a,vec2 b,vec2 c,vec2 d){ vec2 v[4]=vec2[4](a,b,c,d); float m=1e3; for(int i=0;i<4;i++){ vec2 e=v[(i+1)&3]-v[i]; m=min(m,dot(p-v[i],normalize(vec2(-e.y,e.x)))); } return m; }
vec3 env(vec3 R){ vec3 g=uAmbDn.rgb; vec3 s=skyCol(normalize(vec3(R.x,max(R.y,.01),R.z))); if(uHaze.z>.01) s=mix(s,uAmbUp.rgb*1.2,smoothstep(.0,1.,uHaze.z)*.6); return mix(g,s,smoothstep(-.12,.10,R.y)); }
// Spiegelbild für Hochglanzlack: Himmel mit Wolken, Horizontdunst, Felder oder Vorfeld unter dem Flugzeug
vec3 envG(vec3 R,vec3 w){ vec3 hz=skyCol(normalize(vec3(R.x,.015,R.z))); if(R.y>0.){ vec3 s=skyCol(normalize(vec3(R.x,max(R.y,.01),R.z))); if(uHaze.z>.01){ float c=cloudCov(w.xz+R.xz/max(R.y,.07)*max(uCloudP.x-w.y,60.))*step(w.y,uCloudP.y); vec3 cl=uAmbUp.rgb*.95+uLightCol.rgb*(.16+.10*max(dot(R,uLight.xyz),0.)); s=mix(s,cl,c*.80*smoothstep(.0,.14,R.y)); } return s; }
  float h=max(w.y,2.), t=h/max(-R.y,.004); vec2 g=w.xz+R.xz*min(t,60000.); float n=textureLod(uNoise,g/1900.,1.).r,n2=textureLod(uNoise,g/430.,1.).r; vec3 a=mix(vec3(.050,.072,.026),vec3(.150,.120,.066),smoothstep(.42,.62,n*.6+n2*.4)); a=mix(a,mix(vec3(.070,.070,.074),vec3(.060,.082,.030),smoothstep(.10,.45,-R.y*-1.+.45)),uMisc.w); vec3 c=a*(uLightCol.rgb*max(uLight.y,0.)*mix(1.,.45,uMisc.w*smoothstep(.2,.9,-R.y))/PI+uAmbUp.rgb); return mix(hz,c,exp(-t*mix(1.,.0,0.)/9000.)*smoothstep(0.,.035,-R.y)); }
// ---- Echte Spiegelungen: Umgebung aus der laufend erneuerten Würfelkarte, das eigene Flugzeug per Strahl gegen vereinfachte Körper
uniform samplerCube uEnvC; uniform vec4 uEnvM; uniform vec3 uEnvP[6]; uniform vec4 uOLp[8]; uniform vec3 uOLc[8]; uniform vec4 uOLd[8]; uniform float uOLe[8]; // uEnvM: Modus (0 aus, 1 Umgebung, 2 mit Flugzeug), Bodenhöhe relativ, Kantenlänge
int cubeF(vec3 d){ vec3 a=abs(d); return a.x>=a.y&&a.x>=a.z?(d.x>0.?0:1):a.y>=a.z?(d.y>0.?2:3):(d.z>0.?4:5); }
vec3 envC(vec3 p,vec3 R,float lod){ vec3 d=R; if(R.y<-.0005){ float t=min(max(p.y-uEnvM.y,.05)/-R.y,4000.); vec3 h=p+R*t; int f=cubeF(h-uEnvP[cubeF(R)]); d=h-uEnvP[f]; } return textureLod(uEnvC,d,lod).rgb; }
const float FAR=1e6;
// schiefer Kegelstumpf längs z: Mitte und Radius laufen linear
float cone(vec3 o,vec3 d,float z0,float c0,float r0,float z1,float c1,float r1){ float kc=(c1-c0)/(z1-z0),kr=(r1-r0)/(z1-z0); vec2 a=vec2(o.x,o.y-c0-kc*(o.z-z0)),b=vec2(d.x,d.y-kc*d.z); float e=r0+kr*(o.z-z0),f=kr*d.z,A=dot(b,b)-f*f,B=dot(a,b)-e*f,C=dot(a,a)-e*e,D=B*B-A*C; if(D<0.||A<1e-6) return FAR; float t=(-B-sqrt(D))/A,z=o.z+d.z*t; return t>.03&&z>z0&&z<z1?t:FAR; }
float fusT(vec3 o,vec3 d){ return min(min(min(cone(o,d,-16.6,-.37,.25,-14.3,0.,1.48),cone(o,d,-14.3,0.,1.48,-11.4,.38,1.95)),cone(o,d,-11.4,.40,1.99,9.,.40,1.99)),min(cone(o,d,9.,.40,1.99,14.,.95,1.47),cone(o,d,14.,.95,1.47,20.8,1.84,.17))); }
vec3 paintF(vec3 p,out vec3 em){ em=vec3(0); vec3 a=vec3(.74,.75,.76); a=mix(a,vec3(.47,.50,.54),step(p.y,-.60)); float s=p.z-11.6+(p.y-.4)*1.25; if(s>-.75&&s<-.30) a=vec3(.80,.30,.02); if(s>0.) a=uBase;
  if(p.z>-11.35&&p.z<10.95){ vec2 q=abs(vec2((fract(p.z/.533)-.5)*.533,p.y-.80)); float w=step(q.x,.115)*step(q.y,.165); a=mix(a,vec3(.02,.025,.03),w); em=vec3(1.,.80,.52)*w*uNight*.05*step(.25,fract(sin(floor(p.z/.533)*12.98+sign(p.x))*4375.)); }
  if(p.y>1.05&&p.y<2.02&&p.z>-10.4&&p.z<-1.6) a=mix(a,uBase,textureLod(uReg,vec2(p.x<0.?(p.z+10.4)/8.8:(-1.6-p.z)/8.8,.5-(p.y-1.05)/.97*.5),1.).r); return a; }
// Eigenes Licht i am Punkt p (relativ zur Kamera): nur im Abstrahlkegel, Rumpf wirft Schatten
float ownI(int i,vec3 p,vec3 n,bool hull){ vec3 l=uOLp[i].xyz-p; float r2=dot(l,l); if(r2>900.) return 0.; float r=sqrt(r2); float k=smoothstep(uOLd[i].w,uOLe[i],dot(-l/r,uOLd[i].xyz)); if(k<=0.||dot(n,l)<=0.) return 0.; if(!hull){ mat3 M=transpose(mat3(uModel)); vec3 o=M*(p+n*.05-uModel[3].xyz); if(fusT(o,M*(l/r))<r-.05) return 0.; } return k*uOLp[i].w/(r2+.15); }
// p, d im Flugzeugsystem; liefert Farbe und Treffer
vec4 selfR(vec3 p,vec3 d,int m){ float T=FAR; vec3 n=vec3(0,1,0),a=vec3(.5),em=vec3(0); float s=abs(p.x)>2.3?sign(p.x):(d.x<0.?-1.:1.), side=abs(p.x);
  bool eng=(m==33||m==4||m==37)&&side>4.;
  if(m!=30){ float t=fusT(p,d); if(t<T){ T=t; vec3 h=p+d*t; float c=h.z<9.?mix(.40,0.,clamp((-11.4-h.z)/2.9,0.,1.)):.40+(h.z-9.)*.122; n=normalize(vec3(h.x,h.y-c,h.z>9.?.25:h.z<-13.?-.5:0.)); a=paintF(h,em); }
    vec3 iv=1./(d+vec3(1e-5)), c0=(vec3(-2.08,-1.88,-5.4)-p)*iv, c1=(vec3(2.08,-.8,4.9)-p)*iv, lo=min(c0,c1), hi=max(c0,c1); float tn=max(max(lo.x,lo.y),lo.z), tf=min(min(hi.x,hi.y),hi.z); if(tn<tf&&tn>.12&&tn<T){ T=tn; n=tn==lo.x?vec3(-sign(d.x),0,0):tn==lo.y?vec3(0,-sign(d.y),0):vec3(0,0,-sign(d.z)); a=vec3(.50,.53,.56); em=vec3(0); } }
  // Tragfläche und Höhenleitwerk
  for(int i=0;i<2;i++){ float k=i==0?.089:.105, y0=i==0?-1.296:1.25; float hv=p.y-y0-k*s*p.x, up=hv>0.?1.:-1.; y0+=up*(i==0?.14:.06); float dn=d.y-k*s*d.x, t=(y0+k*s*p.x-p.y)/dn; if(t<=.22||t>=T||dn*up>0.) continue; vec3 h=p+d*t; float x=h.x*s; if(i==0?(x<1.9||x>17.1):(x<.25||x>6.22)) continue; float q=(x-.3)/5.92; float le=i==0?-3.6+(x-1.98)*.522:mix(14.9,18.55,q), ch=i==0?(x<6.4?mix(6.07,3.84,(x-1.98)/4.42):mix(3.84,1.5,(x-6.4)/10.65)):mix(3.9,1.35,q); float u=(h.z-le)/ch; if(u<0.||u>1.) continue; T=t; n=vec3(-k*s*up,up,0.); a=vec3(.50,.53,.56); if(u<.12&&i==0&&x>2.5) a=vec3(.60,.62,.64); if(abs(u-.72)<.012) a*=.55; em=vec3(0); }
  // Triebwerk mit Träger
  if(!eng){ vec3 o=p-vec3(5.75*s,-1.72,0.); if(dot(cross(o,d),cross(o,d))<14.){ float t=min(min(cone(o,d,-5.68,0.,1.02,-4.9,0.,1.19),cone(o,d,-4.9,0.,1.19,-3.6,0.,1.21)),cone(o,d,-3.6,0.,1.21,-2.58,0.,1.0)), t2=cone(o,d,-2.6,0.,.62,-1.25,0.,.42); if(t<T){ T=t; vec3 h=o+d*t; n=normalize(vec3(h.xy,h.z>-3.6?.25:h.z<-4.9?-.25:0.)); a=h.z<-5.48?vec3(.62):uBase; if(abs(h.z+5.02)<.05) a=vec3(.80,.30,.02); if(abs(h.z+3.74)<.02) a*=.4; em=vec3(0); } if(t2<T){ T=t2; n=normalize(vec3((o+d*t2).xy,.15)); a=vec3(.30); em=vec3(0); } }
    float t=(5.75*s-p.x)/d.x; vec3 h=p+d*t; if(t>.2&&t<T&&h.z>-4.8&&h.z<1.4&&h.y>-1.05&&h.y<-.55-max(0.,-1.6-h.z)*.0){ T=t; n=vec3(-sign(d.x),0,0); a=vec3(.50,.53,.56); em=vec3(0); } }
  // Seitenleitwerk
  if(m!=35){ float t=-p.x/d.x; vec3 h=p+d*t; float k=(h.y-2.1)/6.2; if(t>.05&&t<T&&k>-.02&&k<1.){ float u=(h.z-mix(11.9,17.35,k))/mix(5.9,1.95,k); if(u>0.&&u<1.){ T=t; n=vec3(-sign(d.x),0,0); a=uBase; float r=length(h.zy-vec2(10.4,-2.6)); if(r>8.6&&r<9.15) a=vec3(.80,.30,.02); if(r>9.4&&r<9.6) a=vec3(.74,.75,.76); em=vec3(0); } } }
  // Sharklet
  if(m!=32){ float t=(17.78*s-p.x)/d.x; vec3 h=p+d*t; float k=pow(clamp((h.y-.22)/2.45,0.,1.),.8); float u=(h.z-4.29-k*k*1.15-k*.75)/mix(1.5,.52,k); if(t>.3&&t<T&&h.y>.3&&h.y<2.67&&u>0.&&u<1.){ T=t; n=vec3(-sign(d.x),0,0); a=h.y>1.9?vec3(.80,.30,.02):uBase; em=vec3(0); } }
  if(T>=FAR*.5) return vec4(0); vec3 hw=(uModel*vec4(p+d*T,1.)).xyz, nw=mat3(uModel)*n; if(dot(n,d)>0.) nw=-nw; vec4 q=uShA*vec4(hw+nw*.12,1.); vec3 c=q.xyz*.5+.5; float sh=any(greaterThan(abs(c.xy-.5),vec2(.5)))?1.:textureLod(uShTexA,vec3(c.xy,min(c.z,.9999)-.0012),0.);
  vec3 L=uLightCol.rgb*max(dot(nw,uLight.xyz),0.)*sh*uAcP.y/PI+amb(nw); for(int i=0;i<8;i++) if(uOLp[i].w>0.)L+=uOLc[i]*ownI(i,hw,nw,false)*max(dot(nw,normalize(uOLp[i].xyz-hw)),0.); return vec4(a*L+amb(nw)*.05+em,1.); }
vec3 mirror(vec3 N,vec3 vd,float lod,int m){ vec3 R=reflect(vd,N); vec3 w=fwidth(R); float l=max(lod,log2(max(max(w.x,max(w.y,w.z))*uEnvM.z*.5,1.))); vec3 c=envC(vRel,R,min(l,6.)); if(uEnvM.x>1.5){ mat3 M=transpose(mat3(uModel)); vec3 o0=vL+M*N*.02,d0=M*R,ox=dFdx(vL),oy=dFdy(vL),dx=dFdx(d0),dy=dFdy(d0); int n=int(uEnvM.w); vec4 s=vec4(0); for(int i=0;i<n;i++){ vec2 j=n==1?vec2(0):vec2(i==0?-.375:i==1?.125:i==2?.375:-.125,i==0?-.125:i==1?-.375:i==2?.125:.375); vec4 q=selfR(o0+ox*j.x+oy*j.y,normalize(d0+dx*j.x+dy*j.y),m); q.rgb=min(q.rgb,vec3(60.)); s+=vec4(q.rgb*q.a,q.a); } s/=float(n); c=c*(1.-s.a)+s.rgb; } return c; }
// Streiflicht der eigenen Positionslichter, Drehfeuer und Blitze
void ownL(vec3 N,vec3 V,float ro,float gl,bool hull,inout vec3 dif,inout vec3 sp){ for(int i=0;i<8;i++){ if(uOLp[i].w<=0.) continue; float I=ownI(i,vRel,N,hull); if(I<=0.) continue; vec3 L=normalize(uOLp[i].xyz-vRel); vec3 c=uOLc[i]*I; dif+=c*max(dot(N,L),0.); sp+=c*ggx(N,V,L,ro)*gl; } }
void main(){ vec3 N=normalize(vN); vec3 vd=normalize(vRel); vec3 fn=mat3(uModel)*cross(dFdx(vL),dFdy(vL)); /* im Flugzeugsystem gerechnet, dort sind die Zahlen klein und genau */ if(dot(fn,vd)>0.) fn=-fn; if(dot(N,fn)<0.) N=-N; int m=int(vM+.5); vec3 a=vec3(.6); float ro=.4,me=0.; vec3 em=vec3(0); float al=1.; bool in0=uAcP.x>.5; float coat=0.;
  vec3 white=vec3(.74,.75,.76), red=uBase, dark=vec3(.03,.045,.09);
  if(m==0){ if(in0&&vL.z>-1.03&&vL.z<2.3) discard; vec3 n0=normalize(transpose(mat3(uModel))*N); a=white; ro=.32; coat=1.; float sw=.10+.055*max(vL.z-.2,0.)-.02*vL.z; float y=vL.y; float st=smoothstep(.004,-.004,abs(y-sw+.02)-.075); float s2=smoothstep(.004,-.004,abs(y-sw+.135)-.018); a=mix(a,red,st); a=mix(a,dark,s2); if(y<-.36&&vL.z<3.) a=mix(a,red,smoothstep(-.36,-.37,y)); 
    if(vL.z>1.45&&vL.z<2.65&&abs(n0.x)>.3){ vec2 q=vec2(n0.x<0.?(vL.z-1.45)/1.2:(2.65-vL.z)/1.2,1.-(y+.225)/.19); if(q.y>0.&&q.y<1.) a=mix(a,dark,texture(uReg,vec2(q.x,q.y)).r); }
    float wd=-1.; float zz=vL.z; if(abs(n0.x)>.35){ wd=max(wd,poly(vec2(zz,y),vec2(-.80,.40),vec2(.36,.40),vec2(.36,.84),vec2(-.42,.84))); wd=max(wd,poly(vec2(zz,y),vec2(.46,.40),vec2(1.30,.42),vec2(1.12,.82),vec2(.46,.84))); }
    if(zz<-.30&&y>.40&&(n0.z<-.25||n0.y>.35)&&abs(n0.x)<.93) wd=max(wd,min(min(.50-abs(vL.x),y-.415),min(.90-y,(abs(vL.x)-.012))));
    if(zz>1.22&&zz<2.25&&n0.y>.25) wd=max(wd,min(min(.40-abs(vL.x)-.06*(zz-1.2),zz-1.30),2.12-zz)); float g=smoothstep(-.004,.004,wd-.015); float fr=smoothstep(-.004,.004,wd+.012); a=mix(a,vec3(.12),fr*.8); if(g>.0){ a=mix(a,vec3(.012,.015,.018),g); ro=mix(ro,.06,g); coat=mix(coat,2.,g); }
    if(vL.z<-1.02&&vL.z>-1.03) a*=.5; if(abs(fract(vL.z*1.1)-.5)<.004&&vL.z>1.4) a*=.75; if(vL.z<-2.02&&abs(abs(vL.x)-.24)<.12&&abs(y-.0)<.075) a=vec3(.01); }
  else if(m==1){ a=white; ro=.32; coat=1.; float x=abs(vL.x); if(x>4.55&&x<4.95) a=red; if(x>4.97&&x<5.02) a=dark; float rb=abs(fract(x*1.9)-.5); a*=1.-.10*smoothstep(.012,.004,rb)*step(.9,vL.y)*step(1.,x); }
  else if(m==2){ a=red; coat=1.; ro=.32; } else if(m==3){ a=vec3(.035); ro=.55; } else if(m==4){ a=vec3(.62); ro=.32; me=1.; } else if(m==5){ a=vec3(.018); ro=.9; }
  else if(m==6){ float F=.04+.5*pow(1.-abs(dot(N,vd)),4.); o=vec4(env(reflect(vd,N))*F,in0?F+.05:1.); return; }
  else if(m==7){ a=vec3(.33,.32,.30); ro=.85; } else if(m==8){ vec3 t=texture(uPanel,vUV).rgb; t=t*t; a=t*.85; ro=.5; em=t*uAcP.z; } else if(m==9){ a=vec3(.022,.022,.024)*(.8+.4*texture(uNoise,vL.xz*3.).r); ro=.95; } else if(m==10){ a=vec3(.10,.11,.14); ro=.9; }
  else if(m==11){ a=vec3(.03); ro=.45; if(vUV.x>.88) a=vec3(.75,.55,.05); } else if(m==12){ a=vec3(.4,.02,.02); em=vec3(3.,.1,.05)*uNight; } else if(m==13){ a=vec3(.02,.35,.05); em=vec3(.1,2.6,.5)*uNight; } else if(m==14){ a=vec3(.7); em=vec3(1.)*uNight*.4; }
  else if(m==15){ a=vec3(.60,.60,.58)*(.85+.3*texture(uNoise,vL.xy*.2+vL.z*.13).r); ro=.85; } else if(m==16){ a=fract(vUV.x*2.5)<.5?vec3(.75,.16,.02):vec3(.7); ro=.9; } else if(m==17){ a=vec3(.03,.045,.05); ro=.08; coat=2.; em=vec3(.7,.85,.6)*uNight*.03; } else if(m==18){ a=vec3(.42,.03,.02); ro=.4; } else if(m==19){ a=vec3(.13,.13,.135); ro=.6; }
  else if(m==21){ vec3 t=texture(uPanel,mix(vec2(.002,.885),vec2(.148,.995),vUV)).rgb; t=t*t; a=t*.85; em=t*uAcP.z; ro=.5; }
  else if(m==22){ vec3 t=texture(uPanel,vUV).rgb; t=t*t; float F=.03+.4*pow(1.-abs(dot(N,vd)),5.); o=vec4(t*uAcP.z*mix(3.2,1.35,uNight)+uAmbUp.rgb*.035*F*8.*.4,1.); return; }
  else if(m==30){ if(in0&&vL.z<-12.4) discard; vec3 n0=normalize(transpose(mat3(uModel))*N); a=white; ro=.30; coat=1.; float y=vL.y,z=vL.z; float aa=.004+length(fwidth(vL))*.5; float side=n0.x<0.?-1.:1.;
    a=mix(a,vec3(.47,.50,.54),smoothstep(-.60+aa,-.60-aa,y)); float s=z-11.6+(y-.4)*1.25; a=mix(a,vec3(.80,.30,.02),smoothstep(-aa,aa,s+.75)*smoothstep(aa,-aa,s+.30)); a=mix(a,red,smoothstep(-aa,aa,s));
    if(abs(n0.x)>.35){ if(z>-11.35&&z<10.95){ vec2 q=abs(vec2((fract(z/.533)-.5)*.533,y-.80))-vec2(.115,.165)+.08; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-.08; float w=smoothstep(aa,-aa,d); float bl=min(1.,.18/(aa*2.+.0)); w=mix(.30*smoothstep(.2,.1,abs(y-.80)),w,smoothstep(.0,.6,bl)); a=mix(a,vec3(.02,.025,.03),w); ro=mix(ro,.1,w); em+=vec3(1.,.80,.52)*w*uNight*.05*step(.25,fract(sin(floor(z/.533)*12.98+side)*4375.)); a*=1.-.25*smoothstep(aa,-aa,abs(d-.035)-.006); }
      for(int k=0;k<2;k++){ vec2 q=abs(vec2(z-(k==0?-12.25:12.1),y-.62))-vec2(.41,.93)+.12; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-.12; a*=1.-.55*smoothstep(aa,-aa,abs(d)-.010); vec2 w=abs(vec2(z-(k==0?-12.25:12.1),y-1.0)); a=mix(a,vec3(.03),smoothstep(aa,-aa,max(w.x-.09,w.y-.13))); }
      if(y>1.05&&y<2.02&&z>-10.4&&z<-1.6){ vec2 q=vec2(side<0.?(z+10.4)/8.8:(-1.6-z)/8.8,1.-(y-1.05)/.97); a=mix(a,uBase,texture(uReg,vec2(q.x,q.y*.5)).r); }
      if(y>1.12&&y<1.60&&z>6.9&&z<9.0){ vec2 q=vec2(side<0.?(z-6.9)/2.1:(9.0-z)/2.1,1.-(y-1.12)/.48); a=mix(a,uBase,texture(uReg,vec2(q.x*.5,.5+q.y*.5)).r); } }
    if(z<-12.9){ float az=atan(abs(vL.x),-(z+12.6)); float lo=1.03+.02*az,hiY=1.70-.10*max(az-.8,0.); float dy=min(y-lo,hiY-y); float d=-1.; d=max(d,min(az-.035,.52-az)*2.1); d=max(d,min(az-.56,.93-az)*1.9); d=max(d,min(az-.97,1.22-(y-1.03)*.18-az)*1.7); d=min(d,dy); float g=smoothstep(-aa,aa,d-.02); a=mix(a,vec3(.10),smoothstep(-aa,aa,d+.03)); a=mix(a,vec3(.012,.016,.02),g); ro=mix(ro,.05,g); coat=mix(1.,2.4,g); }
    if(min(abs(z+8.2),min(abs(z+4.),min(abs(z-4.6),abs(z-8.9))))<.006+aa*.2) a*=.88; if(z<-15.75) a*=.97; }
  else if(m==31){ a=vec3(.50,.53,.56); ro=.42; coat=.6; float aa=length(fwidth(vL)); a*=1.-.10*smoothstep(.012+aa*.5,.004,abs(fract(vL.x*.42)-.5)*2.38)*step(2.2,abs(vL.x)); } else if(m==32){ a=uBase; ro=.3; coat=1.; if(vL.y>1.9) a=vec3(.80,.30,.02); }
  else if(m==33){ a=uBase; ro=.26; coat=1.2; if(abs(vL.z+3.74)<.012) a*=.4; if(abs(vL.z+5.02)<.05) a=vec3(.80,.30,.02); } else if(m==34){ a=vec3(.60,.62,.64); ro=.34; me=.6; }
  else if(m==35){ a=red; ro=.3; coat=1.; float d=length(vL.zy-vec2(10.4,-2.6)); if(d>8.6&&d<9.15) a=vec3(.80,.30,.02); if(d>9.4&&d<9.6) a=white; } else if(m==36){ a=vec3(.44,.47,.50); ro=.5; }
  else if(m==37){ a=vec3(.13); ro=.5; me=.4; } else if(m==38){ a=vec3(.16,.165,.18); ro=.3; me=.7; } else if(m==39){ a=vec3(.05); ro=.35; float r=length(vUV); float g=fract(atan(vUV.y,vUV.x)/6.2832-r*3.2); if(g<.22&&r>.02) a=vec3(.75); }
  else if(m==40){ a=vec3(.158,.222,.268)*(.93+.14*texture(uNoise,vL.xy*3.+vL.z).r); ro=.46; } else if(m==41){ a=vec3(.40,.41,.40); ro=.6; }
  else if(m==42){ vec3 t=texture(uArt,vUV).rgb; a=pow(t,vec3(2.2)); ro=.5; float k=smoothstep(.455,.74,min(t.r,min(t.g,t.b))); em=mix(vec3(1.,.80,.56),t,.45)*k*uCk.x; }
  else if(m==43){ vec3 t=texture(uPanel,vUV).rgb; t=t*t; o=vec4(t*uAcP.z*mix(3.4,1.1,uNight)+uAmbUp.rgb*.004,1.); return; }
  else if(m==44){ a=vec3(.040,.044,.050)*(.8+.4*texture(uNoise,vL.xz*9.+vL.y*7.).r); ro=.62; } else if(m==45){ a=vec3(.60,.61,.59); ro=.34; em=vec3(1.,.85,.65)*uCk.x*.10; } else if(m==46){ a=vec3(.25,.33,.39)*(.95+.1*texture(uNoise,vL.xz*5.).r); ro=.38; }
  else if(m==47){ float w=texture(uNoise,vec2(vL.x+vL.z*.7,vL.y-vL.z*.4)*14.).g; a=vec3(.026,.042,.078)*(.65+.7*w); ro=.95; } else if(m==48){ vec2 q=vec2(vL.x+vL.z*.6,vL.y+vL.z*.5); float w=texture(uNoise,q*7.).g; vec2 b=texture(uNoise,q*5.).ba-.5; N=normalize(N+vec3(b.x,b.y,-b.x)*1.6); a=vec3(.26,.25,.235)*(.45+.85*w); ro=1.; }
  else if(m==49){ a=vec3(.055,.060,.070)*(.5+texture(uNoise,vL.xz*6.).g); ro=1.; } else if(m==50){ a=vec3(.33,.345,.34)*(.94+.12*texture(uNoise,vL.zy*6.+vL.x*5.).r); ro=.72; }
  else if(m==51){ float w=texture(uNoise,vec2(vL.x+vL.z*.6,vL.y-vL.z*.5)*16.).g; a=vec3(.22,.20,.175)*(.60+.75*w); ro=.96; } else if(m==52){ a=vec3(.075,.078,.084)*(.85+.3*texture(uNoise,vL.xy*11.+vL.z*5.).r); ro=.58; }
  else if(m==20){ // Propellerscheibe
    float r=length(vUV); if(r>1.) discard; float an=atan(vUV.y,vUV.x); float s=uBase.x, bl=uBase.y; float k=clamp(.5+.5*cos(2.*(an-uBase.z)),1e-4,1.); float f=mix(pow(k,60.),mix(pow(k,6.),.45,.55),bl); float edge=smoothstep(1.,.985,r)*smoothstep(.10,.16,r); al=f*edge*.20*s; vec3 c=mix(vec3(.05),vec3(.55,.42,.06),smoothstep(.90,.91,r)); c*=(uLightCol.rgb*.12*uAcP.y+uAmbUp.rgb*.7); o=vec4(c*al,al); return; }
  float ch=abs(uAcP.x)<.25?1.-uAcP.w:0.; if(ch>.001){ vec3 ln=transpose(mat3(uModel))*vN; if(m==0||m==30){ vec2 rd=vL.xy-vec2(0.,m==30?.4+max(vL.z-10.,0.)*.13:.0); vec3 ow=dot(ln.xy,rd)<0.?-vN:vN; if(dot(ow,vd)>0.){ float rib=step(.86,fract(vL.z*(m==30?1.9:3.4))); a=mix(vec3(.13,.14,.12),vec3(.24,.25,.20),rib)*(.6+.7*texture(uNoise,vL.zy*.31).r); coat=0.; ro=.8; me=0.; em=vec3(0); } }
    float nz=texture(uNoise,vL.xz*.11+vL.y*.07).r*.6+texture(uNoise,vL.zy*.43).r*.4; float bu=smoothstep(.12,.62,ch*1.35-nz*.62); a=mix(a,vec3(.014,.013,.012),bu); em*=0.; coat*=1.-bu; me*=1.-bu; ro=mix(ro,.92,bu); a*=1.-.35*smoothstep(.52,.68,nz); }
  float sh=uAcP.y; if(uAcP.x>-.5) sh*=shA(vRel+N*.012,in0?.0009:.0014); else sh*=shS(vRel+N*.3)*cloudShadow(vRel+uCam.xyz)*texture(uTSh,(vRel.xz+uCam.xz+HALF)/SIZE).r; bool jet=uAcP.x>1.5; bool cab=jet? vL.z<-12.5&&m!=30 : in0&&m!=0&&m!=1&&m!=2&&vL.z>-1.0&&abs(vL.x)<.62; float ai=cab?uAcP.w:1.; if(cab){ ai*=mix(.55,1.35,smoothstep(-.35,.45,jet?(vL.y-.85)*.8:vL.y)); if(m==8||m==21) ai=1.15; if(jet){ if(vL.z<-14.76&&vL.y<.93) ai*=mix(.42,1.,smoothstep(.925,.80,vL.y)); ai*=mix(.6,1.,smoothstep(.0,.55,vL.y)); if(vL.y>1.72) ai*=1.25; } }
  vec3 V=-vd; float nl=max(dot(N,uLight.xyz),0.); vec3 F0=mix(vec3(.04),a,me); vec3 AM=amb(N); if(cab) AM=mix(vec3(dot(AM,vec3(.3,.55,.15))),AM,.30)*vec3(1.03,1.,.96)*(jet?3.0:2.1)*mix(.50,1.30,dot(N,mat3(uModel)*vec3(0.,.42,-.907))*.5+.5); vec3 dif=a*(1.-me)*(uLightCol.rgb*nl*sh/PI+AM*ai); vec3 sp=uLightCol.rgb*sh*ggx(N,V,uLight.xyz,ro)*F0*2.; float fr=pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(vd,N); bool cu=uEnvM.x>.5&&!in0; bool gloss=m==30||m==32||m==33||m==35; vec3 er=cu&&!gloss?mirror(N,vd,m==4?.5:coat>.5?1.5:3.,m):env(R); if(me>.5&&!cu) er=mix(er,amb(R),.35); vec3 re=er*(F0+(1.-F0)*fr*(1.-ro))*(1.-ro)*(cab?.15*ai:1.); if(coat>.5){ sp+=uLightCol.rgb*sh*ggx(N,V,uLight.xyz,.10)*.05*coat; re=er*(.04+.55*fr)*coat*.8; if(gloss){ vec2 wv=texture(uNoise,vec2(vL.z*.21+vL.x*.07,vL.y*.33+vL.x*.11)).ba-.5; vec3 GN=normalize(N+vec3(wv.x,wv.y,-wv.x)*.030); float f2=pow(1.-max(dot(GN,V),0.),4.2), wh=smoothstep(.25,.65,dot(a,vec3(.33))); re=(cu?mirror(GN,vd,0.,m):envG(reflect(vd,GN),vRel+uCam.xyz))*(mix(.075,.21,wh)+(1.-mix(.075,.21,wh))*f2)*min(coat,1.6)*1.12*(cu?1.:mix(1.,.55,smoothstep(.0,-.8,GN.y)*uMisc.w)); dif*=(1.-.60*f2)*mix(.95,.74,wh); sp=uLightCol.rgb*sh*(ggx(GN,V,uLight.xyz,.085)*.085+ggx(GN,V,uLight.xyz,.21)*mix(.055,.120,wh))*coat; } }
  if(cu){ vec3 od=vec3(0),os=vec3(0); ownL(N,V,gloss?.12:max(ro,.2),gloss?.10:.05,m==30,od,os); dif+=a*od*(1.-me); sp+=os; }
  if(cab) em+=a*(uCk.z*vec3(1.,.93,.82)*mix(.55,1.,N.y*.5+.5)+uCk.y*vec3(1.,.90,.74)*(jet?smoothstep(-14.2,-14.7,vL.z)*smoothstep(1.02,.90,vL.y):1.));
  vec3 c=dif+sp+re+em; if(uAcP.x<-.5||ch>.001) c+=a*landing(vRel,N); if(uAerial>.5) c=aerial(c,vRel); o=vec4(min(c,vec3(60.))*al,al); }`;

// ---------------------------------------------------------------- Crash: Partikel und Splitter
const VS_PAR = GL_HEAD + GL_FRAME + `layout(location=0) in vec4 aA; layout(location=1) in vec4 aB; layout(location=2) in vec4 aC; uniform vec3 uR,uU; out vec2 vUV; out vec3 vRel; flat out vec4 vB,vC; out float vZ; flat out float vS;
void main(){ vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; vec3 p=aA.xyz; vS=aA.w; if(aC.z>.5&&aC.z<1.5){ vec3 v=aB.xyz; float l=length(v)+.01; vec3 d=v/l; vec3 s=normalize(cross(d,normalize(p+1e-4))+1e-5); float w=max(aA.w,length(p)*.0011*min(1.,2.05/length(vec3(uVP[0][1],uVP[1][1],uVP[2][1])))); /* Mindestbreite folgt der Brennweite */ p+=d*c.x*(w+l*.018)+s*c.y*w; } else p+=(uR*c.x+uU*c.y)*aA.w; vUV=c; vB=aB; vC=aC; vRel=p; vec3 r=p; r.y-=dot(r.xz,r.xz)/12742e3; gl_Position=uVP*vec4(r,1.); vZ=gl_Position.w; }`;
const FS_PAR = GL_HEAD + GL_FRAME + GL_ATMO + GL_LIT + `in vec2 vUV; in vec3 vRel; flat in vec4 vB,vC; in float vZ; flat in float vS; layout(location=0) out vec4 o; uniform sampler2D uDepth; uniform sampler3D uN3; uniform vec3 uR,uU; uniform float uSunV;
float lz(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }
vec3 fire(float h){ return mix(mix(vec3(1.,.13,.012),vec3(1.,.42,.07),smoothstep(.25,.7,h)),vec3(1.,.82,.45),smoothstep(.75,1.35,h)); }
void main(){ float sd=lz(textureLod(uDepth,gl_FragCoord.xy/uRes.xy,0.).r); float ex=max(uLightCol.w,.01); if(vC.z>.5&&vC.z<1.5){ if(vZ>sd+.3) discard; float k=exp(-vUV.y*vUV.y*4.)*(1.-abs(vUV.x)*.8)*(1.-vUV.y*vUV.y)*smoothstep(1.,.8,abs(vUV.x)); o=vec4(fire(vC.x*.7)*k*vB.w*6./ex,0.); return; }
  float r=length(vUV); if(r>=1.) discard; float cs=cos(vB.x),sn=sin(vB.x); vec2 q=mat2(cs,sn,-sn,cs)*vUV; vec3 np=vec3(q*.17+vB.y,vB.y*1.7+vB.z*.035); float n=textureLod(uN3,np,0.).r,n2=textureLod(uN3,np*2.7+.3,0.).g; bool sp=vC.z>1.5; float d=smoothstep(.02,sp?.8:.50,(1.-r)*1.45-(1.-(n*.62+n2*.38))*(sp?1.15:.95)); float soft=clamp((sd-vZ)/(vS*.40)+.12,0.,1.)*smoothstep(vS*.55+.4,vS*1.7+2.5,vZ); float al=vB.w*d*soft; if(al<.004) discard;
  vec3 F=-normalize(vRel); vec3 N=normalize(uR*(vUV.x+(n2-.5)*1.1)+uU*(vUV.y+(n-.5)*1.1)+F*(sqrt(max(1.-r*r,0.))+.25)); vec3 tint=mix(vec3(1.),vec3(1.08,.84,.60),vC.w); float wr=clamp(dot(N,uLight.xyz)*.55+.45,0.,1.); float tr=pow(max(dot(-F,uLight.xyz),0.),6.)*(1.-d)*.8; vec3 c=vC.y*tint*(uLightCol.rgb*uSunV*(wr*(.45+.55*n)+tr)/PI*1.35+amb(N)*(.55+.45*n)); c+=(vC.y+.03)*fireL(vRel,N)*1.4;
  float h=vC.x*(-.10+1.25*n*(.55+.45*d)+.38*n2); float f=smoothstep(.16,.60,h); c=c*(1.-f)+fire(h*.92)*f*(.55+2.6*h*h)/ex; o=vec4(aerial(c,vRel)*al,al); }`;
const VS_SHD = GL_HEAD + GL_FRAME + `layout(location=0) in vec3 aP; layout(location=1) in vec4 aA; layout(location=2) in vec4 aQ; layout(location=3) in vec3 aS; uniform int uPass; out vec3 vRel,vN; flat out float vC;
vec3 qr(vec4 q,vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
void main(){ vec3 p=aP; p.x*=1.+.5*sin(aA.w*31.)*aP.z; vec3 n=normalize(aP*vec3(.3,2.,.3)); vec3 w=qr(aQ,p*aS)+aA.xyz-uCam.xyz; vRel=w; vN=qr(aQ,n); vC=aA.w; gl_Position=uPass==1?uShA*vec4(w,1.):uVP*vec4(w,1.); }`;
const FS_SHD = GL_HEAD + GL_FRAME + GL_ATMO + GL_LIT + `in vec3 vRel,vN; flat in float vC; layout(location=0) out vec4 o; uniform vec3 uBase; uniform float uSunV;
void main(){ vec3 fn=normalize(cross(dFdx(vRel),dFdy(vRel))); vec3 vd=normalize(vRel); if(dot(fn,vd)>0.) fn=-fn; vec3 N=fn; float k=fract(vC*17.3); vec3 a=vC<.42?vec3(.62):vC<.62?vec3(.30,.31,.32):vC<.78?uBase:vec3(.05); a*=.35+.65*k; float sh=uSunV*shA(vRel+N*.05,.002); vec3 c=a*(uLightCol.rgb*max(dot(N,uLight.xyz),0.)*sh/PI+amb(N))+uLightCol.rgb*sh*ggx(N,-vd,uLight.xyz,.4)*.06+a*fireL(vRel,N); o=vec4(aerial(c,vRel),1.); }`;
