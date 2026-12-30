#!/usr/bin/env python3
# Quick pictures of a plane without the game (seconds instead of minutes): builds the shape with the sources of the game, puts the moving parts where [move] says, and draws it with a small rasteriser.
# python3 tools/preview_b748/preview.py flugzeuge/b748.flugzeug OUT_DIR SET   SET: engine gear retract flaps details reverse (views at the end of this file)
# Colours are only guides to the material numbers; light, paint and windows must be judged in the game (shots.py). Needs numpy, Pillow, clang++, freetype, fontconfig, and one finished build of the game (build/gen/planes_gen.h).
import re,sys,os,subprocess,math,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); N=os.path.dirname(os.path.dirname(HERE)); TMP=os.environ.get('PREVIEW_TMP','/tmp/preview_b748')
def build():
    os.makedirs(TMP,exist_ok=True); r,m=TMP+'/raster',TMP+'/meshinfo'
    if not os.path.exists(r) or os.path.getmtime(r)<os.path.getmtime(HERE+'/raster.cpp'): subprocess.check_call(['clang++','-O2','-o',r,HERE+'/raster.cpp'])
    src=[HERE+'/meshinfo.cpp',HERE+'/meshinfo_stub.cpp']+[N+'/core/%s.cpp'%f for f in 'world physics flex plane models math unpack cockpits meshbuilder atmo program canvas plate gauges flightplan fms routemap panel172 glass320 glass747 glassef'.split()]
    if not os.path.exists(m) or any(os.path.getmtime(f)>os.path.getmtime(m) for f in src): subprocess.check_call('clang++ -std=c++20 -O1 -fno-rtti -ffunction-sections -fdata-sections -w -I%s/core $(pkg-config --cflags freetype2 fontconfig) %s -fuse-ld=lld -Wl,--gc-sections -lfreetype -lfontconfig -o %s'%(N,' '.join(src),m),shell=True)
def mesh(p):
    o=TMP+'/'+os.path.basename(p)[:-9]+'.obj'
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(p): r=subprocess.run([TMP+'/meshinfo',p,'-obj',o],capture_output=True,text=True); print(r.stdout[-300:],r.stderr[-300:]); assert 'ERROR' not in r.stdout+r.stderr
    return o
def rot(p,a,w): a=np.array(a,float);a/=np.linalg.norm(a);c,s=math.cos(w),math.sin(w);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);R=np.eye(3)*c+s*K+(1-c)*np.outer(a,a);M=np.eye(4);M[:3,:3]=R;M[:3,3]=np.array(p)-R@np.array(p);return M
def hinges(path):
    sys.path.insert(0,N+'/tools'); from outside_kit import Wing
    L=open(path,encoding='utf8').read().split('\n'); W={n:Wing(path,n) for n in 'WT'}; W['F']=None; H={}; F=[[float(x) for x in l.split()] for l in L[next(i for i,l in enumerate(L) if l.startswith('fin F'))+1:][:2]]
    def at(sf,x,c):
        if sf=='F': t=(x-F[0][0])/(F[1][0]-F[0][0]); return np.array((0,x,F[0][2]+(F[1][2]-F[0][2])*t+c*(F[0][3]+(F[1][3]-F[0][3])*t)))
        a=W[sf].at(abs(x)); return np.array((x,a[0],a[1]+a[2]*c))
    for l in L:
        w=l.split()
        if w and w[0]=='hinge':
            for sg,n in((-1,'L'),(1,'R')):
                sf=w[2]; g=1 if sf=='F' else sg; a,b=at(sf,float(w[3])*g,float(w[5])),at(sf,float(w[4])*g,float(w[5])); d=(b-a)/np.linalg.norm(b-a); H[w[1].replace('%',n)]=(a,d if sg>0 or sf=='F' else -d)
    return H
def poses(path,ch):
    # reads the [move] section for the outside parts; H (hinges) only for those given in HG
    L=open(path,encoding='utf8').read().split('\n'); i=L.index('[move]') if '[move]' in L else next(k for k,l in enumerate(L) if l.startswith('[move]')); cur={}; out={}; both=False; body=[]
    for l in L[i+1:]:
        l=l.split('# ')[0].strip()
        if l.startswith('['): break
        if l: body.append(l)
    ex=[];j=0
    while j<len(body):
        if body[j]=='both':
            e=body.index('end',j)
            for sg,nm in((-1,'L'),(1,'R')): ex+=[(sg,q.replace('%',nm)) for q in body[j+1:e]]
            j=e+1
        else: ex.append((1,body[j]));j+=1
    HG=hinges(path)
    def val(c):
        if c in ch: return ch[c]
        if c in cur: xs=cur[c][1]; return float(np.interp(val(cur[c][0]),xs[::2],xs[1::2]))
        return {'one':1.,'airbody':ch.get('air',0.)}.get(c,0.)
    for sg,l in ex:
        w=l.split()
        if w[0]=='curve': cur[w[1]]=(w[2],[float(x) for x in w[3:]]); continue
        n=w[1]; k=2; M=np.eye(4); vis=True
        while k<len(w):
            t=w[k]
            if t in '?!' : v=val(w[k+1]); vis&= v>float(w[k+2]) if t=='?' else v<float(w[k+2]); k+=3; continue
            def f(x): return float(x[:-1])*math.pi/180 if x.endswith('d') else float(x)
            if t in 'TR':
                m=3 if t=='T' else 6; a=[float(x) for x in w[k+1:k+1+m]]; a[0]*=sg; c=w[k+1+m]; q=1.; k+=m+2
                if k<len(w) and re.match(r'^-?[\d.]+d?$',w[k]): q=f(w[k]); k+=1
                v=val(c)*q
                if t=='T': mm=np.eye(4); mm[:3,3]=np.array(a)*v; M=M@mm
                else: M=M@rot(a[:3],np.array(a[3:])*(np.array([1,-1,-1]) if sg<0 else 1),v)
            elif t=='H':
                nm=w[k+1]; c=w[k+2]; q=1.; k+=3
                if k<len(w) and re.match(r'^-?[\d.]+d?$',w[k]): q=f(w[k]); k+=1
                if nm in HG: M=M@rot(*HG[nm],val(c)*q)
            else: k+=1
        out[n]=(M,vis)
    return out
