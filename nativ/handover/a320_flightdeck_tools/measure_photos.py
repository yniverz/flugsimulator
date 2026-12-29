import numpy as np
from scipy.optimize import least_squares
# names: base+L/R mirrored; C.. on the centre plane
D={}
def add(ph,size,s):
    D[ph]=(size,{k:tuple(map(float,v.split(','))) for k,v in (t.split('=') for t in s.split())})
add('v2',(2560,1707),'''fTL=470,815 fBL=470,1054 fTR=2056,819 fBR=2060,1054 jTL=903,810 jBL=903,1054 jTR=1625,810 jBR=1630,1054
eTL=1100,1228 eTR=1476,1228 eBL=1100,1605 eBR=1476,1605 nTL=270,1238 mTL=644,1238 nBL=270,1608 mBL=644,1608 mTR=1854,1241 nTR=2230,1244 mBR=1854,1612 pTR=2319,1250 pTL=206,1238 oL=1152,738 oR=1368,738 qL=1131,115 qR=1404,115 Cd=1265,406 gL=434,781 gR=2090,775''')
add('l5',(1024,683),'''fTL=375,74.7 fBL=378,153.7 fTR=887,80 fBR=882,156 jTL=517,70 jBL=516,154 jTR=749,70 jBR=750.5,154 eTL=551.6,184 eTR=664,184 eBL=551.6,293.7 eBR=664,293.7 sTL=551.6,310.5 sTR=663,310.5 sBL=552.6,413 sBR=658,413
nTL=300.5,191 mTL=413.7,191 nBL=301.6,300 mBL=412,300 rTL=159,193.7 pTL=275,192.6 mTR=782,189.5 nTR=887,190.5 mBR=778,298 pTR=907,192 rTR=1015,192 cBL=424,424 cBR=770,423 kTL=445,441 lTL=509.5,441 kBL=443.7,488 lBL=511,488 lTR=684.7,439 kTR=753.7,439 lBR=688,484 kBR=761.6,482 oL=557,48.4 oR=615,48.4''')
add('l2',(2560,1920),'''fTL=934.7,711.8 fBL=934.7,809.4 fTR=1570,714 fBR=1570,811.8 eTL=1155.9,868 eTR=1312,868 eBL=1155.9,1027 eBR=1312,1027 sTL=1153.5,1050.6 sTR=1312,1050.6 sBL=1153.5,1208 sBR=1312,1208 nTL=786.5,874 mTL=952,874 nBL=786.5,1035 mBL=952,1035 mTR=1480.6,876.5 nTR=1631,876.5 mBR=1480.6,1029.4 nBR=1631,1029
pTR=1666.5,876.5 rTR=1811,876.5 pTL=738,876.5 cBL=961.8,1227 cBR=1477,1214 kTL=993.5,1248 lTL=1094.7,1248 kBL=991,1308 lBL=1097,1308 lTR=1352,1242 kTR=1454.7,1242 oL=1165,662 oR=1247.6,667 Cd=1247.6,514 xTR=1911,762 xBR=1911,815 aBR=2109,782 aTR=2323,441''')
add('s1',(768,1024),'''fTL=238.6,427.9 fBL=238.6,469.6 fTR=576.8,425 fBR=577,469.6 eTL=352,522 eTR=440,522 eBL=354,609 eBR=443,609 sTL=355,626 sTR=447.5,626 sBL=359,716 sBR=448,716 mTR=536.8,526.8 nTR=623.6,525 mBR=540,611 nBR=626,610 pTR=642,523 rTR=727,523 pBR=646.8,609 rBR=730,607 cBR=543,721 oL=351.8,399 oR=400,399 qL=373.6,261 qR=426.8,263.6 Cd=393,324 uL=332.9,206.4 uR=549.6,207.5 vL=236.8,191 vR=665.7,203.6 wL=304,191 wR=584,200''')
add('l3',(2048,1536),'''fTL=719,571.6 fBL=719,663 fTR=1330.5,574.7 fBR=1329.5,669.5 jTL=889.5,568 jBL=889.5,663 jTR=1165,568 jBR=1165,665 eTL=931.6,723 eTR=1090.5,723 eBL=929.5,879 eBR=1088.4,879 sTL=931.6,903 sTR=1088.4,903 sBL=931.6,1059 sBR=1089.5,1059 mTR=1252.6,731.6 nTR=1403,731.6 mBR=1252.6,882 nBR=1403,882
pTR=1436.8,731.6 rTR=1582,731.6 pBR=1436.8,880 rBR=1582,880 nTL=573.7,733.7 mTL=739,733.7 rTL=374.7,733.7 pTL=539,733.7 cBL=743,1066 cBR=1249.5,1071.6 kTL=773.7,1092.6 lTL=879,1092.6 kBL=773.7,1147 lBL=882,1147 lTR=1126,1086 kTR=1234.7,1086 lBR=1136.8,1140 kBR=1249.5,1140 Cd=1012.6,381 uL=879,219 uR=1331.6,233.7 vL=673.7,200 vR=1513.7,229.5 wL=816,200 wR=1361,219 tL=1056,131.6 Ct=1129.5,137 tR=1203,142 xTR=1665,623 xBR=1665,665 xTL=343,618 xBL=343,661 aTR=2005,295''')
add('l4',(2560,1920),'''fTL=660,763 fBL=660,876 fTR=1363.8,733 fBR=1367.6,850.5 jTL=864.8,757 jBL=867.6,868.6 jTR=1180,747.6 jBR=1185.7,857 eTL=909.5,931.4 eTR=1100,916 eBL=919,1109.5 eBR=1107.6,1097 sTL=922,1133 sTR=1105.7,1124 sBL=930.5,1319 sBR=1109.5,1300 mTR=1269.5,919 nTR=1438,906.7 mBR=1282.9,1087.6 pTR=1471.4,906.7 rTR=1623.8,900 mTL=681,949.5 mBL=683.8,1142.9 cBL=711,1352 cBR=1293,1292 oL=898,709.5 oR=981,704.8 Cd=990.5,536 uL=841,360 uR=1298,366.7 vL=598,357 vR=1576,354 wL=776,345 wR=1403,352 tL=1071,268.6 Ct=1160,271 tR=1241,271 xTR=1722,776 xBR=1723.8,828.6 aTR=2114,419 aBR=1947.6,785.7''')
add('n1',(2560,1707),'''fTL=880,706 fBL=882,812 fTR=1642,712 fBR=1642,815 eTL=1179,820 eTR=1355,820 eBL=1179,986 eBR=1355,988 sTL=1176.5,1016 sTR=1350.6,1016 sBL=1174,1180 sBR=1347,1181 nTL=773,815 mTL=949.4,815 nBL=773,992 mBL=950.6,992 rTL=550.6,818 pTL=729,818 rBL=547,986 mTR=1550.6,826 nTR=1723.5,826 mBR=1547,996.5 nBR=1723.5,997.6 pTR=1763.5,830.6 rTR=1935,830.6 pBR=1761,997.6 rBR=1935,997.6
cBL=961,1196.5 cBR=1531.8,1196.5 kTL=997.6,1228 lTL=1108,1228 kBL=991.8,1297.6 lBL=1106,1300 lTR=1396.5,1228 kTR=1501,1228 lBR=1402,1301 kBR=1513,1301 wL=865,308 wR=1706,335 tL=1173,261 Ct=1300,264.7 tR=1426,270.6''')
add('v1',(2560,1697),'''jTR=827,1083 jBR=849,1320 fTR=1227,1083 fBR=1250,1288 eTL=279.5,1567 eTR=660,1536 mTR=1032,1510 nTR=1391,1468 pTR=1442,1455 rTR=1743.6,1420.5 qL=282,423 qR=545,423 Cd=414,713 xTR=1961.5,1124 xBR=1984.6,1215 Cs=502.6,179 bR=1160,211.5 hL=288,333 hR=624,333 aBR=2301,1096 gR=1263,1015''')
D['v2'][1].update(hL=(1100,19),hR=(1465,19))
add('l1',(1024,768),'''fBL=291,68.4 fBR=722.6,71 jBL=411.6,68.4 jBR=608,71 eTL=446.3,87.9 eTR=552,87.9 eBL=447.4,192 eBR=552,192 sTL=446.3,209 sTR=550,209 sBL=448.4,308 sBR=547.4,309 nTL=204,93.7 mTL=314.7,93.7 nBL=205,197 mBL=314.7,198.4 rTL=71,93.7 pTL=180,93.7 rBL=72.6,197 pBL=181.6,198.4 mTR=664.7,94.7 nTR=767.4,94.7 mBR=660.5,196 nBR=765.8,196 pTR=788.4,94.7 rTR=888,94.7 pBR=783,196 rBR=886.8,196
cBL=323.7,320 cBR=655,316 kTL=342,332.6 lTL=409,332.6 kBL=342,374.7 lBL=410.5,374.7 lTR=573.7,330.5 kTR=638.4,330.5 lBR=579,372 kBR=644.7,372 xBR=955,78 xBL=26,69.5 yL=326,604 yR=714.7,590.5 iL=496,568 iR=536,568''')
D['l2'][1].update(yL=(970,1641),yR=(1591,1615),iL=(1250,1594),iR=(1312,1588))
D['l3'][1].update(yR=(1358,1434),iL=(1026,1405),iR=(1086,1405),Cs=(1080,268))
D['l4'][1].update(Cs=(1025,414))
D['s1'][1].update(yL=(275,897),yR=(630,883),zL=(337,977),zR=(650,962),Cs=(391,232))
add('p2',(1434,1920),'''kTL=180,508 lTL=355,485 kBL=170,590 lBL=358,575 iL=603,1003 iR=718,980 yL=62,1190 yR=1255,955 zR=1345,1600 zL=120,1700 sTL=398,108 sTR=672,52 sBL=450,390 sBR=727,322 cBL=130,490''')
ph=list(D); names=[]
def key(n): return (n,0) if n[0]=='C' else (n[:-1],1 if n[-1]=='R' else -1)
for p in ph:
    for n in [n for n in D[p][1] if n[0]=='o' and p not in('l4','l2')]: del D[p][1][n]
