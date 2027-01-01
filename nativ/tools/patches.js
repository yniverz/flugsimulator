// Changes of the native version against the browser original. They are applied in memory to the text of the original files while
// shaders and cockpits are being packed, the original files themselves are never touched. Every needle must occur exactly once.
const R = {}; module.exports = { apply(name, text) { for (const [a, b] of R[name] || []) { if (typeof a === 'function') { text = a(text); continue; } if (text.split(a).length !== 2) throw new Error(`patch for ${name} does not fit: ${a.slice(0, 70)}`); text = text.replace(a, () => b); } return text; }, programs: [['heat', 'VS_FULL', 'FS_HEAT'], ['lens', 'VS_FULL', 'FS_LENS'], ['rsv', 'VS_FULL', 'FS_RSV'], ['fxaa', 'VS_FULL', 'FS_FXAA'], ['wake', 'VS_WAKE', 'FS_WAKE']] };
// After Airbus Aircraft Characteristics A320, fig. 2-2-0-991-004-A01: the wing sits 42 cm further forward (main wheels 5.06 m behind the root's leading
// edge), engine inlet 11.19 m behind the nose and 3.43 m ahead of the leading edge, nacelle 3.35 m long
const EZ = z => z < -2.58 ? -5.53 + (z + 5.70) * 1.0833 : -2.15 + (z + 2.58) * .9, z = v => EZ(v).toFixed(3);
R['a320model.js'] = [
  ['z = lerp(-5.0, 1.6, k), top = z < -1.6 ? lerp(-.62, A3W.y(x) + .06, clamp((z + 5.0) / 3.4, 0, 1))', 'z = lerp(-4.75, 1.6, k), top = z < -1.6 ? lerp(-.62, A3W.y(x) + .06, clamp((z + 4.75) / 3.15, 0, 1))'],
  ["P['eng' + n] = e;", "P['eng' + n] = e; const EZ = m => { for (let i = 2; i < m.v.length; i += 9) { const z = m.v[i]; m.v[i] = z < -2.58 ? -5.53 + (z + 5.70) * 1.0833 : -2.15 + (z + 2.58) * .9; } }; EZ(e);"],
  ["P['rev' + n] = e2;", "P['rev' + n] = e2; EZ(e2);"], ["A3['fan' + n] = [X, Y, -4.72];", "A3['fan' + n] = [X, Y, -4.468];"],
  ['return -3.6 + (x - 1.98) * .522;', 'return -4.02 + (x - 1.98) * .522;'], ['f.tube([[17.15 * s, .30, 4.55], [17.32 * s, .33, 4.62]]', 'f.tube([[17.15 * s, .30, 4.13], [17.32 * s, .33, 4.20]]']];
// Cockpit: side wall down to the floor, shelf and cupboard behind the side console; the wipers are moving parts now (core/cockpits.cpp)
R['cockpit320.js'] = [
  ['mb.quad(M([1.04, .70, -14.84]), M([1.36, .70, -14.18]), M([1.36, .66, -14.18]), M([1.04, .66, -14.84]), 40);', `$&
    { const w = [[1.04, -14.84], [1.36, -14.18], [1.40, -14.05], [1.45, -13.55], [1.47, -12.65]]; for (let i = 0; i < 4; i++) { const [a, b] = w[i], [c, d] = w[i + 1]; mb.quad(M([a, .72, b]), M([c, .72, d]), M([c + .01, 0, d]), M([a + .01, 0, b]), LIN); }
      const s = [[1.386, -14.13], [1.40, -14.05], [1.45, -13.55], [1.466, -13.0]]; for (let i = 0; i < 3; i++) mb.quad(M([1.36, .659, s[i][1]]), M([1.36, .659, s[i + 1][1]]), M([s[i + 1][0], .659, s[i + 1][1]]), M([s[i][0], .659, s[i][1]]), 44);
      mb.box(M([1.228, .42, -12.84]), [.486, .46, .37], 40); mb.box(M([1.228, .656, -12.84]), [.486, .012, .37], 44); if (q > 0) { mb.quad([-.42, 0, -12.622], [.42, 0, -12.622], [.42, 2.06, -12.622], [-.42, 2.06, -12.622], 3); } }`.replace('$&', 'mb.quad(M([1.04, .70, -14.84]), M([1.36, .70, -14.18]), M([1.36, .66, -14.18]), M([1.04, .66, -14.84]), 40);')],
  ['for (const q of [-1, 1]) { mb.tube([[q * .10, .985, -15.22], [q * .52, 1.02, -15.13]], .007, 3, 6); mb.tube([[q * .30, 1.02, -15.185], [q * .80, .995, -15.075]], .005, 3, 6); }', '']];
const rot = (c, s) => `mat2(${c},${s},${-s},${c})`;
R['shaders.js'] = [
  // fire and smoke of other planes do not cover the own cockpit
  ['void main(){ float sd=lz(textureLod(uDepth,gl_FragCoord.xy/uRes.xy,0.).r); float ex=max(uLightCol.w,.01); if(vC.z>.5', 'uniform sampler2D uAcT; uniform float uAc; void main(){ if(uAc>.5&&textureLod(uAcT,gl_FragCoord.xy/uRes.xy,0.).a>.5) discard; float sd=lz(textureLod(uDepth,gl_FragCoord.xy/uRes.xy,0.).r); float ex=max(uLightCol.w,.01); if(vC.z>.5'],
  // clouds without a visible grid: rotated and warped layers, tops of different height
  ['float a=textureLod(uNoise,p/46000.,0.).r, b=textureLod(uNoise,p/14500.+.37,0.).r;', `float a=textureLod(uNoise,p/46000.,0.).r, b=textureLod(uNoise,${rot('.8', .6)}*p/14500.+.37,0.).r, g=textureLod(uNoise,${rot('.92', -.39)}*p/97000.+.71,0.).r;`],
  ['float n=a*.55+b*.45, th=', 'float n=a*.46+b*.38+g*.16, th='],
  ['float prof=smoothstep(0.,.07,h)*smoothstep(1.,.25,h/(.30+.70*c)); vec3 q=p-vec3(uCloudP.z,0,uCloudP.w); float n=textureLod(uN3,vec3(q.x,q.y*1.25,q.z)/4300.,0.).r;',
    `vec3 q=p-vec3(uCloudP.z,0,uCloudP.w); float tv=mix(.42,1.12,smoothstep(.32,.68,textureLod(uNoise,${rot('.6', .8)}*q.xz/12700.+.7,0.).r)); float prof=smoothstep(0.,.07,h)*smoothstep(1.,.25,h/((.30+.70*c)*tv)); if(c*prof*1.12<=0.) return 0.;
  vec2 wz=q.xz+(vec2(textureLod(uNoise,q.xz/17300.+.21,0.).r,textureLod(uNoise,q.zx/19100.+.63,0.).r)-.5)*5200., w2=${rot('.788', .616)}*wz; float n=mix(textureLod(uN3,vec3(wz.x,q.y*1.25,wz.y)/4300.,0.).r,textureLod(uN3,vec3(w2.x,q.y*1.25+900.,w2.y)/6700.+.37,0.).r,smoothstep(.40,.60,textureLod(uNoise,q.zx/9700.+.4,0.).r));`],
  ['float cn=textureLod(uNoise,cw/6100.+.13,0.).r*.65+textureLod(uNoise,cw/1700.+.5,0.).r*.35;', `float cn=textureLod(uNoise,cw/6100.+.13,0.).r*.38+textureLod(uNoise,${rot('.788', .616)}*cw/8900.+.4,0.).r*.27+textureLod(uNoise,${rot('.6', -.8)}*cw/1700.+.5,0.).r*.35;`],
  // engine further back, in paint and mirror image
  ['cone(o,d,-5.68,0.,1.02,-4.9,0.,1.19),cone(o,d,-4.9,0.,1.19,-3.6,0.,1.21)),cone(o,d,-3.6,0.,1.21,-2.58,0.,1.0)), t2=cone(o,d,-2.6,0.,.62,-1.25,0.,.42)', `cone(o,d,${z(-5.68)},0.,1.02,${z(-4.9)},0.,1.19),cone(o,d,${z(-4.9)},0.,1.19,${z(-3.6)},0.,1.21)),cone(o,d,${z(-3.6)},0.,1.21,-2.15,0.,1.0)), t2=cone(o,d,-2.17,0.,.62,${z(-1.25)},0.,.42)`],
  ['n=normalize(vec3(h.xy,h.z>-3.6?.25:h.z<-4.9?-.25:0.)); a=h.z<-5.48?vec3(.62):uBase; if(abs(h.z+5.02)<.05) a=vec3(.80,.30,.02); if(abs(h.z+3.74)<.02) a*=.4;', `n=normalize(vec3(h.xy,h.z>${z(-3.6)}?.25:h.z<${z(-4.9)}?-.25:0.)); a=h.z<${z(-5.48)}?vec3(.62):uBase; if(abs(h.z-(${z(-5.02)}))<.05) a=vec3(.80,.30,.02); if(abs(h.z-(${z(-3.745)}))<.02) a*=.4;`],
  ['if(abs(vL.z+3.74)<.012) a*=.4; if(abs(vL.z+5.02)<.05) a=vec3(.80,.30,.02); }', `if(abs(vL.z-(${z(-3.745)}))<.012) a*=.4; if(abs(vL.z-(${z(-5.02)}))<.05) a=vec3(.80,.30,.02); }`],
  ['float le=i==0?-3.6+(x-1.98)*.522', 'float le=i==0?-4.02+(x-1.98)*.522'], ['float u=(h.z-4.29-k*k*1.15-k*.75)', 'float u=(h.z-3.87-k*k*1.15-k*.75)'],
  // rain: its way is summed up by the renderer (uRw, uRg). Time * speed jumped with every change of the speed: the rain stood still or ran backwards
  ['float rain(vec3 d){', 'uniform vec4 uRw; uniform float uRg;\nfloat rain(vec3 d){'], ['z+uTime*uRn.w/L); g.y+=h3(vec2(floor(g.x),float(k)*7.)).x*17.; vec2 id=floor(g),f=fract(g);', 'z); vec3 hc=h3(vec2(floor(g.x),float(k)*7.)); g.y+=hc.x*17.+uRw.x*(9.+floor(hc.y*14.99))/16.; vec2 id=vec2(floor(g.x),mod(floor(g.y),256.)),f=fract(g);'], // every column at its own speed (9/16 to 23/16), else all streaks seem to stand still when they move by one whole step per picture; in 16ths and modulo 256, so nothing jumps when uRw.x starts again at 4096
  ['q-=mix(vec2(0.,-1.),rd,sp)*mv*uTime*.02*sp;', 'q-=(vec2(0.,-uRw.z)+rd*uRw.w)*mv*.02;'],
  ['float life=fract(uTime*(.10+.12*h.z)*(1.+sp)+h.x*7.);', 'float life=fract(uRw.y*(.10+.12*h.z)+h.x*7.);'], ['floor(uTime*(.10+.12*h.z)*(1.+sp)+h.x*7.)', 'floor(uRw.y*(.10+.12*h.z)+h.x*7.)'],
  // rain on the A320's panes: drops lie on the glass, the airflow drives them, the wiper clears its sector
  ['float lz(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }\nvoid main(){ vec2 U=vUV;', `float lz(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }
uniform vec4 uGl,uGw; uniform vec3 uGe,uGP[6],uGU[6],uGV[6]; uniform vec2 uGS[6]; uniform mat3 uGm;
vec2 dropL(vec2 p,float sz,float k,float den,float age){ vec2 g=p/sz,id=floor(g),f=fract(g)-.5; vec3 h=h3(id+k); float T=.7+2.*h.z,tt=uTime/T+h.x*7.,a=fract(tt)*T; vec3 b=h3(id+floor(tt)*3.7+k*11.); if(b.x>den||a>age) return vec2(0); float r=(.10+.26*b.z*b.z)*smoothstep(0.,.05,a); vec2 q=(f-(b.xy-.5)*.5)/r; float l=dot(q,q); return l<1.?q*sqrt(1.-l)*r*(1.-.6*a/T):vec2(0); }
vec2 glass(vec3 d){ vec3 v=uGm*d; for(int i=0;i<6;i++){ vec3 n=cross(uGU[i],uGV[i]); float dn=dot(v,n), t=dot(uGP[i]-uGe,n)/dn; if(t<=0.) continue; vec3 h=uGe+v*t-uGP[i]; vec2 p=vec2(dot(h,uGU[i]),dot(h,uGV[i])); if(p.x<-.02||p.y<-.05||p.x>uGS[i].x||p.y>uGS[i].y) continue;
  float age=9.; if(i<2&&uGl.x>1.5){ vec2 w=p-uGw.xy; float th=atan(w.y,w.x),r=length(w); if(r>.17&&r<uGw.w&&th>0.&&th<uGw.z){ float f=acos(1.-2.*th/uGw.z); float a=min(mod(uGl.y-f,6.28318),mod(uGl.y+f,6.28318))/uGl.z; if(a<uGl.w) age=a; } }
  float sp=clamp(uRn.w/70.,0.,1.), wet=.35+.6*uWx.x; vec2 fl=i<2?normalize(vec2(.30,1.)):normalize(vec2(1.,.25)); vec2 o=dropL(p,.040,3.,wet*mix(1.,.55,sp),age)*1.5+dropL(p+.17,.026,7.,wet*mix(1.,.8,sp),age)*1.2+dropL(p+.37,.015,19.,wet,age)+dropL(p+.71,.008,41.,wet,age)*.8;
  vec2 q=vec2(dot(p,vec2(fl.y,-fl.x)),dot(p,fl)); for(int k=0;k<2;k++){ float cw=k==0?.020:.011; float id=floor(q.x/cw); vec3 h=h3(vec2(id,float(k)*9.+float(i))); float y=q.y*mix(5.,2.2,h.x)-uRg*(.6+.8*h.y)+h.z*17.; vec3 b=h3(vec2(id,floor(y)+float(k)*31.)); float x=fract(q.x/cw)-.5+.16*sin(q.y*38.+h.x*30.+floor(y)); float m=smoothstep(.30,.0,abs(x))*smoothstep(0.,.12,fract(y))*smoothstep(1.,.25,fract(y))*step(b.x,wet*(.25+.6*sp)); o+=vec2(fl.y,-fl.x)*x*m*1.5; }
  o*=smoothstep(.0,.12,age)*(age>8.?1.25:1.); o+=(texture(uNoise,p*3.1+vec2(0.,-uTime*.21)).ba-.5)*.10*wet*smoothstep(0.,1.5,age); vec2 s=vec2(uGU[i].x<0.?-1.:1.,1.); return o*s*.13; } return vec2(0); }
void main(){ vec2 U=vUV;`],
  ['U=clamp(vUV-drops(vUV,clamp(uRn.w/60.,0.,1.)),0.,1.); }', 'if(uGl.x>.5){ vec4 q=uInvVP*vec4(vUV*2.-1.,.5,1.); U=clamp(vUV-glass(normalize(q.xyz/q.w)),0.,1.); } else U=clamp(vUV-drops(vUV,clamp(uRn.w/60.,0.,1.)),0.,1.); }'],
  // hot exhaust: air of a different density bends the light, only what lies behind it wobbles
  ['// Fernes Flugzeug aus dem fein gerasterten Einzelbild einsetzen', `const FS_HEAT = GL_HEAD + GL_FRAME + \`in vec2 vUV; out vec4 o; uniform sampler2D uT,uDepth; uniform sampler3D uN3; uniform vec4 uO[2],uAx,uPl; uniform vec2 uUv; uniform float uTm; // outlet and strength; direction, length; radius, spread, bending angle, flow; image units per angle; time
float dist(vec2 u){ float z=textureLod(uDepth,u,0.).r; if(z>=1.) return 1e6; vec4 w=uInvVP*vec4(u*2.-1.,z*2.-1.,1.); return length(w.xyz/w.w); }
// eddies grow with the jet; two neighbouring sizes are blended, so neither size nor pattern jumps, and none gets finer than a few pixels
vec2 eddy(vec3 p,float S,float t){ float l=log2(S), i=floor(l), f=l-i; vec2 r=vec2(0); for(int k=0;k<2;k++){ float z=exp2(i+float(k)), h=i+float(k); vec3 a=(p-vec3(uPl.w*(.8+.17*sin(h*2.4))*t,0.,0.))/z+vec3(h*.37,h*.71,h*.13+t*.045), b=(p.yxz-vec3(0.,uPl.w*(.8+.17*sin(h*2.4))*t,0.))/z*1.13+vec3(h*.53+.4,h*.29,h*.83-t*.038); r+=vec2(textureLod(uN3,a,0.).b,textureLod(uN3,b,0.).b)*(k==0?1.-f:f); } return r-.55; }
void main(){ vec3 c=texture(uT,vUV).rgb; vec4 q=uInvVP*vec4(vUV*2.-1.,.5,1.); vec3 d=normalize(q.xyz/q.w); float z0=dist(vUV), W=0.,tm=0.; vec2 off=vec2(0);
  vec3 e1=normalize(cross(uAx.xyz,abs(uAx.y)>.9?vec3(1,0,0):vec3(0,1,0))), e2=cross(uAx.xyz,e1); vec3 P[2]; vec3 Q[2]; P[0]=P[1]=Q[0]=Q[1]=vec3(0);
  for(int e=0;e<2;e++){ float bw=0.,bs=0.,bt=1.; vec3 bl=vec3(0); for(int i=0;i<10;i++){ float s0=uAx.w*pow(float(i)/10.,1.7), s1=uAx.w*pow(float(i+1)/10.,1.7); vec3 a=uO[e].xyz+uAx.xyz*s0, v=uAx.xyz*(s1-s0); float B=dot(d,v), C=dot(v,v), den=C-B*B; float k=den>1e-4*C?clamp((B*dot(d,a)-dot(v,a))/den,0.,1.):.5; vec3 X=a+v*k; float t=dot(X,d); if(t<.4||t>z0) continue; float s=mix(s0,s1,k), R=uPl.x+uPl.y*s; vec3 l=d*t-X; float g=exp(-dot(l,l)/(R*R)*1.5)*(1.-smoothstep(.15,1.,s/uAx.w)); if(g>bw){ bw=g; bs=s; bt=t; bl=l; } }
    P[e]=vec3(bs,dot(bl,e1),dot(bl,e2)); Q[e]=vec3(bw,bt,uPl.x+uPl.y*bs); }
  vec3 fa=fwidth(P[0]), fb=fwidth(P[1]);
  for(int e=0;e<2;e++){ float bw=Q[e].x*uO[e].w; if(bw<.004) continue; float fw=min(length(e==0?fa:fb),6.), S=max(Q[e].z*3.4,fw*42.); /* bending angle: things right behind the jet hardly move, the distance moves most */ float far=1.-Q[e].y/min(z0,1e5); off+=eddy(P[e]+vec3(0.,float(e)*37.,float(e)*11.),S,uTm)*bw*uPl.z*far*min(1.,Q[e].z*3.4/S*1.6); W=max(W,bw); tm=max(tm,Q[e].y); }
  if(W>.004){ off=clamp(off*uUv*2.6,-.016,.016); vec3 s=c*.35; float k=.35; for(int i=0;i<4;i++){ vec2 u=clamp(vUV+off*(.79+.14*float(i)),0.,1.); float ok=smoothstep(tm-.5,tm+1.5,dist(u)); s+=texture(uT,u).rgb*ok; k+=ok; } c=mix(c,s/k,smoothstep(.004,.05,W)); } o=vec4(c,1.); }\`;
// Fernes Flugzeug aus dem fein gerasterten Einzelbild einsetzen`]];

