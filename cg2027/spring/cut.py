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
# ------------------------------------------------------------------ the goat (faces +x). joints in GJ
GJ=dict(head=(.47,.66),fu=(.37,.10),fl=(.015,-.33),hu=(-.45,.14),hl=(-.10,-.31))
def goat():
    G={}
    body=cr([(-.56,.33),(-.40,.40),(-.16,.385),(.06,.36),(.20,.41),(.30,.55),(.36,.72),(.44,.80),(.56,.76),(.61,.64),(.60,.50),(.61,.36),(.57,.20),(.47,.06),(.30,-.01),(.08,-.03),(-.14,.0),(-.30,.05),(-.44,.03),(-.60,.06),(-.67,.18),(-.64,.28)])
    H=[]
    # shoulder and hip cloud scrolls
    for c,r,a0,a1,w in(((.34,.235),.150,-150,330,.034),((-.45,.205),.135,-60,420,.032)): H.append(stroke(spiral(c,r,.022,a0,a1,80),taper(w,.45)))
    H.append(stroke(cr([(.17,.33),(.13,.20),(.18,.07),(.27,.03)],0),taper(.030,.6))); H.append(stroke(cr([(-.27,.34),(-.23,.22),(-.27,.11)],0),taper(.026,.6)))
    # wool: two rows of crescents along the back, plum blossom at the flank
    back=cr([(-.40,.345),(-.16,.335),(.05,.315),(.17,.345)],0); H+=teeth(back,10,.062,.022,-62,.35)
    f=(-.045,.165); H.append(flower(f,.034,5)); H+=[drop((f[0]+.052*math.cos(math.radians(90+72*k)),f[1]+.052*math.sin(math.radians(90+72*k))),90+72*k,.070,.050) for k in range(5)]
    bel=cr([(-.20,.035),(0,.012),(.16,.018)],0); H+=teeth(bel,7,.045,.016,78,-.3)
    # neck mane
    mane=cr([(.335,.56),(.40,.70),(.455,.755)],0); H+=teeth(mane,5,.085,.024,-70,.3); ch=cr([(.575,.62),(.565,.50),(.575,.37)],0); H+=teeth(ch,6,.075,.022,-110,-.3)
    G['body']=[body]+H
    G['tail']=[cr([(0,0),(-.07,.075),(-.145,.12,1),(-.125,.035),(-.10,-.02,1),(-.05,-.045),(.01,-.05)])]+[drop((-.03,.0),140,.07,.018)]
    # legs: thigh + shank, pivot at (0,0)
    G['fu']=[cr([(-.095,.05),(-.02,.10),(.08,.06),(.085,-.06),(.060,-.20),(.052,-.34),(.015,-.365),(-.025,-.34),(-.035,-.20),(-.085,-.06)])]+[drop((0,.0),-90,.20,.030,.15)]
    G['fl']=[cr([(-.036,.02),(0,.036),(.036,.02),(.030,-.10),(.024,-.22),(.030,-.255),(.052,-.33,1),(-.030,-.33,1),(-.022,-.25),(-.022,-.10)])]+[stroke(cr([(-.040,-.272),(.055,-.272)],0),.010)]
    G['hu']=[cr([(-.12,.04),(-.03,.12),(.11,.08),(.13,-.04),(.05,-.17),(-.045,-.29),(-.075,-.335),(-.115,-.335),(-.135,-.28),(-.125,-.15)])]+[stroke(cr([(.07,.03),(.03,-.07),(-.045,-.17)],0),taper(.026,.6))]
    G['hl']=[cr([(-.040,.03),(0,.045),(.036,.02),(.040,-.08),(.036,-.21),(.042,-.255),(.066,-.33,1),(-.018,-.33,1),(-.010,-.25),(-.006,-.10)])]+[stroke(cr([(-.030,-.272),(.07,-.272)],0),.010)]
    # head, pivot at poll/neck joint
    head=cr([(-.055,.075),(.02,.125),(.105,.118),(.19,.065),(.275,-.005),(.335,-.055),(.340,-.105),(.300,-.135),(.235,-.135),(.165,-.150),(.08,-.165),(-.02,-.125),(-.075,-.02)])
    eye=[cr([(.090,.040,1),(.125,.066),(.165,.034,1),(.127,.026)])]; hh=eye+[drop((.300,-.075),200,.035,.014),stroke(cr([(.312,-.108),(.262,-.098),(.215,-.106)],0),taper(.010,.6)),stroke(cr([(.03,-.02),(.075,-.085),(.15,-.095)],0),taper(.020,.6)),drop((.205,.018),-40,.055,.014,.1)]
    G['head']=[head]+hh
    G['beard']=[cr([(.245,-.115),(.275,-.20),(.245,-.30),(.185,-.385,1),(.190,-.30),(.150,-.345,1),(.160,-.26),(.120,-.285,1),(.140,-.20),(.150,-.13)])]+[drop((.215,-.16),-100,.13,.016,.15),drop((.180,-.16),-105,.09,.014,.15)]
    G['ear']=[cr([(.0,.03),(-.05,.045),(-.13,.02),(-.215,-.055,1),(-.13,-.055),(-.04,-.035)])]+[drop((-.025,.0),197,.13,.020,-.12)]
    sp=spiral((-.115,.125),.245,.072,48,500,120); horn=stroke(sp,lambda u:.120*(1-u)**.72+.012); rid=[]
    for k in range(4,92,6):
        p=sp[k]; d=sp[k+1]-sp[k-1]; th=math.degrees(math.atan2(d[1],d[0])); w=.120*(1-k/119)**.72+.012; q=p+A([math.cos(math.radians(th-90)),math.sin(math.radians(th-90))])*w*.32; rid.append(drop(q,th+90,w*.62,w*.15,.22))
    G['horn']=[horn]+rid
    return G
