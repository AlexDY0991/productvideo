"""Spring Festival score: own arrangement of "Jin She Kuang Wu" (Golden Snake Dance; Nie Er, 1934, public domain) + sound design. 120 BPM, 32 s."""
import sys,re; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from synth import *
M=Mix(32.0); F=lambda f:f/24; DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
def parse(txt,root=74):
    """jianpu, one bar per '|', beats split by spaces ('5 55' style bars use '/' between beats). -> [(t beats, midi, dur beats)]"""
    ev=[]; t=0
    for bar in txt.strip().strip('|').split('|'):
        for beat in bar.split('/'):
            tok=re.findall(r"([0-7])([_']*)(\.?)([-]*)",beat.replace(' ','')) ; sp=beat.split(); 
            if len(sp)==1:
                n=len(tok); durs=[.75,.25] if tok[0][2] else ([1.0] if n==1 else [.5,.5] if n==2 else [1/3]*3 if n==3 else [.25]*4)
            else: durs=[.5,.25,.25]
            q=t
            for (d,o,_,_),L in zip(tok,durs):
                if d!='0': ev.append((q,root+DEG[d]+12*(o.count("'")-o.count('_')),L))
                q+=L
            t+=1
    return ev
A="55/44|55/2|25/44|6_1/2|42/24|5/56|1'/61'|1'6/5"
B1="5.6/56|54/5"; B1r="1.2/12|5_6_/1"; B2="56/5"; B2r="12/1"
C="5 55/4 44|5 55/2 22|2 55/4 44|6_ 11/2 22|4 22/2 44|5 55/5 66|1' 1'1'/6 1'1'"
END="1' 66/5 55|46/5|5"
b2s=.5
def line(txt,t0,root=74): return [(t0+t*b2s,m,d*b2s) for t,m,d in parse(txt,root)]
# ---------------------------------------------------------------- instruments
def dizi(m,d,v=1,grace=True,vib=.012):
    n=d+.09; t=T(n); f0=float(m2f(m)); f=f0*(1+vib*np.sin(2*np.pi*5.6*t)*np.clip((t-.12)/.2,0,1)); 
    if grace: f=f*(1-.055*np.exp(-t/.016))
    ph=2*np.pi*np.cumsum(f)/SR; x=np.sin(ph)+.42*np.sin(2*ph+.4)+.30*np.sin(3*ph)+.14*np.sin(4*ph)+.10*np.sin(5*ph)+.05*np.sin(7*ph); buzz=hp(np.tanh(3.2*x),2600)*.20; br=bp(noise(n),f0*.9,min(f0*5,14000))*.10*(1+2.5*np.exp(-t/.03)); return (x*.55+buzz+br)*env(len(t),.014,.25,.80,.08)*v
def suona(m,d,v=1):
    n=d+.07; t=T(n); f=float(m2f(m))*(1+.010*np.sin(2*np.pi*6*t)*np.clip((t-.1)/.15,0,1))*(1-.07*np.exp(-t/.02)); x=saw(f,n)+.5*saw(f*1.003,n,.4); x=bp(x,500,1500,1)*1.0+bp(x,1700,3400,1)*1.2+.25*bp(x,3800,8000,1); return np.tanh(x*1.3)*env(len(t),.012,.2,.85,.05)*v