// contrails: smaller, crisper billows on the edge
R['trails.js'] = [['vol=ty>.5&&ty<1.5?0.:smoothstep(.7,1.6,px);', 'vol=ty>.5&&ty<1.5?0.:smoothstep(.7,1.6,px)*(1.-min(fract(ty)/.44,1.)); /* up to .45 more: bent sharply by the wake of a plane. The pieces of the volume are cut at planes, which showed there as straight edges; the closed solution has none */'], ['if(fine>.5) n=n*.70+lob(q+vec3(3.1,1.7,5.3),s,4.6)*.30;', 'if(fine>.5) n=n*(vD.w<.5?.60:.70)+lob(q+vec3(3.1,1.7,5.3),s,vD.w<.5?5.2:4.6)*(vD.w<.5?.40:.30);'], ['return smoothstep(0.,vD.w<.5?.70:.42,1.06-r/1.80-(1.-n)*mix(1.25,.74,on)-(1.-on)*.22);', 'if(vD.w<.5){ float q=clamp((1.14-r/1.70-(1.-n)*mix(1.10,.66,on)-(1.-on)*.20)/1.05,0.,1.); return min(q*q*(2.9-1.7*q),1.)+.08*exp(-r*r*1.1)*on; } return smoothstep(0.,.42,1.06-r/1.80-(1.-n)*mix(1.25,.74,on)-(1.-on)*.22);']];
// surface imperfections of both aircraft: uneven gloss, skin waviness between the frames, scratches, grime along the airflow, soot and oil where they collect
R['shaders.js'].push(['void main(){ vec3 N=normalize(vN); vec3 vd=normalize(vRel); vec3 fn=', `// one streak field: across and along the flow in metres. Three layers of unrelated size, bent and patchy, so nothing repeats visibly
float skr(vec2 p){ p.x+=(texture(uNoise,p*vec2(.071,.023)).r-.5)*1.1; float a=texture(uNoise,vec2(p.x*.157,p.y*.017)).g, b=texture(uNoise,vec2(p.x*.0613+.37,p.y*.0091+.2)).g, c=texture(uNoise,vec2(p.x*.0271+.71,p.y*.0391)).r, e=texture(uNoise,vec2(p.x*.0473+.13,p.y*.0127+.6)).r; return smoothstep(.30,.64,a*.55+b*.45)*smoothstep(.40,.62,c)*(.25+.75*smoothstep(.36,.58,e)); }
void main(){ vec3 N=normalize(vN); vec3 vd=normalize(vRel); vec3 fn=`]);
R['shaders.js'].push(['  float ch=abs(uAcP.x)<.25?1.-uAcP.w:0.;', `  vec3 gN=vec3(0); float gR=0.;
  if(m<=2||(m>=30&&m<=36)){ vec3 nq=normalize(transpose(mat3(uModel))*N); bool jt=m>=30; float top=m==1||m==31||m==34||m==36?1.:smoothstep(.45,.75,abs(nq.y)), lo=smoothstep(-.1,-.7,nq.y), gz=step(.16,ro); vec2 S=vL.zy, T=vL.zx;
    vec4 n1=mix(texture(uNoise,S*.19),texture(uNoise,T*.19+.3),top), n2=mix(texture(uNoise,S*1.3+.1),texture(uNoise,T*1.3+.6),top), n3=mix(texture(uNoise,S*7.7),texture(uNoise,T*7.7),top); float st=mix(skr(S.yx),skr(T.yx+7.),top), ru=skr(S*vec2(1.,1.)+vec2(3.,5.))*(1.-top), pt=.2+1.2*smoothstep(.40,.66,n1.r), d=0.;
    a*=1.+gz*((n1.r-.5)*.14+(n2.r-.5)*.08); ro=max(ro+gz*((n1.r-.5)*.09+(n2.g-.5)*.05),min(ro,.12)); coat*=mix(1.,.91+.18*n1.r,gz);
    if(m==30){ d=smoothstep(-.35,-1.35,vL.y)*(.05+.06*pt+.20*st)+.42*smoothstep(19.4,20.8,vL.z)+.09*ru; d+=.13*smoothstep(1.5,3.,vL.z)*smoothstep(11.,5.,vL.z)*lo*exp(-pow(abs(vL.x)-.9,2.)*6.); }
    else if(m==31||m==34||m==36){ d=.015*pt+(.07+.05*lo)*st; if(vL.z<8.) d+=.17*lo*(.6+.6*n1.r)*exp(-pow((abs(vL.x)-5.75)*1.5,2.))*smoothstep(-2.,.8,vL.z); }
    else if(m==33){ d=smoothstep(-.4,-1.1,vL.y+1.72)*(.04+.20*st)*smoothstep(-4.8,-3.,vL.z)+.12*smoothstep(-3.1,-2.2,vL.z)*st; } else if(jt) d=.07*st;
    else if(m==0){ d=smoothstep(-.30,-.62,vL.y)*(.05*pt+.18*st)+.08*ru; d+=.50*exp(-pow((vL.x-.20)*4.,2.))*smoothstep(-1.25,-.85,vL.z)*exp(-max(vL.z+.85,0.)*.55)*lo*(.55+.7*n2.r); d+=.24*(1.-top)*skr(S.yx*2.3+11.)*smoothstep(-1.05,-.95,vL.z)*smoothstep(.8,-.9,vL.z); d+=.22*lo*smoothstep(.68,.78,n3.g)*smoothstep(.2,.9,vL.z); if(vL.z<-1.85) a=mix(a,vec3(.42),gz*.6*smoothstep(.72,.78,n3.g)); }
    else if(m==1) d=.012*pt+(.07+.05*lo)*st; else d=.06*st;
    d=clamp(d*.8,0.,.7)*gz; a=mix(a,a*vec3(.30,.27,.23)+vec3(.030,.027,.022),d); ro=mix(ro,.72,d*.3); coat*=1.-.2*d; /* a film of dirt darkens the paint and dulls it a little; the clear coat still mirrors, above all at flat angles. Taking most of the reflection away left matt patches in a low sun */
    float fz=fwidth(vL.z)+fwidth(vL.y)+fwidth(vL.x), am=(jt?.0052:.0080)*smoothstep(.20,.04,fz), c1=cos(vL.z*6.2832/(jt?.533:.38))*(.3+1.4*n1.g)*am, c2=cos((top>.5?vL.x:vL.y)*6.2832/.42)*(.3+1.4*n1.r)*am*.8; vec3 w=vec3(top>.5?c2:0.,top>.5?0.:c2,c1)+vec3(n2.b-.5,n2.a-.5,n1.b-.5)*.020+vec3(n3.b-.5,n3.a-.5,n3.a-.5)*.010; w*=gz; gN=mat3(uModel)*(w-nq*dot(w,nq)); gR=gz*(.012+.020*smoothstep(.42,.68,n1.r)+.025*d); }
  float ch=abs(uAcP.x)<.25?1.-uAcP.w:0.;`], ['  vec3 V=-vd; float nl=max(dot(N,uLight.xyz),0.); vec3 F0=mix(vec3(.04),a,me);', '  vec3 V=-vd; N=normalize(N+gN); float nl=max(dot(N,uLight.xyz),0.); vec3 F0=mix(vec3(.04),a,me);'],
  ['re=(cu?mirror(GN,vd,0.,m):', 're=(cu?mirror(GN,vd,gR*22.,m):'], ['ggx(GN,V,uLight.xyz,.085)*.085', 'ggx(GN,V,uLight.xyz,.085+gR)*.085']);

