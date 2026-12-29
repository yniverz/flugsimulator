// Wings that bend (core/flex.h, section [flex] of a plane file). uFx: 0 bends from x, 1 / length, height of the left and right tip; 1 line the sections turn around: height at the centre and slope, elastic axis: z at the centre and slope; 2 sweep, z behind which nothing bends, 1 on.
// The place on the unbent plane (vL, vP) stays what paint, shading and mirror image use: so nothing slides over the wing when it moves. Zero for every plane without [flex], and then not a single number changes. flexPoint in core/flex.cpp does the same for lamps and trails.
module.exports = R => {
  const S = R['shaders.js'], P = (a, b) => S.push([a, b]);
  P('uniform float uThin; out float vTh;', `uniform float uThin; uniform vec4 uFx[4];
void bendW(inout vec3 p,inout vec3 n){ float ax=abs(p.x),s=(ax-uFx[0].x)*uFx[0].y; if(s<=0.||p.z>uFx[2].y) return; float g=p.x<0.?-1.:1.,q=p.x<0.?uFx[0].z:uFx[0].w,w=q*s*s*(.75+s*(.5-.25*s)),t=q*uFx[0].y*s*(1.5+s*(1.5-s)),c=uFx[1].y*w+.5*q*q*uFx[0].y*s*s*s*(.75+s*(1.125+s*(-.15+s*(-.5+s/7.)))),tz=t*uFx[2].x,yc=p.y-uFx[1].x-uFx[1].y*ax,zc=p.z-uFx[1].z-uFx[1].w*ax;
 p+=vec3(-g*(t*yc+c),w+tz*zc,-tz*yc); n=normalize(n+vec3(-g*t*n.y,g*t*n.x+tz*n.z,-tz*n.y)); }
out float vTh;`);
  P('vL=l.xyz; vRel=w.xyz; vN=mat3(uModel)*mat3(uPart)*aNr;', 'vL=l.xyz; vN=mat3(uModel)*mat3(uPart)*aNr; if(uFx[2].z>.5){ vec3 b=l.xyz,n=mat3(uPart)*aNr; bendW(b,n); w=uModel*vec4(b,1.); vN=mat3(uModel)*n; } vRel=w.xyz;');
  // which side of a face is seen: from the bent one, otherwise the wing would be lit from the wrong side at flat angles
  P('uniform float uAoK,uAb,uThin; uniform int uMsk;', 'uniform float uAoK,uAb,uThin; uniform int uMsk; uniform vec4 uFx[4];');
  P('vec3 fn=mat3(uModel)*cross(dFdx(vL),dFdy(vL));', 'vec3 fn=uFx[2].z>.5?cross(dFdx(vRel),dFdy(vRel)):mat3(uModel)*cross(dFdx(vL),dFdy(vL));');
};
