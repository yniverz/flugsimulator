// Shaders of the real world (multiplayer server with a map, see server/map): variants of the ground, the trees and the sky, made from the text of the original after all other patches.
// Coordinates on the ground are metres from a moving origin (uOrg, always a multiple of 81,920 m), so that they stay small and exact anywhere on the map. The textures of the ground are used in a circle: what leaves
// the 82 km around the plane on one side is overwritten with what comes in on the other. Two coarser levels lie around them: far (328 km) and the whole region.
module.exports = R => R['shaders.js'].push(
  // things that are stored relative to the corner of their tile; 0 in the invented world
  ['uniform int uPass; uniform vec4 uCasV; out vec3 vRel,vN,vL,vLN,vO;', 'uniform vec3 uOff; uniform int uPass; uniform vec4 uCasV; out vec3 vRel,vN,vL,vLN,vO;'], ['+(aI.xyz-uCam.xyz)', '+(aI.xyz+uOff-uCam.xyz)'], ['uniform sampler2D uPath; out vec3 vC;', 'uniform sampler2D uPath; uniform vec3 uOff; out vec3 vC;'], ['vec3 rel=aP.xyz-uCam.xyz, cd=aD.xyz;', 'vec3 rel=aP.xyz+uOff-uCam.xyz, cd=aD.xyz;'],
  [t => t + `
const cutR = (s, a, b, r) => { const i = s.indexOf(a), j = s.indexOf(b, i + a.length); if (i < 0 || j < 0 || s.indexOf(a, i + 1) >= 0) throw new Error('real world, cut does not fit: ' + a.slice(0, 60)); return s.slice(0, i) + r + s.slice(j); };
const fixR = (s, l) => { for (const [a, b] of l) { if (s.split(a).length !== 2) throw new Error('real world, patch does not fit (' + (s.split(a).length - 1) + '): ' + a.slice(0, 70)); s = s.replace(a, () => b); } return s; };
// patterns that repeat every sc metres go on without a jump when the origin moves; noise that never repeats uses the position on the map (W)
const patR = s => s.replace(/texture(Lod)?\\(uNoise,w\\/([\\d.]+)/g, (q, l, n) => 'texture' + (l || '') + '(uNoise,w/' + n + '+fract(uOrg/' + n + ')').replace(/fbm\\(w\\//g, 'fbm(W/');
const REAL_G = \`
#define uOrg vec2(uMisc.z,uLLDir.w)
#define W (w+uOrg)
uniform vec4 uWin,uFW,uFo,uOv; uniform sampler2D uFar,uOvH; // inner edges of the near and the far level; offset of the far level; place and size of the overview
float inR(vec4 r,vec2 w,float b){ vec2 d=min(w-r.xy,r.zw-w); return clamp(min(d.x,d.y)/b,0.,1.); }
float hFar(vec2 w){ return textureLod(uFar,(w+uFo.xy)/327680.+uFo.z,0.).r; }
float hOv(vec2 w){ return textureLod(uOvH,(w-uOv.xy)/uOv.zw,0.).r; }
\`;
const REAL_H = \`uniform highp sampler2D uHgt; uniform float uCell; uniform int uN;
float hNear(vec2 w){ vec2 t=(w+HALF)/uCell; vec2 f=fract(t); ivec2 i=ivec2(floor(t)); int m=uN-1; return mix(mix(texelFetch(uHgt,i&m,0).r,texelFetch(uHgt,(i+ivec2(1,0))&m,0).r,f.x),mix(texelFetch(uHgt,(i+ivec2(0,1))&m,0).r,texelFetch(uHgt,(i+1)&m,0).r,f.x),f.y); }
float H(vec2 w){ float n=inR(uWin,w,2500.); if(n>=1.) return hNear(w); float f=inR(uFW,w,9000.), h=f<=0.?hOv(w):f>=1.?hFar(w):mix(hOv(w),hFar(w),f); return n<=0.?h:mix(h,hNear(w),n); }
\`;
// roads and paved ground are painted from above into three square pictures around the camera (0.5, 2 and 8 m per point), used in a circle like the ground itself.
// red: asphalt; green: gravel, together with red concrete; blue: streams, .35 a taxiway, .18 a building (keeps the trees away). Close to the camera the exact shapes of core/linenet.h take over (net)
const REAL_C = \`uniform sampler2DArray uRoad; uniform vec4 uClip[3];
\`;
const VS_CLIP = GL_HEAD + \`layout(location=0) in vec4 aA; layout(location=1) in vec4 aB; uniform vec4 uQ; uniform float uTx; uniform int uMode; out vec2 vP; flat out vec4 vA; flat out vec2 vB; // uQ: shift and scale to the picture; uTx: metres per point
void main(){ vec2 p; vA=aA; vB=aB.xy; vec2 c=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);
  if(uMode==3||uMode==4){ float r=uMode==3?aB.x+80.:80.; vec2 d=aA.zw-aA.xy; float l=max(length(d),1e-3); d/=l; p=(aA.xy+aA.zw)*.5+d*c.x*(l*.5+r)+vec2(-d.y,d.x)*c.y*r; if(uMode==3?abs(aB.y-11.)>.5:aB.x>.5) p=vec2(-1e6); } else if(uMode==5){ vec2 h=aB.xz*.5+80.; vB=aB.xz; if(aB.x*aB.z<700.) h=vec2(0); float s=sin(aA.w),k=cos(aA.w); vec2 q=c*h; vP=q; p=aA.xz+vec2(k*q.x-s*q.y,s*q.x+k*q.y); gl_Position=vec4((p*uQ.z+uQ.xy)*2.-1.,0.,1.); return; }
  else if(uMode==0){ float r=aB.x+uTx*1.5; vec2 d=aA.zw-aA.xy; float l=max(length(d),1e-3); d/=l; p=(aA.xy+aA.zw)*.5+d*c.x*(l*.5+r)+vec2(-d.y,d.x)*c.y*r; } else if(uMode==1||uMode==6){ p=aA.xy; vB=vec2(0.,aB.x); if(uMode==6&&aB.x>.5) p=vec2(-1e6); } else { vec2 h=aB.xz*.5+1.2+uTx*.5; float s=sin(aA.w),k=cos(aA.w); vec2 q=c*h; p=aA.xz+vec2(k*q.x-s*q.y,s*q.x+k*q.y); }
  vP=p; gl_Position=vec4((p*uQ.z+uQ.xy)*2.-1.,0.,1.); }\`;
const FS_CLIP = GL_HEAD + \`in vec2 vP; flat in vec4 vA; flat in vec2 vB; uniform float uTx; uniform int uMode; out vec4 o;
void main(){ if(uMode>2){ float e=0.; if(uMode==5){ vec2 b=max(abs(vP)-vB*.5,0.); e=length(b); } else if(uMode<5){ vec2 d=vA.zw-vA.xy,q=vP-vA.xy; e=length(q-d*clamp(dot(q,d)/max(dot(d,d),1e-6),0.,1.))-(uMode==3?vB.x:0.); } vec2 v=clamp(1.-max(e,0.)/vec2(80.,40.),0.,1.); o=vec4(uMode==4||uMode==6?v.x:0.,v.y,0.,0.); return; } // how close: red an apron (0 from 80 m on), green anything paved or a large building (0 from 40 m on)
  if(uMode==2){ o=vec4(0,0,.18,0); return; } if(uMode==1){ o=vB.y<.5?vec4(1.,.6,.35,0.):vec4(1.,0.,0.,0.); return; } vec2 d=vA.zw-vA.xy,q=vP-vA.xy; float l=dot(d,d),t=l>0.?clamp(dot(q,d)/l,0.,1.):0.,r=length(q-d*t),k=vB.y; float c=clamp((min(r+uTx*.5,vB.x)-max(r-uTx*.5,-vB.x))/uTx,0.,1.); if(r-uTx*.5>vB.x) c=0.;
  o=k<6.5||k>7.5&&k<8.5?vec4(c,0.,0.,0.):k<7.5?vec4(0.,c*.8,0.,0.):k<9.5?vec4(c*.45,c,0.,0.):k<10.5?vec4(0.,0.,c,0.):k<11.5?vec4(c,0.,c*.35,0.):vec4(0.,c*.3,c*.13,0.); }\`;
const FS_CLOS = GL_HEAD + \`uniform sampler2D uS; uniform float uTx; out vec4 o; // closes the gaps between aprons, taxiways and halls: grown by R and shrunk again. Red: how close an apron is; green: metres inside (.5 the edge, 32 m the whole range)
void main(){ const float R=26.; ivec2 p=ivec2(gl_FragCoord.xy),m=textureSize(uS,0)-1; vec4 t=texelFetch(uS,p,0); o=vec4(t.r,0.,0.,0.); if((1.-t.r)*80.>79.) return; float F=1e3; int s=uTx<3.?2:1,n=int(ceil(R/(uTx*float(s)))); for(int j=-n;j<=n;j++) for(int i=-n;i<=n;i++){ float l=length(vec2(i,j))*uTx*float(s); if(l>R+2.) continue; float e=(1.-texelFetch(uS,(p+ivec2(i,j)*s)&m,0).g)*40.; if(e>R-uTx*2.) F=min(F,l+max(R-e,0.)); } o.g=clamp(.5+(F-R)/32.,0.,1.); }\`;
const VS_TERR_R = cutR(VS_TERR, 'uniform highp sampler2D uHgt;', 'void main(){', REAL_G + REAL_H + 'uniform int uPass; out vec3 vRel; out vec2 vW;\\n');
const FS_SURF_R = fixR(FS_SURF, [['texelFetch(uB,clamp(c,ivec2(0),ivec2(uN-1)),0)', 'texelFetch(uB,c&(uN-1),0)']]);
const meadR = s => s.replace('#ifndef REALG', () => \`#define REALG
#define GORG uOrg
#define MOWN (mix(smoothstep(.7,3.1,gVerge),1.,step(20.,fp))*mownR(w))
float mownR(vec2 w){ float k=1.; for(int i=0;i<uNR;i++){ vec2 d=w-uRA[i].xy; float a=uRA[i].z; vec2 q=abs(vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a)))))-vec2(uRA[i].w,uRB[i].x); k=min(k,smoothstep(62.,96.,max(q.x,q.y))); } return k; }
#ifndef REALG\`);
let terrR = FS_TERR('//LAYOUT\\n'); const MEAD_R = meadR(terrR.slice(terrR.indexOf('#ifndef REALG'), terrR.indexOf('void main(){ float dist='))); // the cuts below would take it away
terrR = cutR(terrR, '//LAYOUT', 'float kl(float v)', REAL_G + 'uniform sampler2D uMat2,uFarM,uFarM2,uOvM; uniform vec4 uRA[8],uRB[8]; uniform int uNR; // runways: middle, direction, half length; half width, surface, first line of lettering, height of the lettering\\n' + REAL_C);
terrR = cutR(terrR, 'void airport(int i,vec2 w', 'void main(){ float dist=', \`void runway(int i,vec2 w,float fp,inout vec3 alb,inout float rough,inout float grassy){
  vec2 d=w-uRA[i].xy; float a=uRA[i].z,hl=uRA[i].w,hw=uRB[i].x; vec2 q=vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a)))); vec2 o=abs(q)-vec2(hl,hw); if(max(o.x,o.y)>90.) return;
  gF=max(vec2(abs(dot(gX,vec2(sin(a),-cos(a))))+abs(dot(gY,vec2(sin(a),-cos(a)))),abs(dot(gX,vec2(cos(a),sin(a))))+abs(dot(gY,vec2(cos(a),sin(a))))),.01); float big=step(20.,hw), n=tn(w,61.).r, n2=tn(w,7.3).r;
  float inz=smoothstep(85.,45.,max(o.x,o.y)), mow=.5+.5*sign(sin(q.y*.21)); vec3 gr=mix(vec3(.060,.086,.026),vec3(.076,.101,.032),mow*sat(1.-fp/8.)*.7)*(.62+.45*n+.30*tn(w,330.).r); gr=mix(gr,vec3(.125,.115,.058),smoothstep(.52,.8,tn(w,140.).r)*.45); alb=mix(alb,gr,inz*(1.-step(.5,1.-grassy))); 
  float rw=box(q,vec2(hl,hw),fp); if(rw<=0.) return;
  if(uRB[i].y<.5){ vec3 c=mix(vec3(.074,.104,.034),vec3(.088,.112,.042),mow)*(.7+.35*n+.2*n2); c=mix(c,vec3(.13,.115,.062),exp(-pow(q.y/(hw*.28),2.))*(.35+.5*n2)); float e=max(cvL(abs(q.y)-hw+.4,.35,gF.y)*cvL((fract(q.x/60.)-.5)*60.,2.5,gF.x),cvL(abs(q.x)-hl+.5,.45,gF.x)*step(hw*.45,abs(q.y))); alb=mix(alb,mix(c,vec3(.62),e*.8),rw); return; }
  vec3 c=mix(cAsph*(.85+.5*n+.18*n2),vec3(.19,.185,.175)*(.82+.28*n+.12*n2),step(1.5,uRB[i].y)); float sgn=q.x<0.?1.:-1., u=hl-abs(q.x), v=q.y*sgn; if(uRB[i].y>1.5){ vec2 j=abs(fract(q/7.5)-.5)*7.5; c*=1.-.22*sat((.05-3.75+max(j.x,j.y))/max(fp,.05)+1.)*sat(1.-fp*2.); }
  float rub=exp(-pow((u-330.*mix(.45,1.,big))/170.,2.))*(exp(-pow((abs(q.y)-3.2)/1.7,2.)))*smoothstep(700.,1300.,hl*2.); c*=1.-.62*rub*(.6+.6*n2);
  float m=line(q.y,.24*mix(.7,1.,big),gF.y)*cvL((fract(q.x/50.+.2)-.5)*50.,15.,gF.x)*step(95.,u); if(big>.5) m=max(m,line(abs(q.y)-hw+1.4,.45,gF.y));
  if(hw>8.){ float st=box(vec2(u-21.,0),vec2(15.,hw-2.2),fp)*cvL(mod(abs(q.y)-1.6,3.6)-1.8,.9,gF.y)*step(1.6,abs(q.y)); m=max(m,st); }
  float ay=mix(180.,320.,big); if(hl>400.) m=max(m,box(vec2(u-ay,abs(q.y)-hw*.36),vec2(mix(12.,24.,big),mix(1.2,3.,big)),fp));
  if(big>.5&&hl>800.) for(int k=0;k<3;k++) m=max(m,box(vec2(u-(k==0?170.:k==1?500.:650.),abs(q.y)-8.-float(2-k)*1.3),vec2(11.,k==2?.9:2.4),fp));
  vec2 dq=vec2(v/(min(hw,24.)*.62)+.5,(u-44.)/uRB[i].w); if(all(greaterThan(dq,vec2(0)))&&all(lessThan(dq,vec2(1)))){ float idx=uRB[i].z+(q.x<0.?0.:1.); m=max(m,textureLod(uDig,vec2(dq.x,(idx+dq.y)/16.),max(log2(fp*9.),0.)).r); }
  c=mix(c,vec3(.62)*(.75+.3*n2),m*(.88-.35*rub)); alb=mix(alb,c,rw); rough=mix(rough,.7,rw); grassy*=1.-rw; }
\`);
terrR = cutR(terrR, 'void main(){ float dist=', 'vec3 vd=vRel/dist;', MEAD_R + \`uniform highp usampler2DArray uLine; uniform vec4 uLV[4]; // exact shapes of roads, see core/linenet.h: corner of the tile in this layer, first texel of its pieces (0: none)
uvec4 LT(int i,int l){ return texelFetch(uLine,ivec3(i&1023,i>>10,l),0); }
float crs(vec2 a,vec2 b){ return a.x*b.y-a.y*b.x; }
float fw(vec2 n){ return max(abs(dot(gX,n))+abs(dot(gY,n)),.004); }
float dash(float a,float on,float off,float f){ float k=on+off; return cvL((fract(a/k)-.5)*k,on*.5,min(f,k)); } // on: length of a dash
vec3 slabs(vec2 w,float fp,vec4 nA,vec4 nB,float near){ // concrete of an apron: slabs along the next runway, joints, oil and rubber
  float a=uNR>0?uRA[0].z:0.; vec2 q=vec2(dot(W,vec2(sin(a),-cos(a))),dot(W,vec2(cos(a),sin(a))))/7.5, j=abs(fract(q)-.5)*7.5; vec2 h=hash2(ivec2(floor(q))); vec3 c=vec3(.205,.200,.188)*(.80+.22*nB.r+.16*nA.g)*(1.+(.16*h.x-.08)*sat(1.5-fp)); float n=textureLod(uNoise,w/3.1+fract(uOrg/3.1),max(3.5,log2(fp*165.))).r, o=textureLod(uNoise,w/9.7+fract(uOrg/9.7),max(4.,log2(fp*53.))).g;
  c*=1.-.34*sat((max(j.x,j.y)-3.75+.03)/max(fp,.03)+1.)*min(1.,.09/max(fp,.03)); c*=1.-.30*smoothstep(.58,.85,o)*(.7+.3*n); c*=.96+.08*n; return mix(c,c*vec3(1.05,1.,.92),h.y*.6); }
bool net(vec2 w,float bu,float ap,float fill,vec4 nA,vec4 nB,inout vec3 alb,inout vec2 rg,inout float pvd,inout float hard){ // bu: built-up; ap: metres to an apron; fill: ground between apron, taxiway and hall
  int l=-1; vec2 p=vec2(0); for(int k=0;k<4;k++){ if(uLV[k].z<1.) continue; p=w-uLV[k].xy; if(p.x>=0.&&p.y>=0.&&p.x<5120.&&p.y<5120.){ l=k; break; } } if(l<0) return false;
  ivec2 ic=ivec2(p/10.); int ci=ic.y*512+ic.x; uint ce=LT(ci>>2,l)[ci&3]; int n=int(ce>>20u&255u), o=int(ce&0xFFFFFu)+262144, base=int(uLV[l].z), i=0; float fp=max(length(gX),length(gY)), ff=max(min(length(gX),length(gY)),.005);
  float bu0=bu; vec2 cp=(vec2(ic)+vec2(.371,.437))*10.; int wn[2]=int[2](int(ce>>28u&3u),int(ce>>30u)); vec2 ad=vec2(1e3); vec2 af=vec2(1.);
  for(;i<n;i++){ uint it=LT((o+i)>>2,l)[(o+i)&3]; if((it&0x40000000u)==0u) break; int k=base+int(it&0x3FFFFFFFu)*2; vec4 g=uintBitsToFloat(LT(k,l)); int c=int(LT(k+1,l).y)-20; vec2 d=g.zw-g.xy,q=p-g.xy; float L=max(dot(d,d),1e-6),e=length(q-d*clamp(dot(q,d)/L,0.,1.)),s1=crs(d,cp-g.xy),s2=crs(d,q); if((s1>0.)!=(s2>0.)){ vec2 m=p-cp; if((crs(m,g.xy-cp)>0.)!=(crs(m,g.zw-cp)>0.)) wn[c]+=s2>0.?1:-1; } if(e<ad[c]){ ad[c]=e; af[c]=fw(vec2(-d.y,d.x)/sqrt(L)); } }
  float pk=sat(.5+(wn[1]>0?1.:-1.)*ad.y/af.y), cn=max(sat(.5+(wn[0]>0?1.:-1.)*ad.x/af.x),fill); if(i==n&&pk+cn<=0.) return true; float n1=tn(w,4.3).r, n2=tn(w,1.15).g, cl=sat(1.-ff*2.2); // fine grain of the surface
  if(pk>0.){ vec3 c=vec3(.083,.083,.086)*(.72+.34*n1+.26*nA.g); alb=mix(alb,c,pk); } if(cn>0.) alb=mix(alb,slabs(w,ff,nA,nB,ap),cn); gVerge=min(min(ad.x,ad.y),max(ap-3.,0.)*.5); float pav=max(pk,cn), under=0.; hard=pav; rg.y*=1.-pav; pvd=max(pvd,pav);
  float td=1e3,tl=1e3,tf=1.,lf=1.,big=0.,tg=0.,hm=0.; vec2 tnn=vec2(0); // taxiways
  float bd=1e9,bt=0.; int bi=-1; vec2 br=vec2(0),bn=vec2(0);
  for(;i<=n;i++){ uint it=i<n?LT((o+i)>>2,l)[(o+i)&3]:0x80000000u;
    if((it>>31u)!=0u&&bi>=0){ uvec4 at=LT(bi+1,l); float hw=uintBitsToFloat(at.x),run=uintBitsToFloat(at.z)+bt,lk=uintBitsToFloat(at.w); int c=int(at.y&255u); bool one=at.y>255u; float e=sqrt(bd),fA=fw(bn),fL=fw(vec2(bn.y,-bn.x)),s=dot(br,bn),d=e-hw; if(c!=7&&c!=9&&c!=22) gVerge=min(gVerge,c==11||c==12?max(d-5.,0.)*.55:d);
      if(c==11||c==12){ vec2 nn=br/max(e,1e-3); float kk=hw*1.3*smoothstep(.85,.1,dot(nn,tnn)),h=kk>0.?max(kk-abs(d-td),0.)/kk:0.,nd=min(d,td)-h*h*kk*.25; if(d<td){ tnn=nn; tf=fA; big=hw; tg=c==12?1.:0.; } td=nd; if(e<tl){ tl=e; lf=fA; } }
      else if(c==22){ float m=max(cvL(s-.9,.15,fA),cvL(s-.3,.15,fA)); m=max(m,max(cvL(s+.3,.15,fA),cvL(s+.9,.15,fA))*dash(run,.9,.9,fL)); hm=max(hm,m*step(0.,1.5-abs(s))*step(d,0.)); }
      else if(c==9){ float bl=sat(.5-(e-1.75-.5*n1)/max(fA,.3))*(1.-under); alb=mix(alb,vec3(.128,.112,.098)*(.55+.55*n2+.35*n1),bl); float sl=cvL((fract(run/.6)-.5)*.6,.13,min(fL,.6))*cvL(s,1.3,fA)*(1.-under); alb=mix(alb,vec3(.17,.165,.155),sl*.75); alb=mix(alb,vec3(.035,.025,.02),cvL(abs(s)-.7525,.07,fA)*.8*step(d,.5)); alb=mix(alb,vec3(.34,.33,.32),cvL(abs(s)-.7525,.034,fA)*step(d,.5)); rg.y*=1.-bl; pvd=max(pvd,bl*.5); hard=max(hard,bl*.5); }
      else if(c==7){ float x=e+(n1-.5)*.5, r=cvL(x-.75,.34,max(fA,.15)), a=sat(.5-(d+(n1-.5)*.7)/max(fA,.3))*(1.-pav)*(1.-under); alb=mix(alb,mix(vec3(.165,.140,.105),vec3(.20,.185,.155),lk)*(.62+.38*n1+.35*n2),a*mix(.30+.35*smoothstep(.45,.7,nA.r),1.,r)); rg.y*=1.-a*mix(.25,.95,r); pvd=max(pvd,a*.5*r); hard=max(hard,a*r*.7); }
      else { float a=sat(.5-d/fA), on=c==6?pav:0.; bu=c<2?0.:bu0; if(bu>0.&&c>=2&&c<=5){ float wk=bu*(1.-under)*(1.-pav)*(1.-a), kb=cvL(d-.08,.08,fA), sw=cvL(d-1.10,.95,fA); vec2 t=vec2(run,s)/.5; vec2 tj=abs(fract(t)-.5); alb=mix(alb,vec3(.150,.147,.140)*(.80+.25*n1+.15*nA.r)*(1.-.25*sat((max(tj.x,tj.y)-.47)*30.)*sat(1.-ff*12.)),sw*wk*.95); alb=mix(alb,vec3(.235,.23,.22),kb*wk); rg.y*=1.-max(sw,kb)*wk; pvd=max(pvd,max(sw,kb)*wk); hard=max(hard,wk*sw); }
        if(bu<1.&&c!=8){ float vg=smoothstep(1.5,.2,d+(n1-.5)*1.3)*(1.-bu)*(1.-pav)*(1.-under)*(1.-a); alb=mix(alb,vec3(.150,.132,.088)*(.6+.5*n1+.3*n2),vg*.62); rg.y*=1.-vg*.7; }
        vec3 b=c==0?vec3(.098,.097,.096):c==8?vec3(.165,.155,.142):mix(vec3(.060,.060,.063),vec3(.112,.110,.106),lk); b*=.76+.20*nA.g+.20*n1+.18*n2*cl; // age, grain
        if(c==8){ vec2 t=vec2(run,s)/.22,j=abs(fract(t)-.5); b*=1.-.3*sat((max(j.x,j.y)-.44)*12.)*sat(1.-ff*14.); } else { float lo=c==0?abs(abs(s+1.15)-1.88):abs(s)-hw*.5; float wt=exp(-pow((abs(lo)-.85)/.34,2.)); b*=1.-.10*wt*sat(1.4-fA); b*=1.+.07*exp(-lo*lo*9.)*sat(1.-fA); float pt=step(.90,hash2(ivec2(floor(run/17.+lk*50.),int(lk*999.)+(s>0.?1:0))).x)*step(.3,lk); b*=1.-.16*pt*sat(2.-fA); } // tyre tracks, mended places
        b*=1.-.30*smoothstep(-.55,0.,d)*(c<1?0.:1.); a*=1.-on*.75; alb=mix(alb,b,a); float mk=0., wear=.72+.35*n1-.25*n2*cl, in_=step(d,0.);
        if(c==0){ mk=max(cvL(s+5.05,.15,fA),cvL(s-2.75,.15,fA))*(1.-under); mk=max(mk,cvL(s+1.15,.075,fA)*dash(run,6.,12.,fL)); }
        else if(c<=4&&hw<2.75){ mk=cvL(e-hw+.3,.06,fA)*(1.-under); }
        else if(c<=4){ mk=cvL(s,.06,fA)*(bu>.5?dash(run,3.,6.,fL):dash(run,4.,8.,fL))*(one&&hw<3.2?0.:1.); mk=max(mk,cvL(e-hw+.28,.06,fA)*(1.-under)*(1.-bu)); } else if(on>.5) mk=cvL(e-hw+.1,.06,fA)*(1.-under);
        alb=mix(alb,vec3(.56),min(mk*1.15,1.)*wear*in_); rg.y*=1.-max(a,on); pvd=max(pvd,a); hard=max(hard,a); rg.x=mix(rg.x,.82,a); under=max(under,sat(.5-(d+.35)/fA)); }
      bi=-1; bd=1e9; }
    if(i==n) break; int k=base+int(it&0x3FFFFFFFu)*2; vec4 g=uintBitsToFloat(LT(k,l)); vec2 d=g.zw-g.xy,q=p-g.xy; float L=length(d); d/=L; float t=clamp(dot(q,d),0.,L); vec2 r=q-d*t; float e=dot(r,r); if(e<bd){ bd=e; bt=t; bi=k; br=r; bn=vec2(-d.y,d.x); } }
  if(td<20.){ float a=sat(.5-td/tf), con=smoothstep(.3,.7,fill)*step(big,40.); con=max(con,cn); if(tg>.5){ a=sat(.5-(td+(n1-.5)*.8)/max(tf,.4)); alb=mix(alb,vec3(.105,.118,.048)*(.7+.5*n1),a*.55); rg.y*=1.-.25*a; }
    else { float sh=big>7.?sat(.5-(td-4.)/tf)*(1.-cn):0.; vec3 b=vec3(.083,.083,.085)*(.74+.22*nA.g+.20*n1+.16*n2*cl+.10*nB.r); alb=mix(alb,b*.74,sh*(1.-a)); b*=1.-.16*exp(-pow((tl-3.6)/1.3,2.))*step(7.,big); if(con>0.) b=mix(b,slabs(w,ff,nA,nB,ap)*(1.-.13*exp(-pow((tl-3.4)/1.5,2.))),con); alb=mix(alb,b,a); float hv=max(a,sh); rg.y*=1.-hv; rg.x=mix(rg.x,.8,hv); pvd=max(pvd,hv); hard=max(hard,hv);
      float y=cvL(tl,mix(.075,.11,step(7.,big)),lf); alb=mix(alb,vec3(.03),cvL(tl,.24,lf)*con*.7*a); float ed=big>7.?max(cvL(td+.55,.075,tf),cvL(td+.85,.075,tf))*(1.-con)*(1.-cn):0.; float ym=max(max(y,ed),hm*step(td,-.3)); alb=mix(alb,vec3(.62,.40,.022)*(.85+.25*n1),min(ym*1.15,1.)*a*.92); } }
  return true; }
void main(){ float dist=length(vRel); \`);
terrR = cutR(terrR, 'vec4 s=texture(uSurf,uv); vec4 m=texture(uMat,uv);', 'float h=s.z;', \`float nr=inR(uWin,w,2500.); vec4 s=vec4(0,0,0,1),m=vec4(0); vec2 m2=vec2(0); if(nr<1.){ float f=inR(uFW,w,9000.); vec2 uf=(w+uFo.xy)/327680.+uFo.z, uo=(w-uOv.xy)/uOv.zw; if(f>0.){ s.z=hFar(w); s.xy=vec2(hFar(w+vec2(160.,0))-hFar(w-vec2(160.,0)),hFar(w+vec2(0,160.))-hFar(w-vec2(0,160.)))/320.; m=texture(uFarM,uf); m2=texture(uFarM2,uf).rg; }
    if(f<1.){ vec4 s1=vec4(vec2(hOv(w+vec2(640.,0))-hOv(w-vec2(640.,0)),hOv(w+vec2(0,640.))-hOv(w-vec2(0,640.)))/1280.,hOv(w),1.); s=mix(s1,s,f); m=mix(texture(uOvM,uo),m,f); } }
  if(nr>0.){ vec4 s1=texture(uSurf,uv); s=mix(s,s1,nr); m=mix(m,texture(uMat,uv),nr); m2=mix(m2,texture(uMat2,uv).rg,nr); } const bool outside=false; \`);
terrR = cutR(terrR, '// Landstraßen', '    grassy*=1.-pvd;', \`{ float bare=m2.g*(1.-m.b); alb=mix(alb,rock*mix(vec3(1.05,1.02,.95),vec3(1.),smoothstep(900.,1700.,h)),sat(bare*1.5-(nB.r-.5)*.8)*.85*(1.-sn)); grassy*=1.-.8*bare; }
    if(m.b>.03){ // built-up land: gardens, yards, and from far away the roofs
      float tb=sat(m.b*1.35+(nA.r-.5)*.4), g1=tn(w,41.).r, g2=tn(w,17.).g, dn=smoothstep(.55,1.,textureLod(uMat,uv,4.).b*nr+(1.-nr)*m.b); vec3 lawn=vec3(.060,.083,.027)*(.55+.9*nB.r)*(.75+.5*nA.r), yard=vec3(.150,.146,.138)*(.75+.5*nA.r), roof=mix(vec3(.140,.088,.066),vec3(.140,.136,.132),smoothstep(.42,.58,tn(w,520.).r+(g1-.5)*.6))*(.7+.6*g2);
      vec3 gd=mix(lawn,yard,smoothstep(.62-.32*dn,.74-.30*dn,g1)); float rf=smoothstep(uBldR*.55,uBldR,dist)*(.42+.30*dn); gd=mix(gd,roof,rf*smoothstep(.30,.55,g2+.25*dn)); gd=mix(gd,mix(lawn,roof,rf),sat(fp/45.-.4)); alb=mix(alb,gd,tb); grassy*=1.-.5*tb; pvd=max(pvd,tb*.35*smoothstep(.6,.7,g1)); if(uNight>.01) em+=uNight*tb*(.35+.65*dn)*vec3(1.,.62,.32)*(.0016+.016*smoothstep(6.,24.,fp)*(.3+1.4*g2*g2)); }
    vec4 rc=vec4(0); float rdk=0.; for(int l=0;l<3;l++){ if(uClip[l].w<.5||rdk>.99) continue; vec2 q=abs(w-uClip[l].xy); float e=sat((uClip[l].z-max(q.x,q.y))/(uClip[l].z*.12)); if(e<=0.) continue; float S=uClip[l].w; vec4 t4=textureGrad(uRoad,vec3(w/S,float(l)),gX/S,gY/S); float k=(1.-rdk)*e; rc+=t4*k; rdk+=k; }
    { float wa=sat((rc.b-.45)*2.2), gv=sat(rc.g*1.4)*(1.-wa), as=sat(rc.r)*(1.-wa); if(wa>0.){ alb=mix(alb,mix(vec3(.030,.050,.045),skyCol(normalize(vec3(vd.x,.4,vd.z)))*.10,.4),wa); rough=mix(rough,.5,wa); grassy*=1.-wa; }
      float ap=80.,fill=0.; if(uClip[1].w>.5){ vec2 q=abs(w-uClip[1].xy); if(max(q.x,q.y)<uClip[1].z-8.){ float S=uClip[1].w; vec2 t=textureGrad(uRoad,vec3(w/S,3.),gX/S,gY/S).rg; ap=(1.-t.r)*80.; fill=sat(.5+(t.g-.5)*32./max(fp,.5))*sat(.5+(74.-ap)/max(fp,.5)); } }
      float l0=length(gX),l1=length(gY), ex=smoothstep(1.3,.7,min(l0,l1))*smoothstep(80.,34.,max(l0,l1)); vec3 aN=alb; vec2 rN=vec2(rough,grassy); float pN=pvd,hN=0.; if(ex>0.&&!net(w,sat(m.b*1.6-.35),ap,fill,nA,nB,aN,rN,pN,hN)) ex=0.;
      if(ex<1.){ alb=mix(alb,vec3(.185,.165,.135)*(.7+.35*nB.r+.25*nA.r),gv*(1.-.4*as)); float cc=max(sat(rc.g*1.8)*step(.2,rc.r),fill); as=max(as,fill*(1.-wa)); vec3 ac=mix(vec3(.088,.088,.091),vec3(.21,.205,.195),cc); ac*=.80+.28*nB.r+.16*nA.g; alb=mix(alb,ac,as*mix(1.,.55,sat(rc.g-rc.r))); pvd=max(pvd,max(as,gv*.6)); }
      if(ex>0.){ alb=mix(alb,aN,ex); rough=mix(rough,rN.x,ex); grassy=mix(grassy,rN.y,ex); pvd=mix(pvd,pN,ex); as=mix(as,hN,ex); }
      N=normalize(mix(N,normalize(vec3(-s.x,1.,-s.y)),as*.9)); }
    { float r=sat(m2.r*1.35)*(1.-m.a)*(1.-rdk); alb=mix(alb,vec3(.092,.092,.094)*(.85+.3*nB.r),r*.85); pvd=max(pvd,r); if(uNight>.01) em+=uNight*r*vec3(1.,.72,.42)*.010*m.b; }
\`);
terrR = fixR(patR(terrR), [
  ['vec2 p=w/sc; float k=noised(p*.62+sc).x', 'vec2 p=w/sc+fract(uOrg/sc); float k=noised(W/sc*.62+sc).x'],
  ['vec2 q=(w+vec2(textureLod(', 'vec2 q=(W+vec2(textureLod('], ['vec2 l=vec2(ca*w.x-sa*w.y,sa*w.x+ca*w.y);', 'vec2 wq=W; vec2 l=vec2(ca*wq.x-sa*wq.y,sa*wq.x+ca*wq.y);'], ['(w.x+w.y)/2600.', '(W.x+W.y)/2600.'],
  ['if(m.a>.01) for(int i=0;i<NA;i++) airport(i,w,fp,alb,rough,em,grassy);', 'if(nr>0.) for(int i=0;i<uNR;i++) runway(i,w,fp,alb,rough,grassy);'],
  ['uniform float uTreeR; uniform float uShBlur;', 'uniform float uTreeR,uBldR; uniform float uShBlur;'],
  ['float ts=outside?1.:texture(uTSh,uv).r;', 'float ts=mix(1.,texture(uTSh,uv).r,nr);'],
  ['float wl=h+(nA.r-.5)*.25*nd;', 'float sea=smoothstep(3.,.3,h), wl=.5-m.a+(nA.r-.5)*.10*nd;'], ['float dep=-h; float T=uTime;', 'float dep=mix(4.+(m.a-.5)*22.,(m.a-.5)*12.+max(m.a-.9,0.)*60.,sea); float T=uTime;'],
  ['float fo=smoothstep(1.3,.0,dep+', 'float fo=sea*smoothstep(1.3,.0,dep+'],
  ['fcol*=mix(.55,mix(1.,', 'fcol*=mix(1.,1.45,far); fcol*=mix(.55,mix(1.,'], ['smoothstep(1750.,2150.,h+', 'smoothstep(2650.,3050.,h+'], ['float bea=smoothstep(3.6,1.6,h+(nB.r-.5)*2.5)', 'float bea=smoothstep(.04,.30,m.a)*sea'],
  ['*(1.-m.a)*(1.-m.b); alb=mix(alb,mix(vec3(.42', '*(1.-m.b); alb=mix(alb,mix(vec3(.42'], ['road*=step(3.2,h)*step(m.a,.3)*step(sl,.42);', 'road*=step(m.a,.3)*step(sl,.42);'], ['h<430.&&h>3.&&sl<.42', 'h<1400.&&sl<.42']]);
const FS_TERR_R = terrR;
let treeR = VS_TREE('//LAYOUT\\n');
treeR = cutR(treeR, '//LAYOUT', 'layout(location=1) in vec4 aT;', REAL_C + REAL_G.replace('uniform sampler2D uFar,uOvH;', 'uniform sampler2D uFar,uOvH,uMat2; uniform vec4 uRA[8],uRB[8]; uniform int uNR;'));
treeR = cutR(treeR, 'float H(vec2 w){', 'void main(){', 'float H(vec2 w){ vec2 t=(w+HALF)/uCell; vec2 f=fract(t); ivec2 i=ivec2(floor(t)); int m=uN-1; return mix(mix(texelFetch(uHgt,i&m,0).r,texelFetch(uHgt,(i+ivec2(1,0))&m,0).r,f.x),mix(texelFetch(uHgt,(i+ivec2(0,1))&m,0).r,texelFetch(uHgt,(i+1)&m,0).r,f.x),f.y); }\\n');
treeR = cutR(treeR, '{ float s; vec2 wp=rwarp(w);', 'bool main_=', \`{ { vec2 q=abs(w-uClip[1].xy), q2=abs(w-uClip[2].xy); if(uClip[1].w>0.&&max(q.x,q.y)<uClip[1].z){ vec3 t=textureLod(uRoad,vec3(w/uClip[1].w,1.),0.).rgb; if(max(t.r,max(t.g,t.b))>.12) return; } else if(uClip[2].w>0.&&max(q2.x,q2.y)<uClip[2].z){ vec3 t=textureLod(uRoad,vec3(w/uClip[2].w,2.),0.).rgb; if(max(t.r,max(t.g,t.b*2.))>.30) return; } else if(texture(uMat2,uv).r>.22) return; float af=textureLod(uMat2,uv,0.).g; if(af>.04&&af<.10&&!fo) return; } for(int i=0;i<uNR;i++){ vec2 d=w-uRA[i].xy; float a=uRA[i].z; vec2 q=abs(vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a))))); if(q.x<uRA[i].w+280.&&q.y<uRB[i].x+(q.x>uRA[i].w?70.:55.)) return; } }
  \`);
treeR = fixR(patR(treeR), [['ivec2(floor(aT.xy/aT.z+.5))*n,', 'ivec2(floor((aT.xy+uOrg)/aT.z+.5))*n,'], ['if(any(greaterThan(abs(w),vec2(HALF-100.)))) return;', 'if(inR(uWin,w,1.)<1.) return;'], ['vec2 q=(w+vec2(textureLod(', 'vec2 q=(W+vec2(textureLod('],
  ['m.b>.5?.95:', 'm.b>.4?.22:'], ['if(h<1.5) return;', 'if(m.a>.3) return;'], ['m.a<.01&&r2.x<.62', 'm.a<.1&&r2.x<.62'], ['(r2.x>lone||m.a>.01)', '(r2.x>lone||m.a>.1)'], ['if(ed&&m.a>.01) return;', '']]);
const VS_TREE_R = treeR;
const FS_SKY_R = fixR(cutR(FS_SKY('#define NT 0\\n#define uOrg vec2(uMisc.z,uLLDir.w)\\n'), 'for(int i=0;i<NT;i++){ vec3 t=vec3(TW[i].x', 'c+=stars(', ''), [['s=aerial(uAmbUp.rgb*vec3(.012,.030,.040)+skyCol(normalize(vec3(d.x,.06,d.z)))*.30,seaP(g));', 's=aerial((uAmbUp.rgb+uLightCol.rgb*max(uLight.y,0.)*.3)*vec3(.062,.078,.045),seaP(g));']]);
`]);