for p in ph:
    for n in D[p][1]:
        b=key(n)[0]
        if b not in names: names.append(b)
G={'fT':(.292,1.013,-14.733),'fB':(.292,.925,-14.728)}
def guess(b): 
    g={'f':(.29,.97,-14.73),'j':(.16,.97,-14.73),'e':(.08,.77,-14.82),'s':(.08,.57,-14.78),'n':(.4,.77,-14.82),'m':(.24,.77,-14.82),'p':(.43,.77,-14.82),'r':(.58,.77,-14.82),'c':(.25,.45,-14.76),'k':(.21,.56,-14.6),'l':(.12,.56,-14.6),'o':(.05,1.03,-15.0),'q':(.05,1.45,-14.7),'C':(0,1.3,-14.8),'g':(.3,1.04,-14.75),'u':(.16,1.5,-14.45),'v':(.33,1.55,-14.4),'w':(.21,1.5,-14.4),'t':(.05,1.55,-14.3),'x':(.7,.95,-14.65),'a':(.9,1.0,-14.9),'h':(.05,1.4,-14.7),'b':(.22,1.4,-14.6),'y':(.26,.5,-14.1),'i':(.026,.53,-14.15),'z':(.2,.5,-13.85)}[b[0]]
    y=g[1]+(.04 if 'T' in b else -.04 if 'B' in b else 0); return g[0],y,g[2]