def shoot(p,out,views,ch=None,w=960,h=640,label=True):
    o=mesh(p); os.makedirs(out,exist_ok=True); J=[]; hide=[]
    if p.endswith('.flugzeug'):
        for n,(M,v) in poses(p,ch or {}).items():
            if not v: hide.append('-'+n)
            if not np.allclose(M,np.eye(4)): J.append('P '+n+' '+' '.join('%.6f'%x for x in list(M[:3,:3].ravel())+list(M[:3,3])))
    fs=[]
    for n,v in views.items():
        f='%s/%s.ppm'%(out,n); fs.append(f); ex=[x for x in v if isinstance(x,str)]; q=[x for x in v if not isinstance(x,str)]
        J.append('%s %d %d %g '%(f,w,h,q[6])+' '.join('%g'%x for x in q[:6])+' '+' '.join(ex+([] if any(x[0]=='+' for x in ex) else hide)))
    subprocess.run([TMP+'/raster',o],input='\n'.join(J)+'\n',text=True,stderr=subprocess.DEVNULL)
    for f in fs: Image.open(f).save(f[:-3]+'png'); os.remove(f)
def sheet(out,names,cols=2,name='s',w=960,h=640):
    s=Image.new('RGB',(w*cols,h*-(-len(names)//cols)))
    for i,k in enumerate(names): s.paste(Image.open(out+'/'+k+'.png').resize((w,h)),(i%cols*w,i//cols*h))
    s.save(out+'/'+name+'.png')

def sm(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
SETS={'engine':({'left':(-39.4,-2.57,24.886,-25.662,-1.781,10.373,17.6,'@-.028'),'nozzle':(16.5,-1.6,4.5,11.93,-2.0,-3.2,34),'fan':(12.6,-2.2,-13,11.93,-2.42,-8,30),'side':(26,-1.5,-2,11.93,-1.6,-2,40)},dict(stay=1.)),
 'gear':({'right':(9.406,-3.759,3.56,-8.78,-3.58,-4.77,54.7,'@.012'),'front':(4,-3.6,-11,3.8,-3.4,0,36),'body':(4.6,-3.6,-3.2,1.6,-3.6,3.2,46),'rear':(9,-3.8,9,3.8,-3.2,1.6,40),'nose':(2.6,-3.6,-33,0,-3.5,-27.8,40),'under':(1.5,-9,5,2.5,-2,1.2,50)},dict(stay=1.)),
 'flaps':({'spoiler':(24,8,24,14,-.6,4,40),'below':(17,-5,19,8,-1,2,42),'side':(30,-1,16,9,-1,2,34),'top':(12,7,16,8,-1,2,46)},dict(stay=1.,flapdeg=30.,flap=math.radians(30),flapstep=6,ground=1.)),
 'details':({'root':(9,-.5,-19,4.2,-1.2,-9.8,30),'inlets':(4,-4.6,-20,1.2,-2.6,-11.8,30),'dome':(14,8,-6,0,4,6,40)},dict(stay=1.)),
 'reverse':({'rear':(16.5,-1.6,3,11.93,-2.2,-5,30),'cascades':(15.5,-1.8,-3.2,12.6,-2.4,-6,34)},dict(stay=1.,rev=1.))}
if __name__=='__main__':
    p,out,sel=sys.argv[1:4]; build()
    if sel=='retract':
        V={'f':(9,-6.5,-9,3,-2,1.5,42),'u':(2,-13,5,2.2,-2,1.5,48),'n':(4,-5,-38,0,-2,-28.5,36),'t':(9,7,10,4,-1,1,42)}; Q=(.1,.35,.5,.65,.78,.9)
        for i,q in enumerate(Q): w=sm(.2,.8,q); shoot(p,out,{k+str(i):v for k,v in V.items()},dict(air=5.,swing=w,stay=1-w,doors=sm(0,.18,q)*(1-sm(.82,1,q))),640,430)
        sheet(out,[k+str(i) for i in range(len(Q)) for k in V],4,'sheet',480,322)
    else: V,ch=SETS[sel]; shoot(p,out,V,ch); sheet(out,list(V),2,'sheet')
