import os
import numpy as np,nose
from scipy.spatial.transform import Rotation as Ro
X=np.load(os.path.join(os.environ.get('WORK','.'),'nose.npy')); C,g,h,Q=nose.unpack(X)
def ray(k,u,v): c=C[k-1]; R=Ro.from_rotvec(c[:3]).as_matrix(); t=c[3:6]*np.array([1,1,100.]); f=np.exp(c[6]); e=-R.T@t; d=R.T@np.array([(u-nose.PP[k][0])/f,(v-nose.PP[k][1])/f,1]); return e,d
def at(k,u,v,ax,val): e,d=ray(k,u,v); return e+d*(val-e[ax])/d[ax]
def meet(*o): # (k,u,v,mirror)
  A=np.zeros((3,3)); b=np.zeros(3); L=[]
  for k,u,v,m in o: e,d=ray(k,u,v); M=np.array([m,1,1]); e=e*M; d=d*M; d/=np.linalg.norm(d); P=np.eye(3)-np.outer(d,d); A+=P; b+=P@e; L.append((e,d))
  p=np.linalg.solve(A,b); return p,[np.linalg.norm(np.cross(p-e,d)) for e,d in L]
if __name__=='__main__':
  print('ground',g); print('nav light, side seen: P1 right, P2 P3 left mirrored',meet((1,474,688.3,1),(2,1848,599.5,-1),(3,1480,743.5,-1)))
  for k,u,v in ((1,474,688.3),(2,1848,599.5),(3,1480,743.5)): print(k,'at x 16.9',at(k,u,v,0,16.9 if k==1 else -16.9).round(2))
  print('fin tip rear',meet((1,118.6,357,1),(2,1600.5,229,1),(3,1278.5,417,1)))
  print('fin tip front corner', [at(k,u,v,0,0).round(2) for k,u,v in ((1,(650)/3.5,340+52/3.5),(2,1550,225.4),(3,1240,416))])
  print('fin root rear', [at(k,u,v,0,0).round(2) for k,u,v in ((1,645/3.5,340+1000/3.5),(2,1558.5,540),(3,1241.5,675))])
  print('fin fillet start', [at(k,u,v,0,0).round(2) for k,u,v in ((1,1540/3.5,340+938/3.5),(2,1357,519),(3,1084,664))])
  print('fin LE mid', [at(k,u,v,0,0).round(2) for k,u,v in ((1,900/3.5,340+340/3.5),(2,1492,317),(3,1200,500),(1,1235/3.5,340+750/3.5))])
  print('stab tip', at(1,10.5,648.6,0,6.22).round(2), at(2,1865,562,0,-6.22).round(2), at(3,1495,694,0,-6.22).round(2), meet((1,10.5,648.6,1),(2,1865,562,-1),(3,1495,694,-1)))
  print('APU end top/bottom', [at(k,u,v,0,0).round(2) for k,u,v in ((1,99,651),(1,97,675),(2,1623,571),(2,1624,594),(3,1300,692),(3,1301,717))])