P0=np.array([guess(b) for b in names]); ix={b:i for i,b in enumerate(names)}; cen=[i for i,b in enumerate(names) if b[0]=='C']; P0[cen,0]=0
cam0={'v2':(0,1.05,-13.9,0,.0,.75),'l5':(.05,1.3,-13.5,0,.45,.9),'l2':(.1,1.5,-13.2,0,.25,.78),'s1':(.05,1.4,-12.8,0,.1,1.3),'l3':(.1,1.4,-13.2,0,.25,.9),'l4':(-.1,1.35,-13.4,.1,.05,.93),'n1':(0,1.35,-13.4,0,.2,.8),'v1':(-.2,1.1,-14.0,.3,.0,.9),'l1':(0,1.5,-13.5,0,.5,.9),'p2':(.1,1.3,-13.6,0,.9,.9)}
C0=np.array([[*cam0[p],0,0] for p in ph]) # x y z yaw pitchdown f/width roll k1
def proj(X,c,size):
    d=X-c[:3]; cy,sy=np.cos(c[3]),np.sin(c[3]); cp,sp=np.cos(c[4]),np.sin(c[4]); cr,sr=np.cos(c[6]),np.sin(c[6])
    f=np.array([sy*cp,-sp,-cy*cp]); r=np.array([cy,0,sy]); u=np.cross(r,f)
    z=d@f; x=(d@r)/z; y=-(d@u)/z; x,y=cr*x-sr*y,sr*x+cr*y; q=1+c[7]*(x*x+y*y); F=c[5]*max(size); return np.stack([size[0]/2+F*x*q,size[1]/2+F*y*q],-1)
