"""CES film score + sound design, 120 BPM, 32 s. python score.py out.wav"""
import sys; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from synth import *
M=Mix(32.0); F=lambda f:f/24
# ---------------------------------------------------------------- harmony
# studio: D pedal, colour notes creep in. drop at 14 s: Dm9 Bbmaj7 F C | Gm Bb C | F
def pad(ch,t,d,fc0,fc1,g=.10,a=.4,r=.5):
    x=sum(supersaw(m2f(n),d+r,7,.010) for n in ch); x=np.stack([sweep_lp(x[i],lambda t:fc0*(fc1/fc0)**np.clip(t/d,0,1),1.2,2) for i in(0,1)]); n=x.shape[1]; x*=env(n,a,9,1,r); M.add('pad',x,t,g)
for t,d,ch,f0,f1,g in [(0,4,[38,50],160,340,.10),(4,2,[38,50,57],260,520,.10),(6,4,[38,50,57,64],320,1300,.085),(10,2,[34,46,53,62],500,1500,.09),(12,1.75,[36,48,55,64,67],600,4200,.085)]: pad(ch,t,d,f0,f1,g)
DROP=[(14,2,[50,57,62,65,69,76],38),(16,2,[46,58,62,65,69,74],34),(18,2,[53,57,60,65,69,72],41),(20,2,[48,55,60,64,67,74],36),(22,1.25,[43,55,58,62,67,74],31),(23.25,1.25,[46,58,62,65,70,74],34),(24.5,1.5,[41,57,60,65,69],29),(26,1.5,[48,55,60,65,67],36),(27.5,4.4,[41,53,57,60,65,72,81],29)]
for t,d,ch,b in DROP: pad(ch,t,d,1500 if t<24 else 900,(3600 if t<22 else 1500),.055 if t<24.5 else .05,.03 if t<24.5 else .15,.35 if t<27 else 1.4)
# low strings / brass weight from the soundfont, tucked under the synth
st=[];br=[];ch_=[]
for t,d,ch,b in DROP:
    for n in ch[1:4]: st.append((t,n,d+.05,78)); 
    for n in (b+12,b+19): br.append((t,n,d*.92,86))
    for n in ch[2:5]: ch_.append((t,n,d+.1,70))
for n,k,g in ((st,48,.55),(br,61,.34),(ch_,52,.30)): M.add('orch',fluid(n,k,32),0,g)
# hook: four notes, first heard as glass in the hall, then carried by the drop, then the logo
HOOK=[(0,74,.5),(.75,69,.25),(1.0,77,.75),(1.75,76,.25)]; H2=[(0,74,.5),(.75,70,.25),(1.0,79,.5),(1.5,77,.5)]
def glass(m,d=1.6): f=m2f(m); return modal([f,f*2.756,f*5.40,f*2.0],[1,.34,.10,.22],[.9,.35,.12,.6],d)
def lead(m,d): f=float(m2f(m)); x=supersaw(f,d+.12,5,.007,.7)+.5*supersaw(f/2,d+.12,3,.004,.3); x=np.stack([sweep_lp(x[i],lambda t:900+5200*np.exp(-t/.16),1.3,2) for i in(0,1)]); return x*env(x.shape[1],.008,.25,.55,.10)
for t0,g in((4,.055),(10,.10)):
    for t,m,d in HOOK: M.add('glass',glass(m),t0+t,g,pan=.3*np.sin(t*5))
for t0,h in((14,HOOK),(16,HOOK),(18,H2),(20,HOOK)):
    for t,m,d in h: M.add('lead',lead(m,d),t0+t,.105); M.add('glass',glass(m+12),t0+t,.03)
for t,m in((22,79),(22.5,77),(23.25,77),(23.75,74),(24.5,72),(25.25,69),(26,72),(26.75,76)): M.add('lead',lead(m,.45),t,.085); M.add('glass',glass(m+12),t,.05)
for t,m in((27.5,77),(28.0,72),(28.5,81),(29.0,84)): M.add('glass',glass(m,3),t,.12)
# ---------------------------------------------------------------- pulse
for i in range(28): # studio heartbeat on every beat, growing
    t=i*.5
    if t>=13.5: break
    M.add('sub',lp(kick(.4,90,41,.1,.12),900),t,.30+.012*i if i%4==0 else .10+.008*i)
for i in range(4,54): # precision ticks 8ths -> 16ths
    t=i*.25
    if t<13.5: M.add('tick',modal([3100,5230,7900],[1,.6,.3],[.010,.006,.004],.05),t,(.05+.0016*i)*(1 if i%2==0 else .55),pan=.5*(-1)**i)
for i in range(48,108):
    t=i*.125
    if 6<=t<13.5: M.add('tick',hat(.05,.008,9000),t,.018+.03*(t-6)/7.5,pan=.4*np.sin(i))
