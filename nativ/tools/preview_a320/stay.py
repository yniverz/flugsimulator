import os
import numpy as np, math, sys
sys.argv=['x','n.flugzeug']; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools'))
from outside_kit import Wing
W=Wing('n.flugzeug','W'); roof=lambda x:W.y(x,(.885-W.at(x)[1])/W.at(x)[2],1); low=lambda x:W.under(x,.885)
P=np.array((3.82,-.65)); A=-88
def rot(p,a): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); d=np.array(p)-P; return P+(d[0]*c-d[1]*s,d[0]*s+d[1]*c)
P0=P; res=[]
for tx in np.arange(2.6,2.96,.04):
 for ty in np.arange(-1.02,-.74,.04):
  for q in np.arange(.26,.46,.02):
   for A_ in (-88,-85):
    B=np.array((3.625,-1.935)); T=np.array((tx,ty)); D=np.linalg.norm(B-T); r1,r2=q*D*1.0003,(1-q)*D*1.0003; mx=-9; e=None; bad=0; path=[]; tot=0; pa=None
    for side in (1,-1):
      e=None; mx=-9; bad=0; tot=0; pa=None; path=[]
      for k in range(61):
        b=rot(B,A_*k/60); d=b-T; L=np.linalg.norm(d); bad=max(bad,abs(r1-r2)-L); u=(r1*r1-r2*r2+L*L)/2/L; h=math.sqrt(max(r1*r1-u*u,0)); m=T+d/L*u; n=np.array((-d[1],d[0]))/L; e=m+n*h*side; a=math.degrees(math.atan2(e[1]-T[1],e[0]-T[0]))
        if pa is not None: s=(a-pa+180)%360-180; tot+=s
        pa=a; mx=max(mx,e[1]-roof(e[0])); path.append(e)
      if tot>0: res.append((max(mx+.03,0)*3+max(bad,0)*4+abs(tx-2.775)+abs(ty+.815)+abs(q-.37)*.5,mx,bad,tx,ty,q,A_,side,tot,path[-1],low(path[-1][0])))
res.sort(key=lambda r:r[0])
for r in res[:8]: print([np.round(x,3).tolist() for x in r])