// Long-lens views: straight up the clear sky is deep blue and darker than a sunlit aircraft, the air in between tints the shadows in the same blue
R['shaders.js'].push(['  if(uVe.x>0.){ float z=textureLod(uDepth,U,0.).r; if(z<1.){', '  if(uVe.w>0.&&textureLod(uDepth,U,0.).r>=1.) c=mix(c,uSk,uVe.w);\n  if(uVe.x>0.){ float z=textureLod(uDepth,U,0.).r; if(z<1.){'],
  ['c=mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),c,T); } } /* Dunst', 'c=mix(mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),uSk,uVe.w),mix(c,mix(c,vec3(dot(c,vec3(.25,.6,.15))),.45)*1.55,uVe.w),T*mix(1.,.80,uVe.w)); } } /* Dunst'],
  ['tc=mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),tc,uVe.z);', 'tc=mix(mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),uSk,uVe.w),mix(tc,vec3(dot(tc,vec3(.3,.5,.2)))*1.45,uVe.w),mix(uVe.z,1.,.35*uVe.w));'],
  ['const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + `uniform vec4 uVe;', 'const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + `uniform vec4 uVe; uniform vec3 uSk;'],
  // the camera itself: little real detail, sharpening halos, colour coarser than brightness, sensor noise, faint compression blocks
  ['const FS_HEAT = GL_HEAD', `const FS_LENS = GL_HEAD + \`in vec2 vUV; out vec4 o; uniform sampler2D uT; uniform vec4 uQ; // amount, lines of real detail, seed
vec3 G(vec2 u,vec2 r){ vec3 s=texture(uT,u).rgb*.25; for(int i=0;i<4;i++){ float a=float(i)*1.5708; vec2 k=vec2(cos(a),sin(a)); s+=texture(uT,u+k*r).rgb*.125+texture(uT,u+(k+vec2(-k.y,k.x))*r).rgb*.0625; } return s; }
float h1(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yzx+33.33); return fract((p.x+p.y)*p.z); }
float gs(vec2 i,float k){ return h1(vec3(i,k))+h1(vec3(i+71.3,k+3.1))+h1(vec3(i+19.7,k+7.7))-1.5; }
void main(){ vec2 R=vec2(textureSize(uT,0)); float px=R.y/uQ.y; vec2 e=px/R, c=(vUV-.5)*2.; vec3 c0=texture(uT,vUV).rgb; const vec3 L=vec3(.299,.587,.114);
  vec2 ca=c*dot(c,c)*e*.36; vec3 s=G(vUV,e*.80); s.r=G(vUV+ca,e*.85).r; s.b=G(vUV-ca,e*.95).b; vec3 w=G(vUV,e*2.1), ch=G(vUV,e*3.4)*.6+G(vUV+e*vec2(2.7,-1.9),e*3.)*.4; float y=dot(s,L); y+=.68*(y-dot(w,L)); vec3 r=y+(ch-dot(ch,L))*1.05;
  vec2 g=floor((vUV-.5)*R/(R.y/440.)); /* grain has a fixed size and hangs on the centre, it belongs to the sensor and not to the zoom */ float dk=1.-.55*clamp(y,0.,1.); r+=gs(g,uQ.z)*.0152*dk; vec2 g3=floor(g/3.); r+=vec3(gs(g3,uQ.z+11.),-.5*gs(g3,uQ.z+11.),gs(g3,uQ.z+23.))*.008*dk; r+=(h1(vec3(floor(g/8.),floor(uQ.z*.2)))-.5)*.0064;
  r=mix(r,smoothstep(vec3(-.04),vec3(1.02),r),.28); o=vec4(mix(c0,clamp(r,0.,1.),uQ.x),1.); }\`;
const FS_HEAT = GL_HEAD`]);
// ---------------------------------------------------------------- smooth edges
R['shaders.js'].push(
  // fields: where a border runs through the pixel, average four points inside it
  ['float ed=min(min(e.x,e.y),eb);', 'float ed=min(min(e.x,e.y),eb); gEd=ed;'],
  ['vec3 fieldCol(vec2 w,float fp,bool full,out float hedge,out float road){', 'float gEd=1e6;\nvec3 fieldCol(vec2 w,float fp,bool full,out float hedge,out float road){'],
  ['vec3 fc=fieldCol(w,fp,ff,hedge,road); if(ff){', 'vec3 fc=fieldCol(w,fp,ff,hedge,road); if(ff&&gEd<fp*.9){ vec3 s=vec3(0); float h2=0.,r2=0.,hh=0.,rr=0.; for(int i=0;i<4;i++){ vec2 j=i==0?vec2(-.375,-.125):i==1?vec2(.125,-.375):i==2?vec2(.375,.125):vec2(-.125,.375); s+=fieldCol(w+gX*j.x+gY*j.y,fp,true,h2,r2); hh+=h2; rr+=r2; } fc=s*.25; hedge=hh*.25; road=rr*.25; } if(ff){'],
  // painted stripes with an edge exactly one pixel wide
  ['float poly(vec2 p,vec2 a,vec2 b,vec2 c,vec2 d){', 'float bnd(float x,float a,float b){ float w=max(fwidth(x)*.75,1e-5); return clamp((x-a)/w+.5,0.,1.)*clamp((b-x)/w+.5,0.,1.); }\nfloat poly(vec2 p,vec2 a,vec2 b,vec2 c,vec2 d){'],
  ['a=red; ro=.3; coat=1.; float d=length(vL.zy-vec2(10.4,-2.6)); if(d>8.6&&d<9.15) a=vec3(.80,.30,.02); if(d>9.4&&d<9.6) a=white; }', 'a=red; ro=.3; coat=1.; float d=length(vL.zy-vec2(10.4,-2.6)); a=mix(a,vec3(.80,.30,.02),bnd(d,8.6,9.15)); a=mix(a,white,bnd(d,9.4,9.6)); }'],
  [`if(abs(vL.z-(${z(-3.745)}))<.012) a*=.4; if(abs(vL.z-(${z(-5.02)}))<.05) a=vec3(.80,.30,.02); }`, `a*=1.-.6*bnd(vL.z,${z(-3.745)}-.012,${z(-3.745)}+.012); a=mix(a,vec3(.80,.30,.02),bnd(vL.z,${z(-5.02)}-.05,${z(-5.02)}+.05)); }`],
  ['a=uBase; ro=.3; coat=1.; if(vL.y>1.9) a=vec3(.80,.30,.02); }', 'a=uBase; ro=.3; coat=1.; a=mix(a,vec3(.80,.30,.02),bnd(vL.y,1.9,99.)); }'],
  ['if(x>4.55&&x<4.95) a=red; if(x>4.97&&x<5.02) a=dark;', 'a=mix(a,red,bnd(x,4.55,4.95)); a=mix(a,dark,bnd(x,4.97,5.02));'],
  // samples of one pixel are averaged by their visible brightness, otherwise a single very bright one wins and the edge becomes a staircase
  ['const FS_LENS = GL_HEAD', `const FS_RSV = GL_HEAD + \`out vec4 o;
#ifdef GL_ES
void main(){ o=vec4(0); }
#else
uniform sampler2DMS uMS; uniform vec4 uQ; // samples, exposure. WebGL has no such textures, see Renderer::resolve
void main(){ vec4 s=vec4(0); float k=0.; ivec2 p=ivec2(gl_FragCoord.xy); for(int i=0;i<int(uQ.x);i++){ vec4 c=texelFetch(uMS,p,i); float w=1./(1.+uQ.y*max(c.r,max(c.g,c.b))); s+=c*w; k+=w; } o=s/k; }
#endif
\`;
// edge smoothing on the finished picture: finds the length of a staircase and shifts the pixel towards the true line (method of FXAA)
const FS_FXAA = GL_HEAD + \`in vec2 vUV; out vec4 o; uniform sampler2D uT;
float lu(vec2 u){ return dot(textureLod(uT,u,0.).rgb,vec3(.299,.587,.114)); }
void main(){ vec2 e=1./vec2(textureSize(uT,0)), u=vUV; vec3 c=textureLod(uT,u,0.).rgb; o=vec4(c,1.); float M=dot(c,vec3(.299,.587,.114)), N=lu(u+vec2(0,e.y)), S=lu(u-vec2(0,e.y)), E=lu(u+vec2(e.x,0)), W=lu(u-vec2(e.x,0)); float hi=max(M,max(max(N,S),max(E,W))), lo=min(M,min(min(N,S),min(E,W))), rg=hi-lo; if(rg<max(.045,hi*.11)) return;
  float NE=lu(u+e), SW=lu(u-e), NW=lu(u+vec2(-e.x,e.y)), SE=lu(u+vec2(e.x,-e.y)); float eh=abs(NW+SW-2.*W)+2.*abs(N+S-2.*M)+abs(NE+SE-2.*E), ev=abs(NW+NE-2.*N)+2.*abs(W+E-2.*M)+abs(SW+SE-2.*S); bool h=eh>=ev; float a=h?S:W, b=h?N:E, ga=abs(a-M), gb=abs(b-M), st=h?e.y:e.x, G=.25*max(ga,gb); if(ga>=gb) st=-st; float av=.5*((ga>=gb?a:b)+M);
  vec2 q=u; if(h) q.y+=st*.5; else q.x+=st*.5; vec2 d=h?vec2(e.x,0.):vec2(0.,e.y), q1=q-d, q2=q+d; float l1=lu(q1)-av, l2=lu(q2)-av; bool r1=abs(l1)>=G, r2=abs(l2)>=G; for(int i=0;i<11&&!(r1&&r2);i++){ float k=i<3?1.:i<5?1.5:i<9?2.:i<10?4.:8.; if(!r1){ q1-=d*k; l1=lu(q1)-av; r1=abs(l1)>=G; } if(!r2){ q2+=d*k; l2=lu(q2)-av; r2=abs(l2)>=G; } }
  float d1=h?u.x-q1.x:u.y-q1.y, d2=h?q2.x-u.x:q2.y-u.y, dm=min(d1,d2), off=.5-dm/(d1+d2); bool good=((d1<d2?l1:l2)<0.)!=(M-av<0.); if(!good) off=0.; float sb=clamp(abs((2.*(N+S+E+W)+NE+NW+SE+SW)/12.-M)/rg,0.,1.); sb=smoothstep(0.,1.,sb); off=max(off,sb*sb*.55); if(h) u.y+=off*st; else u.x+=off*st; o=vec4(textureLod(uT,u,0.).rgb,1.); }\`;
const FS_LENS = GL_HEAD`]);
// ---------------------------------------------------------------- thin lines: exact share of the pixel that is covered. A line between two rows gives half to each instead of nothing to both
R['shaders.js'].push(
  ['float line(float x,float w,float fp){ return sat(.5-(abs(x)-w)/fp)*min(1.,2.*w/fp+.15); }', 'float cvL(float d,float w,float f){ return clamp((min(d+f*.5,w)-max(d-f*.5,-w))/f,0.,1.); }\nvec2 gF=vec2(1.);\nfloat line(float x,float w,float f){ return min(1.,cvL(x,w,f)*1.25); }'],
  ['float box(vec2 p,vec2 b,float fp){ vec2 q=abs(p)-b; return sat(.5-max(q.x,q.y)/fp); }', 'float box(vec2 p,vec2 b,float fp);'],
  ['void airport(int i,vec2 w,float fp,inout vec3 alb', 'float box(vec2 p,vec2 b,float fp){ return cvL(p.x,b.x,gF.x)*cvL(p.y,b.y,gF.y); }\nvoid airport(int i,vec2 w,float fp,inout vec3 alb'],
  ['float hl=AQ[i].x*1000., hw=RW[i].x; float big0=step(20.,hw);', 'gF=max(vec2(abs(dot(gX,vec2(sin(a),-cos(a))))+abs(dot(gY,vec2(sin(a),-cos(a)))),abs(dot(gX,vec2(cos(a),sin(a))))+abs(dot(gY,vec2(cos(a),sin(a))))),.01); float hl=AQ[i].x*1000., hw=RW[i].x; float big0=step(20.,hw);'],
  ['line(q.y-ty,.12,fp)', 'line(q.y-ty,.12,gF.y)'], ['line(q.x-cx,.12,fp)', 'line(q.x-cx,.12,gF.x)'], ['line(mod(pq.x,26.)-13.,.12,fp)', 'line(mod(pq.x,26.)-13.,.12,gF.x)'],
  ['line(q.y,.24*mix(.7,1.,big),fp)*step(fract(q.x/50.),.6)', 'line(q.y,.24*mix(.7,1.,big),gF.y)*cvL((fract(q.x/50.+.2)-.5)*50.,15.,gF.x)'], ['line(abs(q.y)-hw+1.4,.45,fp)', 'line(abs(q.y)-hw+1.4,.45,gF.y)'],
  ['sat(.5-(abs(mod(abs(q.y)-1.6,3.6)-1.8)-.9)/fp)', 'cvL(mod(abs(q.y)-1.6,3.6)-1.8,.9,gF.y)'],
  ['float fp=max(length(fwidth(w))*.75,.01); gX=dFdx(w); gY=dFdy(w);', 'float fp=max(length(fwidth(w))*.9,.01); gX=dFdx(w); gY=dFdy(w);'],
  ['road=sat(.5+(2.5-eb)/max(fp,.5))*min(1.,5./fp)*(1.-.75*sat(.5+(.42-eb)/fp));', 'road=cvL(eb,2.5,max(fp,.5))*(1.-.75*cvL(eb,.42,fp));'],
  ['sat((2.2-ed)/max(fp,1.)+.3)*min(1.,5./fp)', 'cvL(ed,2.4,max(fp,1.))*.85'],
  ['hedge=sat(-min(min(e.x,e.y)-3.4,abs(eb-7.2)-1.7)/max(fp,1.))*step(4.6,eb)*step(.55,k.y+.25*hh.x)*min(1.,7./fp);', 'hedge=max(cvL(min(e.x,e.y),3.2,max(fp,1.)),cvL(eb-7.2,1.7,max(fp,1.)))*step(4.6,eb)*step(.55,k.y+.25*hh.x);'],
  ['sat(.5+(5.2-ds)/fp)*min(1.,10./fp)', 'cvL(ds,5.2,fp)'], ['max(sat(.5+(.075-abs(ds-4.75))/fp),sat(.5+(.075-ds)/fp)*step(.5,fract(sl0/12.)))', 'max(cvL(ds-4.75,.075,fp),cvL(ds,.075,fp)*step(.5,fract(sl0/12.)))'],
  ['max(sat(.5+(.6-abs(fract(a0/(17.+9.*hsh))-.5)*(17.+9.*hsh))/fp)*step(9.,se)*step(.25,fract(a0*.013+hsh*3.)),sat(.5+(.6-abs(mm.y+(hsh-.5)*14.))/fp))*min(1.,1.3/fp)', 'max(cvL((fract(a0/(17.+9.*hsh))-.5)*(17.+9.*hsh),.6,fp)*step(9.,se)*step(.25,fract(a0*.013+hsh*3.)),cvL(mm.y+(hsh-.5)*14.,.6,fp))'],
  ['sat(.5+(1.4-abs(fract(dv/(19.+8.*hsh)+.31)-.5)*(19.+8.*hsh))/fp)', 'cvL((fract(dv/(19.+8.*hsh)+.31)-.5)*(19.+8.*hsh),1.4,fp)'], ['*min(1.,2.8/fp)', ''],
  ['sat(.5+(1.5-p1)/fp)*min(1.,3./fp)', 'cvL(p1,1.5,fp)'], ['sat(.5+(1.1-p1)/fp)*min(1.,2.2/fp)', 'cvL(p1,1.1,fp)'],
  ['max(sat(.5+(.07-abs(max(a.x-48.,a.y-29.)))/fp),max(sat(.5+(.07-a.x)/fp)*step(a.y,29.),sat(.5+(.07-abs(length(z)-9.15))/fp)))', 'max(cvL(max(a.x-48.,a.y-29.),.07,fp),max(cvL(a.x,.07,fp)*step(a.y,29.),cvL(length(z)-9.15,.07,fp)))'], ['sat(.5+(.07-abs(max(bx2.x,bx2.y)))/fp)', 'cvL(max(bx2.x,bx2.y),.07,fp)'],
  ['sat(.5+(.06-abs(fract(q.x/g.x/2.6)-.5)*2.6)/fp)', 'cvL((fract(q.x/g.x/2.6)-.5)*2.6,.06,fp)'], ['sat(.5+(.06-abs(rr-8.))/fp)', 'cvL(rr-8.,.06,fp)'], ['sat(.5+(.10-abs(sd-.08))/fp)', 'cvL(sd-.08,.10,fp)'],
  ['kc>2.5?max(sat(.5+(.07-abs(ac-.16))/fp),sat(.5+(.07-abs(ac-4.0))/fp)*step(.55,fract(al/9.))):sat(.5+(.07-ac)/fp)*step(.5,fract(al/9.))', 'kc>2.5?max(cvL(ac-.16,.07,fp),cvL(ac-4.0,.07,fp)*step(.55,fract(al/9.))):cvL(ac,.07,fp)*step(.5,fract(al/9.))'],
  // lettering: the size of the pixel is measured outside of the frame, otherwise its border turns into a dotted line
  ['if(abs(n0.x)>.35){ if(z>-11.35', 'vec2 gz=vec2(dFdx(z),dFdy(z)), gy=vec2(dFdx(y),dFdy(y)); if(abs(n0.x)>.35){ if(z>-11.35'],
  ['texture(uReg,vec2(q.x,q.y*.5)).r', 'textureGrad(uReg,vec2(q.x,q.y*.5),vec2(gz.x/8.8,gy.x/1.94),vec2(gz.y/8.8,gy.y/1.94)).r*step(.004,q.x)*step(q.x,.996)'],
  ['texture(uReg,vec2(q.x*.5,.5+q.y*.5)).r', 'textureGrad(uReg,vec2(q.x*.5,.5+q.y*.5),vec2(gz.x/4.2,gy.x/.96),vec2(gz.y/4.2,gy.y/.96)).r*step(.01,q.x)*step(q.x,.99)']);