def bassn(m,d,fc=900,g=1): f=float(m2f(m)); x=saw(f,d)+.6*saw(f*1.005,d,.3)+.8*np.sign(np.sin(2*np.pi*f*T(d)))*.5; x=sweep_lp(x,lambda t:120+fc*np.exp(-t/.07),1.7,3); return x*env(len(x),.003,.10,.45,.03)*g
for i in range(28): # arpeggio in the hall
    t=6+i*.25; 
    if t<13.4: M.add('bass',bassn([38,38,50,38,45,38,50,53][i%8] if t<10 else [34,34,46,34,41,46,34,50][i%8] if t<12 else [36,36,48,36,43,48,52,55][i%8],.2,200+140*(t-6)),t,.09+.012*(t-6))
kt=[]
for t,d,ch,b in DROP[:-1]:
    n=int(round(d/.25))
    for i in range(n):
        tt=t+i*.25
        if t<24.5: M.add('bass',bassn(b+(12 if i%4==3 else 0),.21,1500 if t>=14 else 600),tt,.21); M.add('bass',bassn(b,.1,900),tt+.125,.10)
    M.add('sub',np.sin(2*np.pi*float(m2f(b if b>30 else b+12))*T(d))*env(int(d*SR),.02,9,1,.08),t,.17)
    for i in range(int(round(d/.5))):
        tt=t+i*.5
        if t<24.5: kt.append(tt)
for tt in kt:
    M.add('kick',kick(.45,165,48,.5,.17),tt,.62)
    k=round((tt-14)/.5)
    if k%2==1: M.add('snare',clap(),tt,.17); M.add('snare',bp(noise(.3),150,900)*np.exp(-T(.3)/.06),tt,.16)
    M.add('hat',hat(.2,.05,7000),tt+.25,.075); M.add('hat',hat(.06,.012,9000),tt+.125,.035,pan=.4); M.add('hat',hat(.06,.012,9000),tt+.375,.045,pan=-.4)
# tom fill into the canyon shot and out of it
for i,(t,f) in enumerate(((21.5,120),(21.625,120),(21.75,95),(21.875,80),(24.0,130),(24.125,110),(24.25,92),(24.375,76))): M.add('snare',kick(.4,f*1.7,f,.3,.14),t,.42,pan=.5-(i%4)*.33)
# ---------------------------------------------------------------- sound design locked to picture
def clank(f=420,d=.9,g=1): return modal([f,f*1.48,f*2.31,f*3.7,f*5.1,f*7.3],[1,.8,.7,.5,.35,.2],[.20,.16,.12,.08,.05,.03],d,.0008)+.7*hp(noise(d),2500)*np.exp(-T(d)/.006)
M.add('fx',boom(3,80,30,1.0),0,.42); M.add('fx',whoosh(1.9,180,2600,.62,1.0,p=2.6),.05,.30)
for t in(2,3,4): M.add('fx',whoosh(.7,500,5200,.72,.8),t-.5,.17); M.add('fx',boom(1.2,95,38,.25),t,.30)
M.add('fx',modal([1318,2637,3951],[1,.4,.2],[.12,.08,.05],.4),3+F(8),.13); M.add('fx',modal([1760,3520],[1,.4],[.16,.08],.4),3+F(12),.10) # LED wakes
for f,g in((102,.10),(106,.16)): M.add('fx',hp(noise(.12),1800)*np.exp(-T(.12)/.012)+.4*modal([120],[1],[.05],.12),F(f)-.17,g) # tube strike
for i in range(11): t=6+F(2+i*1.1); M.add('fx',clank(330+53*i,.5),t,.050,pan=.7*np.sin(i*2.1)); M.add('fx',whoosh(.45,700+80*i,3600,.4,.7),t-.05,.05,pan=.7*np.sin(i*2.1))
for f in(168,180,192): M.add('fx',modal([2093,3136],[1,.5],[.05,.03],.2),F(f),.07)
M.add('fx',riser(1.0,300,6000),8.55,.12)
for i in range(11): t=6+F(82.3+i*.35); M.add('fx',clank(240+41*i,.6),t,.085,pan=.6*np.sin(i*1.7))
M.add('fx',clank(150,1.6),6+F(86),.42); M.add('fx',boom(1.6,110,40,.35),6+F(86),.42)
x=saw(55,.95)*.5+saw(110.4,.95)*.3; M.add('fx',sweep_lp(x,lambda t:200+2600*np.clip(t/.85,0,1)**2,2)*(T(.95)/.95)**1.5,10,.10) # ring draws on
for t,g in((10+F(16),.2),(10+F(23),.45)): M.add('fx',boom(1.4,120,42,.3),t,g); M.add('fx',hp(noise(.1),3000)*np.exp(-T(.1)/.008),t,g*.4)
def props(d,rate,level,seed=1):
    """eight blade-pass voices, slightly detuned, plus broadband wash. rate(t)=Hz of blade pass, level(t)"""
    t=T(d); r=np.random.default_rng(seed); L=np.zeros((2,len(t))); lv=level(t); bpf=rate(t)
    for i in range(8):
        f=bpf*(1+.035*(r.random()-.5))*(1+.006*np.sin(2*np.pi*(1.1+r.random())*t+i)); ph=2*np.pi*np.cumsum(f)/SR; s=sum(a*np.sin(k*ph+r.random()*6) for k,a in((1,1),(2,.55),(3,.34),(4,.2),(6,.12))); p=r.random(); L[0]+=s*np.cos(p*np.pi/2); L[1]+=s*np.sin(p*np.pi/2)
    w=bp(noise(d,1),400,5200)*(.6+.4*np.sin(2*np.pi*np.cumsum(bpf*.5)/SR)); return (L*.16+w*.42)*lv
