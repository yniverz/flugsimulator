#!/usr/bin/env python3
# Real pictures of the 747 with the free camera of --shot, all in one process: python3 tools/preview_b748/shots.py OUT_DIR FILE.flugzeug VIEW[:day|low|night] ... [gear=.6 flaps=30 rev=1 n1=60 sb=1]
# A picture takes one to three minutes with software drawing, the start another three to five. SLOT=<command> is put in front of the game if only a few games may run at once.
import sys,os,subprocess
from PIL import Image
N=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V={'g1':(9.406,-3.759,3.56,-8.78,-3.58,-4.77,54.7,'f',4/3),'p2':(-39.4,-2.57,24.9,-25.7,-1.8,10.4,17.6,'r',1.25),'nozzle':(16.5,-1.6,4.5,11.93,-2.0,-3.2,34,'r'),'fan':(12.6,-2.2,-13,11.93,-2.42,-8,26,'f'),'bf':(4.6,-3.9,-3.2,1.6,-3.6,3.2,44,'f'),'wf':(4.2,-3.7,-9,4.4,-3.2,0,32,'f'),'nose':(2.6,-3.6,-33,0,-3.5,-27.8,38,'f'),
 'full':(-40,4,-52,0,1,-2,46,'f'),'rear':(38,3,46,0,1,4,46,'r'),'under':(2,-13,5,2.2,-2,1.5,48,'f'),'intake':(14.6,-1.6,-13,11.93,-2.45,-8.2,38,'f'),'up':(6.5,4.6,-17,2.2,3.7,-19.5,42,'f'),'side':(70,1,2,0,2.5,2,60,'s'),'ds':(62,-2.5,-72,0,1.5,-1,45,'f'),'flap':(16,-5,20,7,-1,3,44,'r'),'tail':(16,6,50,0,5,31,40,'r'),'belly':(8,-7,-24,0,-2,-6,50,'f'),'top':(2,30,-10,4,0,2,60,'f')}
out,f=sys.argv[1:3]; os.makedirs(out,exist_ok=True); ex=[x for x in sys.argv[3:] if '=' in x]; L=[]
B=os.environ.get('BIN',N+'/build/linux/flugsimulator')
for s in [x for x in sys.argv[3:] if '=' not in x]:
    n,l=(s.split(':')+['day'])[:2]; q=V[n]; h={'day':(12.2,170),'low':(19.4,284),'night':(22.5,284)}[l]; o={'f':-35,'r':-145,'s':-80}[q[7]]; w=1200; hh=int(w/(q[8] if len(q)>8 else 1.5))
    if q[0]<0: o=-o
    a=dict(jet=2,plane=os.path.abspath(f),wx='heiter',hour=h[0],achdg=round((h[1]+o)%360,1),ac=30,agl=160,n=2,q=1,w=w,h=hh,fov=q[6],gear=1); a.update(zip(('cx','cy','cz','tx','ty','tz'),q[:6])); L.append(('%s/%s_%s.bmp'%(os.path.abspath(out),n,l),' '.join('%s=%s'%z for z in a.items())+' '+' '.join(ex)))
t=os.path.abspath(out)+'/list.txt'; open(t,'w').write('\n'.join(a+' '+b for a,b in L)+'\n'); os.environ.setdefault('MESA_SHADER_CACHE_DIR',os.path.abspath(out)+'/mesa')
r=subprocess.run(os.environ.get('SLOT','').split()+['xvfb-run','-a',B,'--shot','x.bmp','list='+t],capture_output=True,text=True,cwd=N); print(r.stdout[-900:],r.stderr[-600:]); os.remove(t)
for b,_ in L:
    if os.path.exists(b): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b); print(b[:-3]+'png')