// patterns inside of lines get the same treatment: stop line across the taxiway (two solid lines), dashes on roads, zebra crossings
R['shaders.js'].push(
  ['float hs=box(q-vec2(cx,hy),vec2(tw,.55),fp)*step(.4,fract((q.y-hy)*1.8)); yel=max(yel,hs*sat(1.5-fp));', 'float hs=cvL(q.x-cx,tw,gF.x)*min(1.,(cvL(q.y-hy-.30,.17,gF.y)+cvL(q.y-hy+.30,.17,gF.y))*1.25); yel=max(yel,hs);'],
  ['cvL(ds,.075,fp)*step(.5,fract(sl0/12.))', 'cvL(ds,.075,fp)*cvL((fract(sl0/12.+.75)-.5)*12.,3.,fp)'],
  ['cvL(ac-4.0,.07,fp)*step(.55,fract(al/9.))):cvL(ac,.07,fp)*step(.5,fract(al/9.))', 'cvL(ac-4.0,.07,fp)*cvL((fract(al/9.+.725)-.5)*9.,2.025,fp)):cvL(ac,.07,fp)*cvL((fract(al/9.+.75)-.5)*9.,2.25,fp)'],
  ['step(.5,fract(ac/1.05+.25))', 'mix(cvL((fract(ac/1.05)-.5)*1.05,.2625,fp),.5,sat(fp-.6))']);
// ---------------------------------------------------------------- outline of the aircraft. Facets just past the edge still show a sliver there; turning their normal round, or letting the waviness of the skin tip it away from the eye, made the belly reflect the sky (light dots along the lower edge).
// The model builder marks outer skins (u = -9) whose normals point outwards for certain: they are turned only when clearly seen from behind. Every normal is kept facing the eye, and a mirror never returns more than it receives
R['shaders.js'].push(['float bnd(float x,float a,float b){', 'vec3 fc(vec3 n,vec3 v){ float k=dot(n,v)+.01; return k>0.?normalize(n-v*k):n; }\nfloat bnd(float x,float a,float b){'],
  ['if(dot(N,fn)<0.) N=-N;', 'float nv=dot(N,vd); if(vUV.x<-8.&&uAcP.x<.5&&nv<(vM>3.5&&vM<4.5||vM>32.5&&vM<33.5?.30:.50)) N=fc(N,vd); else if(dot(N,fn)<0.) N=-N;'],
  ['N=normalize(N+gN);', 'N=normalize(N+gN); if(uAcP.x<.5) N=fc(N,vd);'],
  ['+vec3(wv.x,wv.y,-wv.x)*.030);', '+vec3(wv.x,wv.y,-wv.x)*.030); if(uAcP.x<.5) GN=fc(GN,vd);'],
  ['(mix(.075,.21,wh)+(1.-mix(.075,.21,wh))*f2)*min(coat,1.6)*1.12*', 'min((mix(.075,.21,wh)+(1.-mix(.075,.21,wh))*f2)*min(coat,1.6)*1.12,1.)*'],
  ['dif*=(1.-.60*f2)*', 'dif*=(1.-.60*f2-.35*smoothstep(.6,1.,f2))*']);
// Slivers seen edge-on: the normal is taken inside of the covered part, and the differences to the neighbouring pixels (blur of the reflection, spread of the rays) fade out, they are meaningless there
R['shaders.js'].push(['uniform float uCurv; out vec3 vRel,vN,vL;', 'uniform float uCurv; centroid out vec3 vN; out vec3 vRel,vL;'],
  ['in vec3 vRel,vN,vL; in vec2 vUV; flat in float vM; layout(location=0) out vec4 o; uniform sampler2D uPanel', 'centroid in vec3 vN; in vec3 vRel,vL; in vec2 vUV; flat in float vM; layout(location=0) out vec4 o; uniform sampler2D uPanel'],
  ['vec3 c=envC(vRel,R,min(l,6.));', 'float eq=smoothstep(.06,.24,-dot(N,vd)); l=mix(min(l,log2(max(abs(R.y)*uEnvM.z*.06,1.))),l,eq); vec3 c=envC(vRel,R,min(l,6.));'],
  ['ox=dFdx(vL),oy=dFdy(vL),dx=dFdx(d0),dy=dFdy(d0);', 'ox=dFdx(vL)*eq,oy=dFdy(vL)*eq,dx=dFdx(d0)*eq,dy=dFdy(d0)*eq;']);
// ---------------------------------------------------------------- horizon from high up. The sky table is split exactly at the true horizon (uAmbUp.w = dip in radians), haze over the ground uses the light on the way to the ground (at dawn it lies in the shadow of the earth) and the sea goes on behind the edge of the map
R['shaders.js'].push(
  ['float az=acos(clamp(dot(a,s),-1.,1.)); float v=sign(el)*sqrt(abs(el)/(PI*.5));', 'float az=acos(clamp(dot(a,s),-1.,1.)), e=el+uAmbUp.w, v=e>=0.?64.5+63.*sqrt(e/(PI*.5+uAmbUp.w)):63.5-63.*sqrt(-e/(PI*.5-uAmbUp.w));'],
  ['mix(.5/256.,1.-.5/256.,az/PI), .5+.5*v*(1.-1./128.))', 'mix(.5/256.,1.-.5/256.,az/PI), v/128.)'],
  ['float v=(vUV.y*2.-1.)/(1.-1./128.); float el=sign(v)*v*v*PI*.5; el=clamp(el,-1.5707,1.5707);', 'float hh0=max(uP.x,2.), dp=atan(sqrt(2.*hh0/RE)), j=floor(vUV.y*128.), v=j>63.5?(j-64.)/63.:(63.-j)/63.; bool gr=j<63.5; float el=clamp(gr?-dp-v*v*(PI*.5-dp):-dp+v*v*(PI*.5+dp),-1.5707,1.5707);'],
  ['float disc=r0*r0*(mu*mu-1.)+RE*RE; bool gr=mu<0.&&disc>0.; float L=gr? -r0*mu-sqrt(disc) :', 'float L=gr? 2.*h0/(-mu+sqrt(max(mu*mu-2.*h0*(1.-mu*mu)/RE,0.))) :'],
  ['  if(gr) L=max(-h0/min(mu,-1e-4)*1.,0.)<L? L:L;\n', ''],
  ['  if(gr) sum+=T*Tsun(1.,max(s.y,0.))*max(s.y,0.)*vec3(.02,.03,.04);\n', ''],
  ['vec3 aerial(vec3 c,vec3 rel){ vec3 T=aerialT(rel); vec3 d=normalize(rel); d.y=max(d.y,-.015)+.012; return c*T+skyCol(normalize(d))*(1.-T); }', `vec3 seaP(vec3 d){ float c=max(length(d.xz),1e-4), k=d.y/c; return vec3(d.x/c,0.,d.z/c)*(2.*uCam.y/(-k+sqrt(max(k*k-2.*uCam.y/6371e3,0.))))-vec3(0.,uCam.y,0.); } // where a ray meets the sea, height as on a flat map
vec3 hzc(vec3 c,vec3 rel,vec3 T){ float w=smoothstep(500.,2600.,uCam.y)*smoothstep(.22,.05,uSun.y); if(w<=0.) return c; vec3 d=normalize(rel-vec3(0.,dot(rel.xz,rel.xz)/12742e3,0.)), e=vec3(0); float dp=-sin(uAmbUp.w), up=smoothstep(dp,dp+.05,d.y); if(up>0.) e=skyCol(d)*(1.-T)*up; if(up<1.){ vec3 g=normalize(vec3(d.x,min(d.y,dp-1e-4),d.z)); e+=skyCol(g)*min((1.-T)/max(1.-aerialT(seaP(g)),1e-4),1.)*(1.-up); } return mix(c,e+uAmbUp.rgb*vec3(.30,.32,.36)*(1.-T),w); }
vec3 aerial(vec3 c,vec3 rel){ vec3 T=aerialT(rel); vec3 d=normalize(rel); d.y=max(d.y,-.015)+.012; return c*T+hzc(skyCol(normalize(d))*(1.-T),rel,T); }`],
  ['S=S*A+skyCol(ad)*(1.-A)*(1.-T);', 'S=S*A+hzc(skyCol(ad)*(1.-A),rel+vec3(0.,dot(rel.xz,rel.xz)/12742e3,0.),A)*(1.-T);'],
  ['vec3 d=normalize(q.xyz/q.w); vec3 c=skyCol(d); float cs=dot(d,uSun.xyz);\n  float dip=-sqrt(2.*max(uCam.y,2.)/6371e3);', `vec3 d=normalize(q.xyz/q.w); float cs=dot(d,uSun.xyz), dip=-sin(uAmbUp.w), hw=max(fwidth(d.y),1e-5); vec3 c=skyCol(normalize(vec3(d.x,max(d.y,dip+1e-5),d.z)));
  if(d.y<dip+hw){ vec3 g=normalize(vec3(d.x,min(d.y,dip-1e-5),d.z)), s=aerial(uAmbUp.rgb*vec3(.012,.030,.040)+skyCol(normalize(vec3(d.x,.06,d.z)))*.30,seaP(g)); c=mix(s,c,smoothstep(-hw,hw,d.y-dip)); }
 `]);