# the lens slides over the headrest into the seat, a belt clicks, only then do the rotors start
M.add('fx',whoosh(.62,260,1700,.62,.8),12.0,.17); M.add('fx',boom(.9,85,46,.2),12+F(14),.24); M.add('fx',clank(900,.25),12+F(17),.10); M.add('fx',modal([2300,3900],[1,.5],[.03,.02],.1),12+F(18.5),.12)
M.add('prop',props(1.30,lambda t:16+96*np.clip(t/1.22,0,1)**1.25,lambda t:np.clip(t/1.15,0,1)**1.1*np.clip((1.29-t)/.04,0,1)),12.45,.25)
M.add('fx',riser(2.0,180,9000,110),11.75,.30)
# drop
M.add('fx',boom(3.4,120,30,1.1),14,.75); M.add('fx',hp(noise(2.4,1),2500)*np.exp(-T(2.4)/.55),14,.16)
# on board, up the dune face: the rotors work harder toward the crest (0.70 s in), then unload as the valley opens
CREST=.70; M.add('prop',props(2,lambda t:np.where(t<CREST,112+16*(np.clip(t,0,CREST)/CREST)**1.5,104+24*np.exp(-np.clip(t-CREST,0,9)/.16)),lambda t:np.where(t<CREST,.62+.38*t/CREST,.50+.50*np.exp(-np.clip(t-CREST,0,9)/.22)),3),14,.22); M.add('fx',whoosh(1.0,320,5200,.55,1.0),14+CREST-.55,.17)
M.add('prop',props(2,lambda t:112+0*t,lambda t:.55+0*t,4),16,.18); M.add('prop',props(2,lambda t:98+0*t,lambda t:.30+0*t,5),18,.16); M.add('prop',props(2,lambda t:108+0*t,lambda t:.5+0*t,6),20,.18); M.add('prop',props(2.5,lambda t:96+0*t,lambda t:.42+0*t,7),22,.16)
# parked from here on: no rotor sound under the last shot
w=noise(8.5,1); M.add('wind',shape(w,lambda f,t:np.exp(-((np.log2(f)-np.log2(520+240*np.sin(t*1.3)))/1.2)**2)),14,.13)
for t in(16,18,20,22): M.add('fx',whoosh(.55,500,6500,.8,.9),t-.44,.20); M.add('fx',boom(1.5,110,36,.35),t,.34)
for t0 in(16+F(2),18+F(2)): 
    for i in range(7): M.add('tick',modal([2600,4100],[1,.5],[.012,.008],.05),t0+i*.07*(1+.12*i),.07)
M.add('fx',whoosh(1.4,900,220,.25,1.1,p=1),24.5,.16); M.add('fx',boom(2.2,70,34,.5),24.5,.30); M.add('fx',modal([146.8,220,293.7],[1,.5,.3],[1.2,.9,.7],2.4),24.5+F(8),.06)
M.add('fx',riser(.9,400,9000),26.6,.20); M.add('fx',whoosh(.7,300,5000,.7,1.0),27.0,.30)
M.add('fx',boom(4,130,29,1.3),27.5,.85); M.add('fx',hp(noise(3,1),3000)*np.exp(-T(3)/.7),27.5,.14); M.add('fx',clank(98,2.5),27.5,.12)
M.add('sub',np.sin(2*np.pi*43.65*T(4.4))*env(int(4.4*SR),.02,1.6,.0,.5),27.5,.30)
# silence before the drop
i0,i1=int(F(330)*SR),int(14*SR); 
for k in list(M.b):
    g=np.ones(M.n); g[i0:i1]=0; r=int(.03*SR); g[i0-r:i0]=np.linspace(1,0,r); M.b[k]=M.b[k]*g
M.add('fx',modal([55,82],[1,.4],[.3,.2],.3),F(330),.05)
M.verb('glass',3.0,.55); M.verb('fx',2.6,.26); M.verb('lead',2.2,.30); M.verb('orch',2.4,.35); M.verb('snare',1.2,.22); M.verb('tick',1.4,.22); M.verb('pad',2.0,.18)
for k in list(M.b): # keep the pre-drop hole clean of reverb tails
    g=np.ones(M.n); r=int(.10*SR); g[i0:i0+r]=np.linspace(1,.05,r); g[i0+r:i1]=.05; M.b[k]=M.b[k]*g
M.duck('pad',kt,.62); M.duck('bass',kt,.5,.14); M.duck('orch',kt,.40); M.duck('sub',kt,.6,.16)
M.out(sys.argv[1],{'hat':1.5,'snare':1.35,'tick':1.5,'lead':1.35,'orch':1.35,'glass':1.2,'sub':.72,'kick':.92},lufs=-14,auto=((0,-3.5),(3.9,-5),(8,-5),(10,-3.5),(13.7,-2),(13.99,0),(27.4,0),(27.5,0),(32,0)))
