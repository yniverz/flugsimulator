#!/usr/bin/env python3
# freecam.py g|p <outdir or -> plane:view,view:light,light ... [key=value] [FILE=x BIN=x]   g: the game, p: quick preview (needs a viewer of its own, not kept)
# WORK=<folder> for lists and the shader cache (default /tmp/flugsim-work). BIN= another build; the plane files are those of this working copy unless FILE= names one
import sys,os,subprocess,math
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('WORK','/tmp/flugsim-work'); W=os.path.abspath(H+'/../..'); os.makedirs(D,exist_ok=True)
N=dict(c172=0,a320=1,b748=2,bu131=3,me262=4,ef2000=5,concorde=6)
src=open(H+'/views.py').read(); ns={}; exec(src[src.index('V={'):src.index('def args')],ns); V=ns['V']
X={'me262':{'fan':(2.45,-.45,-3.4, 2.05,-.62,-1.9,26,'f'),'noz2':(2.65,-.35,3.2, 2.05,-.62,1.6,28,'r'),'eng':(4.6,-.9,-2.6, 2.05,-.6,-.2,40,'f'),'mg':(2.6,-1.15,-1.3, 1.0,-1.05,.42,34,'f'),'mgr':(-.3,-1.2,2.4, 1.0,-1.0,.42,40,'r'),'ng':(1.1,-1.0,-4.9, 0,-1.05,-3.4,34,'f'),'ngr':(-.9,-1.35,-2.0, 0,-.95,-3.4,40,'r'),'well':(1.4,-2.4,2.0, .4,-.6,.3,46,'r'),'cock':(1.5,1.5,-1.5, 0,.5,-.4,34,'f'),'cock2':(-1.3,1.45,.9, 0,.5,-.4,36,'r'),'full':(7,1.6,-8.5, 0,-.1,0,46,'f'),'fullr':(7,1.4,8.5, 0,-.1,.3,46,'r')},
'ef2000':{'mouth':(.7,-.95,-7.0, .3,-.8,-4.2,32,'f'),'duct':(.5,-.85,-5.9, .45,-.8,-3.6,44,'f'),'noz2':(.9,.1,7.6, .465,-.115,5.8,34,'r'),'nozside':(2.6,.3,7.2, .4,0,5.6,36,'r'),'mg':(3.4,-1.35,-1.3, 1.5,-1.15,.85,34,'f'),'mgr':(.2,-1.4,3.2, 1.4,-1.1,.85,40,'r'),'ng':(1.4,-1.5,-6.2, 0,-1.35,-4.3,34,'f'),'ngr':(-1.2,-1.7,-2.4, 0,-1.3,-4.2,40,'r'),'well':(2.0,-3.4,3.6, .9,-.8,.6,46,'r'),'msl':(6.2,-.9,-.4, 4.5,-.55,2.6,38,'f'),'belly':(3,-3.6,-4.5, 0,-.8,-.5,60,'f'),'can':(3.4,1.3,-7.4, 1.0,.2,-5,36,'f'),'full':(9,2.4,-13, 0,0,-1,46,'f'),'fullr':(8,2.2,13, 0,0,1,46,'r')},
'concorde':{'mouth':(6.6,-2.0,-2.6, 5.5,-2.2,4,32,'f'),'duct':(4.9,-2.1,.6, 4.6,-2.2,5,50,'f'),'noz2':(5.2,-1.2,17.8, 4.7,-1.6,13.6,34,'r'),'nozside':(10.5,-1.0,16.5, 5.5,-1.6,13,36,'r'),'mg':(8,-3.6,-1.6, 3.9,-3.4,3.1,38,'f'),'mgr':(.6,-3.8,9, 3.6,-3.2,3.1,42,'r'),'ng':(3,-3.6,-20.5, 0,-3.3,-15.1,34,'f'),'ngr':(-2.6,-4.0,-10, 0,-3.2,-15.4,40,'r'),'well':(4,-7.4,9, 2,-1.4,2.6,46,'r'),'tail':(3,-1.6,22.5, 0,-.4,19,40,'r'),'under':(12,-7,-6, 4,-1,4,60,'f'),'nose':(4,.4,-36.5, 0,-.2,-29.5,38,'f'),'full':(26,5,-44, 0,0,-4,50,'f'),'fullr':(24,5,38, 0,0,4,46,'r')},
'bu131':{}}
for q in X: V[q].update(X[q])
G=dict(c172=(5.5,-2.2,5.8,1.0,2.4),a320=(17.2,-17,20,-.6,6),b748=(33,-35,40,.4,10),bu131=(3.7,-2.2,4.4,.6,1.4),me262=(6.3,-5,5.5,-.2,1.8),ef2000=(5.4,-9,6.5,-.2,3.2),concorde=(12.7,-32,28,-1,5)) # half span, nose, tail end, wing height, fin top
for p,(b,n,t,wy,f) in G.items():
  m=(n+t)/2; R=(t-n)*.62+b*.35
  V[p].update({'q_fl':(-R*.75,R*.2,m-R*.95, 0,0,m,46,'f'),'q_l':(-R*1.25,R*.05,m, 0,0,m,48,'s'),'q_r':(R*1.25,R*.05,m, 0,0,m,48,'s'),'q_rr':(R*.7,R*.22,m+R*.95, 0,0,m,46,'r'),'q_top':(.6,R*1.35,m+.1, 0,0,m,50,'f'),'q_bot':(.6,-R*1.35,m+.1, 0,0,m,50,'f'),'q_front':(.3,0,n-R*.7, 0,0,m,46,'f'),
   'z_tail':((t-n)*.17,f*.9,t+(t-n)*.12, 0,f*.4,t-(t-n)*.08,42,'r'),'z_tip':(b*1.12,wy+b*.10,(n+t)/2+b*.32, b*.94,wy,m+.02*b,40,'r'),'z_root':(b*.42,wy+b*.16,m-b*.42, b*.08,wy,m,46,'f'),'z_rootb':(b*.42,wy-b*.2,m-b*.42, b*.08,wy,m,46,'f')})