// ---------------------------------------------------------------- stars. One fixed set for every zoom: 28,000 stars, counts per magnitude as in the real sky (N = 10^(m/2+.7)), always drawn. Only the exposure decides what shows:
// uSt.y is what the camera makes of a star of magnitude 0 (moonlight and twilight close it down), a longer lens changes nothing but the distances. A star is one pixel, only the few brightest spill over
R['shaders.js'].push(['const FS_SKY = L => GL_HEAD + GL_NOISE + GL_FRAME + GL_ATMO + L + `in vec2 vUV; layout(location=0) out vec4 o; uniform vec3 uSunT; uniform vec3 uMoon;', `const FS_SKY = L => GL_HEAD + GL_NOISE + GL_FRAME + GL_ATMO + L + \`in vec2 vUV; layout(location=0) out vec4 o; uniform vec3 uSunT; uniform vec3 uMoon; uniform vec2 uSt; // sidereal angle, exposure
vec3 stars(vec3 d){ const vec3 P=vec3(0.,.7373,-.6756), X=vec3(0.,.6756,.7373); float cs=cos(uSt.x), sn=sin(uSt.x); vec2 e=vec2(dot(d,X),d.x); vec3 v=vec3(e.x*cs-e.y*sn,e.x*sn+e.y*cs,dot(d,P)), a=abs(v), gx=dFdx(v), gy=dFdy(v); int f; vec2 u;
  if(a.z>=max(a.x,a.y)){ f=v.z>0.?0:1; u=v.xy/a.z; } else if(a.x>=a.y){ f=v.x>0.?2:3; u=v.yz/a.x; } else { f=v.y>0.?4:5; u=v.xz/a.y; } ivec2 id=ivec2(floor((u*.5+.5)*160.)), sd=id+ivec2(f*7919,0); vec2 r=hash2(sd), q=hash2(sd+ivec2(3571,86028)); u=(vec2(id)+.15+.7*q)/80.-1.;
  float w=.35*pow(1.+dot(u,u),-1.5); if(r.x>w) return vec3(0); float hi=exp(-uCam.y/8000.), air=min(hi/(max(d.y,0.)+.04),20.), m=7.5+.60206*log2(max(r.x/w,1e-6)), g=f==0||f==2||f==4?1.:-1.; vec3 s=normalize(f<2?vec3(u,g):f<4?vec3(g,u):vec3(u.x,g,u.y));
  vec3 dl=s-v; vec2 o=vec2(dot(dl,gx)/max(dot(gx,gx),1e-14),dot(dl,gy)/max(dot(gy,gy),1e-14)); /* distance in pixels: exactly one pixel holds the star, so it neither fades between two nor grows */ float b=max(1.8-m,0.), x=(o.x>=-.5&&o.x<.5&&o.y>=-.5&&o.y<.5?1.:0.)+min(b*.35,.7)*exp(-dot(o,o)/(.5+.35*b)); if(x<.003) return vec3(0); vec3 col=mix(vec3(.72,.84,1.12),vec3(1.25,.92,.62),smoothstep(.25,1.,r.y*r.y)); float tw=1.+min(.05*air,.4)*sin(uTime*(7.+q.x*9.)+q.y*40.)*sin(uTime*(3.1+q.y*4.)+q.x*50.); return col*(uSt.y*tw*x*pow(10.,-.32*(m+.2*air))); }`],
  ['vec3 a=abs(d); vec2 st=a.y>max(a.x,a.z)?d.xz/a.y:a.x>a.z?d.yz/a.x+7.:d.xy/a.z+19.; st*=130.; ivec2 id=ivec2(floor(st)); vec2 r=hash2(id), r2=hash2(id+501); vec2 f=fract(st)-.2-.6*r2; float mag=pow(r.x,90.)*1.5; float tw=.75+.25*sin(uTime*(3.+r2.x*5.)+r.y*40.); c+=mix(vec3(1.,.8,.6),vec3(.7,.85,1.),r.y)*mag*exp(-dot(f,f)*230.)*.15*uNight*up*tw*smoothstep(-.02,.25,d.y);\n    float md=', 'if(uSt.y>0.&&up>0.) c+=stars(d)*up; float md='],
  // single points are no staircase: leave them alone, or every star grows into a small cross
  ['if(rg<max(.045,hi*.11)) return;\n  float NE=lu(u+e), SW=lu(u-e), NW=lu(u+vec2(-e.x,e.y)), SE=lu(u+vec2(e.x,-e.y));', 'if(rg<max(.045,hi*.11)) return;\n  float NE=lu(u+e), SW=lu(u-e), NW=lu(u+vec2(-e.x,e.y)), SE=lu(u+vec2(e.x,-e.y)), mh=(max(hi,max(max(NE,SW),max(NW,SE)))+min(lo,min(min(NE,SW),min(NW,SE))))*.5; if(step(mh,M)+step(mh,N)+step(mh,S)+step(mh,E)+step(mh,W)+step(mh,NE)+step(mh,SW)+step(mh,NW)+step(mh,SE)<1.5) return;'],
  // the soft lens would smear a star of one pixel into nothing
  ['r=mix(r,smoothstep(vec3(-.04),vec3(1.02),r),.28); o=vec4(', 'vec2 p2=2./R; float nb=max(max(dot(texture(uT,vUV+vec2(p2.x,0.)).rgb,L),dot(texture(uT,vUV-vec2(p2.x,0.)).rgb,L)),max(dot(texture(uT,vUV+vec2(0.,p2.y)).rgb,L),dot(texture(uT,vUV-vec2(0.,p2.y)).rgb,L))), lc=dot(c0,L); r=max(r,c0*smoothstep(.25,.6,(lc-nb)/max(lc,.02)));\n  r=mix(r,smoothstep(vec3(-.04),vec3(1.02),r),.28); o=vec4(']);
// ---------------------------------------------------------------- exhaust. The gas is so fast (about 300 m/s, 5 m per picture) that no eddy is seen twice: the pattern is thrown anew for every picture (`uTm` counts the pictures and rests in a pause). During one exposure many eddies pass, so every ray is spread along its bend and a little to all sides: the view through it is matte. Hardly any tint
{ const i = R['shaders.js'].findIndex(p => p[1].includes('const FS_HEAT = GL_HEAD')); let t = R['shaders.js'][i][1]; const rep = (a, b) => { if (t.split(a).length !== 2) throw new Error('heat patch does not fit: ' + a.slice(0, 60)); t = t.replace(a, () => b); };
  const a = t.indexOf('// eddies grow with the jet'), b = t.indexOf('void main(){', a); t = t.slice(0, a) + `float rnd(float n,float t){ return fract(sin(n*12.9898+t*78.233)*43758.5453); }
vec2 eddy(vec3 p,float S,float px){ vec2 r=vec2(0); float z=S; for(int k=0;k<4;k++){ float n=float(k)*7., t=uTm, a=k==0?.21:k==1?.24:k==2?.38:.36; if(k<3){ t=floor((uTm+float(k)*3.)*(k<2?.25:.5)); a*=mod(uTm,2.)<.5?1.:-1.; } /* the large eddies swing to and fro from picture to picture: pure chance would also contain slow swings, and the eye sees those as bobbing */ vec3 q=vec3(p.x/(z*2.2),p.yz/z)+vec3(rnd(n+1.,t),rnd(n+2.,t),rnd(n+3.,t)); r+=(vec2(textureLod(uN3,q,0.).b,textureLod(uN3,q.yzx+vec3(.37,.71,.13),0.).b)-.55)*a*smoothstep(8.,24.,z/px); z*=.40; } return r; }
` + t.slice(b);
  rep('uniform float uTm;', 'uniform float uTm,uTi;'); rep('W=0.,tm=0.;', 'W=0.,tm=0.,den=0.;');
  rep('for(int e=0;e<2;e++){ float bw=Q[e].x*uO[e].w; if(bw<.004) continue; float fw=min(length(e==0?fa:fb),6.), S=max(Q[e].z*3.4,fw*42.);', 'for(int e=0;e<2;e++){ den+=Q[e].x*uPl.x/max(Q[e].z,.1); float bw=Q[e].x*uO[e].w; if(bw<.004) continue; float S=Q[e].z*3.4;');
  rep('off+=eddy(P[e]+vec3(0.,float(e)*37.,float(e)*11.),S,uTm)*bw*uPl.z*far*min(1.,Q[e].z*3.4/S*1.6);', 'off+=eddy(P[e]+vec3(0.,float(e)*37.,float(e)*11.),S,Q[e].y/(uUv.y*uRes.y))*bw*uPl.z*far;');
  const c = t.indexOf('if(W>.004){ off='), d2 = t.indexOf('o=vec4(c,1.); }', c); t = t.slice(0, c) + `if(W>.004){ off=clamp(off*uUv*2.6,-.016,.016); vec2 bl=uUv*.0088*W, ed=1.5/uRes.xy; float ro=6.2832*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))+rnd(50.,uTm)); vec3 s=c*.2; float k=.2; for(int i=0;i<14;i++){ float g=float(i)*2.39996+ro; vec2 u=clamp(vUV+off*(.1+1.5*fract(float(i)*.61803+ro))+vec2(cos(g),sin(g))*sqrt((float(i)+.5)/14.)*bl,0.,1.); float ok=smoothstep(tm-.5,tm+1.5,min(dist(u+ed),dist(u-ed))); s+=texture(uT,u).rgb*ok; k+=ok; } c=mix(c,s/k,smoothstep(.004,.05,W)); }
  if(uTi>0.&&den>.002){ float si=dot(d,uAx.xyz); c*=exp(-vec3(.35,.65,1.)*(uTi*min(den*min(1./sqrt(max(1.-si*si,.04)),4.),1.6))); } ` + t.slice(d2); rep('uniform vec4 uO[2],uAx,uPl;', 'uniform vec4 uO[4],uAx,uPl;'); rep('vec3 P[2]; vec3 Q[2]; P[0]=P[1]=Q[0]=Q[1]=vec3(0);', 'vec3 P[4]; vec3 Q[4]; for(int e=0;e<4;e++) P[e]=Q[e]=vec3(0);'); rep('for(int e=0;e<2;e++){ float bw=0.,', 'for(int e=0;e<4;e++){ if(uO[e].w<=0.&&uTi<=0.||dot(uO[e].xyz,uO[e].xyz)==0.) continue; float bw=0.,'); rep('for(int e=0;e<2;e++){ den+=', 'for(int e=0;e<4;e++){ den+='); t = t.replace(/\n\s*vec3 fa=fwidth\(P\[0\]\), fb=fwidth\(P\[1\]\);/, ''); R['shaders.js'][i][1] = t; }
require('./patches_planes.js')(R);

// distant trees: of every block of four places one tree stays, and always another one. With the same corner every time they stood in rows
R['shaders.js'].push(['ivec2 c=ivec2(k%(n/uStr),k/(n/uStr))*uStr; ivec2 gid=ivec2(floor(aT.xy/aT.z+.5))*n+c;', 'ivec2 c=ivec2(k%(n/uStr),k/(n/uStr))*uStr, g0=ivec2(floor(aT.xy/aT.z+.5))*n, bl=(g0+c)>>1; int pk=int(hash2(bl+4711).x*3.999); ivec2 pc=ivec2(pk&1,pk>>1); if(uStr==2) c+=pc; ivec2 gid=g0+c;'],
  ['bool main_=((c.x|c.y)&1)==0;', 'bool main_=(gid&1)==pc;']);
