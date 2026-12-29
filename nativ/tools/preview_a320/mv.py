import os
import sys; from ov import view; from pose_parts import parts; import subprocess
W=os.environ.get('WORK','.')+'/'; F=W+(sys.argv[2] if len(sys.argv)>2 else 'n')
def V(o,eye,tgt,fov,**k): view(F+'.obj',eye,tgt,fov,size=(1200,800),extra=parts(F+'.flugzeug',**k)).save(W+''+o)
A=[]
def go(n,*a,**k): V(n,*a,**k); A.append(W+''+n)
b=((3.2,-2.6,13),(2.6,-1.3,0),20)
for g in (.72,.62,.52,.42,.32,.0): go('g%02d.png'%(g*100),*b,gear=g)
c=((-6,-3,-13.5),(0,-1.6,-12.2),30)
for g in (.65,.5,.35): go('ng%02d.png'%(g*100),*c,gear=g)
A.clear(); u=((2,-14,1),(2,0,.9),28)
for g in (1,.5,0): go('u%02d.png'%(g*100),*((3.2,-9,-1),(2.2,0,.9),34),gear=g)
go('r1.png',(9.6,-.6,2.6),(5.75,-1.6,-2.4),32,rev=1); go('r2.png',(9.6,-1.2,-7),(5.75,-1.6,-2.4),28,rev=1); go('st.png',(6.5,-2.7,-2),(3.6,-1.9,.9),32,comp=(.24,.26,.26))
