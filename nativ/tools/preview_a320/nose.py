import os
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
A=np.array
def q(s): return A([float(x) for x in s.replace(';',',').split(',')]).reshape(-1,2)
S={}
S[1]=A([1350,560])+q('100,140;200,141;330,148;450,153;550,163;650,182;750,205;850,235;950,277;1000,306;1040,335;1080,375;1120,420;1160,465;1190,487;1230,505;1280,528;1330,555;1380,585;1420,617;1455,655;1480,693;1493,725;1495,745;1488,780;1465,820;1430,855;1390,885;1340,912;1280,938;1200,968;1120,990;1030,1013;960,1024;880,1037;780,1050;680,1059;560,1062')/5
S[2]=A([290,460])+q('1270,128;1100,126;1000,130;900,140;800,155;700,180;620,205;560,232;500,263;450,300;400,335;370,352;340,365;320,385;290,420;265,455;240,480;200,510;150,560;110,605;80,650;58,700;47,740;50,790;70,840;110,890;170,935;240,972;320,1000;420,1030;520,1050;640,1068;740,1080')/4
S[3]=A([260,640])+q('1200,125;1050,125;950,131;850,140;750,162;650,190;570,220;500,255;430,300;370,340;325,375;300,395;270,430;240,480;205,515;160,565;120,620;85,680;62,740;56,780;62,830;85,880;130,930;190,970;270,1005;370,1035;480,1058;600,1074;700,1082')/5
names='1ta 1tf 1bf 1ba 2ta 2tf 2bf 2ba 3tf 3ta 3m 3ba 3bf dta dtf dba dbf'.split()
# 2: pane 2 has its low point aft in photos 2,3 (bottom aft) -> 2ba is the aft lower corner, 2bf the forward one
W={1:A([1350,560])+q('942,383;1087,387;1170,488;1010,480;838,388;918,388;980,475;815,503;800,388;730,388;688,430;672,508;780,513;175,255;388,252;140,705;352,705')/5,
2:A([290,460])+q('592,370;395,380;340,478;555,472;697,374;622,374;590,468;755,493;740,376;802,378;850,410;887,500;797,495;1222,236;1060,232;1325,690;1180,690')/4,
3:A([260,640])+q('590,393;398,405;340,500;560,500;692,395;620,397;588,497;752,520;733,395;790,396;838,430;880,522;790,522;1190,245;1035,245;1298,695;1150,697')/5}
N=[(1426,838.4,.35,-11.64,.36,1),(819,846,4.41,1.,.55,1),(952,841,-3.19,1.,.55,1),(530.5,817,-.35,-11.64,.36,2),(1190,808,-4.41,1.,.55,2),(856,801,3.19,1.,.55,2),(448.8,926,-.35,-11.64,.36,3),(686.4,900,3.19,1.,.55,3),(956,906,-4.41,1.,.55,3)]
T={1:(92,669),2:(1625,581),3:(1301,703)}
DA={1:A([0,340])+q('1310,1013;1435,1016;1272,1325;1403,1325')/3.5,2:A([1340,210])+q('270,865;205,868')/2.6,3:A([1060,400])+q('292,848;228,852')/3}
PP={1:(960,640),2:(960,640),3:(960,720)}
zs=A([-16.62,-16.4,-16.05,-15.6,-15.1,-14.6,-14.1,-13.6,-13.0,-12.3,-11.5,-10.6,-9.8])
def hull0(z): # start: the game's table
  K=A([[-16.72,.03,-.34,-.4,-.37],[-16.66,.22,-.14,-.6,-.37],[-16.45,.47,.12,-.84,-.35],[-16.1,.74,.4,-1.06,-.32],[-15.6,1.02,.7,-1.26,-.25],[-15.1,1.24,.94,-1.4,-.17],[-14.75,1.37,1.12,-1.47,-.11],[-14.3,1.51,1.5,-1.54,-.03],[-13.8,1.64,1.84,-1.59,.06],[-13.2,1.76,2.11,-1.63,.16],[-12.4,1.87,2.31,-1.66,.27],[-11.4,1.95,2.42,-1.67,.36],[-10.2,1.975,2.47,-1.67,.4],[0,1.975,2.47,-1.67,.4]])
  return [np.interp(z,K[:,0],K[:,i]) for i in (1,2,3,4)]
nz=len(zs); w0,t0,b0,m0=hull0(zs)
th=np.linspace(0,2*np.pi,72,endpoint=False)
def pchip(x,y,X):
  from scipy.interpolate import PchipInterpolator; return PchipInterpolator(x,y)(X)