obs=[(pi,ix[key(n)[0]],key(n)[1],v) for pi,p in enumerate(ph) for n,v in D[p][1].items()]
pi=np.array([o[0] for o in obs]); qi=np.array([o[1] for o in obs]); sg=np.array([o[2] if o[2] else 1 for o in obs]); uv=np.array([o[3] for o in obs])
W=np.array([1/max(D[p][0])*1000 for p in ph])
FW=np.array([{'l2':150,'l4':150}.get(p,25) for p in ph])
panel=[i for i,b in enumerate(names) if b[0] in 'esnmpr']
nF=np.array([0,.2084599,.9780309])
def res(v,full=False):
    C=v[:C0.size].reshape(C0.shape); P=v[C0.size:].reshape(-1,3); r=[]
    X=P[qi]*np.c_[sg,np.ones(len(sg)),np.ones(len(sg))]
    e=np.zeros_like(uv)
    for k,p in enumerate(ph):
        m=pi==k; e[m]=(proj(X[m],C[k],D[p][0])-uv[m])*W[k]
    if full: return e
    Q=P[panel]; m_=Q.mean(0); o=np.linalg.svd(Q-m_)[1][2:]
    ex=[(P[ix['eT'],0]-.0795)*2e4,(P[ix['fT']].dot([0,1,0])+P[ix['fB'],1]-1.938)*1e4,(P[ix['fT'],2]+P[ix['fB'],2]+29.4617)*1e4]
    for p,y,e_,w in (('v1',737,3.2,1.),('v2',500,3.5,.3)): c=C[ph.index(p)]; q=proj(c[:3]+np.array([[0,-np.tan(np.radians(e_)),-1.]]),c,D[p][0])[0]; ex.append((q[1]-y)*w*.4)
    return np.r_[e.ravel(),o*300,ex,P[cen,0]*1e4,C[:,7]*40,C[:,6]*20,np.log(np.maximum(C[:,5],.05)/C0[:,5])*FW,(P-P0).ravel()*.7]
s=least_squares(res,np.r_[C0.ravel(),P0.ravel()],loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=300)
C=s.x[:C0.size].reshape(C0.shape); P=s.x[C0.size:].reshape(-1,3); e=res(s.x,True)
for k,p in enumerate(ph): m=pi==k; print(p,'cam',np.round(C[k],3),'rms (1/1000 width)',round(float(np.sqrt((e[m]**2).sum(1).mean())),2))
J=s.jac; cov=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(cov))[C0.size:].reshape(-1,3)
for b,i in ix.items(): m=qi==i; print('%-4s x %.3f y %.3f z %.3f  +- %s n=%d res %.1f'%(b,*P[i],np.round(sd[i]*1000).astype(int),m.sum(),np.sqrt((e[m]**2).sum(1).mean())))
Q=P[panel]; n=np.linalg.svd(Q-Q.mean(0))[2][2]; print('panel normal',np.round(n,3),'tilt deg',np.degrees(np.arctan2(n[1],n[2])))
np.save('ba.npy',{'P':dict(zip(names,P)),'C':dict(zip(ph,C))},allow_pickle=True)
