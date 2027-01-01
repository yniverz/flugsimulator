// Clouds with a shape of their own (core/cloudmap.cpp): a map of their bases and tops, made from the big to the small, instead of a threshold in a noise. Without it (uSm.w = 0) every formula is the one of before.
// The map lies in the texture of the sky, like the weather map, because many shaders are at the limit of 16: on the right 2048 x 2048 points for the low clouds, on the left above the weather 1024 x 1024 for the ones above them. Both cover 128 km around the camera and travel with the wind.
// Each point: top and base in metres above the sea, kind (0: heaps, 1: a sheet), how much it stands out above its surroundings (0 to 1). Top below base: no cloud; the values go on smoothly there, so the edge lies between the points.
// uSm: corner of the map, 1 / its size, 1: on, 2: on and there are upper clouds, 3: and thunderstorms, with rain down to the ground.
module.exports = (R, programs) => {
  const S = R['shaders.js'], P = (a, b) => S.push([a, b]);
  P('uLLA,uLLB,uWm; };', 'uLLA,uLLB,uWm,uSm; };');
  P('mix(.5/256.,1.-.5/256.,az/PI), v/384.); }', 'mix(.5,255.5,az/PI),v)/ATL; }');
  P('vec2 skyUV(vec3 d){', '#ifndef SHON\n#define SHON (uSm.w>.5)\n#endif\nconst vec2 ATL=vec2(3072.,2048.)/SHQ;\nvec2 skyUV(vec3 d){');
  P('.5/128.,1.-.5/128.)*vec2(.5,1./3.)+vec2(0.,1./3.); }', '.5/128.,1.-.5/128.)*vec2(128.)/ATL+vec2(0.,128.)/ATL; }');
  P('wxUV(p)+vec2(.5,0.),0.); }', `wxUV(p)+vec2(128.,0.)/ATL,0.); }
vec4 shE(vec4 s,vec2 u){ u=abs(u-.5); s.x-=4e5*max(max(u.x,u.y)-.485,0.); return s; } // no clouds beyond the edge
vec4 shL(vec2 p){ vec2 u=(p-uSm.xy)*uSm.z; return shE(textureLod(uSky,(clamp(u*2048./SHQ,.5,2048./SHQ-.5)+vec2(1024./SHQ,0.))/ATL,0.),u); }
vec4 shM(vec2 p){ vec2 u=(p-uSm.xy)*uSm.z; return shE(textureLod(uSky,(clamp(u*1024./SHQ,.5,1024./SHQ-.5)+vec2(0.,1024./SHQ))/ATL,0.),u); }
float shC(vec4 s){ return smoothstep(30.,280.,s.x-s.y); }`);
  P('float cloudCov(vec2 p){ return', 'float cloudCov(vec2 p){ if(SHON) return max(shC(shL(p)),uSm.w>1.5?.8*shC(shM(p)):0.); return');
  // shadow: the clouds on the way to the sun, looked at at two heights
  P('float cloudShadow(vec3 w){', `float cSh(vec4 b,vec3 w,bool m){ vec2 l=uLight.xz/max(uLight.y,.1); float s=0.; for(int k=0;k<2;k++){ float y=b.y+(k==0?140.:max(b.x-b.y,0.)*.55+200.); if(y<w.y) continue; vec2 p=w.xz+l*(y-w.y); vec4 c=m?shM(p):shL(p); s=max(s,smoothstep(0.,1.,(c.x-max(y-90.,c.y))/190.)); } return s; }
float cloudShadow(vec3 w){ if(SHON){ float s=1.-.92*cSh(shL(w.xz),w,false); if(uSm.w>1.5) s*=1.-.80*cSh(shM(w.xz),w,true); return s; }`);
  // density: how deep a place lies below the top and above the base, less what the noise eats away. 250 m are 1
  P('float densR(vec3 p,float alt,bool fine,vec3 pf){', `float shD(vec4 s,float alt){ return min(s.x-alt,(alt-s.y)*1.5); }
float densS(vec3 p,float alt,bool fine,vec3 pf){ vec4 s=shL(p.xz); bool up=uSm.w>1.5; float m=shD(s,alt); vec4 b; if(up){ b=shM(p.xz); m=max(m,shD(b,alt)); } float sto=uSm.w>2.5?smoothstep(300.,3600.,alt-s.y):0.; /* only the height counts: bound to the storm itself it would begin at its edge and make a wall there */ if(m<-520.-1700.*sto) return 0.; // far from everything
vec3 q=p-vec3(uCloudP.z,uTime*.9,uCloudP.w); vec4 n=textureLod(uN3,q/1510.,0.); // the map knows only one top for each place: the noise moves the places to and fro, differently at each height, so heaps are no balls and their sides have bulges
vec2 g=p.xz+vec2(n.z-.55,n.x-.45)*(mix(420.,620.,max(s.z,0.))+420.*sto); if(sto>.03){ vec4 v=textureLod(uN3,q/5300.+.17,0.); g+=vec2(v.z-.55,v.x-.45)*1900.*sto; } /* whole towers lean and bulge */ vec4 w=vec4(.55),v=vec4(1.); if(fine){ w=textureLod(uN3,q.zyx/590.+.3,0.); v=textureLod(uN3,(pf-vec3(uCloudP.z,0,uCloudP.w))/210.+vec3(0.,-uTime*.004,0.),0.); g+=vec2(w.z-.55,w.x-.45)*170.+vec2(v.z-.55,v.x-.45)*85.; } /* the last one: from close by the points of the map, 62 m apart, would show as flat walls */
s=shL(g); m=min(s.x-alt,(alt-s.y+(w.y-.5+v.y-.5)*mix(60.,330.,max(-s.z,0.)))*1.5); if(up){ b=shM(g); float k=shD(b,alt); if(k>m){ m=k; s=b; } } if(m<=0.) return 0.;
s.z=max(s.z,0.); float k=mix(1.,.5,s.z)*smoothstep(-80.,240.,alt-s.y); m-=(1.-n.y)*120.*k+(1.-w.y)*90.*(k*.8+.2); float u=smoothstep(0.,clamp((s.x-s.y-1900.)*.4,30.,1300.),alt-s.y), cap=mix(1.,.03+.24*u*u,s.z); /* the underside of a thick sheet has no edge, it gets denser over a long way */ if(m<=0.||!fine) return min(max(m,0.)/250.,cap);
m-=(1.-v.y)*46.*(k*.7+.3); return min(max(m,0.)/250.,cap); }
float gain(vec3 p);
// rain under a thunderstorm: thin, in streaks
float densN(vec3 p,float alt,bool fine,vec3 pf){ float d=densS(p,alt,fine,pf); if(uSm.w<2.5||d>.02) return d; vec4 s=shL(p.xz); if(s.z>-.15||alt>s.y+150.) return d; vec2 q=p.xz-uCloudP.zw; float r=smoothstep(.15,.8,-s.z)*smoothstep(.36,.60,textureLod(uNoise,(q+alt*.25)/9000.,0.).r)*(.6+.8*textureLod(uNoise,(q+alt*.25)/1300.,0.).r); return max(d,.050*r/gain(p)); }
float densR(vec3 p,float alt,bool fine,vec3 pf){ if(SHON) return densN(p,alt,fine,pf);`);
  P('vec4 layer(vec2 p,float alt,out float mid){ mid=0.;', 'vec4 layer(vec2 p,float alt,out float mid){ mid=0.; if(SHON){ vec4 m=shL(p); float dk=uWm.z>0.?.45*wxLow(p).w:.45*uWx.w+.25*uWx.x; if(m.x-m.y>3500.) dk*=1.-smoothstep(.10,.55,(alt-m.y)/(m.x-m.y)); if(uSm.w>1.5&&alt>m.x+40.){ m=shM(p); dk=0.; } return vec4(m.y,max(m.x,m.y+100.),mix(.5,1.,max(m.z,0.)*smoothstep(500.,1100.,m.x-m.y)),dk); }');
  // light of the sky: little of it gets into the creases between two heaps and deep below the top
  P('vec3 Li=E*(exp(-od)*p0+.55*exp(-od*.33)*p1+.42*exp(-od*.09)*p2*1.7)*3.1*(1.-.45*exp(-de*7.)); Li+=oc*', 'float crs=1.,stz=0.; if(SHON){ vec3 qn=p-vec3(uCloudP.z,uTime*.9,uCloudP.w); vec4 wn=textureLod(uN3,qn.zyx/590.+.3,0.); vec2 gn=p.xz+vec2(wn.z-.55,wn.x-.45)*330.; /* moved like the shape, otherwise the creases are stripes down the sides */ vec4 m=shL(gn); if(uSm.w>1.5&&alt>m.x+40.) m=shM(gn); float dp=max(m.x-alt,0.); stz=uSm.w>2.5?max(-m.z,0.):0.; crs=m.w; hh=min(hh,mix(.30,1.,m.w)*mix(exp(-dp/420.),exp(-dp/1500.),abs(m.z))+.10); } vec3 Li=E*(exp(-od)*p0+.55*exp(-od*(SHON?.42:.33))*p1+.42*exp(-od*(SHON?.20:.09))*p2*1.7)*3.1*(1.-.45*exp(-de*7.)); if(SHON) Li*=.70*(uSm.w>2.5?mix(.38,1.,smoothstep(-250.,60.,alt-Y.x)):1.)*mix(1.,mix(.52-.27*stz,1.,smoothstep(-40.,430.+2300.*stz,alt-Y.x)),smoothstep(250.,900.,Y.y-Y.x)*(1.-.5*Y.w))*mix(mix(.50,.62,Y.z*Y.z),mix(.88,1.,Y.z*Y.z),smoothstep(.15,.80,crs)); Li+=(SHON?.74*mix(1.,.38+.62*smoothstep(0.,2600.,alt-Y.x),stz):1.)*oc*');

  // ---- the generator. Places are in the pattern, which travels with the wind: place over the ground less the way of the wind
  const GEN = `in vec2 vUV; layout(location=0) out vec4 o; uniform sampler2D uT,uB,uNoise; uniform vec4 uA,uO,uP; // uA: corner, size, edge of a cell of the weather; uO: way of the wind, its direction; uP: corner of the weather, 1 / its size, 1: water and hills are known
uniform float uMd,uTc; // uTc: clock of the clouds in seconds
float nz(vec2 p){ return textureLod(uNoise,p,0.).r; }
uvec2 pcg(uvec2 v){ v=v*1664525u+1013904223u; v.x+=v.y*1664525u; v.y+=v.x*1664525u; v^=v>>16u; v.x+=v.y*1664525u; v.y+=v.x*1664525u; return v^(v>>16u); }
vec4 rnd(vec2 c,uint k){ uvec2 a=pcg(uvec2(ivec2(c)+ivec2(1048576))+k*uvec2(7919u,104729u)), b=pcg(a); return vec4(a>>8u,b>>8u)/16777216.; }
// Everything lives for a while: it comes, grows, and fades away, and then something else begins in its cell. c: cell, k: kind, L: how long in seconds -> how large it is now, 0 to 1, which life this is, how far it is
vec3 life(vec2 c,uint k,float L){ float t=uTc/L+rnd(c,k+90u).x*9.; return vec3(smoothstep(0.,.32,fract(t))*smoothstep(1.,.58,fract(t)),floor(t),fract(t)); }
vec2 wrp(vec2 q){ return q+(vec2(nz(q/37000.),nz(q.yx/31000.+.37))-.5)*7000.+(vec2(nz(q/9000.+.2),nz(q.yx/8300.+.6))-.5)*2200.; }
vec4 rec(vec2 q,float l){ vec2 u=clamp((wrp(q)+uO.xy-uP.xy)*uP.z,.5/128.,1.-.5/128.); return textureLod(uT,vec2((u.x+l)/3.,u.y),0.); }
uniform vec4 uD;
vec2 aw(vec2 q){ return vec2(dot(q,uO.zw),dot(q,vec2(-uO.w,uO.z))); } // along and across the wind, only for what is small
float na(vec2 q,vec2 s,float o){ vec2 a=vec2(cos(uD.x),sin(uD.x)),b=vec2(cos(uD.y),sin(uD.y)); return mix(nz(vec2(dot(q,a),dot(q,vec2(-a.y,a.x)))/s+o),nz(vec2(dot(q,b),dot(q,vec2(-b.y,b.x)))/s+o),uD.z); } // noise drawn out along the wind
`;
  // the cloud shader exists twice: with the formulas for the shapes and with the old ones. Both in one made every picture several times slower, also where only one of them was used
  // The surface of a cloud: steps in empty air are up to 200 m long, so a ray came to rest anywhere in the first 100 m of the cloud and its surface was a blur. Now the place where the cloud begins is halved in between the last empty place and the first full one, and from there on the steps are short and grow
  P('int nf=0; bool loose=true;', 'float te_=t,hs=0.; int nf=0; bool loose=true;');
  P('float de=dens(p,alt,t<26000.);', 'float de=dens(p,alt,t<26000.);\nif(SHON){ if(de<=0.) hs=0.; else if(de<.08&&hs<=0.) ; else if(hs<=0.){ hs=clamp(dt*(uSteps>70?.17:.25),6.,60.); if(i>0&&ws>=dt&&t-te_>10.){ float a=te_,b=t; for(int k=0;k<(uSteps>70?3:uSteps>45?2:1);k++){ float c=(a+b)*.5; vec3 pc=uCam.xyz+d*c; float ac=altAt(d.y,c,hz); if(dens(pc,ac,c<26000.)>0.) b=c; else a=c; } t=b+hs*.5*sh; p=uCam.xyz+d*t; alt=altAt(d.y,t,hz); de=max(dens(p,alt,t<26000.),.002); } } else hs*=1.7; if(hs>0.) dt=min(dt,hs); }'); // rain and the thinnest veils are no surface
  P('vec3 Li=cldL(p,alt,de,p0,p1);', 'bool rn=SHON&&uSm.w>2.5&&de<.08&&alt<Y.x+60.; vec3 Li=rn?uAmbUp.rgb*.30+uAmbDn.rgb*.32+uLightCol.rgb*.006:cldL(p,alt,de,p0,p1); /* rain: even grey */');
  P('float te=t+wxGap(p,alt,d.y+hz*hz*t/R2*2.,hz); t+=da;', 'float te=t+wxGap(p,alt,d.y+hz*hz*t/R2*2.,hz); te_=t; t+=da;');
  P('t+=min(base*(1.+t/22000.),12.+t*.10)*1.7; continue; }', '{ te_=t; t+=min(base*(1.+t/22000.),12.+t*.10)*1.7; } continue; }');
  // below an anvil it is dark: the way to the sun in the cloud shader is only 700 m long
  P('vec3 E=uLightCol.rgb; float od=0.;', 'vec3 E=uLightCol.rgb; if(SHON&&uSm.w>2.5&&alt<8500.){ vec4 an=shM(p.xz+uLight.xz/max(uLight.y,.15)*(9000.-alt)); E*=1.-.75*smoothstep(80.,900.,an.x-max(an.y,alt+300.))*smoothstep(8500.,6000.,alt); } float od=0.;');
  // cirrus seen from its own height or from above lies in front of the ground and of far clouds, but not of near ones. Towards the horizon it gives way to clouds altogether: above the horizon the sky shader draws it behind them
  P('if((z<1.||!ciUp(d))&&(uAc<.5||a.a<.99)) ci=cirrus(d,z<1.?length(r):1e6,px);', 'cd_=d; cs_=z<1.?length(r):1e6; cp_=px; cg_=(z<1.||!ciUp(d))&&(uAc<.5||a.a<.99); if(cg_&&uCam.y<CB) ci=cirrus(d,cs_,px);');
  P('vec4 ci=vec4(0,0,0,1); {', 'float ca=0.,cs_=0.,cp_=0.; vec3 cd_=vec3(0); bool cg_=false; vec4 ci=vec4(0,0,0,1); {');
  P('wt+=w; } s/=wt;', 'wt+=w; } s/=wt; ca=1.-s.a;');
  P('if(uCam.y>=CB) c=c*ci.a+ci.rgb;', 'if(uCam.y>=CB&&cg_){ vec4 nc=vec4(0,0,0,1); if(ca<.97) ci=cirrus(cd_,cs_,cp_); if(ca>.03) nc=mix(nc,cirrus(cd_,min(cs_,textureLod(uCd,U,0.).r),cp_),smoothstep(0.,.03,-sin(uAmbUp.w)-cd_.y)); ci=mix(ci,nc,smoothstep(.03,.97,ca)); c=c*ci.a+ci.rgb; }');
  P('uniform sampler2D uWorld,uCloud,uDepth,uAcT,uTr;', 'uniform sampler2D uWorld,uCloud,uDepth,uAcT,uTr,uCd;');
  // light from below is green and that from above blue: next to each other in the shade of a storm they looked like two materials
  P('if(uWx.z>.001) Li+=vec3(.75,.82,1.)*uWx.z*mix(.9,.16,uNight)*exp(-length(p.xz-uCam.xz-uWx2.xz)/2400.); return Li; }', 'if(SHON&&uSm.w>2.5) Li=mix(vec3(.96,1.,1.06)*dot(Li,vec3(.3,.55,.15)),Li,.30); if(uWx.z>.001) Li+=vec3(.75,.82,1.)*uWx.z*mix(.9,.16,uNight)*exp(-length(p.xz-uCam.xz-uWx2.xz)/2400.); return Li; }');
  // rays begin at the ground where rain falls out of thunderstorms, the other users of uCloudP keep the base of the clouds
  S.push([t => { const a = t.indexOf('float enter(vec3 d){'), b = t.indexOf('bool before(', a), c = t.indexOf('vec2 sb=shell(d.y,hz,uCloudP.x)'), d = t.indexOf('t0=max(t0,0.);', c); if (a < 0 || b < 0 || c < 0 || d < 0) throw new Error('patches_clouds: start of the rays not found'); const f = x => x.split('uCloudP.x').join('(uSm.w>2.5?-60.:uCloudP.x)'); return t.slice(0, a) + f(t.slice(a, b)) + t.slice(b, c) + f(t.slice(c, d)) + t.slice(d); }, '']);
  S.push([t => { const k = t.indexOf('const FS_CTAA ='); if (k < 0) throw new Error('patches_clouds: FS_CTAA not found'); return t.slice(0, k) + "const FS_CLOUDN = L => FS_CLOUD(L).replace('#define SHON false', '#define SHON true');\n" + t.slice(k); }, '']);
  S.push([t => { const k = t.indexOf('const FS_CLOUD = L =>'); if (k < 0) throw new Error('patches_clouds: FS_CLOUD not found'); return t.slice(0, k) + `const FS_CFLD = GL_HEAD + \`${GEN} layout(location=1) out vec4 oS;
// What the big order is at a place: share of it that heaps may take, how much it belongs to a group of them, and how far inside a sheet it lies, for the low clouds and the ones above
float land(vec2 g){ vec2 u=clamp((g-uP.xy)*uP.z,.5/128.,1.-.5/128.); return textureLod(uT,vec2((u.x+2.)/3.,u.y),0.).w; }
float order(vec2 q){ vec2 w=q+(vec2(nz(q/26000.),nz(q.yx/23000.+.1))-.5)*5000.; return (nz(q/190000.+.13)-.5)*1.1+(na(w,vec2(105000.,26000.),.41)-.5)*1.5+(nz(q/39000.+.77)-.5)*.8; } // wide clearings, rows along the wind, clusters
float may(vec2 q){ vec4 r=rec(q,0.); float s=r.x*(1.-max(r.w,0.)); if(s<.004) return 0.; return clamp(s*1.15*exp(3.4*order(q)+1.5*(land(q+uO.xy)-.5)*uP.w),0.,1.); }
void main(){ vec2 q=uA.xy+vUV*uA.z; float m=may(q), P=0.; vec2 w=q+(vec2(nz(q/5200.),nz(q.yx/4700.+.5))-.5)*1500.;
for(int k=0;k<2;k++){ float s=k==0?6100.:3300.; vec2 c0=floor(w/s); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 c=c0+vec2(i,j); vec3 l=life(c,uint(k),k==0?2600.:1500.); vec4 r=rnd(c,uint(k)+uint(l.y)*13u); vec2 x=(c+.15+.7*r.xy)*s; float a=may(x), pr=clamp((a*(k==0?1.2:1.36)-r.z)/.12,0.,1.); if(pr<=0.) continue; l.x*=pr; /* never there or not there at once: what allows it changes while one flies and the weather goes on */ float R=s*mix(.17,.52,pow(r.w,2.2))*(.6+.4*sqrt(a))*mix(.45,1.08,l.x); vec2 d=aw(w-x)/vec2(R*1.35,R*.85); P=max(P,((1.-dot(d,d))*(.45+.55*R/(s*.52))*(k==0?1.:.72)+.25)*smoothstep(0.,.45,l.x)-.25); } }
vec4 L=rec(q,0.),M=rec(q,1.); 
// thunderstorm: one mountain with towers of different height on it, and how thick the anvil is; top of the storm, rain
vec4 C=rec(q,2.); float T=0.; if(C.z>.01){ vec2 ws=q+(vec2(nz(q/9000.+.1),nz(q.yx/8100.+.7))-.5)*2600.; float ms=rec(ws,2.).x; ms=smoothstep(.22,1.,ms+(nz(q/14000.+.27)-.5)*.5*smoothstep(0.,.3,ms)); float tu=0.; vec2 c0=floor(ws/3700.); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 c=c0+vec2(i,j); vec3 l=life(c,11u,1300.); vec4 r=rnd(c,11u+uint(l.y)*13u); vec2 x=(c+.1+.8*r.xy)*3700.; float R=3700.*mix(.45,.85,r.z), g=1.-dot(ws-x,ws-x)/(R*R); if(g>0.) tu=max(tu,(.35+.65*r.w)*smoothstep(0.,.9,g)*l.x); } T=ms*(.56+.50*tu); }
oS=vec4(T,C.z>.01?C.z+((na(q,vec2(52000.,9000.),.2)-.5)*.5+(nz(q/12000.+.45)-.5)*.35)*smoothstep(.9,.3,C.z):-.5,C.y,C.w); float n=(na(q,vec2(140000.,47000.),.3)-.5)*.75+(nz(q/21000.+.6)-.5)*.42+(nz(q/6100.+.15)-.5)*.06;
o=vec4(m,P,L.x-.5+n*(1.2*smoothstep(0.,.25,L.x)-.5*smoothstep(.8,1.,L.x))-1.5*(1.-max(L.w,0.)),M.x-.5+n*(1.2*smoothstep(0.,.25,M.x)-.5*smoothstep(.8,1.,M.x))+.10*(nz(q/33000.+.9)-.5)*smoothstep(0.,.25,M.x)); }\`;
const FS_CSHP = GL_HEAD + \`${GEN} uniform sampler2D uT2;
// Base and top: domes of four sizes, where and how large the groups allow it. uMd: 0 low clouds, 1 the ones above
void main(){ vec2 q=uA.xy+vUV*uA.z; vec4 F=texture(uB,vUV), r=rec(q,uMd); float e=uMd<.5?F.z:F.w; vec4 G=texture(uT2,vUV); float th=max(r.z-r.y,150.), ts=max(G.z-r.y,150.), top=-900., ch=0., rel=0.;
vec2 w=q+(vec2(nz(q/1300.),nz(q.yx/1170.+.5))-.5)*330.+(vec2(nz(q/3900.+.3),nz(q.yx/3500.+.8))-.5)*700.;
for(int k=0;k<4;k++){ float s=k==0?1500.:k==1?860.:k==2?500.:310.; vec2 c0=floor(w/s); for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 c=c0+vec2(i,j); vec3 l=life(c,uint(k+5),k==0?1100.:k==1?800.:k==2?560.:400.); vec4 a=rnd(c,uint(k+5)+uint(l.y)*13u); vec2 x=(c+.1+.8*a.xy)*s, d=w-x, t=vec2(cos(a.y*43.),sin(a.y*43.)); d=vec2(dot(d,t)*(.78+.3*a.x),dot(d,vec2(-t.y,t.x))*(1.30-.3*a.x)); float R=s*mix(.30,.62,a.w*a.w)*max(1.10*sqrt(l.x),.02), g=1.-dot(d,d)/(R*R); if(g<-1.) continue; rel=max(rel,g*R/900.); if(uMd>.5) continue;
vec4 f=textureLod(uB,(x-uA.xy)/uA.z,0.); float tw=textureLod(uT2,(x-uA.xy)/uA.z,0.).x, in_=max(smoothstep(-.05,.35,f.y),smoothstep(.02,.10,tw)), here=max(in_*.93,f.x*(k==0?.02:k==1?.12:k==2?.29:.41)); float pr=clamp((here*1.06-a.z)/(.02+.14*here),0.,1.); if(pr<=0.) continue; float big=mix(.45+.4*min(a.z/max(here,.01),1.),1.,in_); R=max(R*big*sqrt(pr),s*.01); g=1.-dot(d,d)/(R*R); float lift=min(th,2600.)*.72*max(f.y,0.)*(.55+.45*a.w), mo=ts*.92*G.x; R*=1.+(k<2?.9:.35)*min(tw*1.6,1.); g=1.-dot(d,d)/(R*R); lift=mix(lift,ts*tw*.17*(a.w-.25),smoothstep(0.,.08,tw)); float bf=mix(1.,mix(.22,1.,smoothstep(0.,.45,tw)),smoothstep(0.,.05,tw)); top=max(top,mo+(g<0.?g*R*1.5:g*R*1.05*bf+(lift*mix(.55,1.05,l.x)+(l.z-.45)*R*.7)*smoothstep(0.,.45,g))); /* young domes come from below, old ones have risen */ } }
if(uMd<.5&&G.x>.005) top=max(top,mix(-400.,ts*.92*G.x-120.,smoothstep(.005,.12,G.x))); /* no holes between the domes of a storm */ float lim=max(th*1.12,ts*1.16); if(top>.78*lim) top=lim*(.78+.22*(1.-exp(-(top/lim-.78)/.22))); float b=r.y; if(uMd<.5) b+=(nz(q/4200.+.15)-.5)*520.*smoothstep(.01,.25,G.x)-260.*smoothstep(.25,.8,G.x); /* a storm hangs down unevenly */ if(uMd<.5) ch=-smoothstep(.004,.11,G.x); vec2 l=q+(vec2(nz(q/7000.),nz(q.yx/6100.+.5))-.5)*2400.; float fr=(na(l,vec2(15000.,4700.),.35)-.5)*.34+(nz(q/3900.+.55)-.5)*.16; if(G.x<.01) top=mix(top,-900.,smoothstep(-.24,-.15,e+fr)*smoothstep(700.,1600.,th)); /* no heaps at the edge of a thick sheet: its base is kilometres higher, and between two points of the map that would make a wall */
if(e>-.3){ float f=smoothstep(0.,.5,e); f*=1.+.35*(1.-f)*fr*3.; e+=fr; /* ragged, drawn out along the wind: that decides where the edge is, but hardly how thick the sheet is, otherwise a thick one has walls of kilometres at its edge */ float lo=smoothstep(3600.,2200.,r.z), thick=mix(-500.,th,f*f*(1.-.35*f)/.65)+380.*smoothstep(-.03,.16,e), bu=smoothstep(.42,.62,nz(q/27000.+.7)); thick=mix(e*2500.-120.,thick,smoothstep(-.06,.02,e));
float wv=(nz(q/52000.+.2)-.5)*.9+(na(q,vec2(21000.,7000.),.5)-.5)*.5+(na(l,vec2(9000.,2600.),.1)-.5)*.16, y=th*(1.-.10*(1.-f))+min(th*.34,760.)*wv+rel*mix(50.+260.*bu,330.,lo)*f-mix(0.,150.,lo)*f*smoothstep(.35,.05,rel);
if(!(ch<-.1&&top>y)&&(y>top&&thick>-600.||thick>0.)){ float B=max(y-thick,(nz(q/11000.+.8)-.5)*min(th*.25,160.)); if(top<B-200.||y>top){ ch=1.; top=thick<0.?B+thick:y; b+=B; top-=B; } } }
if(uMd>.5&&G.y>-.25){ float a=G.y-.10, k=smoothstep(0.,.75,a), th2=a<0.?a*2200.:60.+2700.*k*k+700.*smoothstep(0.,.25,a), y=G.z+(na(q,vec2(30000.,7000.),.6)-.5)*420.-(1.-k)*380.; if(a>0.) th2+=clamp(y-r.y-ts*.92*G.x+500.-th2,0.,1300.)*smoothstep(.25,.6,G.x)+(rel*900.-120.)*smoothstep(.1,.5,a); top=th2; b=y-th2; ch=1.; } // the anvil: it reaches down to the tower, with bulges below
o=vec4(b+top,b,ch,0.); }\`;
const FS_CFIN = GL_HEAD + \`${GEN}
// uMd 0: into the map, with how much a point stands out above its surroundings; 1: the middle half of both, for the program itself
void main(){ if(uMd>.5){ vec2 u=.25+vUV*.5; o=vec4(textureLod(uT,u,0.).xy,textureLod(uB,u,0.).xy); return; }
vec4 s=textureLod(uT,vUV,0.); float m=0.,n=0.; for(int i=0;i<12;i++){ float a=float(i)*2.4,r=(i<6?230.:620.)*(.8+.4*fract(float(i)*.618)); vec4 t=textureLod(uT,vUV+vec2(cos(a),sin(a))*r/uA.z,0.); m+=max(t.x,t.y-60.); } o=vec4(s.xyz,smoothstep(-210.,190.,s.x-m/12.)); }\`;
` + t.slice(k); }, '']);
  P('const FS_CLOUD = L => GL_HEAD +', "const FS_CLOUD = L => GL_HEAD + '#define SHON false\\n' +");
  programs.push(['cloudn', 'VS_FULL', 'FS_CLOUDN(L)'], ['cfld', 'VS_FULL', 'FS_CFLD'], ['cshp', 'VS_FULL', 'FS_CSHP'], ['cfin', 'VS_FULL', 'FS_CFIN']);
};