# along s=sqrt distance from the nose, so that the round tip is smooth
s_=lambda z:np.sqrt(np.maximum(z+16.72,0))
Z=-16.72+np.linspace(0,np.sqrt(8.5),110)**2
def surf(h):
  yt=h[0]; w,t,b=h[1:1+nz],h[1+nz:1+2*nz],h[1+2*nz:1+3*nz]; X=np.r_[0,s_(zs),s_(-7.)]; f=lambda v,e,o:pchip(X,np.r_[o,v,e],s_(Z))
  W=f(w,1.975,0); tt=f(t,2.47,yt); bb=f(b,-1.67,yt); mm=bb+(tt-bb)*np.interp(Z,zs,(m0-b0)/(t0-b0)); return W,tt,bb,mm
def pts(h):
  W,t,b,m=surf(h); c,s=np.cos(th),np.sin(th); X=W[:,None]*c; Y=m[:,None]+np.where(s>0,(t-m)[:,None]*s,(m-b)[:,None]*s); return np.stack([X,Y,np.repeat(Z[:,None],len(th),1)],-1).reshape(-1,3)
def cam(c,P,k): # c: rotvec3, trans3, log f
  p=Ro.from_rotvec(c[:3]).apply(P)+c[3:6]*A([1,1,100.]); f=np.exp(c[6]); return p[...,:2]/p[...,2:]*f+A(PP[k])
def start(right,yaw,dist,f): # x right y down z ahead
  # view direction in plane axes
  y=np.radians(yaw); d=A([-np.cos(y),0,np.sin(y)]) if right else A([np.cos(y),0,np.sin(y)]) # looking towards
  z=d; up=A([0,1,0]); x=np.cross(z,up); yv=np.cross(z,x); R=np.stack([x,yv,z]); return np.r_[Ro.from_matrix(R).as_rotvec(),0,0,dist/100,np.log(f)]