def pluck(m,d=1.2,v=1,bright=.72): x=ks(float(m2f(m)),d,bright,.9965,.11); x=x+.35*np.roll(x,int(.0007*SR)); return hp(x,120)*np.exp(-T(d)[:len(x)]/(.55*d))*v
def yang(m,d=1.1,v=1): f=float(m2f(m)); return (modal([f,2*f*1.001,3*f*1.003,4.02*f,5.05*f,7.1*f],[1,.6,.42,.25,.14,.08],[.7,.5,.32,.2,.13,.07],d,.0012)+modal([f*1.0025,2.004*f],[.7,.4],[.6,.4],d,.0012))*.5*v
def dagu(v=1,f=62,d=1.1): t=T(d); ph=2*np.pi*np.cumsum(f*(1+.9*np.exp(-t/.022)))/SR; return (np.tanh(1.7*np.sin(ph)*np.exp(-t/.26))+.35*np.sin(1.59*ph)*np.exp(-t/.12)+.35*bp(noise(d),300,2600)*np.exp(-t/.012))*v
def paigu(f=180,v=1,d=.45): t=T(d); ph=2*np.pi*np.cumsum(f*(1+.35*np.exp(-t/.018)))/SR; return (np.sin(ph)*np.exp(-t/.11)+.4*np.sin(1.6*ph)*np.exp(-t/.05)+.35*bp(noise(d),900,5000)*np.exp(-t/.007))*v
def xiaoluo(v=1,d=.9): t=T(d); g=1+.09*(1-np.exp(-t/.07)); r=np.random.default_rng(5); return sum(a*np.sin(2*np.pi*np.cumsum(f*g)/SR+r.random()*6)*np.exp(-t/q) for f,a,q in((742,1,.30),(1180,.7,.24),(1633,.55,.18),(2290,.45,.14),(3140,.35,.10),(4480,.22,.07)))*np.minimum(t/.0015,1)*v
def daluo(v=1,d=4.2,f=136): 
    t=T(d); g=1-.045*(1-np.exp(-t/.25)); r=np.random.default_rng(9); x=np.zeros(len(t))
    for i in range(46): fr=f*(1+i*.61+r.random()*.32); q=2.3/(1+i*.085); bl=1-np.exp(-t/(.004+.010*i*.4)); x+=np.sin(2*np.pi*np.cumsum(fr*g)/SR+r.random()*6)*np.exp(-t/q)*bl/(1+i*.10)
    return x*.22*v
