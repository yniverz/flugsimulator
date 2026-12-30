#!/usr/bin/env python3
# Which corners of the cockpit lie outside the hull, by material: inhull.py MESH.obj PLANE_FILE
import sys,re,numpy as np; sys.path.insert(0,__file__.rsplit('/',1)[0]); import hullfit as f, math
from collections import Counter,defaultdict
L=open(sys.argv[2],encoding='utf8').read(); ck=L[L.index('[cockpit]'):]; names={l.split()[1] for l in ck.split('\n') if l.startswith('mesh ')}
K=[]; q=L.split('\n'); i=next(i for i,l in enumerate(q) if l.startswith('hull H'))
for l in q[i+1:]:
    if not l.startswith('  '): break
    K.append([float(x) for x in l.split()])
K=np.array(K); zs=np.arange(-16.7,-12.2,.02); ang=np.linspace(-math.pi/2,math.pi/2,181); T={}
prof=np.array([[f.point(r,a) for a in ang] for r in (f.at(K,z) for z in zs)])  # z, angle -> x,y
R=np.hypot(prof[:,:,0],0)
mid=np.array([f.at(K,z)[3] for z in zs])
P=[];M=[];cur=None;v=[]
for l in open(sys.argv[1]):
    if l[0]=='o': on=l[2:].strip() in names
    elif not on: continue
    elif l.startswith('v '): v.append([float(x) for x in l.split()[1:]])
    elif l[0]=='u': m=int(l.split('m')[-1]); P+=v; M+=[m]*3; v=[]
P=np.array(P);M=np.array(M); iz=np.clip(((P[:,2]+16.7)/.02).round().astype(int),0,len(zs)-1)
m=mid[iz]; a=np.arctan2(P[:,1]-m,np.abs(P[:,0])); r=np.hypot(P[:,1]-m,P[:,0]); ia=np.clip((a+math.pi/2)/math.pi*180,0,180); lo=ia.astype(int); hi=np.minimum(lo+1,180); fr=ia-lo
pa=np.hypot(prof[:,:,0],prof[:,:,1]-mid[:,None]); th=np.arctan2(prof[:,:,1]-mid[:,None],prof[:,:,0])
rr=np.array([np.interp(x,th[j],pa[j]) for x,j in zip(a,iz)]) ; d=r-rr
for mt in sorted(set(M)):
    k=(M==mt); b=d[k]; n=(b>0).sum()
    if n: j=np.argmax(b); print('mat',mt,'points outside',n,'of',k.sum(),'max %.3f'%b.max(),P[k][j].round(3))
g=(M==61); print('glass: distance to skin min %.3f max %.3f'%(d[g].min(),d[g].max()))
bad=P[(d>0)&(M!=61)]; h=Counter((round(p[0]*5)/5,round(p[1]*5)/5,round(p[2]*5)/5) for p in bad); print(h.most_common(25))
