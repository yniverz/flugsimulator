'use strict';
// ============================================================================ Fahnen in der Luft: Kondensstreifen, Wirbelzöpfe, Kunstflugrauch
// Jede Fahne ist eine Kette von Knoten, die mit dem Wind treiben. Der Shader rechnet die optische Dicke jedes Stücks entlang des Sehstrahls aus.
const SMOKE = [['Weiß', [.82, .83, .85]], ['Rot', [.78, .025, .03]], ['Orange', [.90, .24, .015]], ['Gelb', [.88, .62, .03]], ['Grün', [.03, .42, .08]], ['Blau', [.02, .10, .62]], ['Violett', [.28, .04, .52]], ['Pink', [.88, .12, .38]]];
const esW = T => 611.2 * Math.exp(17.62 * (T - 273.15) / (T - 30.03)), esI = T => 611.2 * Math.exp(22.46 * (T - 273.15) / (T - .53)); // Sättigungsdampfdruck über Wasser und Eis in Pa
const CTR = 2.5, stretch = a => a < .3 ? a : .3 + (a - .3) / CTR; // Kondensstreifen halten sich CTR-mal so lange
class Trails {
  constructor(world) { this.W = world; this.clear(); }
  clear() { this.t = 0; this.ch = []; this.on = {}; this.acc = {}; this.info = null; }
  // Relative Feuchte über Wasser: Grundschicht und Wolken nach Wetterlage, in der Höhe geschichtete feuchte und trockene Luft
  humid(p, e) {
    const h = p[1], T = isa(h).T, rs = e.rain ? .95 : e.haze > 2e-4 ? .92 : lerp(.45, .86, e.cover), base = e.base, top = e.top, inn = .84 + .15 * e.cover, nz = (u, v) => this.W.nz ? this.W.nz(u, v) : .5;
    const hi = clamp((e.cover > .8 ? .70 + .2 * (e.storm || 0) : .36 + .56 * e.cirrus) + (nz(h / 2600 + p[0] / 90000, p[2] / 90000 + .3) - .5) * 1.15 + (nz(p[0] / 52000, p[2] / 52000 + h / 5000) - .5) * .55, .12, 1.28) * esI(Math.min(T, 273.15)) / esW(Math.min(T, 273.15));
    if (h < base) return lerp(rs, Math.max(rs, lerp(rs, inn, .7)), h / base); if (h < top) return e.cover > .05 ? inn : lerp(rs, hi, .5); return lerp(e.cover > .05 ? inn * .8 : .5, hi, smooth(top, top + 2500, h));
  }
  // Schmidt-Appleman-Kriterium: Erreicht der Abgasstrahl beim Mischen mit der Umgebungsluft Wassersättigung?
  contrail(p, M, e) {
    const a = isa(p[1]), U = this.humid(p, e), eta = clamp(.33 * M / .70, .06, .36), G = 1.25 * 1004 * a.p / (.622 * 43.2e6 * (1 - eta)), l = Math.log(Math.max(G - .053, .01)), Tm = 273.15 - 46.46 + 9.43 * l + .72 * l * l;
    const x = (U * esW(a.T) + G * (Tm - a.T) - esW(Tm)) / esW(Tm), rhi = U * esW(a.T) / esI(a.T); return { k: a.T < 233 ? clamp(x * 5, 0, 1) : 0, rhi, T: a.T, U };
  }
  put(key, dt, step, mk) { // Knoten im festen Takt anlegen; mk(Anteil zurück) liefert den Knoten oder null
    let c = this.on[key]; const p = mk(0); if (!p || p.r <= 0) { if (c) { c.on = false; delete this.on[key]; } return; }
    if (!c) { c = this.on[key] = { on: true, key, n: 1, N: [{ ...p, r: 0, i: 0 }] }; this.ch.push(c); this.acc[key] = 0; return; }
    this.acc[key] += dt; if (this.acc[key] >= step) { this.acc[key] = 0; p.i = c.n++; c.N.push(p); }
  }
  src(ac, pos, q, key) { // Austrittsstellen im Weltsystem
    const R = Q.mat(q), P = { eL: [-5.75, -1.72, -1.2], eR: [5.75, -1.72, -1.2], fL: [-12.95, -.35, 4.6], fR: [12.95, -.35, 4.6], tL: [-17.7, 1.9, 6.6], tR: [17.7, 1.9, 6.6], smk: [.20, -.72, -1.05] }[key]; return V.add(pos, R3.mul(R, P));
  }
  step(dt, ac, e, smoke, sky) {
    this.t += dt; const alive = !ac.hidden && !ac.crashed, Vt = Math.max(ac.tas || 0, .1), R = Q.mat(ac.q), agl = Math.max(ac.agl, 0), w = this.W.weather.mean(agl), l = Math.hypot(R[0], R[6]) || 1, rt = [R[0] / l, R[6] / l], fw = [-R[2], -R[5], -R[8]]; this.s = (this.s || 0) + Vt * dt;
    const node = (key, o) => () => ({ t: this.t, p: this.src(ac, ac.pos, ac.q, key), w, rt, fw, s: this.s, v: Vt, ...o }), jet = ac.K.id === 'a320';
    if (jet && alive) {
      const run = ac.engineOn && ac.fuel > 0 && !ac.onGround, c = this.contrail(ac.pos, Vt / Math.sqrt(1.4 * 287 * isa(ac.pos[1]).T), e), k = run ? c.k * clamp((ac.n1[0] - 20) / 35, .25, 1) : 0; this.info = c;
      const L = c.rhi >= 1 ? 620 : 5 + 62 * Math.pow(c.rhi, 5), sup = clamp((c.rhi - .97) / .12, 0, 1); for (const [key, sg] of [['eL', -1], ['eR', 1]]) this.put(key, dt, .05, k > .02 ? node(key, { k: 0, sg, r: .42 * 228 * k, L0: L, L: .3 + (L - .3) * CTR, sup }) : () => null);
      // Wirbelkerne an Klappenkante oder Flügelspitze: Druckabfall kühlt die Luft unter den Taupunkt
      const a = isa(ac.pos[1]), U = this.humid(ac.pos, e), G = ac.mass * 9.81 * Math.max(ac.G, 0) / (a.rho * Math.max(Vt, 50) * 26.8), fl = ac.flapPos > 12, vq = (fl ? .45 : .34) * G / (2 * Math.PI * .35), dT = a.T * .2857 * .87 * a.rho * vq * vq / a.p, m = !ac.onGround && a.T > 243 ? clamp((dT - (1 - Math.min(U, 1)) * 21) / 1.6, 0, 1) : 0;
      for (const [key, sg, on] of [['fL', -1, fl], ['fR', 1, fl], ['tL', -1, !fl], ['tR', 1, !fl]]) this.put(key, dt, .05, on && m > .04 ? node(key, { k: 1, sg, r: .11 * m * Vt, L: .7 + 1.9 * m, sup: 0 }) : () => null);
    } else for (const k of ['eL', 'eR', 'fL', 'fR', 'tL', 'tR']) this.put(k, dt, 1, () => null);
    const sm = smoke && !jet && alive && ac.engineOn && ac.rpm > 500; this.put('smk', dt, .06, sm ? node('smk', { k: 2, sg: 1, wd: sky ? 1.35 : 1, r: (sky ? 620 : 250) * clamp(ac.rpm / 2200, .35, 1.1), L: (sky ? 1500 : 125) * (1 - .45 * (e.rain || 0)) / (1 + .5 * this.W.weather.turb), sup: 0, c: smoke }) : () => null);
    // Altern: entfernte Knoten ausdünnen, aufgelöste löschen
    if ((this.gc = (this.gc || 0) + dt) > .5) { this.gc = 0; for (const c of this.ch) c.N = c.N.filter((n, j) => { const a = this.t - n.t; if (a > n.L) return false; if (!j || j > c.N.length - 3) return true; return n.k === 0 ? a < 2.5 || n.i % (a < 24 ? 2 : a < 420 ? 6 : a < 800 ? 12 : 24) === 0 : a < 24 || n.i % (a < 90 ? 2 : 4) === 0; }); this.ch = this.ch.filter(c => c.on || c.N.length > 1); }
  }
  // Zustand eines Knotens: o = [x, y, z, Breite, Stärke]
  at(n, o) {
    const a = Math.max(this.t - n.t, 0), p = n.p, w = n.w; let x = p[0] + w[0] * a, y = p[1], z = p[2] + w[2] * a, lat = 0, sg = .3, k = 1;
    if (n.k === 0) { // Strahl wird in die beiden Randwirbel gezogen, sinkt mit ihnen, zerfällt nach zwei Minuten (Crow-Instabilität)
      lat = 7.65 * (1 - Math.exp(-a / 9)); y -= 1.55 * 130 * (1 - Math.exp(-a / 130)); const cr = 11 * smooth(25, 130, a) ** 2 * (1 - .8 * smooth(240, 420, a)), ph = n.s * 6.2832 / 232, q = Math.sin(ph) * .75 + Math.sin(ph * .37 + 1.3) * .5; lat += q * cr; y += q * cr * .8; const f = Math.min(a * .10, 40), g = n.s / 900; x += Math.sin(g * 5.1 + n.sg) * f; z += Math.cos(g * 4.3) * f; y += Math.sin(g * 7.7 + 2) * f * .35;
      const cw = 1 - .8 * smooth(240, 420, a), W = t => .55 + 5.4 * Math.sqrt(t) * t / (t + .5) * (1 - .35 * smooth(0, 60, t)) + .055 * Math.pow(Math.max(t - 60, 0), 1.13), b = stretch(a); sg = W(a); // b: gestreckte Zeit für das Verblassen, die Breite wächst weiter in echter Zeit
      k = sg / W(b) * smooth(3, 53, a * n.v) ** 1.8 * /* beginnt 3 m hinter den Düsen als Hauch und ist nach rund 50 m voll da */ (n.sup > 0 ? 1 + 6 * n.sup * smooth(8, 240, b) : 1) * (1 - smooth(n.L0 * (n.L0 > 300 ? .72 : .30), n.L0, b)) * (1 - .55 * cw * smooth(60, 150, a) * (.5 + .5 * Math.sin(ph * 1 + 2.2)));
    } else if (n.k === 1) { lat = -.9 * a; y -= 1.4 * a; sg = .09 + .10 * Math.sqrt(a); k = smooth(0, .05, a) * (1 - smooth(n.L * .35, n.L, a)); }
    else { const j = .55 * 14 * (1 - Math.exp(-a / .55)), f = 1 - Math.exp(-a / 6), T = .25 + this.W.weather.turb * 1.3; x -= n.fw[0] * j; y -= n.fw[1] * j; z -= n.fw[2] * j; y += -2.6 * (1 - Math.exp(-a / 5)) + a * .012; const s = n.s, h = .45 * (1 - Math.exp(-a * 1.6)); x += Math.sin(s * .19) * h; y += Math.cos(s * .19) * h * .8;
      const A = Math.min(a * .16, 9) * T * f; x += (Math.sin(s * .041 + 1) + .6 * Math.sin(s * .103 + 4)) * A; z += (Math.cos(s * .047 + 2) + .6 * Math.sin(s * .091)) * A; y += (Math.sin(s * .053 + 5) + .5 * Math.sin(s * .117 + 2)) * A * .7; sg = .13 + .43 * Math.pow(a, .60) * (1 + .5 * T * smooth(5, 60, a)) * (n.wd || 1); { const B = Math.min(a * .05, 30) * T; x += Math.sin(s * .013 + 3) * B; z += Math.cos(s * .011 + 1) * B; } k = smooth(0, .06, a) * (1 - smooth(n.L * .45, n.L, a)); }
    o[0] = x + n.rt[0] * lat * n.sg; o[1] = y; o[2] = z + n.rt[1] * lat * n.sg; o[3] = sg; o[4] = k; return o;
  }
  build(D, max, cam, S, pix, vis) { // Stücke für die Grafikkarte, relativ zur Kamera
    let c = 0; const A = this._a || (this._a = Array.from({ length: 4000 }, () => [0, 0, 0, 0, 0, 0]));
    for (const ch of this.ch) {
      let N = ch.N; if (N.length < 1) continue; if (ch.on && S.ac && !S.ac.hidden) { const l = N[N.length - 1]; N = [...N, { ...l, t: this.t, p: this.src(S.ac, S.pos, S.q, ch.key), s: this.s }]; } const n = Math.min(N.length, 4000); if (n < 2) continue;
      for (let i = 0; i < n; i++) { const o = this.at(N[i], A[i]); o[0] -= cam[0]; o[1] -= cam[1]; o[2] -= cam[2]; o[1] -= (o[0] * o[0] + o[2] * o[2]) / 12742e3; }
      const len = i => Math.max(Math.hypot(A[i + 1][0] - A[i][0], A[i + 1][1] - A[i][1], A[i + 1][2] - A[i][2]), .02);
      let lp = 0; for (let i = 0; i < n; i++) { const ln = i < n - 1 ? len(i) : 0, dt = (i < n - 1 ? N[i + 1].t : N[i].t) - (i ? N[i - 1].t : N[i].t), o = A[i]; o[5] = N[i].r * o[4] * dt / (lp + ln); lp = ln; o[3] = Math.max(o[3], Math.hypot(o[0], o[1], o[2]) * pix); }
      for (let i = 0; i < n - 1 && c < max; i++) { const a = A[i], b = A[i + 1]; if (a[5] + b[5] < 1e-4) continue; const r = 2.4 * Math.max(a[3], b[3]); if (!vis(Math.min(a[0], b[0]) - r, Math.min(a[1], b[1]) - r, Math.min(a[2], b[2]) - r, Math.max(a[0], b[0]) + r, Math.max(a[1], b[1]) + r, Math.max(a[2], b[2]) + r)) continue;
        const k = N[i].k, col = k === 2 ? N[i + 1].c : [smooth(3, 60, (this.t - N[i].t) * N[i].v), smooth(3, 60, (this.t - N[i + 1].t) * N[i + 1].v), 1], q = c++ * 24; D[q] = a[0]; D[q + 1] = a[1]; D[q + 2] = a[2]; D[q + 3] = a[3]; D[q + 4] = b[0]; D[q + 5] = b[1]; D[q + 6] = b[2]; D[q + 7] = b[3]; D[q + 8] = a[5]; D[q + 9] = b[5]; D[q + 10] = N[i].s % 9000 + N[i].sg * 40; D[q + 11] = D[q + 10] + N[i + 1].s - N[i].s; D[q + 12] = col[0]; D[q + 13] = col[1]; D[q + 14] = col[2]; D[q + 15] = k;
        // Gehrung: gemeinsame Schnittebene mit dem Nachbarstück
        const p = A[Math.max(i - 1, 0)], e = A[Math.min(i + 2, n - 1)]; let x = b[0] - p[0], y = b[1] - p[1], z = b[2] - p[2], l = Math.hypot(x, y, z) || 1; D[q + 16] = x / l; D[q + 17] = y / l; D[q + 18] = z / l; D[q + 19] = 0; x = e[0] - a[0]; y = e[1] - a[1]; z = e[2] - a[2]; l = Math.hypot(x, y, z) || 1; D[q + 20] = x / l; D[q + 21] = y / l; D[q + 22] = z / l; D[q + 23] = 0; }
    }
    return c;
  }
}
const VS_TRL = GL_HEAD + GL_FRAME + `layout(location=0) in vec4 aA; layout(location=1) in vec4 aB; layout(location=2) in vec4 aC; layout(location=3) in vec4 aD; layout(location=4) in vec4 aE; layout(location=5) in vec4 aF; uniform vec2 uFo; flat out vec4 vA,vB,vC,vD; flat out vec3 vE,vF; out vec2 vUV;
void main(){ vA=aA; vB=aB; vC=aC; vD=aD; vE=aE.xyz; vF=aF.xyz; vec2 q=vec2(gl_VertexID==1||gl_VertexID==3?1.:-1.,gl_VertexID>1?1.:-1.); vec4 a=uVP*vec4(aA.xyz,1.), b=uVP*vec4(aB.xyz,1.); float ra=aA.w*2.4, rb=aB.w*2.4; vec2 p=q;
  if(a.w<-ra&&b.w<-rb){ gl_Position=vec4(2,2,2,1); vUV=vec2(0); return; }
  if(a.w>ra*1.25+.05&&b.w>rb*1.25+.05){ vec2 as=vec2(uFo.y/uFo.x,1.), A=a.xy/a.w*as, B=b.xy/b.w*as; float ox=1.+.35*max(dot(A,A),dot(B,B))/(uFo.y*uFo.y); float Ra=ra/a.w*uFo.y*1.12*ox, Rb=rb/b.w*uFo.y*1.12*ox, R=max(Ra,Rb); vec2 e=B-A; float l=length(e); e=l>1e-6?e/l:vec2(1,0); vec2 n=vec2(-e.y,e.x); p=(q.x<0.?A-e*R:B+e*R)+n*q.y*R; p/=as; }
  gl_Position=vec4(p,0.,1.); vUV=p*.5+.5; }`;