// Clouds: the density is a function of its own now, because the picture asks for it a second time, between the camera and an aircraft. What an aircraft leaves behind in a
// cloud: core/wake.cpp draws a map with the coordinates of the wake and a table that says where the air at a place of the wake came from; the cloud is read there.
R['shaders.js'].push([t => {
  const a = t.indexOf('const float R2=12742e3;\nfloat ign(vec2 p)'), b = t.indexOf('float dens(vec3 p,float alt,bool fine){', a), c = t.indexOf('float altAt(', b), d = t.indexOf('void main(){ o=vec4(0,0,0,1); oD=vec4(1e5);', c), h = t.lastIndexOf('const FS_CLOUD = L =>', a);
  if ([a, b, c, d, h].some(x => x < 0)) throw new Error('clouds not found'); const ign = t.slice(a, b), den = t.slice(b, c), rest = t.slice(c, d);
  const raw = den.replace('float dens(', 'float densR(').replace('return clamp(d*4.2,0.,1.); }', 'return d; }').replace('bool fine){', 'bool fine,vec3 pf){').replace('textureLod(uN3,q/215.,0.)', 'textureLod(uN3,(pf-vec3(uCloudP.z,0,uCloudP.w))/215.,0.)'); if (!raw.includes('(pf-')) throw new Error('fine noise not found'); if (raw.includes('4.2')) throw new Error('density not found');
  const cld = `uniform sampler2DArray uWkA,uWkB; uniform sampler3D uWkD,uN3; uniform vec4 uWk,uWkO,uPl[8]; uniform int uPln;
${ign}${raw}// coordinates in the wake: a height of the flight path, distance to the side, age, distance of the two vortices; b to the right (length: 1 + heat), bank, strength; q place in units of that distance
bool wkAt(vec3 p,float alt,out vec4 a,out vec4 b,out vec2 q){ if(uWk.z<.5) return false; vec2 r=p.xz-uCam.xz, u=(r-uWkO.xy)/uWk.x; float l=0.; if(max(abs(u.x),abs(u.y))>.985){ u=(r-uWkO.zw)/uWk.y; l=1.; if(max(abs(u.x),abs(u.y))>.985) return false; }
  a=textureLod(uWkA,vec3(u*.5+.5,l),0.); if(a.w<.5) return false; b=textureLod(uWkB,vec3(u*.5+.5,l),0.); vec2 e=vec2(a.y,alt-uCam.y-a.x)/a.w; float c=cos(b.z),s=sin(b.z); q=vec2(e.x*c-e.y*s,e.x*s+e.y*c); return abs(q.x)<3.&&q.y+a.z>-2.&&q.y<1.6; }
float gain(vec3 p){ return mix(13.,4.2,smoothstep(150.,2600.,length(p-uCam.xyz))); } // from close by a cloud has a crisp edge
float dens(vec3 p,float alt,bool fine){ vec4 a,b; vec2 q; float k=gain(p); if(!fine||!wkAt(p,alt,a,b,q)) return clamp(densR(p,alt,fine,p)*k,0.,1.);
  vec2 D=textureLod(uWkD,vec3(abs(q.x)/3.,(q.y+a.z+2.)/8.,sqrt(a.z/4.5)*(127./128.)+.5/128.),0.).rg; if(q.x<0.) D.x=-D.x; float c=cos(b.z),s=sin(b.z),ht=length(b.xy); vec2 g=vec2(D.x*c+D.y*s,D.y*c-D.x*s)*a.w; vec3 dp=vec3(b.x/ht*g.x,g.y,b.y/ht*g.x); float mv=min(length(D),1.); /* small eddies in the wake: without them the wound up cloud has even ribs */ vec3 ed=textureLod(uN3,p/(a.w*9.)+.31,0.).rgb+textureLod(uN3,p.zxy/(a.w*3.7)+.17,0.).brg*.45-.72; dp+=ed*a.w*mv*(.25+.35*min(a.z,2.));
  float d=densR(p+dp,alt+dp.y,true,p); /* the coarse shape travels with the air, the smallest eddies form where they are */ d=clamp((d-dp.y*.0035*step(1e-5,d))*(k+2.*mv),0.,1.); /* mixed air has a crisp edge */ vec2 o=q+D; d*=1.-(ht-1.)*exp(-dot(o,o)*4.5); /* air that sinks gets warmer and drier, the exhaust evaporates droplets */ return b.w<1.?mix(clamp(densR(p,alt,true,p)*k,0.,1.),d,b.w):d; }
// longest step that still shows the wake: along the flight path it hardly changes. Towards the edge (same distance as in table() in wake.cpp) it grows into dt, the step outside: a jump would show as a square, because long steps look deeper into a cloud and find it darker
float wkStep(vec3 p,float alt,float t,vec3 d,float dt){ vec4 a,b; vec2 q; if(!wkAt(p,alt,a,b,q)) return 1e9; float y=q.y+a.z,g=smoothstep(.3,1.,length(vec2(q.x/2.95,y<0.?y/2.:max(q.y,0.)/1.6))); float l=dot(d.xz,normalize(b.xy)); return mix(min(dt,max(a.w*.16/max(sqrt(l*l+d.y*d.y),.05),t*.006)),dt*1.14,g); }
${rest}vec3 cldL(vec3 p,float alt,float de,float p0,float p1){ const float p2=.0795775, sg=.030; vec3 E=uLightCol.rgb; float od=0.; float sl=14., tl=0.; for(int k=0;k<5;k++){ tl+=sl; vec3 lp=p+uLight.xyz*tl; od+=dens(lp,alt+uLight.y*tl,k<2)*sl; sl*=2.35; } od*=sg;
  float ne=1.-smoothstep(300.,3000.,length(p-uCam.xyz)), oc=ne>0.?1.-.3*ne*dens(p+vec3(0.,20.,0.),alt+20.,true):1.; float hh=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x); vec3 Li=E*(exp(-od)*p0+.55*exp(-od*.33)*p1+.42*exp(-od*.09)*p2*1.7)*3.1*(1.-.45*exp(-de*7.)); Li+=oc*(1.-.45*uWx.w-.25*uWx.x)*mix(uAmbDn.rgb*1.1+uAmbUp.rgb*mix(.28,.50,smoothstep(.7,1.,uHaze.z)),uAmbUp.rgb*1.15,smoothstep(0.,.9,hh)); if(uWx.z>.001) Li+=vec3(.75,.82,1.)*uWx.z*mix(.9,.16,uNight)*exp(-length(p.xz-uCam.xz-uWx2.xz)/2400.); return Li; }
float cldM(vec3 p,float hh){ if(uHaze.z<=.7) return 1.; vec2 cw=p.xz-uCloudP.zw; CN return mix(1.,mix(.40,1.55,smoothstep(.30,.68,cn)),smoothstep(.7,1.,uHaze.z)*(.55+.45*uWx.w)*(1.-hh)); }
// distance of the picture point, 1e9 for the sky; does it belong to an aircraft?
bool isPl(vec3 r){ for(int i=0;i<uPln;i++){ vec3 d=r-uPl[i].xyz; if(dot(d,d)<uPl[i].w*uPl[i].w) return true; } return false; }
vec3 relAt(vec2 u,float z){ vec4 w=uInvVP*vec4(u*2.-1.,z*2.-1.,1.); return w.xyz/w.w; }
// the pixel whose depth counts for a point of the coarse cloud picture (its middle p, size of that picture cs). That middle often lies exactly between two pixels: the pass of the clouds and the composition have to take the same one
vec2 pixOf(vec2 p,vec2 cs){ return (floor(p/cs*uRes.xy+.01)+.5)/uRes.xy; }
// distance at which a ray enters the layer of the clouds, 1e9: never; does a point lie closer than that, in front of all clouds? k: share of that distance
float enter(vec3 d){ float hz=length(d.xz),y=uCam.y; if(y<uCloudP.x){ vec2 s=shell(d.y,hz,uCloudP.x); return d.y<0.&&s.y<0.?1e9:s.y; } if(y>uCloudP.y){ vec2 s=shell(d.y,hz,uCloudP.y); return s.x<0.?1e9:s.x; } return 0.; }
bool before(vec3 r,float k){ return length(r)<enter(normalize(r))*k; }
`;
  const m = t.slice(d).match(/float cn=[^\n]*?; Li\*=/); if (!m) throw new Error('light of the clouds not found'); const cl2 = cld.replace('CN', () => m[0].slice(0, -5));
  return t.slice(0, h) + 'const GL_CLD = `' + cl2 + '`;\n' + t.slice(h, a).replace('uniform sampler3D uN3; ', '') + '${GL_CLD}' + t.slice(d);
}, ''],
  // an aircraft is not in the way of the clouds here: its outline moved through the picture and drew streaks when the frames were averaged. What lies in front of it is added in FS_COMP
  // Nor is anything that lies in front of all clouds, as trees, houses and hills do for a camera near the ground: otherwise there is no cloud in the points of this coarse picture that hit a leaf, and the sky beside the leaf gets none. FS_COMP gives the cloud to the part of the pixel that is sky. It goes as far as what one sees next to the leaf, up to the sky or to a mountain; where nothing of that is near, nobody sees it and there is none
  ['if(z<1.){ vec4 w=uInvVP*vec4(vUV*2.-1.,z*2.-1.,1.); tmax=min(tmax,length(w.xyz/w.w)); }\n  float hz', 'if(uNear>0){ vec2 u=pixOf(gl_FragCoord.xy,floor((uRes.xy+float(uNear)-1.)/float(uNear))); z=textureLod(uDepth,u,0.).r; if(z<1.){ vec3 w=relAt(u,z); if(!isPl(w)) tmax=min(tmax,behind(w,z,enter(normalize(w)))); } } else if(z<1.) tmax=min(tmax,length(relAt(vUV,z))); \n  float hz'],
  ['void main(){ o=vec4(0,0,0,1); oD=vec4(1e5);', `uniform sampler2D uWorld; uniform int uNear; // pixels per point of the cloud picture, 0: stop at everything
float lzC(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }
// how far the ray goes at a point w of depth z; f: where the clouds begin
float behind(vec3 w,float z,float f){ float l=length(w); if(l>=f) return l; float k=l/lzC(z); vec2 e=2./uRes.xy; for(int r=0;r<=uNear;r++){ float m=0.; for(int i=-r;i<=r;i++) for(int j=-r;j<=r;j++){ if(max(abs(i),abs(j))<r) continue; vec2 u=vUV+e*vec2(i,j); if(textureLod(uWorld,u,0.).a>6.) return 1e9; float zq=textureLod(uDepth,u,0.).r,q=lzC(zq)*k; if(q>=f&&!isPl(relAt(u,zq))) m=max(m,q); } if(m>0.) return m; } return l; }
void main(){ o=vec4(0,0,0,1); oD=vec4(1e5);`],
  [t => { const a = t.indexOf('for(int i=0;i<uSteps*2;i++){ if(t>t1||T<.015) break;'), b = t.indexOf('float ex=de*sg; float Ts=exp(-ex*dt);', a); if (a < 0 || b < 0) throw new Error('march not found');
    return t.slice(0, a) + `int nf=0; bool loose=true; for(int i=0;i<uSteps*2+(uWk.z>.5?110:30);i++){ vec3 p=uCam.xyz+d*t; float alt=altAt(d.y,t,hz); float dt=min(base*(1.+t/22000.),12.+t*.10); /* finer close to the camera, the view through a cloud ends after some ten metres */ float ws=uWk.z>.5&&nf<80?wkStep(p,alt,t,d,dt):1e9; if(ws<dt) nf++;
    float da=min(dt*1.7,ws*1.5); /* step in empty air */ float sh=fract(jit+float(i)*.61803399); if(i==0){ /* each step is longer than the one before by the same factor (1.17 close to the camera), so the shift has to be spread like that too, and the next step is counted from the shifted place: otherwise there is a strip at every step that no ray looks at, and a line */ vec2 g=12.+t*.10<base*(1.+t/22000.)?vec2(120.,1.17):vec2(22000.,1.+base*1.7/22000.); t+=ws<dt?da*sh:(t+g.x)*(pow(g.y,sh)-1.); p=uCam.xyz+d*t; alt=altAt(d.y,t,hz); if(ws>=dt){ dt=min(base*(1.+t/22000.),12.+t*.10); da=min(dt*1.7,ws*1.5); } } else if(loose&&ws>=dt){ da*=sh; dt*=sh; } loose=ws<dt; /* The whole ray is shifted, by up to one full step: every distance is then looked at equally often, and how far a ray gets into a cloud does not depend on where the cloud begins; otherwise lines appear. In a wake the steps are so short that all rays leave it at the same place, so they are shifted anew behind it, by one step of random length. That step counts like any other: left out, it was a gap inside the cloud and drew a dark frame around the wake */ if(t>t1-.1||T<.015) break; float de=dens(p,alt,t<26000.);
    if(de<=0.){ t+=da; continue; } dt=min(min(dt,ws),t1-t);
    float hh=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x); vec3 Li=cldL(p,alt,de,p0,p1); if(uNight>.01) for(int i=0;i<NT;i++){ vec2 q2=p.xz-TW[i].xy*1000.; float rr=TW[i].z*1000.; Li+=vec3(1.,.55,.25)*uNight*.0020*exp(-dot(q2,q2)/(rr*rr*2.6+1e6))*min(1.,rr/1500.)*exp(-hh*3.); }
    Li*=cldM(p,hh);
    ` + t.slice(b); }, ''],
  ['float t=t0+base*1.7*(1.+t0/22000.)*jit;', 'float t=t0;'],
  ['vec3 c=texture(uWorld,U).rgb; if(uMB>0.', 'vec4 cw=texture(uWorld,U); vec3 c=cw.rgb; float sk=cw.a; if(uMB>0.'], ['c=vec3(0); for(int i=0;i<8;i++) c+=texture(uWorld,U+v*((float(i)+.5)/8.-.5)).rgb; c/=8.; } } }', 'cw=vec4(0); for(int i=0;i<8;i++) cw+=texture(uWorld,U+v*((float(i)+.5)/8.-.5)); c=cw.rgb/8.; sk=cw.a/8.; } } } sk=clamp(sk/SKY,0.,1.);'],
  // picture: clouds behind an aircraft and in front of it apart from each other; at its outline by the share of the pixel that it covers
  ['const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + `', 'const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + GL_CLD + `'],
  [t => { const a = t.indexOf('  if(uHaze.z>.01){ vec2 cs=vec2(textureSize(uCloud,0));'), b = t.indexOf('  if(uTrOn>.5){', a); if (a < 0 || b < 0) throw new Error('composition not found');
    return t.slice(0, a) + `  if(uHaze.z>.01){ vec2 cs=vec2(textureSize(uCloud,0)); vec2 p=U*cs-.5; ivec2 i=ivec2(floor(p)); vec2 f=fract(p); float z0=textureLod(uDepth,U,0.).r; vec3 r0=relAt(U,z0); bool P=z0<1.&&isPl(r0),N=z0<1.&&!P&&before(r0,1.),F=z0<1.&&!P&&!N; /* aircraft, in front of all clouds, among or behind them */ float z=F?lz(z0):uRes.w; vec4 s=vec4(0); float wt=0.;
  for(int k=0;k<4;k++){ ivec2 g=ivec2(k&1,k>>1); vec2 w2=mix(1.-f,f,vec2(g)); ivec2 q=clamp(i+g,ivec2(0),ivec2(cs)-1); vec2 uq=pixOf(vec2(q)+.5,cs); float zq=textureLod(uDepth,uq,0.).r; vec3 rq=relAt(uq,zq); bool gq=zq<1.&&!isPl(rq),nq=gq&&before(rq,1.01); float z2=gq&&(F||!nq)?lz(zq):uRes.w; float w=w2.x*w2.y*(1e-3+exp(-abs(z2-z)/(z*.08+20.)))+1e-6; s+=(F&&nq?vec4(0,0,0,1):texelFetch(uCloud,q,0))*w; /* behind something close the clouds go on up to the sky, that is too far for a mountain */ wt+=w; } s/=wt;
  if(!P&&!F&&sk<.996&&(uCam.y<uCloudP.x||uCam.y>uCloudP.y)){ if(!N){ N=true; for(int k=0;k<9;k++){ vec2 u=U+vec2(k%3-1,k/3-1)/uRes.xy; float zq=textureLod(uDepth,u,0.).r; vec3 r=relAt(u,zq); if(zq<1.&&!isPl(r)&&!before(r,1.)) N=false; } } } else N=N&&sk<.996;
  float cv=P?1.:0.; vec3 pc=c; if(uPln>0){ vec2 e=1./uRes.xy; float ne=0.,nb=0.; bool nr=N&&z0<1.; vec3 pv[8],cb=vec3(0),rp=r0; int ni=0; for(int k=0;k<4;k++){ vec2 g=vec2(k<2?float(k*2-1):0.,k<2?0.:float(k*2-5)); for(int j=1;j<3;j++){ vec2 u=U+g*e*float(j); float zq=textureLod(uDepth,u,0.).r; vec3 r=relAt(u,zq); bool b=zq<1.&&isPl(r); if(zq<1.&&!b&&!nr) nr=before(r,1.); if(j==1&&b!=P) ne=1.; if(j==1&&b&&!P) rp=r; if(j==2||(b&&!P)){ vec3 v=textureLod(uWorld,u,0.).rgb; if(b){ pv[ni++]=v; if(j==2&&!P&&ne>.5&&length(rp)>1e4) rp=r; } else { cb+=v; nb+=1.; } } } }
    if(ne>.5){ /* A: the aircraft, B: what is behind it, C: this pixel, all weighted by brightness as in FS_RSV. The neighbours along the outline are mixtures themselves, so A is the one that differs most from B */ float ex=uLightCol.w*1.4; cb=nb>0.?cb/nb:c; vec3 B=toW(cb,ex),C=toW(c,ex),A=C; float m=P?dot(C-B,C-B):0.; for(int k=0;k<ni;k++){ vec3 v=toW(pv[k],ex); float n=dot(v-B,v-B); if(n>m){ m=n; A=v; } }
      vec3 q=A-B; float l=dot(q,q); if(l>1e-5){ float k=dot(C-B,q)/l; cv=clamp(k,P?.25:0.,P?1.:.75); pc=fromW(max(C-B*(1.-min(k,1.))-A*min(k,1.)+A,vec3(0)),ex); /* without the share of what is behind: above a cloud that is the bright sky, and as part of the aircraft it shone through the cloud as a white line */ } }
    if(cv>0.){ vec4 n=nearC(rp); n.rgb=mix(n.rgb,s.rgb*min((1.-n.a)/max(1.-s.a,1e-3),1.),smoothstep(.45,.97,1.-n.a)); /* the thicker the cloud in front, the more it has the colour of the cloud around: the aircraft disappears in it completely and leaves no pale or dark shape */ if(nr) s=mix(vec4(0,0,0,1),s,clamp(sk/max(1.-cv,.01),0.,1.)); /* trees or a hill behind the aircraft: the cloud is behind them */ vec3 X=pc*n.a+n.rgb; if(cv<1.){ float ex=uLightCol.w*1.4; vec3 bg=fromW(max(toW(c,ex)-toW(pc,ex)*cv,vec3(0))/(1.-cv),ex); X=fromW(toW(X,ex)*cv+toW(bg*s.a+s.rgb,ex)*(1.-cv),ex); } c=X; } else c=N?behind(c,sk,s,U,normalize(r0)):c*s.a+s.rgb; } else c=N?behind(c,sk,s,U,normalize(r0)):c*s.a+s.rgb; }
` + t.slice(b); }, ''],
  ['float lz(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }\nuniform vec4 uGl', `float lz(float z){ return uRes.z*uRes.w/(uRes.w-z*(uRes.w-uRes.z)); }
// colour weighted by its brightness, and back
vec3 toW(vec3 c,float e){ return c/(1.+e*max(c.r,max(c.g,c.b))); }
vec3 fromW(vec3 c,float e){ return c/max(1.-e*max(c.r,max(c.g,c.b)),.004); }
// A pixel with something close in it and sky beside it (K: share of the sky, from the alpha value that FS_SKY leaves): the cloud s covers only the sky. Its colour there is that of the clear sky next to it
vec3 behind(vec3 c,float K,vec4 s,vec2 U,vec3 d){ if(K<.004) return c; if(K>.996) return c*s.a+s.rgb; vec3 B=vec3(0); float n=0.; for(int r=1;r<4&&n<.5;r++) for(int k=0;k<9;k++){ vec4 v=textureLod(uWorld,U+vec2(k%3-1,k/3-1)*float(r)/uRes.xy,0.); if(v.a>SKY*.996){ B+=v.rgb; n+=1.; } } B=n>.5?B/n:skyCol(d); if(uVe.w>0.) B=mix(B,uSk,uVe.w);
  B=min(B,c/K); vec3 A=(c-B*K)/(1.-K),C=B*s.a+s.rgb; /* A: what is close */ float e=uLightCol.w*1.4,wc=1.+e*max(C.r,max(C.g,C.b));
#ifdef GL_ES
  vec3 V=A; // here the samples were averaged as they are
#else
  vec3 V=B; // the share is one of samples weighted by their brightness, see FS_RSV: brighter now, so less of it
#endif
  float q=K*(1.+e*max(V.r,max(V.g,V.b)))/wc; return mix(A,C,q/(q+1.-K)); }
// the cloud between the camera and a point of an aircraft: colour and what still comes through
vec4 nearC(vec3 rel){ float L=length(rel); vec3 d=rel/L; float t0=0.,t1=L,y=uCam.y,lo=uCloudP.x,hi=uCloudP.y; if(abs(d.y)>1e-4){ float a=(lo-y)/d.y,b=(hi-y)/d.y; t0=max(0.,min(a,b)); t1=min(L,max(a,b)); } else if(y<lo||y>hi) return vec4(0,0,0,1); if(t1<=t0) return vec4(0,0,0,1);
  float cs=dot(d,uLight.xyz),p0=mix(hg(cs,.72),hg(cs,-.18),.38),p1=mix(hg(cs,.36),hg(cs,-.09),.45),T=1.; float sp=t1-t0,dt=max(sp/16.,min(14.,sp/5.)); vec3 S=vec3(0),Li=vec3(0); int lg=-1; float tm=0.,tw=0.; /* everything has to change smoothly with the distance: with a whole number of steps every part of the aircraft beyond a certain distance suddenly looked different, with a hard edge across the hull. So the last step is a part of one, and the light is taken at places that do not depend on where cloud was found */
  for(int i=0;i<17;i++){ float a=dt*float(i),w=min(dt,sp-a); if(w<=0.) break; float t=t0+a+w*.5; vec3 p=uCam.xyz+d*t; float de=dens(p,p.y,true); if(de<=0.) continue; if(i/2!=lg){ lg=i/2; vec3 l=uCam.xyz+d*(t0+min(dt*(float(lg)*2.+1.),sp)); Li=cldL(l,l.y,.4,p0,p1)*cldM(l,(l.y-lo)/(hi-lo)); } float Ts=exp(-de*.030*w); S+=T*Li*(1.-Ts); tm+=t*T*(1.-Ts); tw+=T*(1.-Ts); T*=Ts; if(T<.01) break; } T=max(0.,(T-.01)/.99);
  if(tw<=0.) return vec4(0,0,0,1); vec3 r=d*(tm/tw),A=aerialT(r); return vec4(S*A+skyCol(normalize(vec3(d.x,max(d.y,0.)+.01,d.z)))*(1.-A)*(1.-T),T); }
uniform vec4 uGl`],
  // fire, smoke and dust of a crash are drawn over the finished picture, so each particle asks itself how much of it the clouds in front of it let through. j shifts the samples and is another one for every particle, so that a fire fades out bit by bit
  ['const VS_PAR = GL_HEAD + GL_FRAME + `', `const VS_PAR = GL_HEAD + GL_FRAME + GL_ATMO + GL_CLD + \`out float vT;
float clearTo(vec3 rel,float j){ if(uHaze.z<.01) return 1.; float L=length(rel),t0=0.,t1=L,y=uCam.y,lo=uCloudP.x,hi=uCloudP.y; vec3 d=rel/max(L,1e-3); if(abs(d.y)>1e-4){ float a=(lo-y)/d.y,b=(hi-y)/d.y; t0=max(0.,min(a,b)); t1=min(L,max(a,b)); } else if(y<lo||y>hi) return 1.; if(t1<=t0) return 1.;
  t1=min(t1,t0+26000.); int n=int(clamp((t1-t0)/90.,8.,48.)); float dt=(t1-t0)/float(n),T=1.; for(int i=0;i<n;i++){ vec3 p=uCam.xyz+d*(t0+dt*(float(i)+j)); T*=exp(-dens(p,p.y,true)*.030*dt); if(T<.015) break; } return mix(1.,max(0.,(T-.015)/.985),smoothstep(62000.,38000.,L)); }
`],
  ['vUV=c; vB=aB; vC=aC; vRel=p; vec3 r=p;', 'vUV=c; vB=aB; vC=aC; vRel=p; vT=clearTo(p,aC.z>.5&&aC.z<1.5?.5:fract(aB.y*7.31)); vec3 r=p;'],
  ['in vec2 vUV; in vec3 vRel; flat in vec4 vB,vC; in float vZ; flat in float vS; layout(location=0) out vec4 o; uniform sampler2D uDepth; uniform sampler3D uN3; uniform vec3 uR,uU;', 'in vec2 vUV; in vec3 vRel; flat in vec4 vB,vC; in float vZ,vT; flat in float vS; layout(location=0) out vec4 o; uniform sampler2D uDepth; uniform sampler3D uN3; uniform vec3 uR,uU;'],
  ['float ex=max(uLightCol.w,.01); if(vC.z>.5&&vC.z<1.5){', 'float ex=max(uLightCol.w,.01); if(vT<.004) discard; if(vC.z>.5&&vC.z<1.5){'],
  ['o=vec4(fire(vC.x*.7)*k*vB.w*6./ex,0.); return; }', 'o=vec4(fire(vC.x*.7)*k*vB.w*6./ex*vT,0.); return; }'],
  ['*(.55+2.6*h*h)/ex; o=vec4(aerial(c,vRel)*al,al); }`;', '*(.55+2.6*h*h)/ex; o=vec4(aerial(c,vRel)*al,al)*vT; }`;'],
  // the map of the wakes, seen from above
  ['const FS_LENS = GL_HEAD', `const VS_WAKE = GL_HEAD + \`layout(location=0) in vec2 aX; layout(location=1) in vec4 aA; layout(location=2) in vec4 aB; uniform vec4 uQ; out vec4 vA,vB; void main(){ vA=aA; vB=aB; gl_Position=vec4((aX-uQ.xy)/uQ.z,0.,1.); }\`;
const FS_WAKE = GL_HEAD + \`in vec4 vA,vB; layout(location=0) out vec4 o; layout(location=1) out vec4 oB; void main(){ o=vA; oB=vB; }\`;
const FS_LENS = GL_HEAD`]);
// ---------------------------------------------------------------- Cirrus: a layer of ice crystals between 8.7 and 10.3 km that one can climb through and look down on. Averages for 45 degrees north (Wikipedia, Cirrus cloud): 9.5 km high, 1.5 km thick.
// The sky shader draws it behind everything (FS_SKY), the composition in front of the ground, the low clouds and aircraft (FS_COMP); ciUp decides, the same way in both, which of the two a ray of the empty sky belongs to
R['shaders.js'].push(['const FS_SKY = L =>', `const GL_CIR = \`
const float CB=8700.,CT=10300.;
vec2 ciSh(float dy,float hz,float H){ float a=hz*hz/12742e3, c=uCam.y-H, D=dy*dy-4.*a*c; if(D<0.) return vec2(-1.); D=sqrt(D); float q=-.5*(dy+(dy>=0.?D:-D)), t1=q/max(a,1e-12), t2=c/(abs(q)<1e-9?1e-9:q); return vec2(min(t1,t2),max(t1,t2)); } // where a ray meets a height above the round earth
bool ciUp(vec3 d){ return uCam.y<CB||d.y>-sin(uAmbUp.w); }
float ciN(vec2 p,vec2 s,vec2 k,vec2 o){ return textureLod(uNoise,p*k+o,log2(max(length(s*k)*512.,1.))).r; } // s: length of a step, the noise is averaged over it, so no step leaves lines behind
// colour and what still comes through, along d up to the distance tm; px: size of a pixel at the distance 1
vec4 cirrus(vec3 d,float tm,float px){ vec4 no=vec4(0,0,0,1); if(uHaze.w<.01) return no; float hz=length(d.xz),y=uCam.y,t0=0.,t1; vec2 b=ciSh(d.y,hz,CB),c=ciSh(d.y,hz,CT); if(y<CB){ t0=b.y; t1=c.y; } else { if(y>CT){ if(c.y<=0.) return no; t0=c.x; } t1=b.x>0.?b.x:c.y; }
  t1=min(t1,min(tm,t0+160000.)); if(t1-t0<20.) return no;
  // in and near the layer it is looked through in 11 steps that grow with the distance; from more than 700 m away one look at its middle is enough and shows the finest streaks (fa: 0 steps, 1 one look). In between both are drawn and faded: with fewer steps instead the horizon got ripples
  float fd=smoothstep(20.,700.,max(CB-y,y-CT)); vec4 res=vec4(0.); float x=log(t0+150.); vec2 dh=d.xz/max(hz,1e-4), w0=uCam.xz-uCloudP.zw*1.5-vec2(uMisc.z,uLLDir.w)*.5; const mat2 M=mat2(.83,.55,-.55,.83);
  for(int o=0;o<2;o++){ float fa=float(o), n=o==0?11.:1., wt=o==0?1.-fd:fd, dx=(log(t1+150.)-x)/n, T=1., ta=0., tw=0.; if(wt<=0.) continue;
  for(int i=0;i<11;i++){ float f=float(i); if(f>=n) break; float a=exp(x+dx*f)-150., e=min(exp(x+dx*min(f+1.,n))-150.,t1), t=.5*(a+e), ds=e-a, h=(y+d.y*t+hz*hz*t*t/12742e3-CB)/(CT-CB);
    vec2 p=w0+d.xz*t, s=dh*max(ds*hz*(1.-fa),t*px/max(abs(d.y),.03)); float w=ciN(p,s,vec2(1./90000.),vec2(0)); vec2 q=M*p, u=M*s; q.y+=h*2600.; q.x+=h*500.; // the crystals fall into slower air: every streak hangs back below
    float m=ciN(q,u,vec2(1./26000.,1./95000.),vec2(w*.25))*.6+ciN(q,u,vec2(1./7000.,1./30000.),vec2(w*.6))*.4; m=m*(.55+.65*w)+.13; if(m<.45) continue;
    m+=(ciN(q,u,vec2(1./2300.,1./13000.),vec2(w))-.5)*.16; float k=smoothstep(.53,.88,m)*smoothstep(170000.,50000.,t); if(k<=0.) continue;
    float hc=clamp(.5+(ciN(p,s,vec2(1./31000.),vec2(.37))-.5)*1.6,.3,.7), v=(h-hc)/.3; k*=mix(max(1.-v*v,0.),.4,fa); // a streaky sheet of about 900 m, higher in one place and lower in another
    v=exp(-k*uHaze.w*.0021*ds); ta+=t*T*(1.-v); tw+=T*(1.-v); T*=v; }
  if(tw<.0005){ res+=wt*no; continue; } float cs=max(dot(d,uLight.xyz),0.); vec3 r=d*(ta/tw), A=aerialT(r), S=uLightCol.rgb*(.06+.35*pow(cs,12.)+.05*cs*cs)+uAmbUp.rgb*.75;
  res+=wt*vec4((S*A+hzc(skyCol(normalize(vec3(d.x,max(d.y,0.)+.01,d.z)))*(1.-A),r+vec3(0.,dot(r.xz,r.xz)/12742e3,0.),A))*(1.-T),T); } return res; }
\`;
const FS_SKY = L =>`],
  [t => { const f = t.indexOf('const FS_SKY = L =>'), a = t.indexOf('  if(uHaze.w>.01&&d.y>.01){ float t=max(9000.', f), b = t.indexOf('\n', a), e = t.indexOf('o=vec4(min(c,vec3(400.)),1.); }`;', b); if (f < 0 || a < 0 || e < 0) throw new Error('cirrus not found'); // sun, moon and stars shine through it, so it comes last
    return t.slice(0, f) + t.slice(f, a).replace('GL_ATMO + L +', 'GL_ATMO + GL_CIR + L +') + '  float cpx=length(fwidth(d));' + t.slice(b, e) + 'if(ciUp(d)){ vec4 ci=cirrus(d,1e6,cpx); c=min(c,vec3(400.))*ci.a+ci.rgb; }\n  ' + t.slice(e); }, ''],
  ['const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + GL_CLD + `', 'const FS_COMP = GL_HEAD + GL_FRAME + GL_ATMO + GL_CLD + GL_CIR + `'],
  ['  if(uHaze.z>.01){ vec2 cs=vec2(textureSize(uCloud,0)); vec2 p=U*cs-.5;', `  vec4 ci=vec4(0,0,0,1); { float z=textureLod(uDepth,U,0.).r; vec4 q=uInvVP*vec4(U*2.-1.,z<1.?z*2.-1.:.5,1.); vec3 r=q.xyz/q.w, d=normalize(r); float px=length(fwidth(normalize((uInvVP*vec4(vUV*2.-1.,.5,1.)).xyz))); if((z<1.||!ciUp(d))&&(uAc<.5||a.a<.99)) ci=cirrus(d,z<1.?length(r):1e6,px); if(uCam.y<CB) c=c*ci.a+ci.rgb; }
  if(uHaze.z>.01){ vec2 cs=vec2(textureSize(uCloud,0)); vec2 p=U*cs-.5;`],
  ['  if(uTrOn>.5){', '  if(uCam.y>=CB) c=c*ci.a+ci.rgb;\n  if(uTrOn>.5){']);