V['c172'].update({'strut':(2.6,-.1,-1.3, .75,-.1,.15,34,'f'),'strutr':(2.4,.0,1.9, .8,.0,.2,34,'r'),'ng':(1.1,-.75,-2.9, 0,-.75,-1.2,36,'f'),'mg':(2.4,-.9,-.9, 1.2,-.95,.4,34,'f'),'mgr':(.2,-1.0,2.2, 1.1,-.9,.4,40,'r')})
V['bu131'].update({'mg':(2.0,-.95,-1.9, .8,-.9,-.5,34,'f'),'ng':(-1.4,-1.0,-2.2, 0,-.6,-.8,40,'f'),'cock':(1.6,1.6,-.4, 0,.5,1.0,40,'f'),'rig':(3.0,.5,-2.4, 1.6,.4,0,44,'f')})
V['a320'].update({'fan':(6.5,-1.4,-8.2, 5.75,-1.74,-5,26,'f'),'mg':(6.5,-3.0,-1.6, 3.6,-2.6,1.6,34,'f'),'mgr':(.4,-3.2,6, 3.4,-2.4,1.6,40,'r'),'ng':(2.6,-2.6,-14.4, 0,-2.6,-11.3,34,'f'),'well':(1,-4.3,6.5, 1.6,-1,1.2,46,'r'),'wins':(8,1.2,-6, 1.9,.6,-6,36,'s','gear=0'),'winl':(4.6,.75,-6.5, 1.9,.55,-6.5,34,'t','gear=0'),'pit':(-4.5,1.6,-19, -.6,1.0,-15,34,'f')})
V['b748'].update({'fan':(12.8,-2.0,-12, 11.93,-2.45,-8,28,'f'),'mg':(10,-5.2,-3, 5,-4.2,2,38,'f'),'mgr':(.5,-5.6,9, 4,-3.8,2,44,'r'),'ng':(5,-4.8,-31, 0,-4.6,-25.5,36,'f'),'well':(2,-8,9, 2.5,-2,1.5,46,'r'),'wins':(12,1.6,-6, 3,1.0,-6,36,'s','gear=0'),'winl':(6.5,1.2,-10, 3.2,.9,-10,34,'t','gear=0'),'pit':(-7,5.0,-38, -.9,3.6,-31,34,'f')})
V['concorde'].update({'wins':(6,1.2,-9, 1.4,.4,-9,36,'s','gear=0'),'winl':(3.6,.7,-9, 1.4,.4,-9,34,'t','gear=0'),'pit':(-4,2.6,-32, 0,.8,-26,36,'f')})
def args(p,v,l,f):
  q=V[p][v]; c=q[:6]; sd=q[7]; L={'day':(12.2,170),'low':(19.4,284),'night':(22.5,284)}[l]; off={'f':-35,'r':-145,'s':-80,'t':0}[sd]
  if sd=='t': off=-math.degrees(math.atan2(c[3]-c[0],-(c[5]-c[2])))
  a=dict(jet=N[p],wx='heiter',hour=L[0],achdg=round((L[1]+off)%360,1),ac=30,agl=160,n=2,q=1,w=900,h=600,fov=q[6],gear=1,plane=f or f'{W}/flugzeuge/{p}.flugzeug')
  a.update(dict(x.split('=') for x in os.environ.get('SUN','').split()));a.update(zip(('cx','cy','cz','tx','ty','tz'),c)); return a,q[8:]
