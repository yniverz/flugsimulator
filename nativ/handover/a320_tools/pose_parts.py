# matrices of the parts from [move] of a plane file for given channel values
import re,math,sys,numpy as np
sys.path.insert(0,'.')
def smooth(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def T(v): M=np.eye(4); M[:3,3]=v; return M
def R(p,a,w): a=np.array(a,float); a/=np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); r=np.eye(3)+math.sin(w)*K+(1-math.cos(w))*K@K; M=np.eye(4); M[:3,:3]=r; p=np.array(p,float); M[:3,3]=p-r@p; return M
def parts(fn,gear=1,comp=(0,0,0),flap=0,rev=0,steer=0,hinges=None,stat=None):
  p=1-gear; ch=dict(one=1,swing=smooth(.2,.8,p),doors=smooth(0,.18,p)*(1-smooth(.82,1,p)),flap=math.radians(flap),flapdeg=flap,rev=rev,steer=steer,comp0=comp[0],comp1=comp[1],comp2=comp[2],compL=comp[1],compR=comp[2]); ch['stay']=1-ch['swing']
  L=open(fn,encoding='utf8').read().split('\n'); L=L[L.index('[move]'):L.index('[cockpit]')]; out=''; both=False; cur={}
  H=hinges or {}
  def val(c,sd): c=c.replace('%','LR'[sd>0]); 
  for l in L:
    l=l.split('#')[0] if l.startswith('#') else l; q=l.split()
    if not q: continue
    if q[0]=='both': both=True; continue
    if q[0]=='end': both=False; continue
    if q[0]=='curve': v=[float(x) for x in q[3:]]; ch[q[1]]=float(np.interp(ch.get(q[2],0),v[::2],v[1::2])); continue
    if q[0]!='move': continue
    for sd in ((-1,1) if both else (0,)):
      m=sd or 1; n=lambda s:s.replace('%','LR'[sd>0]); M=np.eye(4); i=2; show=True; f=lambda k:float(q[k]); c=lambda k:ch.get(n(q[k]),0.)
      def fac(k):
        if k<len(q) and re.match(r'^[-+.\d]',q[k]): return float(q[k].rstrip('d'))*(math.pi/180 if q[k][-1]=='d' else 1),k+1
        return 1.,k
      while i<len(q):
        o=q[i]
        if o in '?!': x=c(i+1); lim,i=fac(i+2); show&= x>lim if o=='?' else x<lim
        elif o=='T': v=np.array([f(i+1)*m,f(i+2),f(i+3)]); x=c(i+4); k,i=fac(i+5); M=M@T(v*x*k)
        elif o=='R': p0=(f(i+1)*m,f(i+2),f(i+3)); a=(f(i+4),f(i+5)*m,f(i+6)*m); x=c(i+7); k,i=fac(i+8); M=M@R(p0,a,x*k)
        elif o=='H': h=H.get(n(q[i+1])); x=c(i+2); k,i=fac(i+3); M=M@R(h[0],h[1],x*k) if h else M
        else: i+=1
      nm=n(q[1])
      if not show: out+='hide %s\n'%nm
      elif not np.allclose(M,np.eye(4)): out+='part %s '%nm+' '.join('%.8f'%x for x in M[:3].ravel())+'\n'
  return out