// Blur of fast flight in the cockpit: the original takes everything in the picture for a thing that stands on the ground. Another plane flying alongside was smeared by the whole own speed. Now its own movement counts too, and the ground behind it no longer picks up its colours
R['shaders.js'].push(['// the cloud between the camera and a point of an aircraft', `uniform vec4 uMv[8],uMp[8]; uniform int uMn; // other planes nearby: way since the last picture, height of the ground below; place, radius
int mvPl(vec3 r){ for(int i=0;i<uMn;i++){ vec3 d=r-uMp[i].xyz; if(dot(d,d)<uMp[i].w*uMp[i].w&&r.y>uMv[i].w) return i; } return -1; }
// the cloud between the camera and a point of an aircraft`],
  ['vec4 p1=uVP*vec4(rl+uDelta.xyz,1.);', 'int mi=mvPl(rl); vec4 p1=uVP*vec4(rl+uDelta.xyz-(mi<0?vec3(0):uMv[mi].xyz),1.);'],
  ['cw=vec4(0); for(int i=0;i<8;i++) cw+=texture(uWorld,U+v*((float(i)+.5)/8.-.5)); c=cw.rgb/8.; sk=cw.a/8.;', 'cw=vec4(0); float cn=0.; for(int i=0;i<8;i++){ vec2 u=U+v*((float(i)+.5)/8.-.5); if(mi<0&&uMn>0){ float z=textureLod(uDepth,u,0.).r; if(z<1.&&mvPl(relAt(u,z))>=0) continue; } cw+=texture(uWorld,u); cn+=1.; } if(cn>0.){ c=cw.rgb/cn; sk=cw.a/cn; }']);
