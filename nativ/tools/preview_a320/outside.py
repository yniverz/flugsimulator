#!/usr/bin/env python3
# Pictures from outside with the free camera, all of one call in one process: outside.py OUT_DIR view[~tag][:day|low|dusk|night][,key=value...] ...   env FILE=<plane file> BIN=<game> WORK=<folder>
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(HERE)); S=os.environ.get('WORK','/tmp/preview_a320'); os.makedirs(S,exist_ok=True)
import sys,os,subprocess,math,tempfile,shutil,time
from PIL import Image
V={'gnd':(9.5,-2.6,6.5, 2,-2.6,.6,30,'r'),'gndn':(4.5,-3.0,-15, 0,-3.0,-11.6,26,'f'),'bay':(3.4,-4.6,-.6, 3.0,-.7,.5,40,'f'),'roots':(9,-.6,-9.5, 1.9,-.6,-3,34,'s'),'under':(.4,-13,-7.5, 0,-1,.2,48,'f'),'sidef':(13,.9,-8.5, 1.9,.2,-8.5,38,'s'),'exits':(8,2.2,-3.5, 1.9,.7,-2,34,'s'),'intake':(7.6,-1.1,-8.6, 5.75,-1.74,-5.0,36,'f'),'nozzle':(8.3,-1.2,2.6, 5.75,-1.75,-2.2,34,'r'),'nozin':(3.2,-1.2,2.6, 5.75,-1.75,-2.2,34,'r'),'side':(30,1.5,0, 0,.6,1,68,'s'),'wing':(6.5,3.2,6, 9,-.6,0,55,'t'),'gear':(8,-2.6,-3.4, 3.4,-2.2,1.2,40,'f'),'glass':(3.6,2.4,-20, .3,1.0,-14,40,'f'),'belly':(9,-6.5,-9, 1,-1,1,55,'f'),
'fan':(6.5,-1.4,-8.2, 5.75,-1.74,-5,26,'f'),'mg':(6.5,-3.0,-1.6, 3.6,-2.6,1.6,34,'f'),'hub':(6.1,-2.9,.2, 4.4,-3.05,.95,30,'s'),'ngd':(-1.3,-3.3,-14.6, .3,-1.75,-13.1,40,'f'),'back':(3.5,5.2,-9, 0,2.3,0,48,'f'),'keel':(3.2,-4.6,-9.5, 0,-1.9,-5.5,46,'f'),'keelr':(3.0,-4.2,12, 0,-1.7,6,46,'r'),'finr':(5,6.5,24.5, 0,6.2,19,34,'r'),'pcs':(-30,16,-34, 0,0,3,62,'f'),'pcsr':(30,-6,36, 0,0,1,62,'r'),'pcst':(34,22,30, 0,0,2,60,'r'),'wip':(1.5,1.9,-18.4, .3,1.0,-14.9,30,'f'),'mgr':(.4,-3.2,6, 3.4,-2.4,1.6,40,'r'),'mgu':(.6,-3.1,4.2, 3.4,-1.4,1.0,46,'r'),'ng':(2.6,-2.6,-14.4, 0,-2.6,-11.3,34,'f'),'ngr':(-1.8,-2.9,-8.2, 0,-2.4,-11.6,40,'r'),'well':(1,-4.3,6.5, 1.6,-1,1.2,46,'r'),'wins':(8,1.2,-6, 1.9,.6,-6,36,'s'),'winl':(4.6,.75,-6.5, 1.9,.55,-6.5,34,'t'),'pit':(-4.5,1.6,-19, -.6,1.0,-15,34,'f'),
'photo':(3.6,3.9,-13.6, .9,1.05,-14.35,34,'s'),'cockr':(6.5,1.5,-15.5, .8,1.0,-14.2,26,'s'),'nose':(.4,1.3,-24, 0,.6,-14,24,'f'),'noseq':(5,1.2,-21.5, .2,.4,-14.5,38,'f'),
'q_fl':(-24,6.5,-30, 0,0,1.5,46,'f'),'q_r':(40,1.5,1.5, 0,.8,1.5,52,'s'),'q_rr':(21,6.5,31, 0,.4,1.5,46,'r'),'q_top':(.6,42,1.6, 0,0,1.5,50,'f'),'q_bot':(.6,-42,1.6, 0,0,1.5,50,'f'),'q_front':(.3,0,-34, 0,0,1.5,50,'f'),
'tail':(6.3,5,24, 0,2.6,16.6,48,'r'),'apu':(1.8,1.9,23.4, 0,1.7,20.6,30,'r'),'tip':(19.6,1.2,9.5, 17.2,1.2,5.0,40,'r'),'root':(8,3.2,-7, 1.4,-.4,1.5,46,'f'),'rootb':(8,-4.2,-7, 1.4,-1,1.5,46,'f'),'rootr':(6,1.6,9, 2,-.5,3,46,'r')}
out,sel=sys.argv[1],sys.argv[2:]; O=S+'/'+out; os.makedirs(O,exist_ok=True); F=os.path.abspath(os.environ.get('FILE',W+'/flugzeuge/a320.flugzeug')); B=os.environ.get('BIN',W+'/build/linux/flugsimulator'); assert os.path.exists(F); L=[]
for s in sel:
  h,*kv=s.split(','); n,_,l=h.partition(':'); l=l or 'day'; name,_,tag=n.partition('~'); c=V[name]
  t,az={'day':(12.2,170),'low':(19.4,284),'dusk':(20.3,284),'night':(22.5,284)}[l]; sd=c[7]; off={'f':-35,'r':-145,'s':-80,'t':0}[sd]
  if sd=='t': off=-math.degrees(math.atan2(c[3]-c[0],-(c[5]-c[2])))
  if c[0]<0 and c[7]!='t': off=-off
  a=dict(jet=1,wx='heiter',hour=t,achdg=round((az+off)%360,1),ac=30,agl=160,n=2,q=1,w=960,h=640,fov=c[6],gear=1,plane=F); a.update(zip(('cx','cy','cz','tx','ty','tz'),c)); a.update(x.split('=') for x in kv)
  L.append((f'{O}/{n}_{l}.bmp',' '.join(f'{k}={v}' for k,v in a.items())))
lf=f'{S}/list_{os.getpid()}.txt'; open(lf,'w').write('\n'.join(a+' '+b for a,b in L)+'\n'); T=tempfile.mkdtemp(); t0=time.time()
r=subprocess.run(['timeout','3000','xvfb-run','-a',B,'--shot',S+'/x.bmp','list='+lf],capture_output=True,text=True,cwd=W,env=dict(os.environ,HOME=T,XDG_CONFIG_HOME=T,MESA_SHADER_CACHE_DIR=S+'/cache')); shutil.rmtree(T); os.remove(lf)
for x in (r.stdout+r.stderr).split('\n'):
  if any(k in x for k in ('rror','ehl','Zeile','unbek')): print(x[:300])
for b,_ in L:
  if os.path.exists(b): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b)
  else: print('MISSING',b,r.stdout[-300:],r.stderr[-300:])
print(round(time.time()-t0),'s')