mode,out=sys.argv[1:3]; sel=[x for x in sys.argv[3:] if '=' not in x]; ex=[x for x in sys.argv[3:] if '=' in x]; F=''; B=W+'/build/linux/flugsimulator'; G='1'
for x in list(ex):
  if x[:5]=='FILE=': F=x[5:]; ex.remove(x)
  elif x[:4]=='BIN=': B=x[4:]; ex.remove(x)
  elif x[:5]=='GEAR=': G=x[5:]; ex.remove(x)
  elif x.split('=')[0] in('REV','FLAP','STEER'): os.environ[x.split('=')[0]]=x.split('=')[1]; ex.remove(x)
os.environ['MESA_SHADER_CACHE_DIR']=D+'/cache'
def cam(p,v):
  if v[0]=='@': n='c'+str(abs(hash(v))%9999); V[p][n]=tuple(float(x) for x in v[1:].split('/'))+('f',); return n
  return v
if mode=='g':
  out=os.path.abspath(out); os.makedirs(out,exist_ok=True); L=[]
  for s in sel:
    p,v,l=(s.split(':')+['day'])[:3]
    for v1 in v.split(','):
      v1=cam(p,v1)
      for l1 in l.split(','): a,e=args(p,v1,l1,F); L.append((f'{out}/{p}_{v1}_{l1}.bmp',' '.join([f'{k}={w}' for k,w in a.items()]+list(e)+ex)))
  f=f'{D}/list_{os.getpid()}.txt'; open(f,'w').write('\n'.join(a+' '+b for a,b in L)+'\n')
  r=subprocess.run([H+'/slot.sh','xvfb-run','-a',B,'--shot','x.bmp','list='+f],capture_output=True,text=True,cwd=W); print(r.stdout[-1500:],r.stderr[-800:]); os.remove(f)
  for b,_ in L:
    if os.path.exists(b): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b); print(b[:-3]+'png')
else:
  for s in sel:
    p,v=s.split(':')[:2]; A=[D+'/prevbin',F or f'{W}/flugzeuge/{p}.flugzeug',G]; L=[]
    for v1 in v.split(','): n=cam(p,v1); c=V[p][n][:7]; o=f'{D}/prev/{p}_{n}.ppm'; L.append(o); A+=[o,str(c[6])]+[str(x) for x in c[:6]]
    r=subprocess.run(A,capture_output=True,text=True); print(r.stdout,r.stderr); im=[Image.open(o) for o in L]; c=min(len(im),2 if len(im)<5 else 3); s=Image.new('RGB',(900*c,600*-(-len(im)//c)))
    for i,x in enumerate(im): s.paste(x,(i%c*900,i//c*600))
    if s.width>1900: s=s.resize((1900,s.height*1900//s.width),Image.LANCZOS)
    s.save(D+f'/prev/{p}.png')
