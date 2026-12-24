"""March 14 score: a clock that becomes a groove. 120 BPM (12 frames a beat), G major, 16 s. All synthesised or played from a GM sound font."""
import sys,math; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from synth import *
M=Mix(16.0); F=lambda f:f/24; B=lambda b:b*.5
def tick(v=1,hi=True): f=3100 if hi else 2350; return (modal([f,f*1.62,f*2.7],[1,.5,.3],[.012,.008,.005],.10,.0004)+.5*bp(noise(.10),1500,9000)*np.exp(-T(.10)/.004)+.35*modal([420,910],[1,.4],[.020,.012],.10,.0006))*v
def bell(m,d=3): f=m2f(m); return modal([f,2.0*f,3.01*f,4.2*f],[1,.4,.18,.08],[1.6,.9,.45,.2],d,.0015)
# ---------------------------------------------------------------- 0-1.75 s: night. the clock alone, then the hour that goes missing
for i,b in enumerate((0,1,2,3)): M.add('fx',tick(1,i%2==0),B(b)+.02,.34)
room=noise(3.6,1); M.add('fx',lp(room,300)*np.interp(T(3.6),[0,.4,1.4,3.6],[0,1,1,.2]),0,.030)
for i in range(12): u=i/11; M.add('fx',tick(.5+.4*u,i%2==0),F(22)+F(14)*(u**.8),.22)
M.add('fx',whoosh(.65,300,4200,.6,.9),F(20),.20); M.add('bell',bell(79),F(36),.075); M.add('bell',bell(83),F(36)+.03,.050); M.add('bell',bell(86),F(36)+.06,.045)
# 1.75-3.5 s: the day runs
for i in range(34): u=i/33; M.add('fx',tick(.35+.5*math.sin(math.pi*u),i%2==0),F(42)+F(36)*(.5-.5*math.cos(math.pi*u)),.20,pan=.5*math.sin(i))
M.add('fx',riser(F(42),220,7800),F(42),.075); M.add('pad',np.stack([sweep_lp(x,lambda t:300+2600*(t/1.75)**2,1,2) for x in supersaw(m2f(43),1.75,7,.008)])*env(int(1.75*SR),.9,9,1,.04),F(42),.085)
# ---------------------------------------------------------------- 3.5 s on: the groove. bars of 4 beats from beat 7
ch={7:(43,(59,62,67,71)),11:(40,(59,64,67,71)),15:(36,(60,64,67,74)),17:(38,(57,62,66,74)),19.5:(43,(59,62,67,74)),23:(36,(60,64,67,76)),25:(38,(57,62,66,78)),26.7:(43,(59,62,67,71,79))}
def at(b): k=max(q for q in ch if q<=b+1e-6); return ch[k]
gt=[];pz=[];bs=[]
for i in range(14,54):                                                      # eighths
    b=i*.5
    if 11.5<=b<13 or b>=26.5: continue                                      # room for the sun; the last sweep
    r_,n=at(b); quiet=13<=b<17; v=(46 if quiet else 78)+(10 if i%2==0 else 0); k=[0,2,1,3,2,1,3,2][i%8]; gt.append((B(b),n[k%len(n)]+(12 if i%8 in(3,6) else 0),.42,v))
    if not quiet and i%2: pz+= [(B(b),n[2]+12,.2,60),(B(b),n[1]+12,.2,54)]
    if i%4==0 or (i%8==3 and not quiet): bs.append((B(b),r_,.55 if i%4==0 else .2,96 if not quiet else 70))
M.add('gt',fluid(gt,25,16),0,.95); M.add('gt',fluid([(t+.004,m,d,v-20) for t,m,d,v in gt],12,16),0,.55); M.add('pz',fluid(pz,45,16),0,.65); M.add('bs',fluid(bs,33,16),0,.85)
st=[]
for b,(r_,n) in ch.items():
    if b<11: continue
    e=min([q for q in ch if q>b],default=30.5); st+=[(B(b),m,B(e-b)+.05,72 if b<15 else 92) for m in (r_+12,*n)]
