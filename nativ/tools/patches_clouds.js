// Clouds with a shape of their own (core/cloudmap.cpp): a map of their bases and tops, made from the big to the small, instead of a threshold in a noise. Without it (uSm.w = 0) every formula is the one of before.
// The map lies in the texture of the sky, like the weather map, because many shaders are at the limit of 16: on the right 2048 x 2048 points for the low clouds, on the left above the weather 1024 x 1024 for the ones above them. Both cover 128 km around the camera and travel with the wind.
// Each point: top and base in metres above the sea, kind (0: heaps, 1: a sheet), how much it stands out above its surroundings (0 to 1). Top below base: no cloud; the values go on smoothly there, so the edge lies between the points.
// uSm: corner of the map, 1 / its size, 1: on, 2: on and there are upper clouds.
module.exports = (R, programs) => {
  const S = R['shaders.js'], P = (a, b) => S.push([a, b]);
  P('uLLA,uLLB,uWm; };', 'uLLA,uLLB,uWm,uSm; };');
  P('mix(.5/256.,1.-.5/256.,az/PI), v/384.); }', 'mix(.5,255.5,az/PI),v)/ATL; }');
  P('vec2 skyUV(vec3 d){', '#ifndef SHON\n#define SHON (uSm.w>.5)\n#endif\nconst vec2 ATL=vec2(3072.,2048.);\nvec2 skyUV(vec3 d){');
  P('.5/128.,1.-.5/128.)*vec2(.5,1./3.)+vec2(0.,1./3.); }', '.5/128.,1.-.5/128.)*vec2(128.)/ATL+vec2(0.,128.)/ATL; }');
  P('wxUV(p)+vec2(.5,0.),0.); }', `wxUV(p)+vec2(128.,0.)/ATL,0.); }
vec4 shE(vec4 s,vec2 u){ u=abs(u-.5); s.x-=4e5*max(max(u.x,u.y)-.485,0.); return s; } // no clouds beyond the edge
vec4 shL(vec2 p){ vec2 u=(p-uSm.xy)*uSm.z; return shE(textureLod(uSky,(clamp(u*2048.,.5,2047.5)+vec2(1024.,0.))/ATL,0.),u); }
vec4 shM(vec2 p){ vec2 u=(p-uSm.xy)*uSm.z; return shE(textureLod(uSky,(clamp(u*1024.,.5,1023.5)+vec2(0.,1024.))/ATL,0.),u); }
float shC(vec4 s){ return smoothstep(30.,280.,s.x-s.y); }`);
  P('float cloudCov(vec2 p){ return', 'float cloudCov(vec2 p){ if(SHON) return max(shC(shL(p)),uSm.w>1.5?.8*shC(shM(p)):0.); return');
  // shadow: the clouds on the way to the sun, looked at at two heights
  P('float cloudShadow(vec3 w){', `float cSh(vec4 b,vec3 w,bool m){ vec2 l=uLight.xz/max(uLight.y,.1); float s=0.; for(int k=0;k<2;k++){ float y=b.y+(k==0?140.:max(b.x-b.y,0.)*.55+200.); if(y<w.y) continue; vec2 p=w.xz+l*(y-w.y); vec4 c=m?shM(p):shL(p); s=max(s,smoothstep(0.,1.,(c.x-max(y-90.,c.y))/190.)); } return s; }
float cloudShadow(vec3 w){ if(SHON){ float s=1.-.92*cSh(shL(w.xz),w,false); if(uSm.w>1.5) s*=1.-.80*cSh(shM(w.xz),w,true); return s; }`);
  // density: how deep a place lies below the top and above the base, less what the noise eats away. 250 m are 1
  P('float densR(vec3 p,float alt,bool fine,vec3 pf){', `float shD(vec4 s,float alt){ return min(s.x-alt,(alt-s.y)*1.5); }
float densN(vec3 p,float alt,bool fine,vec3 pf){ vec4 s=shL(p.xz); bool up=uSm.w>1.5; float m=shD(s,alt); vec4 b; if(up){ b=shM(p.xz); m=max(m,shD(b,alt)); } if(m<-520.) return 0.; // far from everything
vec3 q=p-vec3(uCloudP.z,0,uCloudP.w); vec4 n=textureLod(uN3,q/1510.,0.); // the map knows only one top for each place: the noise moves the places to and fro, differently at each height, so heaps are no balls and their sides have bulges
vec2 g=p.xz+vec2(n.z-.55,n.x-.45)*mix(420.,620.,s.z); vec4 w=vec4(.55); if(fine){ w=textureLod(uN3,q.zyx/590.+.3,0.); g+=vec2(w.z-.55,w.x-.45)*150.; }
s=shL(g); m=shD(s,alt); if(up){ b=shM(g); float k=shD(b,alt); if(k>m){ m=k; s=b; } } if(m<=0.) return 0.;
float k=mix(1.,.5,s.z)*smoothstep(-80.,240.,alt-s.y); m-=(1.-n.y)*120.*k+(1.-w.y)*90.*(k*.8+.2); float u=smoothstep(0.,clamp((s.x-s.y-1900.)*.4,30.,1300.),alt-s.y), cap=mix(1.,.03+.24*u*u,s.z); /* the underside of a thick sheet has no edge, it gets denser over a long way */ if(m<=0.||!fine) return min(max(m,0.)/250.,cap);
m-=(1.-textureLod(uN3,(pf-vec3(uCloudP.z,0,uCloudP.w))/190.+vec3(0.,-uTime*.004,0.),0.).g)*42.*(k*.7+.3); return min(max(m,0.)/250.,cap); }
float densR(vec3 p,float alt,bool fine,vec3 pf){ if(SHON) return densN(p,alt,fine,pf);`);
  P('vec4 layer(vec2 p,float alt,out float mid){ mid=0.;', 'vec4 layer(vec2 p,float alt,out float mid){ mid=0.; if(SHON){ vec4 m=shL(p); float dk=uWm.z>0.?.45*wxLow(p).w:.45*uWx.w+.25*uWx.x; if(uSm.w>1.5&&alt>m.x+40.){ m=shM(p); dk=0.; } return vec4(m.y,max(m.x,m.y+100.),mix(.5,1.,m.z*smoothstep(500.,1100.,m.x-m.y)),dk); }');
  // light of the sky: little of it gets into the creases between two heaps and deep below the top
  P('vec3 Li=E*(exp(-od)*p0+.55*exp(-od*.33)*p1+.42*exp(-od*.09)*p2*1.7)*3.1*(1.-.45*exp(-de*7.)); Li+=oc*', 'float crs=1.; if(SHON){ vec4 m=shL(p.xz); if(uSm.w>1.5&&alt>m.x+40.) m=shM(p.xz); float dp=max(m.x-alt,0.); crs=m.w; hh=min(hh,mix(.30,1.,m.w)*mix(exp(-dp/420.),exp(-dp/1500.),m.z)+.10); } vec3 Li=E*(exp(-od)*p0+.55*exp(-od*.33)*p1+.42*exp(-od*.09)*p2*1.7)*3.1*(1.-.45*exp(-de*7.)); if(SHON) Li*=mix(1.,mix(.52,1.,smoothstep(-40.,430.,alt-Y.x)),smoothstep(250.,900.,Y.y-Y.x)*(1.-.5*Y.w))*mix(mix(.50,.80,Y.z*Y.z),mix(.88,1.,Y.z*Y.z),smoothstep(.15,.80,crs)); Li+=oc*');

  // ---- the generator. Places are in the pattern, which travels with the wind: place over the ground less the way of the wind
  const GEN = `in vec2 vUV; layout(location=0) out vec4 o; uniform sampler2D uT,uB,uNoise,uHgt; uniform vec4 uA,uO,uP; // uA: corner, size, edge of a cell of the weather; uO: way of the wind, its direction; uP: corner of the weather, 1 / its size, 1: over the invented world
uniform float uMd;
float nz(vec2 p){ return textureLod(uNoise,p,0.).r; }
uvec2 pcg(uvec2 v){ v=v*1664525u+1013904223u; v.x+=v.y*1664525u; v.y+=v.x*1664525u; v^=v>>16u; v.x+=v.y*1664525u; v.y+=v.x*1664525u; return v^(v>>16u); }
vec4 rnd(vec2 c,uint k){ uvec2 a=pcg(uvec2(ivec2(c)+ivec2(1048576))+k*uvec2(7919u,104729u)), b=pcg(a); return vec4(a>>8u,b>>8u)/16777216.; }
vec2 wrp(vec2 q){ return q+(vec2(nz(q/37000.),nz(q.yx/31000.+.37))-.5)*7000.+(vec2(nz(q/9000.+.2),nz(q.yx/8300.+.6))-.5)*2200.; }
vec4 rec(vec2 q,float l){ vec2 u=clamp((wrp(q)+uO.xy-uP.xy)*uP.z,.5/128.,1.-.5/128.); return textureLod(uT,vec2((u.x+l)*.5,u.y),0.); }
vec2 aw(vec2 q){ return vec2(dot(q,uO.zw),dot(q,vec2(-uO.w,uO.z))); } // along and across the wind
`;
  // the cloud shader exists twice: with the formulas for the shapes and with the old ones. Both in one made every picture several times slower, also where only one of them was used
  S.push([t => { const k = t.indexOf('const FS_CTAA ='); if (k < 0) throw new Error('patches_clouds: FS_CTAA not found'); return t.slice(0, k) + "const FS_CLOUDN = L => FS_CLOUD(L).replace('#define SHON false', '#define SHON true');\n" + t.slice(k); }, '']);
  S.push([t => { const k = t.indexOf('const FS_CLOUD = L =>'); if (k < 0) throw new Error('patches_clouds: FS_CLOUD not found'); return t.slice(0, k) + `const FS_CFLD = GL_HEAD + \`${GEN}
// What the big order is at a place: share of it that heaps may take, how much it belongs to a group of them, and how far inside a sheet it lies, for the low clouds and the ones above
float land(vec2 g){ if(uP.w<.5||max(abs(g.x),abs(g.y))>39000.) return .5; float s=0.,h=0.; for(int i=0;i<9;i++){ float a=float(i)*2.4,r=sqrt(float(i)/9.)*2300.; float y=textureLod(uHgt,(g+vec2(cos(a),sin(a))*r+40960.)/81920.,0.).r; s+=step(1.,y); h+=max(y,0.); } return s/9.*(.75+min(h/9./900.,.5)); }
float order(vec2 q){ vec2 w=aw(q+(vec2(nz(q/26000.),nz(q.yx/23000.+.1))-.5)*5000.); return (nz(q/190000.+.13)-.5)*1.1+(nz(w/vec2(105000.,26000.)+.41)-.5)*1.5+(nz(q/39000.+.77)-.5)*.8; } // wide clearings, rows along the wind, clusters
float may(vec2 q){ vec4 r=rec(q,0.); float s=r.x*(1.-max(r.w,0.)); if(s<.004) return 0.; return clamp(s*1.15*exp(3.4*order(q)+1.5*(land(q+uO.xy)-.5)*uP.w),0.,1.); }
void main(){ vec2 q=uA.xy+vUV*uA.z; float m=may(q), P=0.; vec2 w=q+(vec2(nz(q/5200.),nz(q.yx/4700.+.5))-.5)*1500.;
for(int k=0;k<2;k++){ float s=k==0?6100.:3300.; vec2 c0=floor(w/s); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 c=c0+vec2(i,j); vec4 r=rnd(c,uint(k)); vec2 x=(c+.15+.7*r.xy)*s; float a=may(x); if(r.z>a*(k==0?.95:1.05)) continue; float R=s*mix(.17,.52,pow(r.w,2.2))*(.6+.4*sqrt(a)); vec2 d=aw(w-x)/vec2(R*1.35,R*.85); P=max(P,(1.-dot(d,d))*(.45+.55*R/(s*.52))*(k==0?1.:.72)); } }
vec4 L=rec(q,0.),M=rec(q,1.); float st=max(-L.w,0.); if(st>.01){ P=max(P,smoothstep(.10,.75,st+(nz(q/15000.+.33)-.5)*.5)*(.88+.5*(nz(q/12000.+.9)-.5))); m=max(m,st); } /* a thunderstorm is one mountain */ vec2 e=aw(q); float n=(nz(e/vec2(140000.,47000.)+.3)-.5)*.75+(nz(q/21000.+.6)-.5)*.42+(nz(q/6100.+.15)-.5)*.18;
o=vec4(m,P,L.x-.5+n*(1.2*smoothstep(0.,.25,L.x)-.5*smoothstep(.8,1.,L.x))-1.5*(1.-max(L.w,0.)),M.x-.5+n*(1.2*smoothstep(0.,.25,M.x)-.5*smoothstep(.8,1.,M.x))+.10*(nz(q/33000.+.9)-.5)*smoothstep(0.,.25,M.x)); }\`;
const FS_CSHP = GL_HEAD + \`${GEN}
// Base and top: domes of four sizes, where and how large the groups allow it. uMd: 0 low clouds, 1 the ones above
void main(){ vec2 q=uA.xy+vUV*uA.z; vec4 F=texture(uB,vUV), r=rec(q,uMd); float e=uMd<.5?F.z:F.w; float th=max(r.z-r.y,150.), top=-900., ch=0., rel=0.;
vec2 w=q+(vec2(nz(q/1300.),nz(q.yx/1170.+.5))-.5)*330.+(vec2(nz(q/3900.+.3),nz(q.yx/3500.+.8))-.5)*700.;
for(int k=0;k<4;k++){ float s=k==0?1500.:k==1?860.:k==2?500.:310.; vec2 c0=floor(w/s); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 c=c0+vec2(i,j); vec4 a=rnd(c,uint(k+5)); vec2 x=(c+.1+.8*a.xy)*s, d=w-x, t=vec2(cos(a.y*43.),sin(a.y*43.)); d=vec2(dot(d,t)*(.78+.3*a.x),dot(d,vec2(-t.y,t.x))*(1.30-.3*a.x)); float R=s*mix(.30,.62,a.w*a.w), g=1.-dot(d,d)/(R*R); if(g<-1.) continue; rel=max(rel,g*R/900.); if(uMd>.5) continue;
vec4 f=textureLod(uB,(x-uA.xy)/uA.z,0.); float in_=smoothstep(-.05,.35,f.y), here=max(in_*.93,f.x*(k==0?.02:k==1?.10:k==2?.24:.34)); if(a.z>here) continue; float big=mix(.45+.4*a.z/max(here,.01),1.,in_); R*=big; g=1.-dot(d,d)/(R*R); float lift=th*(.72*max(f.y,0.)*(.55+.45*a.w)); top=max(top,g<0.?g*R*1.5:g*R*1.05+lift*smoothstep(0.,.45,g)); } }
top=min(top,th*1.12); float b=r.y;
if(e>-.3){ vec2 l=aw(q+(vec2(nz(q/7000.),nz(q.yx/6100.+.5))-.5)*2400.); e+=(nz(l/vec2(15000.,4700.)+.35)-.5)*.34+(nz(q/3900.+.55)-.5)*.16*smoothstep(.45,.1,e); // ragged, drawn out along the wind
float f=smoothstep(0.,.5,e), lo=smoothstep(3600.,2200.,r.z), thick=mix(-500.,th,f*f*(1.-.35*f)/.65)+380.*smoothstep(-.03,.16,e), bu=smoothstep(.42,.62,nz(q/27000.+.7)); thick=mix(e*2500.-120.,thick,smoothstep(-.06,.02,e));
float wv=(nz(q/52000.+.2)-.5)*.9+(nz(aw(q)/vec2(21000.,7000.)+.5)-.5)*.5+(nz(l/vec2(9000.,2600.)+.1)-.5)*.16, y=th*(1.-.10*(1.-f))+min(th*.34,760.)*wv+rel*mix(50.+260.*bu,330.,lo)*f-mix(0.,150.,lo)*f*smoothstep(.35,.05,rel);
if(y>top&&thick>-600.||thick>0.){ float B=max(y-thick,(nz(q/11000.+.8)-.5)*min(th*.25,160.)); if(top<B-200.||y>top){ ch=1.; top=thick<0.?B+thick:y; b+=B; top-=B; } } }
o=vec4(b+top,b,ch,0.); }\`;
const FS_CFIN = GL_HEAD + \`${GEN}
// uMd 0: into the map, with how much a point stands out above its surroundings; 1: the middle half of both, for the program itself
void main(){ if(uMd>.5){ vec2 u=.25+vUV*.5; o=vec4(textureLod(uT,u,0.).xy,textureLod(uB,u,0.).xy); return; }
vec4 s=textureLod(uT,vUV,0.); float m=0.,n=0.; for(int i=0;i<12;i++){ float a=float(i)*2.4,r=(i<6?230.:620.)*(.8+.4*fract(float(i)*.618)); vec4 t=textureLod(uT,vUV+vec2(cos(a),sin(a))*r/uA.z,0.); m+=max(t.x,t.y-60.); } o=vec4(s.xyz,smoothstep(-210.,190.,s.x-m/12.)); }\`;
` + t.slice(k); }, '']);
  P('const FS_CLOUD = L => GL_HEAD +', "const FS_CLOUD = L => GL_HEAD + '#define SHON false\\n' +");
  programs.push(['cloudn', 'VS_FULL', 'FS_CLOUDN(L)'], ['cfld', 'VS_FULL', 'FS_CFLD'], ['cshp', 'VS_FULL', 'FS_CSHP'], ['cfin', 'VS_FULL', 'FS_CFIN']);
};