def cha(v=1,d=.5,dec=.12): t=T(d); n=noise(d,1); r=np.random.default_rng(3); m=sum(np.sin(2*np.pi*(2600+r.random()*7600)*t+r.random()*6) for _ in range(26))*.10; return (hp(n,3400)*.7+m)*np.exp(-t/dec)*np.minimum(t/.001,1)*v
def ban(v=1,f=1150): return modal([f,f*1.62,f*2.4],[1,.5,.3],[.030,.018,.010],.14,.0005)*v
def props(d,rate,level,seed=1):
    t=T(d); r=np.random.default_rng(seed); L=np.zeros((2,len(t))); lv=level(t); bpf=rate(t)
    for i in range(8):
        f=bpf*(1+.035*(r.random()-.5))*(1+.006*np.sin(2*np.pi*(1.1+r.random())*t+i)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(a*np.sin(k*ph+r.random()*6) for k,a in((1,1),(2,.5),(3,.3),(4,.16))); p=r.random(); L[0]+=s*np.cos(p*np.pi/2); L[1]+=s*np.sin(p*np.pi/2)
    return (L*.16+bp(noise(d,1),400,4800)*.36)*lv
def play(ev,fn,bus,g,pan=0,tr=0,sw=.0):
    for i,(t,m,d) in enumerate(ev): M.add(bus,fn(m+tr,d),t,g*(1.12 if abs((t*2)%1)<1e-6 else .92),pan)
# ---------------------------------------------------------------- 0-6 s: night, plucked fragments of the theme, a paper world waking
Dr=lambda m,t,g=.09,d=4,b='pad':M.add(b,np.stack([sweep_lp(x,lambda t:380+0*t,1,2) for x in supersaw(m2f(m),d,5,.006)])*env(int(d*SR),1.0,9,1,1.0),t,g)
Dr(38,0,.10,6.4); Dr(45,0,.07,6.4); Dr(57,1.5,.030,5)
M.add('fx',daluo(.55,5,98),F(8),.20); M.add('fx',boom(2.4,70,36,.7),F(8),.30)
for t,m in((1.0,81),(1.25,81),(1.5,79),(1.75,79),(2.0,81),(2.25,81),(2.5,76),(3.5,76),(3.75,81),(4.0,79),(4.25,79),(4.5,71),(4.75,74),(5.0,76)): M.add('gz',pluck(m,1.8,1,.6),t,.20,pan=.35*np.sin(m)); M.add('gz',yang(m+12,1.5),t+.004,.035,pan=-.3)
for i in range(14): M.add('gz',pluck([62,64,67,69,71,74,76,79,81,83,86,88,91,93][i],1.4,1,.7),3.0+i*.032,.055,pan=-.6+i*.09) # guzheng glide as we pass the window
M.add('dz',dizi(81,.42,1),4.98,.0); 
for t,m,d in((4.0,81,.45),(4.5,83,.22),(4.75,81,.22),(5.0,76,.9)): M.add('dz',dizi(m,d),t,.10,pan=.1)
for t in(4,4.5,5,5.25,5.5,5.75): M.add('pc',ban(1),t,.07,pan=.3)
for i,t in enumerate(np.linspace(5.0,5.95,12)): M.add('pc',paigu(150+8*i,.3+.06*i),t,.16,pan=-.2)
# ---------------------------------------------------------------- 6-14 s: section A, a hop on every beat
a=line(A,6); play(a,dizi,'dz',.155,.12); play(a,lambda m,d:pluck(m,.7,1,.78),'gz',.17,-.25,-12); play(a,lambda m,d:yang(m,.8),'gz',.085,.35)
for i in range(16):
    t=6+i*.5; M.add('pc',dagu(1,64 if i%4 else 58),t,.30 if i%2==0 else .17); M.add('pc',ban(1,980),t+.25,.09,pan=.35); M.add('pc',paigu(210,.8),t+.375,.085,pan=-.35)
    if i%2: M.add('pc',cha(.7,.3,.05),t,.055)
for t in(6,7,8,9,12,13,14):                       # one leap a second: fore hooves on the beat, hind hooves two frames later, push off half a beat before the next
    for dt,g_ in((0,.16),(F(1),.11),(F(2),.13),(F(3),.09)): M.add('fx',ban(1,520 if dt<F(2) else 460),t+dt,g_,pan=-.1)
    if t<14: M.add('fx',whoosh(.42,600,3200,.45,.9),t+.46,.055)
for t in(8,10,12): M.add('pc',xiaoluo(),t,.075,pan=.25)
bass=[(6,38),(7,38),(8,43),(9,38),(10,43),(11,45),(12,47),(13,45)]
for t,m in bass:
    for k,o in enumerate((0,12,7,12)): M.add('bs',pluck(m+o,.6,1,.35),t+k*.25,.17)
st=[(t,n,1.02,64) for t,ch in((6,(50,57,62,66)),(7,(50,57,62,66)),(8,(55,59,62,67)),(9,(50,57,62,66)),(10,(55,59,62,67)),(11,(57,61,64,69)),(12,(59,62,66,71)),(13,(57,61,64,69))) for n in ch]
M.add('fx',whoosh(1.1,300,4600,.7,1.0),9.35,.10); M.add('fx',whoosh(1.9,240,1600,.5,1.2),10,.07)
for i,t in enumerate(np.linspace(13.0,13.95,16)): M.add('pc',dagu(.35+.045*i,62,.5),t,.20)
# ---------------------------------------------------------------- 14-16 s: the summit. one gong, wind, almost nothing
M.add('fx',daluo(1.0,4.0,112),14.0,.26); M.add('fx',boom(2.2,90,34,.6),14,.45)
w=noise(2.3,1); M.add('wind',shape(w,lambda f,t:np.exp(-((np.log2(f)-np.log2(620+260*np.sin(t*2.1)))/.9)**2))*env(int(2.3*SR),.5,9,1,.4),14,.17)
M.add('dz',dizi(88,.95,.8,vib=.018),14.98,.055,pan=.2); M.add('gz',yang(93,2),15.0,.05)
# ---------------------------------------------------------------- 16-22 s: call (machine) and answer (goat)
M.add('prop',props(2.6,lambda t:14+92*np.clip(t/1.5,0,1)**.9,lambda t:np.clip(t/.9,0,1)**1.2),16+F(87),.22)      # rotors turn only once the goat sits
for k,m in enumerate((86,93)): M.add('fx',yang(m,1.0),16+F(16+2*k),.05,pan=.3)                 # lamps on: the parked aircraft wakes
call=line(B1,16,62)+line(B2,20,62); ans=line(B1r,18,74)+line(B2r,21,74)
for t,m,d in call: f=float(m2f(m)); x=supersaw(f,d+.1,5,.006); x=np.stack([sweep_lp(q,lambda t:700+2600*np.exp(-t/.14),1.4,2) for q in x])*env(int((d+.1)*SR),.012,.3,.7,.07); M.add('br',x,t,.18)
br=[(t,m-12,d,104) for t,m,d in call]+[(t,m,d,100) for t,m,d in call]; play(ans,suona,'sn',.115,.15); play(ans,lambda m,d:pluck(m,.6,1,.8),'gz',.15,-.2); play(ans,dizi,'dz',.10,.2,12)
for t in(16,16.5,17,17.5,20,20.5): M.add('pc',dagu(1,54,1.3),t,.42); M.add('fx',boom(1,100,40,.22),t,.20)
for t in(18,18.25,18.375,18.5,18.75,19,19.25,19.5,21,21.25,21.5): M.add('pc',paigu(230 if (t*4)%2 else 175),t,.17,pan=.3); M.add('pc',xiaoluo(.7),t,.045 if (t*2)%1 else .075,pan=.3); M.add('pc',ban(),t,.08)
M.add('fx',whoosh(1.15,350,4200,.60,1),18.0,.16); M.add('fx',boom(1.2,120,44,.25),16+F(75),.36); M.add('fx',modal([210,340,515,830],[1,.7,.5,.3],[.25,.18,.12,.08],.8),16+F(75),.07) # lands in the seat
M.add('fx',riser(1.9,220,9000),20.1,.17)
for i,t in enumerate(np.linspace(21.5,21.97,12)): M.add('pc',dagu(.5+.05*i,66,.5),t,.24); M.add('pc',cha(.4+.05*i,.2,.05),t,.06)
# ---------------------------------------------------------------- 22-29 s: sunrise, everybody
c=line(C,22); play(c,suona,'sn',.105,.12); play(c,dizi,'dz',.115,-.15,12); play(c,lambda m,d:pluck(m,.45,1,.82),'gz',.15,-.3); play(c,lambda m,d:yang(m,.6),'gz',.085,.35)
hc=[(22,(50,57,62,66),38),(23,(50,57,62,64),38),(24,(55,59,62,67),43),(25,(52,55,59,64),40),(26,(55,59,62,67),43),(27,(57,61,64,69),45),(28,(59,62,66,71),47),(29,(57,61,64,69),45),(30,(55,59,62,67),43),(30.5,(57,61,64,69),45),(31,(50,57,62,66,69,74),38)]
kt=[]
for t,ch,b in hc:
    d=1.02 if t not in(30,30.5) else .52
    st+=[(t,n,d if t<31 else .95,92) for n in ch]; st+=[(t,n+12,d if t<31 else .95,78) for n in ch[-2:]]
    if t<29:
        br+=[(t,b+12,.24,100),(t+.25,b+12,.2,84),(t+.5,b+19,.24,96),(t+.75,b+12,.2,84)]
        for k in range(4): M.add('bs',pluck(b+(0,12,7,12)[k],.5,1,.4),t+k*.25,.17); 
        M.add('sub',np.sin(2*np.pi*float(m2f(b))*T(.95))*env(int(.95*SR),.01,.5,.5,.06),t,.20)
for i in range(14):
    t=22+i*.5; kt.append(t); M.add('kick',kick(.42,160,50,.35,.16),t,.42); M.add('pc',dagu(1,60),t,.36); M.add('pc',cha(1,.4,.09),t+.25,.085,pan=.3); M.add('pc',ban(),t+.25,.06,pan=-.3)
    for k in(.125,.375): M.add('pc',paigu(240 if i%2 else 200,.8),t+k,.10,pan=-.4)
    if i%2: M.add('pc',xiaoluo(),t,.085,pan=.25); M.add('pc',clap(),t,.09)
for t in(22,26): M.add('fx',daluo(1.0,3.4,124),t,.24); M.add('pc',cha(1.4,1.6,.5),t,.09)
M.add('fx',boom(3,125,32,.9),22,.60)
def pop(v=1): x=bp(noise(.5),200,2600)*np.exp(-T(.5)/.035)+.8*np.sin(2*np.pi*np.cumsum(60+90*np.exp(-T(.5)/.02))/SR)*np.exp(-T(.5)/.09); return x*v
def crackle(d=1.0): 
    x=np.zeros(int(d*SR)); r=np.random.default_rng(int(d*1000))
    for _ in range(70): i=int(r.random()**1.5*d*SR*.95); n=int(.004*SR); m=min(n,len(x)-i); x[i:i+m]+=(r.standard_normal(n)*np.exp(-np.arange(n)/(n*.25)))[:m]*r.random()
    return hp(x,2500)
for t,p in((22.0,-.6),(22.5,.6),(23.0,-.3),(23.5,.4),(26,-.6),(26.5,.6),(27,-.3),(27.5,.4),(28,-.7),(28.02,.7)): M.add('fx',pop(),t+.02,.17,pan=p); M.add('fx',crackle(1.0),t+.12,.07,pan=p)
M.add('prop',props(5,lambda t:96+10*np.sin(t*1.7),lambda t:.45*np.clip((5-t)/.8,0,1),4),22,.13)
M.add('fx',whoosh(.9,300,5200,.75,1.0),28.25,.22)
for i,t in enumerate(np.linspace(28.5,28.97,12)): M.add('pc',dagu(.5+.05*i,66,.5),t,.22)
# ---------------------------------------------------------------- 29-32 s: the title lands
e=line(END,29); play(e,suona,'sn',.105,.12); play(e,dizi,'dz',.12,-.15,12); play(e,lambda m,d:pluck(m,1.2,1,.8),'gz',.16,-.3); play(e,lambda m,d:yang(m,1.6),'gz',.10,.35)
for t in(29,29.5,30,30.25,30.5,31): M.add('pc',dagu(1,58,1.3),t,.44); M.add('kick',kick(.42,150,48,.35,.17),t,.36); M.add('pc',cha(1,.9 if t==31 else .35,.25 if t==31 else .07),t,.11)
for t in(29,31): M.add('fx',daluo(1.1,min(4,32-t),120),t,.28); M.add('fx',boom(min(3,32-t),120,34,.7),t,.55)
M.add('pc',xiaoluo(),30,.09); M.add('pc',xiaoluo(),30.5,.09)
for k,m in enumerate((74,78,81,86,90,93,98)): M.add('gz',yang(m,.95),31+k*.035,.075,pan=-.5+k*.16)
M.add('orch',fluid(st,48,32),0,.62); M.add('orch',fluid(br,61,32),0,.40)
for k,rt,w in(('gz',2.0,.24),('dz',2.4,.30),('sn',1.6,.20),('fx',2.8,.24),('pc',1.3,.16),('orch',2.4,.35),('br',1.8,.22),('pad',2.2,.3)): M.verb(k,rt,w)
i0,i1=int((14+0)*SR),int(15.99*SR)
for k in('pc','bs','orch','dz','gz','pad'): # clear the hall for the summit
    if k in M.b: g=np.ones(M.n); r=int(.35*SR); 
    if k in('pc','bs','orch','pad'): g[i0:i0+r]=np.linspace(1,.0,r); g[i0+r:i1]=0; M.b[k]=M.b[k]*g
M.duck('orch',kt,.35); M.duck('sub',kt,.5,.14); M.duck('br',kt,.25)
M.out(sys.argv[1],{'dz':1.15,'gz':1.25,'pc':1.0,'sn':1.1},lufs=-14,eq=((45,-3),(70,-1),(120,0),(400,0),(1500,1),(3000,0),(5000,1.5),(9000,3)),auto=((0,1),(5.8,1),(6,-1),(13.9,-1),(14,-1),(15.9,-1),(16,0),(32,0)))
