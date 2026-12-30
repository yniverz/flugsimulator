# Place, direction and focal length of the camera of a photo from points whose place on the plane is known; then the plane can be drawn from there and laid over it (preview.py). Numbers of cameras found so far: handover/b748_exterior.md
# solve(points, w, h, x0, extra): camera from picture points. points: (u,v,f(extra)->xyz, weight)
import numpy as np, math
def basis(yaw,pit,rol):
    f=np.array([math.sin(yaw)*math.cos(pit),math.sin(pit),-math.cos(yaw)*math.cos(pit)]); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=math.cos(rol),math.sin(rol); return f,r*c+u*s,-r*s+u*c
def proj(p,X,w,h):
    f,r,u=basis(*p[3:6]); d=np.asarray(X,float)-p[:3]; z=d@f; return np.array([w/2+p[6]*(d@r)/z, h/2-p[6]*(d@u)/z])
def solve(pts,w,h,x0,ex=(),it=200,prior=()):
    p=np.array(list(x0)+list(ex),float)
    def res(p):
        o=[]
        for u,v,X,wt in pts:
            q=proj(p,X(p[7:]) if callable(X) else X,w,h)
            if u is not None:o.append((q[0]-u)*wt)
            if v is not None:o.append((q[1]-v)*wt)
        for i,val,wt in prior:o.append((p[i]-val)*wt)
        return np.array(o)
    lam=1.; r=res(p); st=np.array([.01]*3+[1e-4]*3+[.5]+[.001]*len(ex))
    for _ in range(it):
        J=np.array([(res(p+np.eye(len(p))[i]*st[i])-r)/st[i] for i in range(len(p))]).T; A=J.T@J; d=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),-J.T@r); n=res(p+d)
        if n@n<r@r: p,r=p+d,n; lam*=.4
        else: lam*=3
        if lam>1e12:break
    return p,r
def aim(p): f,_,_=basis(*p[3:6]); return p[:3]+f*20
def fov(p,h): return math.degrees(2*math.atan(h/2/p[6]))
