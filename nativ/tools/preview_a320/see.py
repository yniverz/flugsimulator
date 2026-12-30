#!/usr/bin/env python3
# Is every click zone seen from the eye, and does a click pick it? see.py PLANE_FILE MESH.obj PARTS.txt (names of the cockpit parts); nine rays per zone, only those that do not reach it are printed
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(HERE)); S=os.environ.get('WORK','/tmp/preview_a320'); os.makedirs(S,exist_ok=True)
import sys,numpy as np,re
# see.py plane obj parts : is each click zone seen from the eye, and does a click on its middle pick it?
f,obj,parts=sys.argv[1:4]; cp=set(open(parts).read().split()); L=[l.split() for l in open(f,encoding='utf8')]
eye=np.array([float(v) for v in next(l for l in L if l and l[0]=='eye')[1:4]]); H=[(l[1],np.array(list(map(float,l[2:5]))),float(l[5])) for l in L if l and l[0]=='hot']
P=[];part=[];cur='';on=False;mat=[]
for l in open(obj):
    if l[0]=='o': cur=l[2:].strip(); on=cur in cp
    elif on and l[:2]=='v ': P.append(tuple(map(float,l[2:].split())))
    elif on and l[0]=='u': part.append(cur); mat.append(l.split()[1])
P=np.array(P).reshape(-1,3,3); e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; s=eye-P[:,0]; q=np.cross(s,e1); bad=0
def first(r):
    h=np.cross(r,e2); a=(e1*h).sum(1)
    with np.errstate(all='ignore'): g=1/a; u=g*(s*h).sum(1); v=g*(q@r); k=g*(e2*q).sum(1)
    ok=np.where((np.abs(a)>1e-14)&(u>=0)&(v>=0)&(u+v<=1)&(k>1e-4))[0]; i=ok[np.argmin(k[ok])]; return k[i],part[i],mat[i]
def pick(r):
    b=1;w=None
    for i,(n,p,rr) in enumerate(H):
        d=p-eye; l=d@r
        if l<.1: continue
        m=np.linalg.norm(d-l*r)/max(rr,l*.007)
        if m<b: b=m;w=i
    return w
for i,(n,p,r) in enumerate(H):
    d=p-eye; l=np.linalg.norm(d); rays=[d/l]; x=np.cross(d/l,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,d/l)
    for a in range(8): v=d+(x*np.cos(a*.785)+y*np.sin(a*.785))*r*.6; rays.append(v/np.linalg.norm(v))
    ok=0; why=''
    for k,rr in enumerate(rays):
        t,pt,m=first(rr); w=pick(rr); vis=t>l-r-.012; own=w is not None and H[w][0]==n
        ok+=vis and own
        if k==0 and not(vis and own): why=f'middle: hidden by {pt} {m} {l-t:.3f} m before' if not vis else f'picks {H[w][0] if w is not None else None}'
    az=np.degrees(np.arctan2(d[0],-d[2])); el=np.degrees(np.arcsin(d[1]/l))
    if ok<9: print(f'{n:9s} {ok}/9 az {az:.0f} el {el:.0f} {why}'); bad+=ok==0
print(len(H),'zones',len(set(h[0] for h in H)),'actions; not reachable:',bad)