const FS_TRL = GL_HEAD + GL_FRAME + GL_ATMO + `flat in vec4 vA,vB,vC,vD; flat in vec3 vE,vF; in vec2 vUV; out vec4 o; uniform sampler2D uDepth,uCloud,uCd,uTSh; uniform sampler3D uN3; uniform vec4 uSunC; uniform vec2 uFo; uniform float uCl;
float E(float x){ return sign(x)*sqrt(1.-exp(-1.27324*x*x)); }
// runde Quellköpfe; die Größe wächst mit der Fahne, dazwischen wird übergeblendet
float lob(vec3 q,float s,float k){ float l=log2(max(s,.05)), i=floor(l), f=l-i, S=k*exp2(i); return mix(textureLod(uN3,q/S,0.).g,textureLod(uN3,q/(S*2.)+.37,0.).g,f); }
vec3 A,u,e1,e2; float L,on0,on1;
// Dichte am Punkt: x längs, r quer in Metern
float den(float x,vec3 w,float s,float fine){ float r=length(w)/s, sm=mix(vC.z,vC.w,x/L); vec3 q=vec3(sm,dot(w,e1),dot(w,e2)); float n=lob(q,s,14.); if(fine>.5) n=n*.70+lob(q+vec3(3.1,1.7,5.3),s,4.6)*.30; n=smoothstep(.10,.78,n); float on=mix(on0,on1,x/L); return smoothstep(0.,vD.w<.5?.70:.42,1.06-r/1.80-(1.-n)*mix(1.25,.74,on)-(1.-on)*.22); }
void main(){ vec4 w=uInvVP*vec4(vUV*2.-1.,.5,1.); vec3 d=normalize(w.xyz/w.w); A=vA.xyz; vec3 AB=vB.xyz-A; L=max(length(AB),1e-3); u=AB/L; float s0=max(vA.w,vB.w), ty=vD.w; e2=normalize(vec3(0,1,0)-u*u.y+vec3(1e-4,0,0)); e1=cross(u,e2); on0=ty<.5?vD.x:1.; on1=ty<.5?vD.y:1.;
  float tz=1e6, z=textureLod(uDepth,vUV,0.).r; if(z<1.){ vec4 g=uInvVP*vec4(vUV*2.-1.,z*2.-1.,1.); tz=length(g.xyz/g.w); } vec3 Lt=uLight.xyz; float cs=dot(d,Lt); vec3 wc=(A+AB*.5)+uCam.xyz; float vis=ty>1.5?cloudShadow(wc)*texture(uTSh,(wc.xz+HALF)/SIZE).r:1.; vec3 alb=ty>1.5?vD.rgb:vec3(1.);
  float fw=ty>1.5?.27+.16*pow(max(cs,0.),6.):.27+.12*pow(max(cs,0.),2.)+.9*pow(max(cs,0.),22.); vec3 sun=uSunC.rgb*vis*fw*(ty>1.5?1.:.86), sky=uAmbUp.rgb*(ty>1.5?.80:.62), gnd=uAmbDn.rgb*.40; vec3 col=vec3(0); float tau=0., tc=0.;
  float px=s0*uFo.y*uRes.y*.5/max(length(A+AB*.5),1.), vol=ty>.5&&ty<1.5?0.:smoothstep(.7,1.6,px);
  if(vol>0.){ // Volumen: Strahl durch Zylinder und die beiden Endebenen, dadurch schließen die Stücke lückenlos an
    float tm=dot(A+AB*.5,d); vec3 O=d*tm-A; /* Ursprung nahe am Stück, sonst rauscht es auf große Entfernung */ float da=dot(d,u), oa=dot(O,u); vec3 a=O-u*oa, b=d-u*da; float R=1.80*s0, aa=max(dot(b,b),1e-6), bb=dot(a,b), D=bb*bb-aa*(dot(a,a)-R*R); if(D>0.){ D=sqrt(D); float t0=max((-bb-D)/aa,-tm), t1=min((-bb+D)/aa,tz-tm); float ga=dot(O,vE), gb=dot(d,vE), ha=dot(AB-O,vF), hb=-dot(d,vF); /* Halbräume ab Ebene A und vor Ebene B */ if(abs(gb)>1e-6){ float p=-ga/gb; if(gb>0.) t0=max(t0,p); else t1=min(t1,p); } else if(ga<0.) t1=-1e9; if(abs(hb)>1e-6){ float p=-ha/hb; if(hb>0.) t0=max(t0,p); else t1=min(t1,p); } else if(ha<0.) t1=-1e9;
      if(t1>t0){ float N=clamp(ceil((t1-t0)/(s0*.30)),2.,14.), dt=(t1-t0)/N, T=1.; vec3 S=vec3(0); float ws=0.; for(float i=0.;i<N;i++){ float t=t0+dt*(i+.5), fa=max(ga+gb*t,0.), fb=max(ha+hb*t,0.), h=fa/max(fa+fb,1e-5), x=h*L; vec3 q=O+d*t-AB*h; q-=u*dot(q,u); float s=mix(vA.w,vB.w,h), m=mix(vC.x,vC.y,h), de=den(x,q,s,1.); if(de<.004) continue; float ka=m/(1.55*s*s);
          float o1=den(x,q+Lt*s*.42-u*dot(Lt,u)*s*.42,s,0.)*.62+den(x,q+(Lt-u*dot(Lt,u))*s*1.05,s,0.)*.80; o1*=ka*s; float sh=.80*exp(-o1*1.05)+.20*exp(-o1*.14), up=dot(q,e2)/s; float ao=mix(1.,.55+.45*smoothstep(-1.1,.9,up+de*-.35+.35),clamp(ka*s*.5,0.,1.)); vec3 c=alb*(sun*sh*(1.-.32*exp(-de*4.))+sky*ao+gnd*(1.-ao*.6)); float dT=de*ka*dt, Ts=exp(-dT); S+=T*c*(1.-Ts); T*=Ts; tau+=dT; tc+=(t+tm)*dT; ws+=dT; }
        if(ws>1e-5){ col=S/max(1.-T,1e-5); tc/=ws; } } } }
  if(vol<1.){ // fern oder hauchdünn: geschlossene Lösung für eine Gaußsche Röhre
    vec3 a2=A-d*dot(A,d), b2=AB-d*dot(AB,d); float l2=max(dot(b2,b2),s0*s0*4e-4), l=sqrt(l2), x0=-dot(a2,b2)/l2, xc=clamp(x0,0.,1.), s=mix(vA.w,vB.w,xc)*(ty>.5&&ty<1.5?1.:.74), m=mix(vC.x,vC.y,xc)*(ty>.5&&ty<1.5?1.:.74), r2=max(dot(a2,a2)-x0*x0*l2,0.), t2=dot(A+AB*xc,d), g=0.; if(r2<s0*s0*6.2) g=m*L/(2.*s*l)*exp(-r2/(s*s))*(E((1.-x0)*l/s)-E(-x0*l/s));
    vec3 of=d*t2-(A+AB*xc), q=vec3(mix(vC.z,vC.w,xc),dot(of,e1),dot(of,e2)); float n=lob(q,s,14.); g*=clamp(1.+(n-.45)*(ty>.5&&ty<1.5?.8:1.9),.05,3.)*(.5+.5*E(t2/s))*(.5+.5*E((tz-t2)/(s*.7))); float k=dot(of-d*s*.5,Lt)/s+(n-.45)*1.6, sh=mix(1.,.34+.66*smoothstep(-1.1,.9,k),clamp(m/s*.5,0.,1.)); vec3 c=alb*(sun*sh*.92+sky*.85+gnd*.4);
    float ta=mix(g,tau,vol); col=(c*g*(1.-vol)+col*tau*vol)/max(ta,1e-6); tc=vol>0.&&tau>0.?mix(t2,tc,vol):t2; tau=ta; }
  if(tau<2e-4) discard; if(ty>1.5) col+=alb*alb*uSunC.rgb*vis*.05; if(uCl>.5){ float cd=textureLod(uCd,vUV,0.).r; tau*=mix(1.,textureLod(uCloud,vUV,0.).a,smoothstep(0.,300.,tc-cd)); }
  col=aerial(col,d*max(tc,1.)); o=vec4(min(col,vec3(80.))*tau,tau); }`;
