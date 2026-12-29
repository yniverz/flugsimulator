#!/usr/bin/env python3
# Picture of the flight deck in seconds, without light and lettering: quick.py PLANE_FILE OUT.png view ...   view: fwd left right up down behind dl dr upl upr ped aft or lx/ly/angle[/x/y/z]. The mesh stays in WORK/pvtmp/a320.obj for see.py, inhull.py and handover/tools/rays.cpp
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(HERE)); S=os.environ.get('WORK','/tmp/preview_a320'); os.makedirs(S,exist_ok=True)
import math,subprocess
os.environ['PREVIEW_TMP']=S+'/pvtmp'; sys.path.insert(0,W+'/tools/preview_b748'); import preview as P
import shutil
P.hinges=lambda p:{}; P.build(); r=open(W+'/tools/preview_b748/raster.cpp').read(); a='{86,{.04,.04,.04}}'; assert a in r
if not os.path.exists(S+'/pvtmp/deck'):
  open(S+'/pvtmp/deck.cpp','w').write(r.replace(a,a+',{53,{.55,.6,.65}},{54,{.06,.07,.1}},{55,{.45,.55,.7}},{56,{.08,.1,.3}},{57,{.12,.14,.19}},{58,{.04,.05,.1}},{40,{.22,.3,.38}},{42,{.28,.36,.44}},{45,{.8,.8,.78}},{46,{.3,.38,.44}},{44,{.13,.13,.13}},{52,{.2,.18,.17}},{18,{.8,.05,.05}},{19,{.33,.33,.33}},{22,{.02,.1,.05}},{61,{.5,.7,.9}}')); subprocess.check_call(['clang++','-O3','-o',S+'/pvtmp/deck',S+'/pvtmp/deck.cpp'])
shutil.copy(S+'/pvtmp/deck',S+'/pvtmp/raster')
f=os.path.abspath(sys.argv[1]); V={'fwd':(0,-.1,64),'left':(1.25,-.15,64),'right':(-1.25,-.15,64),'up':(.25,1.0,64),'down':(0,-.95,64),'behind':(2.6,-.2,64),'dl':(.9,-.8,64),'dr':(-.9,-.8,64),'upl':(.8,.5,64),'upr':(-.8,.5,64),'ped':(-.75,-.75,64),'aft':(-2.6,-.2,64)}
e=[float(x) for x in next(l for l in open(f,encoding='utf8') if l.startswith('eye ')).split()[1:4]]; vs={}
o=P.mesh(f); cp=[l[2:].strip() for l in open(o) if l[0]=='o']; out=set(x for x in cp if x in ('body',) )
for a in sys.argv[3:]:
  if a in V: lx,ly,fv=V[a]; q=e
  else: b=[float(x) for x in a.split('/')]; lx,ly,fv=b[:3]; q=b[3:6] if len(b)>3 else e
  n='v%d'%len(vs); d=(-math.sin(lx)*math.cos(ly),math.sin(ly),-math.cos(lx)*math.cos(ly)); vs[n]=(*q,*(q[i]+d[i] for i in range(3)),fv)
t=open(f,encoding='utf8').read(); ck=t[t.index('[cockpit]'):]; names={l.split()[1] for l in ck.split('\n') if l.startswith('mesh ')}; hide=['-'+n for n in cp if n not in names]
if '-hull' not in os.environ.get('PV',''): vs={k:(*v,*hide) for k,v in vs.items()}
P.shoot(f,S+'/pvtmp/o',vs,{},900,600); from PIL import Image
c=1 if len(vs)==1 else 2; s=Image.new('RGB',(900*c,600*-(-len(vs)//c)))
for i,n in enumerate(vs): s.paste(Image.open(f'{S}/pvtmp/o/{n}.png'),(i%c*900,i//c*600))
s.save(sys.argv[2])
