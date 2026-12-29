#!/usr/bin/env python3
# Pictures from the pilot's seat: deck.py OUT_DIR view[~tag][:key=value,...] ...   env FILE BIN WORK, EYE="x y z" puts the head where a photographer stood
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(HERE)); S=os.environ.get('WORK','/tmp/preview_a320'); os.makedirs(S,exist_ok=True)
import sys,os,subprocess,tempfile,shutil,time
from PIL import Image
V={'fwd':'ly=-.1','fwdw':'ly=-.1 zoom=-.6','left':'lx=1.25 ly=-.15','right':'lx=-1.25 ly=-.15','up':'ly=1.0 lx=-.25','down':'ly=-.95','behind':'lx=2.6 ly=-.2','dl':'lx=.9 ly=-.8','dr':'lx=-.9 ly=-.8','upl':'lx=.8 ly=.5','upr':'lx=-.8 ly=.5','ped':'lx=-.75 ly=-.75','board':'lx=-.25 ly=-.30','aft':'lx=-2.6 ly=-.2','stick':'lx=1.3 ly=-.75 zoom=.2','spk':'lx=.65 ly=-.35 zoom=.4','feet':'ly=-.75 zoom=.1'}
F=os.path.abspath(os.environ.get('FILE',W+'/flugzeuge/a320.flugzeug')); assert os.path.exists(F),F
O=f'{S}/{sys.argv[1]}'; os.makedirs(O,exist_ok=True); B=os.environ.get('BIN',W+'/build/linux/flugsimulator'); T=tempfile.mkdtemp(); t=time.time(); fl=F
if 'EYE' in os.environ: fl=T+'/p.flugzeug'; open(fl,'w',encoding='utf8').write('\n'.join('eye '+os.environ['EYE'] if l.startswith('eye ') else l for l in open(F,encoding='utf8').read().split('\n')))
for s in sys.argv[2:]:
  n,_,r=s.partition(':'); d=dict(type=1,scen=2,cam=0,wx=0,wind=0,turb=0,secs=.01,w=960,h=600,hour=12.5,plane=fl)
  for kv in V.get(n.split('~')[0],'').split()+[x for x in r.split(',') if x]: k,_,x=kv.partition('='); d[k]=x.replace('+',',')
  b=f'{O}/{n}.bmp'; r=subprocess.run(['timeout','900','xvfb-run','-a',B,'--fly',b]+[f'{k}={x}' for k,x in d.items()],capture_output=True,text=True,cwd=W,env=dict(os.environ,HOME=T,XDG_CONFIG_HOME=T,MESA_SHADER_CACHE_DIR=S+'/cache')) 
  for l in (r.stdout+r.stderr).split('\n'):
    if any(k in l for k in ('rror','ehl','Zeile')): print(l[:300])
  if os.path.exists(b): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b)
  else: print('MISSING',b,r.stdout[-300:],r.stderr[-300:])
shutil.rmtree(T); print(round(time.time()-t),'s')
