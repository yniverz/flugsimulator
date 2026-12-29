#!/usr/bin/env python3
# Section of the hull as the game builds it (at, point, width), and the fit of its upper lobe to the measured corners of the cockpit windows. Run: prints rows for `hull H`
import os,re,math,numpy as np
from scipy.optimize import least_squares
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../flugzeuge/a320.flugzeug')
L=open(F).read().split('\n'); i=next(i for i,l in enumerate(L) if l.startswith('hull H')); K=[]
for l in L[i+1:]:
    if not l.startswith('  '): break
    K.append([float(x) for x in l.split()][:5])
K=np.array(K)
def at(K,z):
    n=len(K); i=0
    while i<n-2 and z>K[i+1][0]: i+=1
    b,c=K[i],K[i+1]; h=c[0]-b[0]; t=min(max((z-b[0])/h,0),1); a,d=K[max(i-1,0)],K[min(i+2,n-1)]
    m=lambda s1,s2: 0 if s1*s2<=0 else 2*s1*s2/(s1+s2); r=[]
    for k in range(1,K.shape[1]):
        v=b[k]; s=(c[k]-v)/h; m0=m((v-a[k])/(b[0]-a[0]),s) if i else s; m1=m(s,(d[k]-c[k])/(d[0]-c[0])) if i<n-2 else s
        r.append((2*t**3-3*t*t+1)*v+(t**3-2*t*t+t)*h*m0+(3*t*t-2*t**3)*c[k]+(t**3-t*t)*h*m1)
    return r
def point(q,a): # q: w top bot mid exp A c2 q7
    c,s=math.cos(a),math.sin(a)
    up=q[7]-q[3] if s>0 else q[3]-q[2]; r1=1/math.sqrt((c/q[0])**2+(s/up)**2); h1=q[7]-q[3]; uy=q[6]-q[3]; A=q[5]; B=q[1]-q[6]
    if s<=0 or B<.01 or uy+B<=h1+1e-9: return c*r1,q[3]+s*r1
    lo,hi=0,math.pi/2
    for _ in range(30):
        m=(lo+hi)/2; C,S=math.cos(m),math.sin(m)
        if uy*S+math.hypot(A*C,B*S)>math.hypot(q[0]*C,h1*S): hi=m
        else: lo=m
    C,S=math.cos(hi),math.sin(hi); H1=math.hypot(q[0]*C,h1*S); H2=math.hypot(A*C,B*S); p=(q[0]**2*C/H1,h1*h1*S/H1); t=(A*A*C/H2,uy+B*B*S/H2); k=abs(c)
    if k*p[1]-s*p[0]>=0: r=r1
    elif k*t[1]-s*t[0]>=0: r=H1/(k*C+s*S)
    else: qa=(k/A)**2+(s/B)**2; qb=s*uy/(B*B); r=(qb+math.sqrt(max(qb*qb-qa*((uy/B)**2-1),0)))/qa
    return c*r,q[3]+s*r
def width(q,y):
    lo,hi=0,math.pi/2
    if y>=q[1]: return 0
    for _ in range(40):
        m=(lo+hi)/2
        if point(q,m)[1]<y: lo=m
        else: hi=m
    return point(q,lo)[0]
P=[(.76,1.30,-14.47),(.90,.86,-14.83),(.86,1.28,-14.39),(.99,1.29,-14.08),(1.32,.785,-14.08),(.97,.88,-14.71),(1.11,1.29,-13.94),(1.18,1.29,-13.65),(1.31,1.15,-13.50),(1.52,.775,-13.49),(1.43,.77,-13.95)]
if __name__=='__main__':
    zs=[-15.25,-14.85,-14.60,-14.10,-13.60,-13.0,-12.30]; idx=[int(np.argmin(abs(K[:,0]-z))) for z in zs]
    def build(x):
        Q=np.zeros((len(K),9)); Q[:,:5]=K; Q[:,5]=0
        Q[:,6]=K[:,1]; Q[:,7]=K[:,4]; Q[:,8]=K[:,2]
        a=x.reshape(-1,3); s=np.interp(K[:,0],zs,a[:,0]); f=np.interp(K[:,0],zs,a[:,1]); g=np.interp(K[:,0],zs,a[:,2])
        for i,r in enumerate(K):
            if -15.3<r[0]<-12.0:
                H=r[2]-r[4]; Q[i,6]=r[1]*s[i]; Q[i,7]=r[4]+H*f[i]; Q[i,8]=r[4]+H*g[i]
        return Q
    def res(x):
        Q=build(x); o=[(width(at(Q,z),y)-px)*30 for px,y,z in P]; a=x.reshape(-1,3)
        o+=list((np.diff(a,2,axis=0)*1.2).ravel()); o+=list((a[:,2]-.75)*1.0); o+=list((a[-1]-np.array([.97,.05,.99]))*3); o+=list((a[0]-np.array([.95,.1,.95]))*2); return o
    x0=np.array([[.9,.3,.8]]*len(zs)).ravel(); r=least_squares(res,x0,bounds=(np.tile([.5,.02,.3],len(zs)),np.tile([1.,.75,.999],len(zs))))
    Q=build(r.x); print(np.round(r.x.reshape(-1,3),3))
    Q0=np.c_[K,np.zeros(len(K)),K[:,1],K[:,4],K[:,2]]
    for px,y,z in P: print(px,y,z,'now %.3f new %.3f'%(width(at(Q0,z),y),width(at(Q,z),y)))
    for q in Q: print('  '+' '.join(('%.3f'%v).rstrip('0').rstrip('.') for v in q))
