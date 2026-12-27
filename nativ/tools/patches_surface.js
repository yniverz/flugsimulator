// Surfaces outside, switched on by `finish` in [paint] (row 75 of uG); a file without it looks exactly as before. Light: one lobe with the blur of its roughness, real fresnel, and the sky only from where it can be seen (core/surface.cpp works that out at each corner).
// These patches have to fit whether or not the ones for the light in the cockpit (patches_planes.js) are there: every text they look for is left whole by those.
module.exports = R => {
  const S = R['shaders.js'], P = (a, b) => S.push([a, b]);
  // corners: vOp, vOm: middle of the open sky and root of its share for the side of the normal and the other one; vC: middle of the part and its reach (materials from 70), vP: place in the axes of the part, so that a pattern turns with it
  P('uniform mat4 uModel; uniform mat4 uPart; uniform int uPass; uniform vec4 uCasV; uniform float uCurv; centroid out vec3 vN; out vec3 vRel,vL;', 'layout(location=4) in vec4 aOp; layout(location=5) in vec4 aOm; layout(location=6) in vec4 aC; out vec4 vOp,vOm,vC; out vec3 vP; uniform mat4 uModel; uniform mat4 uPart; uniform int uPass; uniform vec4 uCasV; uniform float uCurv; centroid out vec3 vN; out vec3 vRel,vL;');
  P('void main(){ vec4 l=uPart*vec4(aP,1.); vec4 w=uModel*l; vL=l.xyz;', 'void main(){ vec4 l=uPart*vec4(aP,1.); vec4 w=uModel*l; vP=aP; vC=aC; mat3 rO=mat3(uModel)*mat3(uPart); vOp=vec4(rO*aOp.xyz,aOp.w); vOm=vec4(rO*aOm.xyz,aOm.w); vL=l.xyz;');
  P('uniform vec3 uBase; uniform vec4 uG[76]; uniform float uAerial; uniform mat4 uModel;', 'uniform vec3 uBase; uniform vec4 uG[88]; uniform float uAerial; uniform mat4 uModel; in vec4 vOp,vOm,vC; in vec3 vP; uniform float uAoK,uAb;');
  P('void main(){ COVER(-1,1.); vec3 N=normalize(vN);', `// ---- finish
bool fin=false;
float ln(float d,float w,float f){ return (1.-smoothstep(w,w+f,d))*min(1.,2.*w/max(f,1e-6)); } // a line of half width w at distance d, f: width of a pixel. Thinner than a pixel it gets fainter instead of flickering
float fad(float f,float p){ return 1.-smoothstep(.25,.6,f/p); } // a pattern of period p is only drawn while a pixel is smaller than it
vec2 ebr(float r,float nv){ vec4 a=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float k=min(a.x*a.x,exp2(-9.28*nv))*a.x+a.y; return vec2(-1.04,1.04)*k+a.zw; }
// what comes from direction R, blurred as a surface of roughness r blurs it
vec3 blurred(vec3 N,vec3 R,vec3 vd,float r,int m,float occ,vec3 fill){ bool cu=uEnvM.x>.5&&uAcP.x<.5; vec3 c,am=amb(R); if(!cu){ float b=smoothstep(.10,.55,r); c=b<1.?mix(uAcP.x>.5||r>.3?env(R):envG(R,vRel+uCam.xyz),am,b):am; return mix(fill,c,occ); }
  vec3 w=fwidth(R); float l=log2(max(uEnvM.z*max(r*r*1.27,max(w.x,max(w.y,w.z))*.5),1.)); c=mix(envC(vRel,R,min(l,7.)),am,smoothstep(4.8,7.2,l)); c=mix(fill,c,occ); if(uEnvM.x<1.5||r>.40) return c;
  // the plane itself: a sharp picture, so it fades out where a surface is too rough to show one
  mat3 M=transpose(mat3(uModel)); float eq=smoothstep(.06,.24,-dot(N,vd)); vec3 o0=vL+M*N*.02,d0=M*R,ox=dFdx(vL)*eq,oy=dFdy(vL)*eq,dx=dFdx(d0)*eq,dy=dFdy(d0)*eq; int n=r>.24?1:int(uEnvM.w); vec4 s=vec4(0.);
  for(int i=0;i<n;i++){ vec2 j=n==1?vec2(0.):vec2(i==0?-.375:i==1?.125:i==2?.375:-.125,i==0?-.125:i==1?-.375:i==2?.125:.375); vec4 h=selfR(o0+ox*j.x+oy*j.y,normalize(d0+dx*j.x+dy*j.y),m); s+=vec4(min(h.rgb,vec3(60.))*h.a,h.a); }
  s*=(1.-smoothstep(.12,.40,r))/float(n); return c*(1.-s.a)+s.rgb; }
vec3 heatT(float t){ return t<.3?mix(vec3(.46,.44,.42),vec3(.48,.39,.25),t/.3):t<.55?mix(vec3(.48,.39,.25),vec3(.33,.205,.14),(t-.3)/.25):t<.78?mix(vec3(.33,.205,.14),vec3(.23,.17,.245),(t-.55)/.23):mix(vec3(.23,.17,.245),vec3(.24,.27,.34),(t-.78)/.22); } // bare, straw, brown, violet, blue grey: colours of the oxide by temperature
// material from its number: replaces or refines what the old list says. w: share of the sky seen from here
void skinM(int m,inout vec3 N,vec3 vd,float w,inout vec3 a,inout float ro,inout float me,inout float coat,inout vec3 em,inout vec3 gN){
  vec3 p=vP-vec3(vC.xy,0.); float f=length(fwidth(vP))*.6, r=length(p.xy), th=atan(p.y,p.x), s=clamp((vP.z-vC.z)/max(vC.w-vC.z,1e-3),0.,1.); mat3 M=mat3(uModel); vec3 nq=normalize(N*M); float dirt=uG[75].y>0.?uG[75].y:1., wear=uG[75].z;
  vec4 nz=texture(uNoise,vP.zy*.9+vP.x*.37), nf=texture(uNoise,vP.zx*3.7+vP.y*2.9);
  if(m==4){ a=vec3(.60,.60,.59)*(.93+.14*nz.r); ro=.34+.14*(nz.g-.35); me=1.; }
  else if(m==34){ a=vec3(.70,.71,.72)*(.95+.1*nz.r); ro=.36+.12*(texture(uNoise,vec2(vL.x*.35,vL.z*5.)).r-.4); me=1.; coat=0.; a=mix(a,vec3(.12,.115,.10),.22*nz.b*dirt); }
  else if(m==3){ a=vec3(.022); ro=.7; } else if(m==5){ a=vec3(.024)*(.85+.3*nf.r); ro=.82; }
  else if(m==12||m==13||m==14){ coat=1.; ro=.10; if(m==14) a=vec3(.42,.43,.45); }
  else if(m==36){ ro=.42; }
  else if(m==37){ a=vec3(.15,.145,.14)*(.85+.3*nz.r); ro=.62; me=.5; }
  else if(m==38){ a=vec3(.30,.30,.31)*(.9+.2*nz.r); ro=.40; me=1.; } else if(m==39){ ro=.42; coat=.35; }
  else if(m==31){ float x=abs(vL.x); a*=.84; coat*=.55; if(uG[33].z>0.&&abs(nq.y)>.6&&x>uG[32].x&&x<uG[32].z){ // wing with known outline (wing1..4): spars, ribs, tank covers below
      float ch=x<uG[32].y?mix(uG[33].z,uG[33].w,x/uG[32].y):mix(uG[33].w,uG[34].x,(x-uG[32].y)/max(uG[34].y-uG[32].y,.01)), u=(vL.z-uG[33].x-x*uG[33].y)/ch; if(u>0.&&u<1.){ float rb=uG[31].w>0.?.75:.75, k=floor(x/rb), h=fract(sin(k*12.9+floor(u*3.)*4.1)*437.); a*=(.95+.10*h)*.88; float l=max(ln(abs(u-.16)*ch,.006,f),ln(abs(u-.63)*ch,.006,f)); l=max(l,ln(abs(fract(x/rb)-.5)*rb,.0025,f)*.55); if(nq.y>0.) l=max(l,ln(abs(u-.40)*ch,.0025,f)*.5); else { vec2 q=vec2((fract(x/rb)-.0)*rb-rb*.5,(u-.40)*ch); q=vec2(abs(fract(x/rb+.5)-.5)*rb,(u-.40)*ch); l=max(l,ln(abs(length(q*vec2(1.,.62))-.16),.003,f)*.7*step(k,60.)); } a*=1.-.50*l; if(nq.y>0.&&u>.63) a*=.97; } } }
  else if(m==70){ a=uG[77].w>.5?uG[77].rgb:vec3(.088,.088,.085); a*=.92+.16*nz.r; ro=.80; me=0.; float n=floor(6.2832*floor(r*4.+.5)*.25/.0046), z=vP.z/.0040; vec2 q=vec2(th*n/6.2832+.5*mod(floor(z),2.),z); q=fract(q)-.5; float k=fad(f,.0046); a*=mix(.80,1.-.92*smoothstep(.36,.26,length(q)),k); // 1.5 mm holes in rows; from further away only the darker tone is left
    float t3=abs(fract(th/6.2832*3.+.25)-.5)/3.*6.2832*r; a*=1.-.45*ln(t3,.003,f); a*=1.-.4*ln(abs(s-.5)*(vC.w-vC.z),.0025,f); if(s>.90){ a=mix(a,vec3(.055,.052,.048),.8); ro=.55; } a*=1.-.5*ln(abs(s-.90)*(vC.w-vC.z),.003,f); }
  else if(m==71){ float gr=texture(uNoise,vec2(th*.55,s*2.1+r*1.7)).r, g2=texture(uNoise,vec2(th*3.1,r*9.+vP.z*7.)).g; a=vec3(.76,.765,.77)*(.96+.08*gr); me=1.; ro=.33+.10*(gr-.4)+.07*(g2-.4)+.10*smoothstep(.22,.0,s); a*=1.-.10*smoothstep(.62,.80,nf.r)*fad(f,.05); float L=vC.w-vC.z,e=(1.-s)*L-.022, ph=(fract(th*floor(r*6.2832/.032)/6.2832)-.5)*.032; a*=1.-.35*(1.-smoothstep(.0022,.0022+f,length(vec2(e,ph))))*fad(f,.012); }
  else if(m==72||m==77){ float st=texture(uNoise,vec2(th*1.3,vP.z*.35)).r, s2=texture(uNoise,vec2(th*5.,vP.z*.8+.4)).g, amt=uG[76].x>0.?uG[76].x:.8; float n=uG[76].z>1.?uG[76].z:15., pe=0., q=0.; if(m==77){ q=th*n/6.2832; pe=fract(sin(floor(q)*17.3)*91.7); q=abs(fract(q)-.5); q=(.5-q)*6.2832*r/n; }
    float t=clamp(mix(.15,1.02,s)+(st-.5)*.55+(s2-.5)*.2+(pe-.5)*.18,0.,1.); a=mix(vec3(.47,.45,.43),heatT(t),amt)*(.88+.24*s2); if(m==77) a*=.78+.18*pe; me=1.; ro=.44+.20*(st-.4)+(m==77?.05:0.); float so=(uG[76].y>0.?uG[76].y:.5)*(smoothstep(.90,1.,s+(s2-.5)*.08)*.7+smoothstep(.6,.1,w)*1.1); a=mix(a,vec3(.028,.025,.023),clamp(so,0.,.92)); me=mix(me,.2,clamp(so,0.,.9)); ro=mix(ro,.78,clamp(so,0.,1.)); if(m==77) a*=1.-.65*ln(q,.003,f); else { a*=1.-.35*ln(abs(s-.33)*(vC.w-vC.z),.003,f); } }
  else if(m==73){ float st=texture(uNoise,vec2(th*1.1,vP.z*.5)).r; a=mix(vec3(.175,.155,.14),vec3(.112,.095,.094),clamp(s+(st-.5)*.6,0.,1.))*(.85+.3*nf.r); me=.75; ro=.58+.14*(st-.4); a*=1.-.35*ln(abs(s-.35)*(vC.w-vC.z),.003,f); }
  else if(m==74){ float k=clamp(r/max(vC.w,.01),0.,1.); a=vec3(.44,.435,.43)*(.93+.14*texture(uNoise,vec2(r*2.3,vC.z*.4+th)).r)*mix(.45,1.,smoothstep(.30,.70,k)); me=1.; ro=.38; a=mix(a,vec3(.62,.62,.61),1.-smoothstep(.04,.07,vC.z)); ro=mix(ro,.30,1.-smoothstep(.04,.07,vC.z)); }
  else if(m==75){ float e=1.-smoothstep(.085,.10,vC.z); a=mix(vec3(.026,.027,.029),vec3(.66,.65,.63),e); me=e; ro=mix(.40,.36,e); coat=mix(.25,0.,e); }
  else if(m==76){ a=uG[76].w>0.?vec3(uG[76].w):vec3(.28,.285,.29); a*=.94+.12*nz.r; ro=.58; me=0.; a*=1.-.35*ln(abs(fract(vP.z*1.1)-.5)/1.1,.003,f); }
  else if(m==78||m==79){ vec3 h=vP-vC.xyz; float R=max(vC.w,.01), q=length(h.yz)/R, t=atan(h.z,h.y), g=f/R; if(m==78){ float nh=uG[79].x>0.?uG[79].x:10., du=texture(uNoise,h.yz*2.3).r; a=vec3(.56,.57,.57)*(.94+.1*nz.r); ro=.40; me=0.; coat=.3; float v=abs(h.x)>0.?1.:1.;
        if(nh>1.){ float ph=(fract(t*nh/6.2832)-.5)*6.2832/nh; vec2 c=vec2(q*cos(ph)-.66,q*sin(ph)); float d=length(c)-min(.115,1.05/nh); a=mix(a,vec3(.012),1.-smoothstep(-g,g,d)); a*=1.-.25*ln(abs(d),.012,g); float ps=(fract(t*nh/3.1416)-.5)*3.1416/nh; float b=length(vec2(q*cos(ps)-.40,q*sin(ps)))-.022; a=mix(a,vec3(.16,.155,.15),1.-smoothstep(-g,g,b)); a*=1.-.5*ln(abs(q-.24),.008,g); a*=1.-.35*ln(abs(q-.90),.010,g); if(q<.22) a*=.55; }
        float bd=clamp((.30+.9*du)*smoothstep(.25,.75,q)*.75*dirt,0.,.85); a=mix(a,a*vec3(.33,.27,.22),bd); ro=mix(ro,.75,bd); coat*=1.-bd; }
      else { float x=abs(h.x), tr=smoothstep(.90,.94,q); a=mix(vec3(.022,.0215,.021),vec3(.040,.039,.037)*(.8+.4*nf.r),tr); ro=mix(.70,.90,tr); float W=max(R*.5,.05), gr=0.; for(int i=0;i<2;i++) gr=max(gr,ln(abs(x-R*(i==0?.075:.21)),R*.011,f)); a*=1.-.8*gr*tr; a*=1.-.4*ln(abs(q-.80),.006,g)*(1.-tr); a=mix(a,vec3(.10,.085,.065),.16*smoothstep(.45,.75,nz.r)*dirt*tr); } }
  else if(m==80){ a=vec3(.62,.63,.65); me=1.; ro=.09+.05*nz.r; }
  else if(m==81){ a=uG[78].w>.5?uG[78].rgb:vec3(.46,.47,.45); a*=.88+.24*nz.r; ro=.60; me=0.; a=mix(a,vec3(.09,.075,.055),clamp(.5*dirt*smoothstep(.40,.75,nf.r),0.,.6)); }
  else if(m==82){ a=vec3(.60,.61,.61)*(.95+.1*nz.r); ro=.40; me=0.; coat=.55; float g=clamp(smoothstep(.45,.72,texture(uNoise,vec2(vP.x*3.+vP.z*2.7,vP.y*.55)).r)*.22*dirt*smoothstep(.35,.65,nf.r+.1),0.,.7); a=mix(a,a*vec3(.34,.29,.24),g); ro=mix(ro,.7,g); coat*=1.-g; }
  else if(m==83){ a=vec3(.020,.020,.021); ro=.58; me=0.; }
  else if(m==84){ a=vec3(.30,.31,.32); coat=1.; ro=.06; }
  else if(m==85){ float b=texture(uNoise,vP.zy*vec2(.5,6.)+vP.x*3.).r; a=vec3(.56,.555,.54)*(.86+.22*nz.r); me=1.; ro=.44+.16*(nz.g-.4)+.08*(b-.5); a=mix(a,vec3(.16,.13,.10),clamp(.45*dirt*smoothstep(.42,.70,nf.g*.4+nz.b*.6),0.,.6)); }
  else if(m==86){ a=vec3(.024,.022,.020)*(.8+.5*nf.r); ro=.86; me=0.; }
  else if(m==87){ a=mix(vec3(.19,.125,.085),vec3(.13,.115,.105),nz.r)*(.75+.5*nf.g); me=.35; ro=.66; }
  else if(m==88){ a=vec3(.72,.55,.29)*(.85+.25*nz.r); me=1.; ro=.34+.1*nf.r; }
  if(uAb>.01&&(m==73||m==77||m==86)) em+=vec3(1.,.30,.07)*uAb*smoothstep(.55,.02,w)*.9/max(uLightCol.w,.05); // reheat lights up its own pipe
  if(m==60||m==62){ float gl=clamp(uG[60].w,0.,1.); ro=mix(.70,.32,gl); float k=uG[73].x; if(uG[80].x>0.&&m==60&&abs(nq.y)>.30){ // cloth over ribs: it sags between them, a glued tape sits on each
      float x=abs(vL.x), pr=uG[80].x, u=fract(vL.x/pr+.5)-.5, d=abs(u)*pr; if(x>uG[80].w){ float sl=sin(u*6.2832)*uG[80].y*6.2832/pr; gN+=M*vec3(sl*sign(nq.y),0.,0.)*(1.-smoothstep(.3,.8,f/pr)); float tp=1.-smoothstep(uG[80].z,uG[80].z+f,d); a*=1.+.045*tp; a*=1.-.22*ln(abs(d-uG[80].z),.0012,f); } }
    if(k>.5&&m==60){ float lw=uG[73].z>0.?uG[73].z:.0022, y=vL.y, z=vL.z, x=abs(vL.x), d=1., q=0., c; bool fl=abs(nq.y)>.72&&x>(uG[71].y>0.?uG[71].y:.75); // sheets of unequal size: rows with their own offset
      if(fl){ c=floor(x/.92); float J=(c+.5+.28*sin(c*7.1+1.))*.92; d=abs(x-J); if(x<J) c-=1.; float zz=z*.72+sin(c*5.3)*.31; q=c*7.+floor(zz+.5); d=min(d,abs(fract(zz)-.5)/.72); } else { c=floor(z/.86); float J=(c+.5+.30*sin(c*12.9))*.86; d=abs(z-J); if(z<J) c-=1.; float yy=y*1.35+sin(c*3.7)*.33; q=c*5.+floor(yy+.5)+40.; if(x>.25&&fract(sin(c*7.7)*91.)>.35) d=min(d,abs(fract(yy)-.5)/1.35); }
      a*=1.-min(uG[73].y*3.2,.6)*ln(d,lw,f); a*=.975+.05*fract(sin(q*17.3)*437.); a*=1.-.10*smoothstep(.05,.0,d)*nz.g*wear*2.; }
    if(wear>0.&&m==62||wear>.3){ float k2=smoothstep(.70-.10*wear,.76-.06*wear,nf.r*.55+nz.r*.45)*wear; a=mix(a,vec3(.40,.395,.38),k2*.7); me=mix(me,.8,k2*.7); ro=mix(ro,.48,k2); } }
}
void main(){ COVER(-1,1.); vec3 N=normalize(vN);`);
  // a skin that is seen from its back, for instance the inside of a duct: here it is no edge of the outline that has to be bent, the normal is simply turned round
  P('int m=int(vM+.5); vec3 a=vec3(.6); float ro=.4,me=0.;', 'if(uG[75].x>.5&&uAcP.x<.5&&vUV.x<-8.&&dot(fn,vN)<-.5*length(fn)) N=-normalize(vN); vec4 O=dot(N,vN)>=0.?vOp:vOm; O.w=mix(1.,O.w*O.w,uAoK); int m=int(vM+.5); vec3 a=vec3(.6); float ro=.4,me=0.;');
  P('bool in0=uAcP.x>.5;', 'bool in0=uAcP.x>.5; fin=uG[75].x>.5&&(!in0||m>=70||(m>=30&&m<=39)||((m==60||m==62)&&abs(vL.x)>1.)); if(!fin) O=vec4(0.,0.,0.,1.);');
  P('if(uG[73].x>.5&&m==60){', 'if(uG[73].x>.5&&m==60&&!fin){');
  P('f=smoothstep(-.10,.10,h-(n1-.5)*1.5', 'f=smoothstep(fin?-.34:-.10,fin?.34:.10,h-(n1-.5)*1.5'); // mottling: sprayed, not cut out
  P('float ch=abs(uAcP.x)<.25?1.-uAcP.w:0.;', 'if(fin) skinM(m,N,vd,O.w,a,ro,me,coat,em,gN); float ch=abs(uAcP.x)<.25?1.-uAcP.w:0.;');
  P('vec3 er=cu&&!gloss?mirror(', 'vec3 er=cu&&!gloss&&!fin?mirror('); P('if(gloss){ vec2 wv=', 'if(gloss&&!fin){ vec2 wv=');
  P('if(cu){ vec3 od=vec3(0),os=vec3(0);', `if(fin){ if((m==74||m==75)&&uAcP.x>-.5) sh=uAcP.y*shA(vRel+N*.05,.0022); /* thin blades close to each other: further away from the surface, otherwise specks of sun */ vec3 d0=dif,s0=sp,r0=re; float g=clamp(coat,0.,1.), gls=step(1.5,coat), w=O.w, rs=me>.5?ro:mix(max(ro,.2),.075+gls*-.03,g), wet=uWx.x*(1.-me)*(in0?0.:1.)*smoothstep(.2,.8,w); rs=clamp(rs+gR*(me>.5?0.:.8),.04,.95); rs=mix(rs,min(rs,.14),wet*.6); dif*=1.-.18*wet*(1.-g);
    vec3 G=N; if(g>.3&&gls<.5){ vec2 wv=texture(uNoise,vec2(vL.z*.21+vL.x*.07,vL.y*.33+vL.x*.11)).ba-.5; G=normalize(N+vec3(wv.x,wv.y,-wv.x)*.020*g); if(uAcP.x<.5) G=fc(G,vd); }
    float nv=max(dot(G,V),0.), nl2=max(dot(N,uLight.xyz),0.), eng=m==3||(m>=37&&m<=39)||(m>=70&&m<=77)||m==86?1.:0.; vec3 dx=dFdx(N),dy=dFdy(N); float al2=rs*rs; al2=sqrt(al2*al2+min(.5*(dot(dx,dx)+dot(dy,dy)),.12)); float r2=sqrt(al2); // a strong bend inside a pixel is like roughness: no sparkling
    vec3 B=dot(O.xyz,O.xyz)>.01?normalize(O.xyz):N, sun=uLightCol.rgb*sh*(uAcP.x<-.5?smoothstep(.02,.22,w):1.), sky=amb(normalize(mix(B,N,w)+N*.01)), fill=(uAmbUp.rgb+uAmbDn.rgb)*.5*w*(eng>.5?.15:.42)+sun*w*(1.-w)*(eng>.5?.015:.05); // fill: what the neighbouring parts throw back
    a*=1.-.17*g*(1.-me)*smoothstep(.25,.65,dot(a,vec3(.33))); if(gls>.5) a+=vec3(.009,.011,.013); vec3 F0=mix(vec3(gls>.5?.11:.042),a,me); vec2 ab=ebr(max(r2,.05),nv); vec3 R2=reflect(vd,G); R2=normalize(mix(R2,N,r2*r2*.6)); float op=1.; if(w<.97){ float c0=acos(sqrt(clamp(1.-w,0.,1.))), ph=acos(clamp(dot(R2,B),-1.,1.)), lo=.10+r2*.55; op=mix(1.-smoothstep(c0-lo,c0+lo,ph),1.,smoothstep(.80,.97,w)); }
    vec3 Fr=F0*ab.x+ab.y; dif=a*(1.-me)*(1.-min(Fr.g,.6)*(me>.5?0.:1.))*(uLightCol.rgb*0.+sun*nl2/PI+sky*w+fill)*(1.-.18*wet*(1.-g));
    vec3 H=normalize(V+uLight.xyz); vec3 Fs=F0+(1.-F0)*pow(1.-max(dot(H,V),0.),5.); sp=sun*Fs*(ggx(G,V,uLight.xyz,max(r2,.055))*(g>.3&&me<.5?.8:1.)+(g>.3&&me<.5?.2*ggx(N,V,uLight.xyz,.28):0.));
    re=blurred(G,R2,vd,r2,m>=70&&m<=77?4:m,op,fill)*Fr; od_k=smoothstep(0.,.5,w); if(in0&&(m==60||m==62)){ float k=smoothstep(1.,1.7,abs(vL.x)); dif=mix(d0,dif,k); sp=mix(s0,sp,k); re=mix(r0,re,k); } } // from the cockpit the painted skin close to it keeps the light of the cockpit
  if(cu){ vec3 od=vec3(0),os=vec3(0);`);
  P('dif+=a*od*(1.-me); sp+=os; }', 'dif+=a*od*(1.-me)*od_k; sp+=os*od_k; }');
  P('float sh=uAcP.y; if(uAcP.x>-.5)', 'float od_k=1.; float sh=uAcP.y; if(uAcP.x>-.5)');
  // canopy from outside: sky and ground in it, more of it at flat angles, and the tint of the glass
  P('float F=.04+.75*pow(1.-abs(dot(N,vd)),3.5); o=vec4(env(', 'if(uG[75].x>.5){ if(dot(N,vd)>0.) N=-N; float c5=.04+.96*pow(1.-abs(dot(N,vd)),5.); c5=2.*c5/(1.+c5); int k=c5<.28?1:c5<.55?2:c5<.80?3:4; vec3 q=blurred(N,reflect(vd,N),vd,.05,61,1.,vec3(0.))*c5+uLightCol.rgb*uAcP.y*ggx(N,-vd,uLight.xyz,.06)*c5*(uAcP.x<-.5?1.:shA(vRel+N*.03,.0014))+(uG[81].w>0.?uG[81].rgb*uG[81].w:vec3(.010))*(uAmbUp.rgb+uAmbDn.rgb); o=vec4(min(q*4./float(k),vec3(60.)),1.); COVER((1<<k)-1,float(k)*.25); return; } float F=.04+.75*pow(1.-abs(dot(N,vd)),3.5); o=vec4(env(');
};
