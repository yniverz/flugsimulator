#!/usr/bin/env python3
# views.py <outdir> <list of plane:view:light or 'all'> [extra key=value]: exterior close-ups with the free camera (one process for all). WORK=<folder> for lists and the shader cache
import sys,os,subprocess,glob
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.abspath(H+'/../..'); S=os.environ.get('WORK','/tmp/flugsim-work'); os.makedirs(S,exist_ok=True); B=os.environ.get('BIN',W+'/build/linux/flugsimulator')
N=dict(c172=0,a320=1,b748=2,bu131=3,me262=4,ef2000=5,concorde=6)
# view: camera xyz, target xyz, fov, side: f lit from front right, r from rear right, s from right, t sun ahead of the camera (glint), extra
V={
 'a320':{'intake':(7.6,-1.1,-8.6, 5.75,-1.74,-5.0,36,'f'),'nozzle':(8.3,-1.2,2.6, 5.75,-1.75,-2.2,34,'r'),'side':(30,1.5,0, 0,.6,1,68,'s','gear=0'),'wing':(6.5,3.2,6, 9,-.6,0,55,'t'),'gear':(8,-2.6,-3.4, 3.4,-2.2,1.2,40,'f'),'glass':(3.6,2.4,-20, .3,1.0,-14,40,'f'),'belly':(9,-6.5,-9, 1,-1,1,55,'f')},
 'b748':{'intake':(14.6,-1.6,-13.0, 11.93,-2.45,-8.2,38,'f'),'nozzle':(15.8,-1.7,2.8, 11.93,-2.45,-3.6,36,'r'),'side':(56,3,0, 0,2,3,68,'s','gear=0'),'wing':(9,6.5,12, 16,.4,2,55,'t'),'gear':(12,-4.4,-7, 4.4,-3.6,1.5,40,'f'),'glass':(6,5.6,-40, .5,3.2,-31,38,'f')},
 'c172':{'intake':(1.5,.3,-4.6, 0,.0,-2.0,36,'f'),'nozzle':(2.2,-1.5,-3.0, .2,-.45,-1.0,36,'f'),'side':(8.5,.6,.8, 0,.1,.9,66,'s'),'wing':(1.6,2.6,3.6, 2.4,.9,.2,52,'t'),'gear':(3.2,-.8,-1.7, 1.2,-.95,.3,36,'f'),'glass':(2.4,1.3,-2.8, 0,.62,.1,36,'f')},
 'bu131':{'intake':(1.7,.5,-4.2, 0,.0,-1.5,38,'f'),'nozzle':(1.9,-1.0,-2.6, .1,-.3,-1.0,38,'f'),'side':(7,.6,1.2, 0,.1,1.2,64,'s'),'wing':(1.4,2.4,2.4, 2.4,.9,-.3,55,'t'),'gear':(2.6,-.9,-2.2, .7,-.9,-.5,36,'f'),'glass':(2.0,1.7,-.5, 0,.55,1.1,42,'f')},
 'me262':{'intake':(3.0,-.35,-4.2, 2.05,-.64,-1.9,32,'f'),'nozzle':(3.1,-.35,4.0, 2.05,-.64,1.4,32,'r'),'side':(10,.6,.4, 0,0,.4,66,'s','gear=0'),'wing':(1.7,2.2,3.4, 3.2,-.2,.3,55,'t'),'gear':(3.3,-1.0,-2.2, .9,-1.0,.4,38,'f'),'glass':(2.3,1.5,-2.6, 0,.65,0,36,'f')},
 'ef2000':{'intake':(1.8,-1.0,-6.8, 0,-.75,-3.6,36,'f'),'nozzle':(1.9,.35,9.4, .4,-.12,5.8,36,'r'),'side':(13,.8,0, 0,.2,0,66,'s','gear=0'),'wing':(1.9,3.0,6, 3.4,-.2,1,55,'t'),'gear':(4.2,-1.3,-2.2, 1.4,-1.2,.9,38,'f'),'glass':(2.8,2.0,-9.5, 0,.85,-5,36,'f'),'reheat':(1.9,.35,9.4, .4,-.12,5.8,36,'r','ab=1')},
 'concorde':{'intake':(8.6,-1.7,-1.6, 5.5,-2.15,4,36,'f'),'nozzle':(8.6,-.9,20.5, 5.5,-1.6,13.6,34,'r'),'side':(45,2,-3, 0,0,-2,68,'s','gear=0'),'wing':(3,5,19, 7,-1,6,55,'t'),'gear':(9,-3.2,-4, 3.9,-3,3,40,'f'),'glass':(4.4,2.6,-34, 0,.5,-25.5,36,'f'),'reheat':(8.6,-.9,20.5, 5.5,-1.6,13.6,34,'r','ab=1')}}
def args(p,v,l):
  q=V[p][v]; c=q[:6]; sd=q[7]; L={'day':(12.2,170),'low':(19.4,284)}[l]; off={'f':-35,'r':-145,'s':-80,'t':0}[sd]
  if sd=='t':
    import math; az=math.degrees(math.atan2(c[3]-c[0],-(c[5]-c[2]))); off=-az   # camera looks towards the sun
  h=(L[1]+off)%360
  a=dict(jet=N[p],wx='heiter',hour=L[0],achdg=round(h,1),ac=30,agl=160,n=2,q=1,w=900,h=600,fov=q[6],gear=1)
  a.update(zip(('cx','cy','cz','tx','ty','tz'),c))
  return a,q[8:]
out=sys.argv[1]; os.makedirs(out,exist_ok=True); sel=[x for x in sys.argv[2:] if '=' not in x]; ex=[x for x in sys.argv[2:] if '=' in x]
L=[]
for s in sel:
  p,v,l=(s.split(':')+['*','*'])[:3]
  for v1 in (V[p] if v=='*' else v.split(',')):
    for l1 in (('day','low') if l=='*' else l.split(',')):
      a,e=args(p,v1,l1); L.append((f'{out}/{p}_{v1}_{l1}.bmp',' '.join([f'{k}={w}' for k,w in a.items()]+list(e)+ex)))
f=f'{S}/list_{os.getpid()}.txt'; open(f,'w').write('\n'.join(a+' '+b for a,b in L)+'\n')
os.environ['MESA_SHADER_CACHE_DIR']=S+'/cache'
r=subprocess.run(['xvfb-run','-a',B,'--shot','x.bmp','list='+f],capture_output=True,text=True,cwd=os.path.dirname(B)+'/../..'); print(r.stdout[-3000:],r.stderr[-1500:])
for b,_ in L:
  if os.path.exists(b): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b)
