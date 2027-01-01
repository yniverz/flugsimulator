// Weather that differs from place to place, for servers with real weather (core/wxmap.*). Without it (uWm.z = 0) every formula is the one of before.
// The map needs no texture of its own: many shaders are at the limit of 16. It lies above the picture of the sky, in the same texture, which all of them have already: 128 x 128 cells for the low clouds, beside them as many for the clouds above, and above both of them the heights between which there can be clouds at all.
// Low: cover, base, top, how dark rain and storm make them. Above: cover, base, top, cirrus. uWm: corner of the map, 1 / its size, 1: on.
module.exports = R => {
  const S = R['shaders.js'], P = (a, b) => S.push([a, b]);
  const inside = (from, to, list) => S.push([t => { const a = t.indexOf(from), b = t.indexOf(to, a + from.length); if (a < 0 || b < 0) throw new Error('patches_weather: not found: ' + from.slice(0, 60)); let s = t.slice(a, b); for (const [x, y, n = 1] of list) { if (s.split(x).length - 1 !== n) throw new Error(`patches_weather: ${s.split(x).length - 1} times in "${from.slice(0, 40)}": ${x}`); s = s.split(x).join(y); } return t.slice(0, a) + s + t.slice(b); }, '']);
  P('uLLA,uLLB; };', 'uLLA,uLLB,uWm; };');
  P('mix(.5/256.,1.-.5/256.,az/PI), v/128.); }', `mix(.5/256.,1.-.5/256.,az/PI), v/384.); }
vec2 wxUV(vec2 p){ return clamp((p-uWm.xy)*uWm.z,.5/128.,1.-.5/128.)*vec2(.5,1./3.)+vec2(0.,1./3.); }
vec4 wxLow(vec2 p){ return textureLod(uSky,wxUV(p),0.); }
vec4 wxMid(vec2 p){ return textureLod(uSky,wxUV(p)+vec2(.5,0.),0.); }
// The same without the filter of the graphics card (k: 0 low, 128 the clouds above): that one knows only 256 places between two cells, steps of 8 m. Where the tops rise by kilometres from one cell to the next, each of them is a terrace of 10 to 20 m in the cloud
vec4 wxFine(vec2 p,int k){ vec2 u=clamp((p-uWm.xy)*uWm.z*128.-.5,0.,127.); ivec2 a=ivec2(u),b=min(a+1,127); vec2 f=u-vec2(a); ivec2 o=ivec2(k,128); return mix(mix(texelFetch(uSky,a+o,0),texelFetch(uSky,ivec2(b.x,a.y)+o,0),f.x),mix(texelFetch(uSky,ivec2(a.x,b.y)+o,0),texelFetch(uSky,b+o,0),f.x),f.y); }
const vec2 WXM=vec2(31300.,17900.); // the clouds above have another pattern than the low ones`);
  // cover: where the noise is above a threshold
  P('float cloudCov(vec2 p){ p-=uCloudP.zw;', 'float covC(vec2 p,float C){ p-=uCloudP.zw;');
  P('th=mix(.80,.22,uHaze.z); return smoothstep(th,th+.17,n)*step(.01,uHaze.z); }', 'th=mix(.80,.22,C); return smoothstep(th,th+.17,n)*step(.01,C); }\nfloat cloudCov(vec2 p){ return covC(p,uWm.z>0.?wxLow(p).x:uHaze.z); }');
  P('float cloudShadow(vec3 w){', `float cloudShadow(vec3 w){ if(uWm.z>0.){ vec2 l=uLight.xz/max(uLight.y,.1); vec4 a=wxLow(w.xz),b=wxMid(w.xz); vec2 p=w.xz+l*max(a.y+250.-w.y,0.),q=w.xz+l*max(b.y+250.-w.y,0.);
  return mix(1.,.10,smoothstep(.12,.75,covC(p,wxLow(p).x))*smoothstep(a.z,a.y,w.y))*mix(1.,.25,smoothstep(.12,.75,covC(q+WXM,wxMid(q).x))*smoothstep(b.z,b.y,w.y)); }`);
  // density: low clouds up to their tops, above that the others
  P('float densR(vec3 p,float alt,bool fine,vec3 pf){', `// base, top, cover and darkness of the cloud layer at this place and height
vec4 layer(vec2 p,float alt,out float mid){ mid=0.; if(uWm.z<=0.) return vec4(uCloudP.xy,uHaze.z,.45*uWx.w+.25*uWx.x); vec4 m=wxFine(p,0); float dk=m.w; if(alt>=m.z){ m=wxFine(p,128); mid=1.; } return vec4(m.yz,m.x,.45*dk); }
float densR(vec3 p,float alt,bool fine,vec3 pf){ float mid; vec4 Y=layer(p.xz,alt,mid);`);
  inside('float densR(vec3 p,float alt,bool fine,vec3 pf){', '// coordinates in the wake', [['float h=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x);', 'float h=(alt-Y.x)/(Y.y-Y.x);'], ['uHaze.z', 'Y.z', 2], ['900./(uCloudP.y-uCloudP.x)', '900./(Y.y-Y.x)'], ['float c=cloudCov(p.xz);', 'float c=covC(p.xz+WXM*mid,Y.z);']]);
  inside('vec3 cldL(vec3 p,float alt,float de,float p0,float p1){', 'float cldM(', [['float hh=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x);', 'float mid; vec4 Y=layer(p.xz,alt,mid); float hh=clamp((alt-Y.x)/(Y.y-Y.x),0.,1.);'], ['(1.-.45*uWx.w-.25*uWx.x)', '(1.-Y.w)'], ['uHaze.z', 'Y.z']]);
  inside('float cldM(vec3 p,float hh){', '// distance of the picture point', [['float cldM(vec3 p,float hh){ if(uHaze.z<=.7) return 1.;', 'float cldM(vec3 p,float alt){ float mid; vec4 Y=layer(p.xz,alt,mid); float hh=clamp((alt-Y.x)/(Y.y-Y.x),0.,1.); if(Y.z<=.7) return 1.;'], ['uHaze.z', 'Y.z'], ['.45*uWx.w', '(uWm.z>0.?Y.w:.45*uWx.w)']]);
  P('*cldM(l,(l.y-lo)/(hi-lo));', '*cldM(l,l.y);');
  inside('int nf=0; bool loose=true;', 'float ex=de*sg;', [['float hh=(alt-uCloudP.x)/(uCloudP.y-uCloudP.x);', 'float mid; vec4 Y=layer(p.xz,alt,mid); float hh=(alt-Y.x)/(Y.y-Y.x);'], ['Li*=cldM(p,hh);', 'Li*=cldM(p,alt);'], ['if(de<=0.){ t+=da; continue; }', 'if(de<=0.){ float te=t+wxGap(p,alt,d.y+hz*hz*t/R2*2.,hz); t+=da; /* The steps in between are counted, only nobody looks there: the ray comes out where it would be without the gap. A jump of any other length undoes its random shift, and that draws lines like on a map of heights */ for(int k=0;k<60&&t<te;k++) t+=min(base*(1.+t/22000.),12.+t*.10)*1.7; continue; }'], ['(uWk.z>.5?110:30)', '(uWk.z>.5?110:30)+(uWm.z>0.?40:0)']]);
  // How far a ray may go at once where there is nothing. The space between the lowest base and the highest top can be ten times as thick as the clouds in it. The tops are no plane, they can rise by kilometres from one cell to the next: what counts is
  // the lowest base and the highest top of everything that is closer than two cells (WxMap::picture), and no jump is longer than one cell. v: how fast the ray rises, hz: how fast it goes along the ground
  P('// distance of the picture point, 1e9 for the sky; does it belong to an aircraft?', `float wxGap(vec3 p,float alt,float v,float hz){ if(uWm.z<=0.) return 0.; vec4 b=texelFetch(uSky,ivec2(clamp((p.xz-uWm.xy)*uWm.z*128.,0.,127.))+ivec2(0,256),0); float m=uWk.z>.5?90.:10.; /* a wake carries cloud out of the layer */ float g=.99/(uWm.z*128.*max(hz,.05));
  for(int k=0;k<2;k++){ vec2 q=(k==0?b.xy:b.zw)+vec2(-m,m); g=min(g,alt>q.y?(v<0.?(alt-q.y)/-v:g):alt<q.x?(v>0.?(q.x-alt)/v:g):0.); } return g; }
// distance of the picture point, 1e9 for the sky; does it belong to an aircraft?`);
  P('t1=min(t1,tmax); if(t1<=t0) return; t1=min(t1,t0+26000.);', 't1=min(t1,tmax); if(t1<=t0) return; t1=min(t1,t0+(uWm.z>0.?70000.:26000.));');
  // cirrus: thick where it is reported. The place in its pattern is not the place on the ground
  P('v=exp(-k*uHaze.w*.0021*ds);', 'v=exp(-k*(uWm.z>0.?wxMid(uCam.xz+d.xz*t).w:uHaze.w)*.0021*ds);');
};
