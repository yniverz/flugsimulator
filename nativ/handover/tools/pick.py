#!/usr/bin/env python3
# pick.py <plane.flugzeug> x y z dx dy dz [n]: which surfaces a ray through the built plane meets, in order (plane axes, neutral part positions): distance, part, material, point, normal
# needs numpy; NATIV=<worktree>/nativ uses the sources of another checkout
import warnings; warnings.filterwarnings("ignore")
import sys,subprocess,os,tempfile,numpy as np
d=os.path.dirname(os.path.abspath(__file__)); t=tempfile.mktemp('.obj'); subprocess.check_output([d+'/meshinfo.sh',sys.argv[1],'-obj',t]); o=np.array(list(map(float,sys.argv[2:5]))); r=np.array(list(map(float,sys.argv[5:8]))); r/=np.linalg.norm(r); n=int(sys.argv[8]) if len(sys.argv)>8 else 6
P=[];part=[];mat=[];cur=''
for l in open(t):
    if l[0]=='o': cur=l[2:].strip()
    elif l[:2]=='v ': P.append(tuple(map(float,l[2:].split())))
    elif l[0]=='u': mat.append(l.split()[1]); part.append(cur)
os.remove(t); P=np.array(P).reshape(-1,3,3); e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; h=np.cross(r,e2); a=(e1*h).sum(1)
with np.errstate(all='ignore'): f=1/a; s=o-P[:,0]; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@r); k=f*(e2*q).sum(1)
ok=np.where((np.abs(a)>1e-14)&(u>=0)&(v>=0)&(u+v<=1)&(k>1e-4))[0]
for i in ok[np.argsort(k[ok])][:n]: N=np.cross(e1[i],e2[i]); print('%.3f m  %-8s %-4s at %s  normal %s'%(k[i],part[i],mat[i],np.round(o+r*k[i],3),np.round(N/np.linalg.norm(N),2)))
