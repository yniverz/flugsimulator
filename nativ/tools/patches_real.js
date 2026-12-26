// Shaders of the real world (multiplayer server with a map, see server/map): variants of the ground, the trees and the sky, made from the text of the original after all other patches.
// Coordinates on the ground are metres from a moving origin (uOrg, always a multiple of 81,920 m), so that they stay small and exact anywhere on the map. The textures of the ground are used in a circle: what leaves
// the 82 km around the plane on one side is overwritten with what comes in on the other. Two coarser levels lie around them: far (328 km) and the whole region.
module.exports = R => R['shaders.js'].push([t => t + `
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
const VS_TERR_R = cutR(VS_TERR, 'uniform highp sampler2D uHgt;', 'void main(){', REAL_G + REAL_H + 'uniform int uPass; out vec3 vRel; out vec2 vW;\\n');
const FS_SURF_R = fixR(FS_SURF, [['texelFetch(uB,clamp(c,ivec2(0),ivec2(uN-1)),0)', 'texelFetch(uB,c&(uN-1),0)']]);
let terrR = FS_TERR('//LAYOUT\\n');
terrR = cutR(terrR, '//LAYOUT', 'float kl(float v)', REAL_G + 'uniform sampler2D uMat2,uFarM,uFarM2,uOvM; uniform vec4 uRA[8],uRB[8]; uniform int uNR; // runways: middle, direction, half length; half width, surface, first line of lettering, height of the lettering\\n');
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
terrR = cutR(terrR, 'vec4 s=texture(uSurf,uv); vec4 m=texture(uMat,uv);', 'float h=s.z;', \`float nr=inR(uWin,w,2500.); vec4 s=vec4(0,0,0,1),m=vec4(0); vec2 m2=vec2(0); if(nr<1.){ float f=inR(uFW,w,9000.); vec2 uf=(w+uFo.xy)/327680.+uFo.z, uo=(w-uOv.xy)/uOv.zw; if(f>0.){ s.z=hFar(w); s.xy=vec2(hFar(w+vec2(160.,0))-hFar(w-vec2(160.,0)),hFar(w+vec2(0,160.))-hFar(w-vec2(0,160.)))/320.; m=texture(uFarM,uf); m2=texture(uFarM2,uf).rg; }
    if(f<1.){ vec4 s1=vec4(vec2(hOv(w+vec2(640.,0))-hOv(w-vec2(640.,0)),hOv(w+vec2(0,640.))-hOv(w-vec2(0,640.)))/1280.,hOv(w),1.); s=mix(s1,s,f); m=mix(texture(uOvM,uo),m,f); } }
  if(nr>0.){ vec4 s1=texture(uSurf,uv); s=mix(s,s1,nr); m=mix(m,texture(uMat,uv),nr); m2=mix(m2,texture(uMat2,uv).rg,nr); } const bool outside=false; \`);
terrR = cutR(terrR, '// Landstraßen', '    grassy*=1.-pvd;', \`{ float bare=m2.g*(1.-m.b); alb=mix(alb,rock*mix(vec3(1.05,1.02,.95),vec3(1.),smoothstep(900.,1700.,h)),sat(bare*1.5-(nB.r-.5)*.8)*.85*(1.-sn)); grassy*=1.-.8*bare; }
    if(m.b>.03){ // built-up land: gardens, yards, and from far away the roofs
      float tb=sat(m.b*1.35+(nA.r-.5)*.4), g1=tn(w,41.).r, g2=tn(w,17.).g, dn=smoothstep(.55,1.,textureLod(uMat,uv,4.).b*nr+(1.-nr)*m.b); vec3 lawn=vec3(.060,.083,.027)*(.55+.9*nB.r)*(.75+.5*nA.r), yard=vec3(.150,.146,.138)*(.75+.5*nA.r), roof=mix(vec3(.140,.088,.066),vec3(.140,.136,.132),smoothstep(.42,.58,tn(w,520.).r+(g1-.5)*.6))*(.7+.6*g2);
      vec3 gd=mix(lawn,yard,smoothstep(.62-.32*dn,.74-.30*dn,g1)); float rf=smoothstep(uBldR*.55,uBldR,dist)*(.42+.30*dn); gd=mix(gd,roof,rf*smoothstep(.30,.55,g2+.25*dn)); gd=mix(gd,mix(lawn,roof,rf),sat(fp/45.-.4)); alb=mix(alb,gd,tb); grassy*=1.-.5*tb; pvd=max(pvd,tb*.35*smoothstep(.6,.7,g1)); if(uNight>.01) em+=uNight*tb*(.35+.65*dn)*vec3(1.,.62,.32)*(.0016+.016*smoothstep(6.,24.,fp)*(.3+1.4*g2*g2)); }
    { float r=sat(m2.r*1.35)*(1.-m.a); alb=mix(alb,vec3(.092,.092,.094)*(.85+.3*nB.r),r*.85); pvd=max(pvd,r); if(uNight>.01) em+=uNight*r*vec3(1.,.72,.42)*.010*m.b; }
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
treeR = cutR(treeR, '//LAYOUT', 'layout(location=1) in vec4 aT;', REAL_G.replace('uniform sampler2D uFar,uOvH;', 'uniform sampler2D uFar,uOvH,uMat2; uniform vec4 uRA[8],uRB[8]; uniform int uNR;'));
treeR = cutR(treeR, 'float H(vec2 w){', 'void main(){', 'float H(vec2 w){ vec2 t=(w+HALF)/uCell; vec2 f=fract(t); ivec2 i=ivec2(floor(t)); int m=uN-1; return mix(mix(texelFetch(uHgt,i&m,0).r,texelFetch(uHgt,(i+ivec2(1,0))&m,0).r,f.x),mix(texelFetch(uHgt,(i+ivec2(0,1))&m,0).r,texelFetch(uHgt,(i+1)&m,0).r,f.x),f.y); }\\n');
treeR = cutR(treeR, '{ float s; vec2 wp=rwarp(w);', 'bool main_=', \`{ if(texture(uMat2,uv).r>.22) return; for(int i=0;i<uNR;i++){ vec2 d=w-uRA[i].xy; float a=uRA[i].z; vec2 q=abs(vec2(dot(d,vec2(sin(a),-cos(a))),dot(d,vec2(cos(a),sin(a))))); if(q.x<uRA[i].w+280.&&q.y<uRB[i].x+(q.x>uRA[i].w?70.:55.)) return; } }
  \`);
treeR = fixR(patR(treeR), [['ivec2(floor(aT.xy/aT.z+.5))*n+c', 'ivec2(floor((aT.xy+uOrg)/aT.z+.5))*n+c'], ['if(any(greaterThan(abs(w),vec2(HALF-100.)))) return;', 'if(inR(uWin,w,1.)<1.) return;'], ['vec2 q=(w+vec2(textureLod(', 'vec2 q=(W+vec2(textureLod('],
  ['m.b>.5?.95:', 'm.b>.4?.22:'], ['if(h<1.5) return;', 'if(m.a>.3) return;'], ['m.a<.01&&r2.x<.62', 'm.a<.1&&r2.x<.62'], ['(r2.x>lone||m.a>.01)', '(r2.x>lone||m.a>.1)'], ['if(ed&&m.a>.01) return;', '']]);
const VS_TREE_R = treeR;
const FS_SKY_R = fixR(cutR(FS_SKY('#define NT 0\\n#define uOrg vec2(uMisc.z,uLLDir.w)\\n'), 'for(int i=0;i<NT;i++){ vec3 t=vec3(TW[i].x', 'c+=stars(', ''), [['p-=uCloudP.zw*1.5;', 'p-=uCloudP.zw*1.5+uOrg*.5;'], ['s=aerial(uAmbUp.rgb*vec3(.012,.030,.040)+skyCol(normalize(vec3(d.x,.06,d.z)))*.30,seaP(g));', 's=aerial((uAmbUp.rgb+uLightCol.rgb*max(uLight.y,0.)*.3)*vec3(.062,.078,.045),seaP(g));']]);
`]);