Object.assign(Renderer.prototype, {
  initTrails() { const gl = this.gl; this.trails = new Trails(this.world); this.vTr = gl.createVertexArray(); gl.bindVertexArray(this.vTr); this.dTr = new Float32Array(9000 * 24); this.bTr = this.buf(this.dTr.byteLength, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW); for (let i = 0; i < 6; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 96, i * 16); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); },
  drawTrails(S, lt, h0) { // liefert true, wenn etwas zu sehen ist; Ergebnis: Farbe mal Dicke, Dicke
    const T = this.trails, gl = this.gl, e = this.env, cam = S.cam; if (!T || !T.ch.length || S.wreck && !T.ch.length) return false; const n = T.build(this.dTr, 9000, cam, S, Math.tan(S.fov / 2) * 2 / this.h * .6, (...b) => this.vis(...b)); this.nTr = n; if (!n) return false;
    const y = clamp(S.pos[1], 0, 14000), key = `${y / 300 | 0}|${this.lkey}`; if (key !== this.sunHiK) { this.sunHiK = key; const s = lt.sun[1]; this.sunHi = lt.dir === lt.sun || s > -.05 && lum(lt.col) < .3 ? Atmo.trans(y, s, e.haze, e.hm || 1300).map(x => x * 20 * (e.rain && y < e.top ? .5 : 1)) : lt.col; }
    const u = this.use('trl'), f = 1 / Math.tan(S.fov / 2); gl.uniform2f(u.uFo, f * this.h / this.w, f); gl.uniform4f(u.uSunC, ...this.sunHi, 1); gl.uniform1f(u.uCl, e.cover > .01 ? 1 : 0); this.bind(9, this.tDep); this.bind(14, h0.t); this.bind(27, this.tCd); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fTr); gl.viewport(0, 0, this.w, this.h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindVertexArray(this.vTr); gl.bindBuffer(gl.ARRAY_BUFFER, this.bTr); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.dTr, 0, n * 24); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); gl.disable(gl.BLEND); this.bind(27, null); return true; },
});