require('./patches_cabin.js')(R, module.exports.programs);
require('./patches_deck.js')(R, module.exports.programs); // after the cabin: it counts on its cov and uWin
require('./patches_surface.js')(R);
require('./patches_flex.js')(R); // after the finish: it needs the way to the corners as those patches leave it
require('./patches_real.js')(R);
require('./patches_buildings.js')(R);
require('./patches_grass.js')(R); // after the real world: it takes its ground
// Share of the sky in a pixel: the sky writes a large number into the alpha value, all others at most 1 (the fan 8 or 64, taken out by FS_RSV), so their mean over the samples of the pixel is that share. Works in WebGL too, where the single samples cannot be read
R['shaders.js'].push(['const FS_SKY = L =>', "const GL_SKA = '#define SKY 1024.\\n';\nconst FS_SKY = L =>"], ['const FS_COMP = GL_HEAD +', 'const FS_COMP = GL_HEAD + GL_SKA +'], [t => { const f = t.indexOf('const FS_SKY = L =>'), k = 'o=vec4(min(c,vec3(400.)),1.); }`;', a = t.indexOf(k, f); if (f < 0 || a < 0) throw new Error('end of the sky not found'); return t.slice(0, a) + 'o=vec4(min(c,vec3(400.)),1024.); }`;' + t.slice(a + k.length); }, ''],
  ['void main(){ vec3 b=texelFetch(uWorld,ivec2(gl_FragCoord.xy),0).rgb; o=vec4(b,1.);', 'void main(){ o=texelFetch(uWorld,ivec2(gl_FragCoord.xy),0); vec3 b=o.rgb; float sk=o.a;'], ['if(al<=0.) return; c/=ws;', 'if(al<=0.) return; c/=ws; sk*=max(1.-al/ws,0.);'], ['o=vec4(c/max(1.-L,.004),1.); }`;', 'o=vec4(c/max(1.-L,.004),sk); }`;']);
// ---------------------------------------------------------------- Haze in front of a long lens (`uVe`): it lay on the ground and on planes, but not on clouds, although those are further away. At dawn a plane was then a pale flat shape in front of a dark cloud. Now clouds get the same haze, each at its own distance
// The far sea is not in the depth buffer, the sky shader draws it: without its share of the haze a dark band stayed at the horizon from 5 km up
R['shaders.js'].push(['if(z<1.){ vec4 q=uInvVP*vec4(U*2.-1.,z*2.-1.,1.); vec3 rl=q.xyz/q.w; vec3 d=normalize(rl); float T=exp(-uVe.x*odInt(0.,rl.y,length(rl),uVe.y));', 'vec4 q=uInvVP*vec4(U*2.-1.,z<1.?z*2.-1.:.5,1.); vec3 rl=q.xyz/q.w, d=normalize(rl); float dip=-sin(uAmbUp.w), hw=max(fwidth(d.y),1e-5), hz=1.; if(z>=1.){ hz=1.-smoothstep(-hw,hw,d.y-dip); rl=seaP(normalize(vec3(d.x,min(d.y,dip-1e-5),d.z))); }\n    if(hz>0.){ float T=mix(1.,exp(-uVe.x*odInt(uVe.y,uVe.y+rl.y,length(rl),4000.)),hz);'], ['const FS_CLOUD = L =>', `const GL_VEIL = \`uniform vec4 uVe; uniform vec3 uSk;
vec3 veil(vec3 S,float T,vec3 rel){ if(uVe.x<=0.) return S; vec3 d=normalize(rel); return mix(mix(skyCol(normalize(vec3(d.x,max(d.y,-.015)+.012,d.z))),uSk,uVe.w)*(1.-T),S,exp(-uVe.x*odInt(uVe.y,uVe.y+rel.y,length(rel),4000.))); } // uVe: haze at the ground per metre, height of the camera above the land, share that comes through to the plane, deep blue sky | S: light of a cloud that lets T through
\`;
const FS_CLOUD = L =>`],
  ['layout(location=1) out vec4 oD; uniform sampler2D uDepth;', 'layout(location=1) out vec4 oD; ` + GL_VEIL + `uniform sampler2D uDepth;'],
  ['rel+vec3(0.,dot(rel.xz,rel.xz)/12742e3,0.),A)*(1.-T); float fd=', 'rel+vec3(0.,dot(rel.xz,rel.xz)/12742e3,0.),A)*(1.-T); S=veil(S,T,rel); float fd='],
  ['uniform vec4 uVe; uniform vec3 uSk; in vec2 vUV;', '` + GL_VEIL + `in vec2 vUV;'],
  ['return vec4(S*A+skyCol(normalize(vec3(d.x,max(d.y,0.)+.01,d.z)))*(1.-A)*(1.-T),T); }\nuniform', 'return vec4(veil(S*A+skyCol(normalize(vec3(d.x,max(d.y,0.)+.01,d.z)))*(1.-A)*(1.-T),T,r),T); }\nuniform']);
require('./patches_guns.js')(R, module.exports.programs);
require('./patches_weather.js')(R); // after everything that asks for the clouds
require('./patches_clouds.js')(R, module.exports.programs); // after the weather: it changes its formulas
module.exports.programs.push(['terrR', 'VS_TERR_R', 'FS_TERR_R'], ['surfR', 'VS_FULL', 'FS_SURF_R'], ['treeR', 'VS_TREE_R', 'FS_TREE'], ['treeDR', 'VS_TREE_R', 'FS_TREED'], ['skyR', 'VS_FULL', 'FS_SKY_R'], ['clip', 'VS_CLIP', 'FS_CLIP'], ['clos', 'VS_FULL', 'FS_CLOS'], ['grassR', 'VS_GRASS(1)', 'FS_GRASS'], ['gbakeR', 'VS_GBAKE', 'FS_GBAKE_R'], ['str', 'VS_STR', 'FS_STR'], ['strD', 'VS_STR', 'FS_NONE'], ['grass', 'VS_GRASS(0)', 'FS_GRASS'], ['gbake', 'VS_GBAKE', 'FS_GBAKE(L)']); // from terrR on they have to stay the last ones: they are only compiled when they are needed, those with R over a map of the real world
