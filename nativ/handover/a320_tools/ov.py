#!/usr/bin/env python3
import os
# ov.py obj out view : my raster. view = photo name (fitted camera, blended with the photo) or cam x,y,z,tx,ty,tz,fov[,up]
import sys,subprocess,numpy as np
from PIL import Image
sys.path.insert(0,'.')
from pose import look
W=os.environ.get('WORK','.')+'/'; PH=os.environ.get('PHOTOS','.')+'/a320_'
def ras(obj,R,t,f,pp,size,extra=''):
  M=np.c_[R,t]; open(W+'cam.txt','w').write('%d %d %f %f %f\n'%(*size,f,*pp)+'\n'.join(' '.join('%.9f'%x for x in r) for r in M)+'\n'+extra); subprocess.run([W+'ras',obj,W+'cam.txt',W+'o.ppm'],check=True); return Image.open(W+'o.ppm').convert('RGB')
def move(name,c): return 'part %s 1 0 0 0 0 1 0 %f 0 0 1 0\n'%(name,c)
STAT=''.join(move(n,.26) for n in ('mgpL','mgpR','mwL','mwR','mgWL','mgWR'))+''.join(move(n,.24) for n in ('ngp','nw','ngW'))+''.join('hide hole%s%s\n'%(a,b) for a in 'MFA' for b in 'LR')
OLD=''.join(move(n,.26) for n in ('mgL','mgR','mwL','mwR'))+''.join(move(n,.24) for n in ('ng','nw'))+''.join('hide hole%s%s\n'%(a,b) for a in 'MFA' for b in 'LR')
def view(obj,eye,tgt,fov,size=(1200,800),up=(0,1,0),extra=''):
  R=look(eye,tgt,up); return ras(obj,R,-R@np.array(eye,float),size[1]/2/np.tan(np.radians(fov/2)),(size[0]/2,size[1]/2),size,extra)
if __name__=='__main__':
  obj,out,v=sys.argv[1:4]; ex=OLD if 'base' in obj else STAT
  if v[0].isdigit() or v[0]=='-':
    q=[float(x) for x in v.split(',')]; view(obj,q[:3],q[3:6],q[6],extra=ex).save(out)
  else:
    import nose; from scipy.spatial.transform import Rotation as Ro; X=np.load(W+'nose.npy'); C,g,h,Q=nose.unpack(X); k=int(v[-1]); c=C[k-1]; R=Ro.from_rotvec(c[:3]).as_matrix(); t=c[3:6]*np.array([1,1,100.]); f=np.exp(c[6]); im=Image.open(PH+v+'.jpg').convert('RGB'); r=ras(obj,R,t+R@np.array([0,-.10,0]),f,nose.PP[k],im.size,ex)
    a=np.asarray(im,float); b=np.asarray(r,float); e=(b.max(2)==1)|((b.max(2)==0)&False); m=b.max(2)>0; o=a.copy(); o[m]=o[m]*.75+b[m]*.12; o[b.max(2)==1]=[255,0,255]; Image.fromarray(o.clip(0,255).astype('uint8')).save(out)
