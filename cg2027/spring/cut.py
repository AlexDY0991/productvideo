"""Papercut vocabulary in plain geometry: every motif is a list of closed polylines (first = outline, rest = holes)."""
import math,numpy as np
A=np.array
def cr(P,closed=True,n=10):
    """Catmull-Rom through points; a point written (x,y,1) is a hard corner"""
    P=[(*p,0) if len(p)==2 else p for p in P]; N=len(P); out=[]; segs=N if closed else N-1
    for i in range(segs):
        g=lambda k:A(P[k%N][:2],'f8') if closed else A(P[max(0,min(N-1,k))][:2],'f8'); p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        if P[i%N][2]: p0=p1+(p1-p2)*.0+0*p1; m1=(p2-p1)*.55
        else: m1=(p2-p0)/2
        if P[(i+1)%N][2]: m2=(p2-p1)*.55
        else: m2=(p3-p1)/2
        d=np.linalg.norm(p2-p1); 
        for m in(m1,m2):
            q=np.linalg.norm(m); 
            if q>1.6*d: m*=1.6*d/q
        for t in np.linspace(0,1,n,endpoint=False): out.append(p1*(2*t**3-3*t*t+1)+m1*(t**3-2*t*t+t)+p2*(-2*t**3+3*t*t)+m2*(t**3-t*t))
    if not closed: out.append(A(P[-1][:2],'f8'))
    return A(out)
def stroke(C,w,cap=.0):
    """variable-width stroke around centreline C; w = callable(u) or number (full width)"""
    C=A(C); d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; nrm=np.stack([-d[:,1],d[:,0]],1); u=np.linspace(0,1,len(C)); W=A([w(x) for x in u]) if callable(w) else np.full(len(C),w); return np.concatenate([C+nrm*W[:,None]/2,(C-nrm*W[:,None]/2)[::-1]])
taper=lambda w,p=.7,a=0.02:lambda u:w*(np.sin(np.pi*np.clip(a+u*(1-2*a),0,1))**p)
fade=lambda w0,w1:lambda u:w0+(w1-w0)*u
def spiral(c,r0,r1,a0,a1,n=60): a=np.radians(np.linspace(a0,a1,n)); r=r0+(r1-r0)*(np.linspace(0,1,n)**.85); return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def drop(p,ang,L,w,bend=0,n=14):
    """teardrop / crescent tooth"""
    a=math.radians(ang); t=np.linspace(0,1,n); x=t*L; y=bend*L*4*t*(1-t)*.5; c,s=math.cos(a),math.sin(a); C=np.stack([p[0]+x*c-y*s,p[1]+x*s+y*c],1); return stroke(C,lambda u:w*(np.sin(np.pi*min(1,u**.62))**.9)+1e-4)
def teeth(C,n,L,w,ang=90,bend=0,u0=0,u1=1,fall=True):
    """a fringe of teeth along a curve, the classic saw-tooth cut"""
    C=A(C); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; s/=s[-1]; o=[]
    for u in np.linspace(u0,u1,n):
        p=A([np.interp(u,s,C[:,0]),np.interp(u,s,C[:,1])]); q=A([np.interp(min(1,u+.02),s,C[:,0]),np.interp(min(1,u+.02),s,C[:,1])])-A([np.interp(max(0,u-.02),s,C[:,0]),np.interp(max(0,u-.02),s,C[:,1])]); th=math.degrees(math.atan2(q[1],q[0])); k=(.45+.55*math.sin(math.pi*(u-u0)/(u1-u0+1e-9))) if fall else 1; o.append(drop(p,th+ang,L*k,w*(.6+.4*k),bend))
    return o
def flower(c,r,n=5,hole=.0,rot=90,depth=.28):
    a=np.radians(np.linspace(0,360,n*16,endpoint=False)); rr=r*(1-depth*(np.abs(np.cos(n*a/2)))**1.6); return np.stack([c[0]+rr*np.cos(a+math.radians(rot)),c[1]+rr*np.sin(a+math.radians(rot))],1)
def circle(c,r,n=40,a0=0): a=np.linspace(0,2*np.pi,n,endpoint=False)+a0; return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def xf(L,s=1,rot=0,t=(0,0),flip=False):
    a=math.radians(rot); R=A([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])*s; F=A([-1,1]) if flip else A([1,1]); return [(p*F)@R.T+A(t) for p in L]
