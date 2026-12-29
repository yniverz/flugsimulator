import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
A=np.array
def look(eye,tgt,up=(0,1,0)): # rows: x right, y down, z ahead
  e,t=A(eye,float),A(tgt,float); z=t-e; z/=np.linalg.norm(z); x=np.cross(z,A(up,float)); x/=np.linalg.norm(x); y=np.cross(z,x); return A([x,y,z])
def proj(c,P,pp): p=(Ro.from_rotvec(c[:3]).as_matrix()@(A(P,float).reshape(-1,3)-c[3:6]).T).T; f=np.exp(c[6]); return p[:,:2]/p[:,2:]*f+A(pp)
class Pose:
  def __init__(s,size,eye,tgt,f,P,U,up=(0,1,0),w=None,fprior=.5,free=0,xtra=None):
    s.pp=A(size)/2; s.size=size; P=A(P,float); U=A(U,float); w=np.ones(len(P)) if w is None else A(w,float); x0=np.r_[Ro.from_matrix(look(eye,tgt,up)).as_rotvec(),eye,np.log(f)]
    r=lambda c:np.r_[((proj(c,P,s.pp)-U)*w[:,None]).ravel(),(c[6]-np.log(f))/fprior]
    q=least_squares(r,x0,x_scale=A([.02]*3+[1,1,1,.1]),loss='soft_l1',f_scale=6,max_nfev=500); s.c=q.x; s.R=Ro.from_rotvec(s.c[:3]).as_matrix(); s.eye=s.c[3:6]; s.f=np.exp(s.c[6]); s.err=np.linalg.norm(proj(s.c,P,s.pp)-U,axis=1)
  def __repr__(s): return 'eye %s f %.0f fov_v %.1f err %s'%(s.eye.round(2),s.f,np.degrees(2*np.arctan(s.size[1]/2/s.f)),s.err.round(1))
  def p(s,P): return proj(s.c,P,s.pp)
  def ray(s,u,v): d=s.R.T@A([(u-s.pp[0])/s.f,(v-s.pp[1])/s.f,1]); return s.eye,d
  def at(s,u,v,ax,val): e,d=s.ray(u,v); t=(val-e[ax])/d[ax]; return e+d*t
  def camtxt(s,fn,scale=1,extra=''): t=-s.R@s.eye; M=np.c_[s.R,t]; open(fn,'w').write('%d %d %f %f %f\n'%(s.size[0]*scale,s.size[1]*scale,s.f*scale,s.pp[0]*scale,s.pp[1]*scale)+'\n'.join(' '.join('%.8f'%x for x in r) for r in M)+'\n'+extra)