M.add('str',fluid(st,48,16),0,.62)
mel=[(13,74,1,70),(14,79,.9,78),(15,83,1.6,88),(16.6,81,.4,76),(17,78,1,80),(18,81,1.4,84),(19.5,86,1.4,96),(21,83,.9,88),(22,81,.9,84),(23,84,1.4,94),(24.5,83,.5,84),(25,81,1.4,90),(26.7,83,2.4,98)]
M.add('hn',fluid([(B(b),m-12,B(d),v) for b,m,d,v in mel],60,16),0,.50); M.add('str',fluid([(B(b),m,B(d),v-8) for b,m,d,v in mel],48,16),0,.42)
for b in range(7,27):
    q=11<=b<17
    if not q: M.add('dr',kick(.45,130,48,.3,.13),B(b),.42 if b%2 else .30)
    if (b-7)%2==1 and not q: M.add('dr',clap(.4),B(b),.17)
    if not q: M.add('dr',hat(.09,.018),B(b)+.25,.055,pan=.3); M.add('dr',tick(.6),B(b)+.125,.05,pan=-.4); M.add('dr',tick(.5,False),B(b)+.375,.05,pan=-.4)
    elif b>=13: M.add('dr',tick(.8,b%2==0),B(b),.10)
M.add('fx',boom(2.2,80,36,.6),B(7),.30)
# ---------------------------------------------------------------- sounds you can see
wind=noise(16,1); M.add('fx',bp(wind,160,1500)*np.interp(T(16),[0,3.4,3.5,8.5,9.8,11.5,13.2,14],[0,0,.8,.8,2.6,3.0,2.0,0]),0,.012)
r=np.random.RandomState(8)
for t0 in(3.9,5.7,6.6,7.9): # a lark over the meadow
    for i in range(9): d=.055; t=T(d); f=3300+900*math.sin(i*1.7+t0)+500*np.sin(2*np.pi*22*t); M.add('fx',np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**2,t0+i*.068,.012,pan=.5*math.sin(t0*3))
def rotors(d,rate,lv):
    t=T(d); q=np.random.RandomState(2); f=np.interp(t,*rate); L=np.zeros((2,len(t)))
    for i in range(8): g=f*(1+.03*(q.rand()-.5))*(1+.006*np.sin(2*np.pi*(1.1+q.rand())*t+i)); ph=2*np.pi*np.cumsum(g)/SR; s=sum(a*np.sin(k*ph+q.rand()*6) for k,a in((1,1),(2,.4),(3,.2),(4,.1))); p=q.rand(); L+=np.stack([s*np.cos(p*np.pi/2),s*np.sin(p*np.pi/2)])
    return lp((L*.15+bp(noise(d,1),300,3200)*.40),3400,1)*np.interp(t,*lv)
s=F(218); d=F(322)-s; M.add('rot',rotors(d,([0,F(16),F(30),d],[14,84,112,108]),([0,F(6),F(17),F(40),F(92),d],[0,.35,1.0,.62,.5,0])),s,.10)
M.add('fx',riser(F(30),200,5600),F(204),.055); M.add('fx',boom(2.4,72,34,.7),F(234),.30); M.add('fx',whoosh(.8,300,3400,.4,.9),F(272),.12)
for i in range(12): M.add('fx',tick(.9,i%2==0),F(306)+F(13)*i/11,.20)
M.add('fx',whoosh(.62,300,5200,.8,.9),F(304),.17); M.add('fx',boom(2.6,74,33,.8),F(320),.30)
for i,m in enumerate((79,83,86,91)): M.add('bell',bell(m,2.6),F(320)+i*.05,.060,pan=-.4+.27*i)
for b in(28,29): M.add('fx',tick(1,b%2==0),B(b),.16)
M.verb('gt',1.6,.16); M.verb('str',2.4,.28); M.verb('hn',2.4,.28); M.verb('bell',3.0,.45); M.verb('fx',1.5,.12); M.verb('dr',1.0,.08)
M.duck('str',[B(b) for b in range(17,27)],.22)
M.out(sys.argv[1],lufs=-14,fade=.8,eq=((45,-2),(70,0),(120,0),(400,0),(1500,1),(4000,2),(9000,3)),auto=((0,3),(3.4,1),(3.5,0),(5.4,1),(16,0)))
