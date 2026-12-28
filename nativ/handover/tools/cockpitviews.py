#!/usr/bin/env python3
# cp.py <outdir> plane:name:key=value+key=value ... ; every --fly picture of one call in one process
import sys,os,subprocess,tempfile,shutil
from PIL import Image
S='/tmp/flugsim-work'; W='/home/user/flugsimulator/nativ'
N=dict(c172=0,a320=1,b748=2,bu131=3,me262=4,ef2000=5,concorde=6)
V={'fwd':'','left':'lx=1.25 ly=-.15','right':'lx=-1.25 ly=-.15','up':'ly=1.0 lx=-.25','down':'ly=-.95','behind':'lx=2.6 ly=-.2','dl':'lx=.9 ly=-.8','dr':'lx=-.9 ly=-.8','upl':'lx=.8 ly=.5','upr':'lx=-.8 ly=.5','bk':'lx=3.1 ly=-.1','ovh':'ly=1.3'}
O=os.path.abspath(sys.argv[1]); os.makedirs(O,exist_ok=True); L=[]
for s in sys.argv[2:]:
  p,v,*r=s.split(':'); n=f'{p}_{v}'; b=v.split('~')[0]
  d=dict(type=N[p],scen=2,cam=0,wx=0,wind=0,turb=0,secs=.01,w=960,h=540,hour=12.5)
  for kv in V.get(b,'').split()+(r[0].split('+') if r else []): k,_,x=kv.partition('='); d[k]=x
  L.append((f'{O}/{n}.bmp',' '.join(f'{k}={x}' for k,x in d.items())))
f=f'{S}/review/list_{os.getpid()}.txt'; open(f,'w').write('\n'.join(a+' '+b for a,b in L)+'\n')
T=tempfile.mkdtemp(); e=dict(os.environ,HOME=T,XDG_CONFIG_HOME=T,MESA_SHADER_CACHE_DIR=S+'/review/cache')
r=subprocess.run([S+'/slot.sh','xvfb-run','-a',W+'/build/linux/flugsimulator','--fly','x.bmp','list='+f],capture_output=True,text=True,cwd=W,env=e); print(r.stdout[-2500:],r.stderr[-600:]); shutil.rmtree(T)
open(S+'/review/repro.txt','a').write('\n'.join(a+' '+b for a,b in L)+'\n')
for b,_ in L:
  if os.path.exists(b): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b)
  else: print('MISSING',b)