def silres(P2,s):
  t=np.gradient(s,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([t[:,1],-t[:,0]],1); cen=s.mean(0); 
  if ((s-cen)*n).sum()<0: n=-n
  o=[]
  for p,tt,nn in zip(s,t,n):
    d=P2-p; a=d@tt; k=np.abs(a)<2.2; o.append(((d[k]@nn)-.0*a[k]**2).max() if k.any() else 20.)
  return A(o)
def unpack(x): Qa=x[24+1+3*nz:].reshape(-1,3); return x[:21].reshape(3,7),x[21:24],x[24:24+1+3*nz],Qa[:17]
SC={}
def sil(k,c,h):
  key=(k,c.tobytes(),h.tobytes())
  if key not in SC:
    if len(SC)>2000: SC.clear()
    pk=h.tobytes()
    if PC.get('k')!=pk: PC['k'],PC['P']=pk,pts(h)
    SC[key]=silres(cam(c,PC['P'],k),S[k])
  return SC[key]
PC={}
def res(x,full=False):
  C,g,h,Q=unpack(x); r={}
  L=[]
  for k in (1,2,3):
    c=C[k-1]; e=sil(k,c,h); r['s%d'%k]=e; L.append(e/.6)
    X=Q*A([1 if k==1 else -1,1,1]); e=cam(c,X,k)-W[k]; r['w%d'%k]=e; L.append(e.ravel()/.8)
    n=[(u,v,a,zz,rr) for u,v,a,zz,rr,kk in N if kk==k]; X=A([[a,g[k-1]+rr,zz] for u,v,a,zz,rr in n]); e=cam(c,X,k)-A([[u,v] for u,v,*_ in n]); r['n%d'%k]=e; L.append(e.ravel()/1.)
    e=cam(c,A([[0,1.84,20.87]]),k)-A(T[k]); r['t%d'%k]=e; L.append(e.ravel()/2.5)
    L.append([(c[6]-np.log(16000))/1.])
  # corner points lie on the hull
  Wd,t,b,m=surf(h); wz,tz,bz,mz=[1e-9+np.interp(Q[:,2],Z,v) for v in (Wd,t,b,m)]; yy=np.where(Q[:,1]>mz,(Q[:,1]-mz)/(tz-mz),(Q[:,1]-mz)/(mz-bz)); e=np.sqrt((Q[:,0]/wz)**2+yy**2)-1; r['on']=e; L.append(e/.10)
  w=h[1:1+nz]; L.append((w-w0)/.25); 
  for v,v0 in ((h[1+nz:1+2*nz],t0),(h[1+2*nz:],b0)): L.append((v-v0)/1.)
  for v in (w,h[1+nz:1+2*nz],h[1+2*nz:]): L.append(np.diff(np.gradient(v,s_(zs)),2)/1.5)
  L.append((g+3.4)/.15)
  Qd=x[24+1+3*nz:].reshape(-1,3)[17:]
  for k in (1,2,3): e=cam(C[k-1],Qd[:len(DA[k])]*A([1 if k==1 else -1,1,1]),k)-DA[k]; r['d%d'%k]=e; L.append(e.ravel()/.8)
  L.append((Qd-A([[1.25,1.94,12.6],[1.25,1.94,11.7],[1.88,.02,12.6],[1.88,.02,11.7]])).ravel()/A([.08,.03,1.]*4)); L.append([(Qd[0,2]-Qd[1,2]-(Q[13,2]-Q[14,2]))/.02,(Qd[2,2]-Qd[3,2]-(Q[15,2]-Q[16,2]))/.02])
  w1=np.interp(zs,[-16.62,-16.4,-16.05,-15.6,-15.1,-14.6,-14.1,-13.6,-13,-12.3,-11.5,-10.6,-9.8],[.2,.49,.80,1.10,1.34,1.51,1.64,1.74,1.83,1.90,1.945,1.97,1.975]); L.append((w-w1)/.06)
  return r if full else np.concatenate(L)
if __name__=='__main__':
  Q0=A([[1.1,1.4,-14],[.4,1.5,-14.5],[.3,.9,-15],[1.0,.9,-14.6],[1.5,1.4,-13.3],[1.3,1.4,-13.7],[1.2,.9,-14.2],[1.6,.85,-13.3],[1.55,1.4,-13.2],[1.6,1.4,-12.8],[1.7,1.2,-12.6],[1.75,.8,-12.5],[1.65,.8,-13.1],[1.6,1.6,-11.8],[1.6,1.6,-12.6],[1.95,-.3,-11.8],[1.93,-.3,-12.6]])
  C0=[start(True,24,350,16000),start(False,-35,350,16000),start(False,-35,350,16000)]
  # first only cameras from wheels and tail
  def r0(c,k):
    n=[(u,v,a,zz,rr) for u,v,a,zz,rr,kk in N if kk==k]; X=A([[a,-3.4+rr,zz] for u,v,a,zz,rr in n]+[[0,1.84,20.87]]+[[0,-.4,-16.72]]); nose={1:(1649,708),2:(302,646),3:(271,796)}[k]; U=A([[u,v] for u,v,*_ in n]+[T[k]]+[nose]); return np.r_[(cam(c,X,k)-U).ravel(),(c[6]-np.log(16000))*20]
  C=[]
  for k in (1,2,3): s=least_squares(r0,C0[k-1],args=(k,),x_scale=A([.01,.01,.01,1,1,.1,.1])); C.append(s.x); print(k,'start',np.abs(s.fun).max().round(1),'f',np.exp(s.x[6]).round(),'dist',s.x[5]*100)
  x=np.r_[np.ravel(C),[-3.4]*3,[-.4],w0,t0,b0,Q0.ravel(),[1.25,1.94,12.6,1.25,1.94,11.7,1.88,.02,12.6,1.88,.02,11.7]]
  s=least_squares(res,x,x_scale=np.r_[np.tile([.001,.001,.001,.1,.1,.05,.05],3),[.05]*3,np.full(1+3*nz,.05),np.full(Q0.size+12,.05)],loss='soft_l1',max_nfev=40,verbose=0); np.save(os.path.join(os.environ.get('WORK','.'),'nose.npy'),s.x); C,g,h,Q=unpack(s.x); print('cost',s.cost,'ground',g,'f',np.exp(C[:,6]))
  r=res(s.x,True)
  for k,v in r.items(): print(k,'rms %.2f max %.2f'%(np.sqrt((v**2).mean()),np.abs(v).max()))
  print('tip y',h[0].round(3)); print('z     hw    top   bot  | was'); 
  for i in range(nz): print('%.2f %.3f %.3f %.3f | %.3f %.3f %.3f'%(zs[i],h[1+i],h[1+nz+i],h[1+2*nz+i],w0[i],t0[i],b0[i]))
  for n,p in zip(names,Q): print(n,p.round(3))
