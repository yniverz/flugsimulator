# one-time edit of the hand-kept lines of [cockpit]: python3 mig.py orig out. Rigid moves of FCU, pedestal and overhead (with their click zones and pivots) to the measured places; removes the old main panel and side glareshield, which the script now writes.
import sys, re, numpy as np
L=open(sys.argv[1]).read().split('\n'); A=lambda *p: np.array(p,float)
def num(v,d=5):
    s=('%.*f'%(d,v)).rstrip('0').rstrip('.'); s='0' if s in('-0','') else s
    return re.sub(r'^(-?)0\.',r'\1.',s)
class Map:
    def __init__(s,M,t): s.M=np.array(M,float); s.t=A(*t)
    def p(s,v): return s.M@v+s.t
    def v(s,v): return s.M@v
rx=lambda a: np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
a=np.radians(19-3.4336); R=rx(a); c0,c1=A(0,.96912,-14.73087),A(0,.969,-14.7305); FCU=Map(R,c1-R@c0)
PED=Map(np.eye(3),(0,-.114,-.16))
k=.9; u0,d0=A(1,0,0),A(0,-.3387195,-.9408874); n0=np.cross(d0,u0); n0=n0 if n0[1]<0 else -n0
sl=np.radians(25); d1=A(0,-np.sin(sl),-np.cos(sl)); n1=np.cross(d1,u0); n1=n1 if n1[1]<0 else -n1
MO=k*np.outer(u0,u0)+k*np.outer(d1,d0)+np.outer(n1,n0); o0=A(-.393,2.03484,-13.82988); o1=A(-.393*k,1.365,-14.496)-d1*.590*k; OVH=Map(MO,o1-MO@o0)
s2=np.arctan(.36); e0=A(0,-.0995037,-.9950372); m0=np.cross(e0,u0); m0=m0 if m0[1]<0 else -m0; e1=A(0,-np.sin(s2),-np.cos(s2)); m1=np.cross(e1,u0); m1=m1 if m1[1]<0 else -m1
MA=k*np.outer(u0,u0)+k*np.outer(e1,e0)+np.outer(m1,m0); q0=A(-.393,2.09455,-13.23285); q1=A(-.393*k,o1[1]+.012,o1[2]+.022)-e1*.600*k; AFT=Map(MA,q1-MA@q0)
print('overhead plate origin',o1,'aft',q1)
PTS={'quad':4,'quaduv':4,'tri':3,'sq':4}
def tr(l,m,f=5):
    w=l.split()
    if not w: return l
    def pts(i,n): 
        for j in range(n): w[i+3*j:i+3*j+3]=[num(x,f) for x in m.p(A(*map(float,w[i+3*j:i+3*j+3])))]
    if w[0]=='plate':
        if len(w)<4: return l
        pts(2,1); w[5:8]=[num(x,7) for x in m.v(A(*map(float,w[5:8])))]; w[8:11]=[num(x,7) for x in m.v(A(*map(float,w[8:11])))]
    elif w[0] in PTS:
        n=PTS[w[0]]; pts(1,n)
        if w[0]=='sq': 
            for i in (22,25): w[i:i+3]=[num(x,5) for x in m.v(A(*map(float,w[i:i+3])))]
    elif w[0]=='loft': pts(3,int(w[1])*int(w[2]))
    elif w[0]=='tube': pts(2,int(w[1]))
    elif w[0] in('hot','pivot'):
        pts(2,1)
        if w[0]=='pivot' and len(w)>=8: v=m.v(A(*map(float,w[5:8]))); w[5:8]=[num(x,6) for x in v/np.linalg.norm(v)]
        if w[0]=='hot' and m in(OVH,): w[5]=num(float(w[5])*k,5)
    elif w[0] in('box','rbox','fbox'): sys.exit('box '+l)
    else: return l
    return ' '.join(w)
def between(lo,hi,m):
    for i in range(lo-1,hi): L[i]=tr(L[i],m)
# numbers of the original file
assert L[2281].startswith('plate 15') and L[2467].startswith('plate 18') and L[3724].startswith('plate 21') and L[4455].startswith('plate 36')
between(2282,2433,FCU); between(2468,3724,PED); between(3725,4455,OVH); between(4456,5083,AFT)
drop=set(range(1882,2282))|set(range(2434,2468))|{5150}
for i,l in enumerate(L[1685:1882],1686):
    w=l.split()
    if not w or w[0] not in('hot','pivot'): continue
    n,p=w[1],A(*map(float,w[2:5]))
    if n in('gear','ab0','ab1','ab2','terr','mwarn','mcaut','chrono','stkL','stkR','tilL','tilR') : 
        if n[:3] not in('stk','til'): drop.add(i)
        continue
    if n in('ped','pedN'): continue
    m=OVH if (n[:2] in('s_','l_')) else FCU if p[1]>.9 else PED
    if m is OVH: assert p[1]>1.7,l
    if m is PED: assert .4<p[1]<.6,l
    L[i-1]=tr(l,m)
P0=open(sys.argv[1]).read().split('\n').index('mesh cabin')+1; assert P0==1882
o=[]
for i,l in enumerate(L,1):
    if i==1882: o+=['# main panel','# main panel end','mesh cabin']
    if i not in drop: o.append(l)
s='\n'.join(o)
s=s.replace('#72889a','#667886').replace('#667c8c','#667886').replace('#5e717d','#62747f')
s=s.replace('block 0 0 523 527 -240 -.1 40 40','block 0 0 523 527 -90 -.1 57 57').replace('block 63.241 527 396.268 268 -240 -.1 40 40','block 63.241 527 396.268 268 -90 -.1 57 57') # blocksides
a='[paint]\n'; assert s.count(a)==1
i=s.index('\n[',s.index(a)+8)
s=s[:i].rstrip('\n')+'''
panelcolour .132 .187 .236 1        # inside of the cockpit: blue-grey panels
inside1 .33 .38 .43 1               # light lining
inside2 .034 .041 .056 2            # dark blue leather: glareshield, soffit, top of the consoles
inside3 .30 .40 .52 3               # light blue cloth: head rests, sides of the seats
inside4 .036 .056 .130 4            # dark blue cloth with pinstripes
inside5 .050 .061 .080 1            # dark blue-grey plastic: side walls, pedals, seat shells
inside6 .022 .030 .052 5            # carpet
'''+s[i:]
PAN=[[(.052,.845,-15.250),(.900,.860,-14.830),(.760,1.300,-14.470),(.052,1.270,-14.860)],[(.970,.880,-14.710),(1.320,.785,-14.080),(.990,1.290,-14.080),(.860,1.280,-14.390)],[(1.430,.770,-13.950),(1.520,.775,-13.490),(1.215,1.290,-13.500),(1.110,1.290,-13.940)]]
it=iter(PAN)
def pane(_):
    q=np.array(next(it)); n=np.cross(q[1]-q[0],q[3]-q[0]); n/=np.linalg.norm(n); n=n if n@(q.mean(0)-A(0,1,-13.9))>0 else -n; return 'pane '+' '.join(num(v,4) for v in (q-n*.052).ravel())
s,k=re.subn(r'(?m)^pane .*$',pane,s); assert k==3
open(sys.argv[2],'w').write(s)
