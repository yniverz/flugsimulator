// See-through cabin windows: holes in the hull shader, the cabin behind them and the glass. Everything is off while uWin.x is 0: then the windows are painted as before.
// The rule where a window sits is the one of the hull shader ([paint] windows, windowrow, upperwindows, doors); core/cabin.cpp has it a third time for the mesh.
module.exports = (R, programs) => {
  const S = R['shaders.js'], P = (a, b) => S.push([a, b]);
  // uWin: open?, samples per pixel, width of a window in pixels
  const WZ = `float wz(float z){ return z-clamp(z-uG[104].x,0.,uG[104].y)-clamp(z-uG[104].z,0.,uG[104].w)-clamp(z-uG[105].x,0.,uG[105].y)-clamp(z-uG[105].z,0.,uG[105].w); }
`; // [paint] windowgap1, windowgap2: place along the hull without the wider gaps between windows
  const WIN = `uniform vec4 uWin;
float rbx(vec2 p,vec2 h,float r){ vec2 q=abs(p)-h+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
float winC(float z,int rw){ vec3 wr=rw==0?vec3(uG[0].y,uG[1].xy):uG[2].xyz; if(rw==1&&uG[2].w<.5) return 9e9; float zw=rw==0?wz(z):z,c=(floor(zw/uG[0].x)+.5)*uG[0].x; if(c-uG[0].z<wr.y||c+uG[0].z>wr.z) return 9e9; for(int k=0;k<6;k++){ float dz=rw==1?uG[5].z:k<4?uG[4][k]:uG[5][k-4]; if(abs(c-dz)<uG[3].x+uG[0].z+.12) return 9e9; } return c+(z-zw); } // middle of the window at z
float winD(vec2 p,int rw){ float c=winC(p.x,rw); return c>1e9?9.:rbx(vec2(p.x-c,p.y-(rw==0?uG[0].y:uG[2].x)),uG[0].zw,uG[1].z); } // distance to its edge, negative inside
`;
  // ---- hull: a window is a hole. At its edge every sample of the pixel is asked on its own, in the browser the alpha value does that
  P('vec3 fc(vec3 n,vec3 v){', WIN + 'vec3 fc(vec3 n,vec3 v){');
  P('bool in0=uAcP.x>.5; float coat=0.;', 'bool in0=uAcP.x>.5; float coat=0.; int cov=-1; float covA=1.;');
  P('-uG[1].z; float w=smoothstep(aa,-aa,d);', `-uG[1].z; float w=smoothstep(aa,-aa,d);
      if(uWin.x>0.&&d<aa*2.&&cz-uG[0].z>=wr.y&&cz+uG[0].z<=wr.z){ int n=int(uWin.y),c=0; for(int i=0;i<n;i++){ vec2 j=n==1?vec2(0):n==2?vec2(i==0?.25:-.25):vec2(i==0?-.125:i==1?.375:i==2?-.375:.125,i==0?-.375:i==1?-.125:i==2?.125:.375); if(rbx(vec2(zw+dot(gz,j)-cz,y+dot(gy,j)-wr.x),uG[0].zw,uG[1].z)>0.) c|=1<<i; } if(c==0) discard; if(c!=(1<<n)-1){ cov=c; covA=clamp(d/max(aa,1e-5)*.5+.5,.1,1.); } w=0.; }`);
  P('max(w.x-.09,w.y-.13)', 'uWin.x>0.?rbx(vec2(z-dz,y-uG[3].w-dy),vec2(.09,.13),.05):max(w.x-.09,w.y-.13)'); // the window of a door stays painted, but gets round corners
  P('o=vec4(min(c,vec3(60.))*al,al); }', `o=vec4(min(c,vec3(60.))*al,al);
  if(cov>=0) COVER(cov,covA); }`);
  // ---- depth of the plane that is drawn alone in the distance (pass 3): the same holes, otherwise the clouds behind it would be missing in them
  P('flat in float vM; uniform float uIn; void main(){', `flat in float vM; uniform float uIn; uniform vec4 uG[76];
${WZ}${WIN}void main(){ if(uWin.x>0.&&vM>29.5&&vM<30.5&&(winD(vL.zy,0)<0.||winD(vL.zy,1)<0.)) discard;`);
  // ---- cabin and glass. Materials: 0 wall, 1 floor, 2 lockers and ceiling, 3 seat, 4 seal, 5 shade, 6 glass, 7 lamp, 8 reveal, 9 cloth; +10 for the upper deck. vUV.x: half width of the hull at the windows
  const PULL = `float pull(float cell,float side){ float h=fract(sin(cell*12.98+side)*4375.); return h<.25?mix(h<.10?1.:h<.15?.25+7.*(h-.10):0.,1.,uNight):0.; } // how far a shade is down: one in ten by day, a few more in part, by night the quarter of the windows that is dark in the painted picture
`;
  P('const FS_LENS = GL_HEAD', `const VS_CAB = GL_HEAD + GL_FRAME + \`layout(location=0) in vec3 aP; layout(location=1) in vec3 aNr; layout(location=2) in vec2 aUV; layout(location=3) in float aM; uniform mat4 uModel; uniform float uCurv; uniform vec4 uG[106]; centroid out vec3 vN; out vec3 vRel,vL; out vec2 vUV; flat out float vM;
${WZ}${PULL}void main(){ vec3 p=aP; if(int(aM+.5)%10==5) p+=normalize(vec3(aNr.y,-aNr.x,0.))*sign(aNr.x)*(aUV.y*2.12*uG[0].w*pull(floor((aM<9.5?wz(aP.z):aP.z)/uG[0].x),sign(aP.x))); vec3 r=(uModel*vec4(p,1.)).xyz; vL=p; vRel=r; vN=mat3(uModel)*aNr; vUV=aUV; vM=aM; r.y-=uCurv*dot(r.xz,r.xz)/12742e3; gl_Position=uVP*vec4(r,1.); }\`;
const FS_CAB = GL_HEAD + GL_FRAME + GL_ATMO + GL_LIT + \`centroid in vec3 vN; in vec3 vRel,vL; in vec2 vUV; flat in float vM; layout(location=0) out vec4 o; uniform mat4 uModel; uniform vec4 uAcP,uG[106],uCb[3]; uniform float uAerial; uniform samplerCube uEnvC; uniform vec4 uEnvM; uniform vec3 uEnvP[6];
${WZ}${WIN}${PULL}int cubeF(vec3 d){ vec3 a=abs(d); return a.x>=a.y&&a.x>=a.z?(d.x>0.?0:1):a.y>=a.z?(d.y>0.?2:3):(d.z>0.?4:5); }
vec3 mir(vec3 R){ if(uEnvM.x>.5){ vec3 d=R; if(R.y<-.0005){ float t=min(max(vRel.y-uEnvM.y,.05)/-R.y,4000.); vec3 h=vRel+R*t; int f=cubeF(h-uEnvP[cubeF(R)]); d=h-uEnvP[f]; } return textureLod(uEnvC,d,0.).rgb; } vec3 s=skyCol(normalize(vec3(R.x,max(R.y,.01),R.z))); if(uHaze.z>.01) s=mix(s,uAmbUp.rgb*1.2,smoothstep(0.,1.,uHaze.z)*.6); return mix(uAmbDn.rgb,s,smoothstep(-.12,.10,R.y)); }
float shOut(vec3 q){ if(uAcP.x<-.5) return cloudShadow(vRel+uCam.xyz); vec4 k=uShA*vec4((uModel*vec4(q,1.)).xyz,1.); vec3 c=k.xyz*.5+.5; return any(greaterThan(abs(c.xy-.5),vec2(.5)))?1.:textureLod(uShTexA,vec3(c.xy,min(c.z,.9999)-.0006),0.); } // wing, engine or fin in front of the window
uniform vec2 uCz; // the flight deck begins in front of this z, above this y: there the cabin is not drawn (deck_gl.cpp)
void main(){ if(vL.z<uCz.x&&vL.y>uCz.y) discard; int m=int(vM+.5),dk=m/10; m-=dk*10; mat3 M=mat3(uModel); vec3 N=normalize(vN),vd=normalize(vRel),L=transpose(M)*uLight.xyz,p=vL,sE=uLightCol.rgb*uAcP.y,c; vec2 W=uG[0].zw; float wy=dk==0?uG[0].y:uG[2].x,cell=floor((dk==0?wz(p.z):p.z)/uG[0].x),side=p.x<0.?-1.:1.;
  if(m==6){ if(dot(N,vd)>0.){ o=vec4(0.,0.,0.,.07); return; } // seen from inside: only a little darker
    vec2 j=fract(sin(vec2(cell*7.31+side*3.1,cell*3.77-side*1.7))*931.7)-.5; vec3 G=normalize(N+M*vec3(0.,j.x*.010,j.y*.014)); float nv=clamp(-dot(G,vd),0.,1.),f=pow(1.-nv,5.),F=.04+.96*f; F=2.*F/(1.+F); // every pane sits a little differently
    float P=1.-smoothstep(1.5,3.,min(uWin.z,2.*W.x/max(length(vec2(dFdx(p.z),dFdy(p.z))),1e-5))), nl=max(dot(N,uLight.xyz),0.), sh=nl>0.?shOut(p+L*.15):0.; // small in the picture: back to the painted window
    c=mir(reflect(vd,G))*mix(F,min(.075+f,1.),P)+sE*sh*ggx(G,-vd,uLight.xyz,.07)*.08; vec3 pa=vec3(.02,.025,.03)*(sE*nl*sh/PI+amb(N))+vec3(1.,.80,.52)*uNight*.05*step(.25,fract(sin(cell*12.98+side)*4375.)); c+=pa*P; if(uAerial>.5) c=aerial(c,vRel); o=vec4(min(c,vec3(60.)),mix(min(F+.05,1.),1.,P)); return; }
  float back=dot(N,vd); vec3 no=transpose(M)*N; if(back>0.) N=-N; vec3 n=transpose(M)*N; float fl=uCb[2][dk*2],ny=texture(uNoise,p.xz*2.3+p.y*1.7).r;
  vec3 a=m==1?vec3(.050,.054,.066)*(.7+.6*ny):m==2?vec3(.70,.69,.66):m==3?uCb[1].rgb*(.75+.5*ny):m==4?vec3(.035):m==5?vec3(.60,.59,.56):m==9?vec3(.36,.37,.39):m==7?vec3(.8):vec3(.66,.65,.62);
  // the sun: from the point back to the wall it shines through. That gives sharp patches at any size, the shadow map is far too coarse for a window
  float sun=0.,s=L.x<0.?-1.:1.,sl=uCb[0][dk],den=abs(L.x)-sl*L.y; if(den>.02&&uLight.y>-.05){ float t=max((vUV.x+sl*(p.y-wy)-s*p.x)/den,0.); vec3 q=p+L*t; float e=.004+.0047*t+length(vec2(fwidth(p.z),fwidth(p.y)))*.4,w=winC(q.z,dk); if(w<1e9){ sun=smoothstep(e,-e,rbx(vec2(q.z-w,q.y-wy),W,uG[1].z)); float pl=m==5?0.:pull(floor((dk==0?wz(q.z):q.z)/uG[0].x),s); if(pl>0.) sun*=smoothstep(-e,e,wy+W.y*(1.06-2.12*pl)-q.y); if(sun>0.) sun*=.84*shOut(q+L*.15); } }
  // daylight: each row of windows is a bright band along the wall
  vec3 E=vec3(0); float duty=2.*W.x/uG[0].x; if(m==8) E=amb(M*vec3(side,.0,0.))*vUV.y; else for(int i=0;i<2;i++){ vec2 v=vec2((i==0?-1.:1.)*vUV.x-p.x,wy-p.y); float r=length(v)+1e-4; v/=r; E+=amb(M*vec3(v,0.))*(duty*W.y*abs(v.x)*max(dot(n.xy,v)*.85+.15,0.)/max(r,W.y)); }
  float lo=mix(.30,1.,smoothstep(fl-.05,fl+1.05,p.y)); vec3 B=(uAmbUp.rgb+uAmbDn.rgb)*.036+sE*abs(L.x)*.006, lamp=vec3(1.,.80,.52)*(uNight*uCb[0].z+.008)*mix(.45,1.35,n.y*.5+.5)*mix(.45,1.1,smoothstep(fl+.2,fl+2.,p.y));
  if(uNight>0.){ float lt=wy+W.y+.26, dw=max(lt-p.y,0.), wl=smoothstep(.55,.0,vUV.x-abs(p.x)); // the light in the evening: strips under the lockers shine down along the wall, others from the lockers up to the ceiling; seats and floor only get what comes back from there, the less the deeper they are between the rows
    float g=m==2?(p.y>lt+.25?1.15:.42)*(.55+.45*abs(n.y)):.10+.30*smoothstep(fl+.35,fl+1.5,p.y)*(.35+.65*max(n.y,0.)); if(m!=2&&m!=1) g+=wl*(m==3||m==9?.25+.45*max(n.y,0.):1.)*.30/(.16+dw); if(m==1) g=.12; lamp=mix(lamp,vec3(1.,.80,.54)*uCb[0].z*g*1.2,uNight); }
  if(m==8||m==4){ float pl=pull(cell,side); if(pl>0.&&p.y>wy+W.y*(1.06-2.12*pl)) lamp*=mix(.03,1.,smoothstep(.048,.056,vUV.x+sl*(p.y-wy)-abs(p.x))); } // between the glass and a shade it is dark
  c=a*(sE*max(dot(n,L),0.)*sun/PI+E+(B+lamp)*lo); if(m==7) c+=vec3(1.,.86,.66)*(uNight*.12+.02);
  if(m==5){ vec3 out_=sE*max(dot(no,L),0.)*(.2+.8*sun)/PI+amb(M*no); c=back>0.?a*(out_*.16+(B+lamp)):a*(out_+lamp*.012); }
  if(uAerial>.5) c=aerial(c,vRel); o=vec4(min(c,vec3(60.)),1.); }\`;
const FS_LENS = GL_HEAD`);
  programs.push(['cab', 'VS_CAB', 'FS_CAB']);
};
