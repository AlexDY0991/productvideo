"""Score of "First Light": own melody, 120 BPM (one beat = 12 frames), 80 beats = 40 s. One music-box note in the snow; every scene that lights up adds a layer; at the sun everything plays. score3.py out.wav"""
import sys,re; sys.path[:0]=['/home/user/productvideo/cg2027/spring','/home/user/productvideo/cg2027/lib']
_=open('/home/user/productvideo/cg2027/spring/score2.py').read(); exec(_[_.index('import band'):_.index('# -----')].replace('B=60/144','B=60/120').replace('Mix(32.5)','Mix(40.0)'))      # shares the bells, drums and band of the second Spring film
END=40.0; F_=lambda beat,f: t_(beat)+(f-1)/24            # frame f of the shot that starts on `beat`
DG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
def mel(txt,b0,root=74):
    ev=[]; b=b0
    for w in txt.split():
        if w=='|': continue
        d,o,L=re.match(r"([0-7])([_']*):([\d.]+)$",w).groups(); L=float(L); d!='0' and ev.append((t_(b),root+DG[d]+12*(o.count("'")-o.count('_')),L*B)); b+=L
    return ev
A1="5:1 6:.5 1':.5 2':2"; A2="3':1 2':.5 1':.5 6:2"; B1_="5:1 6:.5 1':.5 3':1 5':1"; B2_="3':.5 2':.5 1':1 2':2"; C1="3':1 5':.5 6':.5 5':1 3':1"; C2="2':.5 3':.5 5':1 6:2"; E1="1':1 2':.5 3':.5 5':1 3':1"; E2="2':.5 3':.5 1':1 1':2"
def box(m,d=1.6,v=1): f=float(m2f(m)); return modal([f,2.0*f,3.01*f,5.4*f,8.9*f],[1,.38,.20,.12,.05],[.95,.55,.30,.12,.05],d,.0008)*v          # music box
def glow(m,d,v=1): t=T(d); f=float(m2f(m)); return sum(np.sin(2*np.pi*f*k*(1+q)*t+q*900)/k**1.6 for k in(1,2,3) for q in(-.0018,0,.0021))*.2*np.clip(t/.9,0,1)*np.clip((d-t)/.8,0,1)*v
def zheng(b0,b1,ch,g=.075,div=4):
    n=int((b1-b0)*div); pat=(0,2,1,3,2,4,3,1)
    for i in range(n):
        c=ch[int((i/div)//2)%len(ch)][0]; L=[x+12 for x in c]+[c[0]+24,c[1]+24]; M.add('gz',pluck(L[pat[i%8]%len(L)],.7,1,.70),t_(b0+i/div),g*(1.2 if i%div==0 else .82),pan=.45*math.sin(i*.8))
def pads(b0,ch,v=60,d=2.0,hi=False):
    for i,(c,bs) in enumerate(ch):
        for n in c: st.append((t_(b0+d*i),n,d*B*1.05,v)); hi and st.append((t_(b0+d*i),n+12,d*B*1.05,int(v*.86)))
        st.append((t_(b0+d*i),bs,d*B*1.05,v))
def bass(b0,ch,g=.17,d=2.0):
    for i,(c,bs) in enumerate(ch):
        for k in range(int(d*2)): M.add('bs',pluck(bs+(0,12,7,12)[k%4],.5,1,.42),t_(b0+d*i)+k*B/2,g)
        M.add('sub',np.sin(2*np.pi*float(m2f(bs))*T(d*B*.95))*env(int(d*B*.95*SR),.012,.5,.6,.08),t_(b0+d*i),.12)
def voice(ev,**k): [play(ev,f,b,g,p,tr) for (f,b,g,p,tr) in k.values()]
import math
# ---------------------------------------------------------------- air: a winter night, then nothing but flight
n_=noise(20,1); t=T(20); M.add('air',bp(n_,180,900)*(.55+.45*np.sin(2*np.pi*.11*t)*np.sin(2*np.pi*.043*t+1))*np.clip(t/.6,0,1)*np.interp(t,[0,7,11,20],[1,1,.45,.0]),0,.045)
# 0-8  one spark comes down (frames 12, 24, 37), on 4 the lantern takes
for f,m,g,p in((3,98,.07,-.4),(12,93,.10,-.2),(24,90,.10,-.3),(37,86,.12,0)): M.add('fx',box(m,2.2),F_(0,f),g,pan=p); M.add('fx',box(m+7,1.4),F_(0,f)+.07,g*.3,pan=p)
def fwoomp(v=1,d=1.4): t=T(d); return (lp(noise(d),420)*np.exp(-t/.22)*np.clip(t/.03,0,1)*2.2+.9*np.sin(2*np.pi*np.cumsum(58+36*np.exp(-t/.10))/SR)*np.exp(-t/.34))*v
M.add('fx',fwoomp(),F_(0,48),.34); [M.add('fx',fwoomp(1,.5),F_(0,48+k),g) for k,g in((8,.10),(15,.26))]; M.add('fx',whoosh(1.2,240,2600,.4,1.0),F_(0,46),.05)
for m,g in((50,.18),(57,.15),(62,.13),(66,.10)): M.add('pad',glow(m,5.2),F_(0,55),g*.8)
play(mel(A1,4.5),lambda m,d:box(m,2.4),'mb',.20)
for k in range(9): M.add('fx',bell(.8),F_(0,69)+k*.055,.055*math.exp(-abs(k-3)/4),pan=.3*(-1)**k)
M.add('fx',hp(noise(.7,1),2600)*np.exp(-T(.7)/.16),F_(0,70),.035)
# 8-14  three hops, a look at the sleeping machine
def hop(t,v=1): M.add('fx',modal([148,236,371,560],[1,.7,.4,.2],[.10,.07,.05,.03],.4)*v,t,.20); M.add('fx',lp(noise(.25),1300)*np.exp(-T(.25)/.03),t,.10*v); M.add('fx',bell(.7),t+.02,.055*v); M.add('fx',bell(.5),t+.10,.035*v,pan=.3)
for f,m in((13,69),(25,74),(37,78)): hop(F_(8,f)); st.append((F_(8,f),m-12,.12,84)); M.add('gz',pluck(m,.6,1,.6),F_(8,f),.16); M.add('mb',box(m+12,1.4),F_(8,f),.10); M.add('fx',whoosh(.4,400,1900,.5,.9),F_(8,f)-.36,.022,pan=-.3)
play(mel("3':.5 2':.5 1':.5 6:.5",12),lambda m,d:box(m,2.2),'mb',.17); play(mel("3':.5 2':.5 1':.5 6:.5",12),lambda m,d:pluck(m,.8,1,.62),'gz',.10,-.2)
for m,g in((55,.13),(59,.12),(62,.11),(69,.08)): M.add('pad',glow(m,3.4),t_(11.4),g*.8)
# 14-20  into the seat: thump, two ribbons, the snow blows off
s=F_(14,7); M.add('fx',modal([92,151,240,372],[1,.8,.5,.3],[.20,.14,.09,.06],.7),s,.32); M.add('fx',boom(.8,110,46,.18),s,.22); [M.add('fx',bell(.8),s+.03+k*.09,.06/(k+1)) for k in range(3)]; M.add('fx',modal([210,340,520],[1,.6,.4],[.08,.06,.04],.4),F_(14,14),.09)
for f,p in((17,-.5),(20,.5)): M.add('fx',whoosh(.45,500,4200,.55,.9),F_(14,f),.07,pan=p)
for f,p in((26,-.4),(27,.4)): M.add('fx',ban(1,620),F_(14,f),.11,pan=p); M.add('fx',cha(.5,.15,.04),F_(14,f),.05)
M.add('prop',props(3.2,lambda t:12+92*np.clip(t/1.5,0,1)**.9,lambda t:np.clip(t/.9,0,1)**1.2*np.interp(t,[0,1.6,3.2],[1,1,.0])),F_(14,22),.13)
M.add('fx',whoosh(1.3,300,6200,.35,1.1),F_(14,26),.12); M.add('fx',hp(noise(1.3,1),3000)*np.exp(-T(1.3)/.35),F_(14,28),.030)
SQ=[D,G,Am]; zheng(16,20,[G,Am],.060,2); pads(16,[G,Am],50); play(mel("5:.5 6:.5 1':.5 2':.5 3':.5 5':.5 6':.5 5':.5",16),dizi,'dz',.055,-.15); M.add('fx',riser(1.9,260,7600),t_(20)-1.9,.09)
for i in range(8): M.add('pc',paigu(150+12*i,.3+.07*i),t_(18+i*.25),.12,pan=-.3+.08*i)
# 20-24  off the jetty
M.add('fx',boom(2.0,118,36,.6),t_(20),.40); M.add('pc',cha(1.3,1.5,.45),t_(20),.09); M.add('fx',whoosh(1.6,260,4600,.4,1.1),t_(20)-.2,.13); pads(20,[G,Am],74,hi=True); bass(20,[G,Am]); zheng(20,24,[G,Am],.075); tune([*mel("1':1 2':1 3':1 5':1",20)],.55)
# 24-32  the river. the tune begins
def light_drums(b0,b1,g=1.0):
    for i in range(int((b1-b0)*2)):
        t=t_(b0+i*.5); M.add('pc',paigu((165,235,190,235)[i%4],.8),t,.10*g,pan=(-.3,.3)[i%2]); M.add('pc',cha(.5,.12,.035),t+B/4,.035*g,pan=.3); i%2 and M.add('pc',ban(1,1050),t,.045*g,pan=-.3)
        if i%4==0: M.add('kick',kick(.36,140,48,.2,.16),t,.26*g); kt.append(t)
Q1=[D,G,Bm,Am]; Q2=[D,Bm,G,Am]; Q3=[Bm,G,Em,Am]; Q4=[G,Am,D,D]
M.add('fx',boom(1.8,110,36,.5),t_(24),.28)
def soft(ev,g=1.0): play(ev,dizi,'dz',.115*g,-.15); play(ev,lambda m,d:yang(m,.9),'gz',.085*g,.3); play(ev,lambda m,d:box(m,1.6),'mb',.055*g); [fd.append((t,m,d*.98,int(84*g))) for t,m,d in ev]
soft(mel(A1+' '+A2,24)); pads(24,Q1,64); bass(24,Q1,.14); zheng(24,32,Q1,.070); light_drums(24,32,.8)
for i in range(14): M.add('fx',box(74+(0,2,4,7,9,12,14,16)[(i*5)%8]+12,1.2),t_(24.2)+i*.29,.030,pan=.8*math.sin(i*2.3))      # flowers opening one after another
# 32-40  carp
soft(mel(B1_+' '+B2_,32),1.1); pads(32,Q2,72,hi=True); bass(32,Q2,.16); zheng(32,40,Q2,.075); light_drums(32,40,1.0)
def splash(v=1): t=T(.9); return (hp(noise(.9,1),900)*np.exp(-t/.13)+.9*lp(noise(.9,1),700)*np.exp(-t/.07))*v
for t0,T0,H,g,p in((2,72,3.75,1.,-.5),(26,60,2.5,.7,.6),(24,44,.62,.45,-.3),(10,70,3.9,.35,-.6),(50,54,3.45,.8,.4)):
    q=math.sqrt(1-1/(1+H)); a,b=t0+T0*.5*(1-q),t0+T0*.5*(1+q); [M.add('fx',splash(),F_(32,f),.075*g*k,pan=p*sg) for f,k,sg in((a,1,1),(b,1.2,-1))]; M.add('fx',whoosh(1.2,280,2400,.5,1.0),F_(32,(a+b)/2)-.6,.055*g); [M.add('gz',pluck(m,.8,1,.7),F_(32,a)+k*.045,.055*g,pan=p) for k,m in enumerate((74,76,78,81,83,86,88,90))]
# 40-44  two more wake
for f,ms,p in((8,(81,85,88),.4),(18,(83,86,90),-.4)): M.add('fx',fwoomp(1,1.0),F_(40,f),.26,pan=p); [M.add('mb',box(m,2.2),F_(40,f)+k*.06,.13,pan=p) for k,m in enumerate(ms)]
pads(40,[Em,Am],58); M.add('fx',riser(2*B,260,9000),t_(42),.13)
for i in range(8): M.add('pc',dagu(.7,60,.9),t_(40+i*.5),.14+.012*i)
for i in range(16): M.add('pc',dagu(.35+.045*i,66,.4),t_(42)+i*B/8,.24); M.add('pc',cha(.25+.04*i,.2,.05),t_(42)+i*B/8,.045)
# 44-52  the mountains answer, one drum each
M.add('fx',daluo(1.0,3.6,122),t_(44),.22); M.add('fx',boom(2.4,120,33,.7),t_(44),.46); M.add('pc',cha(1.4,1.7,.5),t_(44),.10)
tune(mel(C1+' '+C2,44),.86,oct_=False); band_on(44,Q3,lv=.92); zheng(44,52,Q3,.06); groove(44,51.5,.85,gong=False)
for y in(46,50,62,78,84,108):
    f=lerp(-24,104,np.clip((y-20)/100,0,1)) if 'lerp' in globals() else -24+128*(y-20)/100; M.add('fx',boom(1.5,105,38,.5),F_(44,f),.24); M.add('fx',modal([146,220,293,440,587],[1,.8,.6,.4,.3],[.7,.6,.5,.3,.2],1.4),F_(44,f),.035,pan=(y%7-3)/5)
for i in range(4): M.add('pc',dagu(.7+.1*i,62,.5),t_(51.5)+i*B/8,.30)
# 52-62  the dragon
M.add('fx',daluo(1.2,4.4,112),t_(52),.31); M.add('fx',boom(2.6,125,31,.85),t_(52),.60); M.add('pc',cha(1.5,1.9,.55),t_(52),.13)
R1=[D,Bm,G,Am,Am]; tune(mel(A1+' '+A2,52),1.0); [br.append((t,m-12,d*.98,112)) for t,m,d in mel(A1+' '+A2,52)]; band_on(52,R1,lv=1.05); groove(52,60,1.05)
for i in range(16): M.add('pc',dagu(.95,52,.8),t_(52)+i*B/2,.15 if i%2 else .25)
for b,g in((53.2,.15),(55.8,.17),(58.4,.15)): M.add('fx',whoosh(1.4,140,1700,.5,1.2),t_(b)-.6,g,pan=(-1)**int(b)*.4)
tune(mel("5:.25 6:.25 1':.25 2':.25 3':.25 5':.25 6':.25 1'':.25",60),1.0); M.add('fx',riser(2*B,220,9500),t_(60),.19)
for i in range(16): M.add('pc',dagu(.45+.045*i,64,.4),t_(60)+i*B/8,.30); M.add('pc',cha(.3+.04*i,.2,.05),t_(60)+i*B/8,.055)
# 62-64  silence: the first four notes again, alone
play(mel("5:.5 6:.25 1':.25 2':1",62),lambda m,d:box(m,2.6),'solo',.30); M.add('solo',glow(57,1.3),t_(62.1),.07)
[M.add('solo',box(m,1.6),F_(62,f),g) for f,m,g in((17,93,.10),(20,98,.09),(23,102,.08))]; M.add('fx',whoosh(.75,700,6200,.9,.6),F_(62,24)-.75,.045)
# 64  the sun
s=F_(62,24); M.add('fx',boom(3.4,135,29,1.1),s,.85); M.add('fx',daluo(1.3,5.0,104),s,.34); M.add('pc',cha(1.6,2.4,.8),s,.17); M.add('fx',whoosh(2.0,220,5200,.25,1.2),s-.12,.18); M.add('kick',kick(.5,160,44,.35,.2),s,.6); kt.append(s)
sun=[(D[0],38),(G[0],43)]; band_on(64,sun,lv=1.08); [st.append((s,m,2*B,108)) for m in(38,50,57,62,66,69,74,78,81)]; [br.append((s,m,1.9*B,116)) for m in(50,57,62,66,69)]; tune(mel(A2,64),1.12); zheng(64,68,sun,.07)
for i in range(8): M.add('pc',dagu(1.0,56,1.0),t_(64+i*.5),.34 if i%2==0 else .2)
for k,m in enumerate((62,66,69,74,78,81,86,90,93,98)): M.add('gz',yang(m,1.1),s+k*.035,.085,pan=-.6+k*.13)
# 68-80  everybody. four words, four bursts of iron flower, last hit on 76
W1=[D,G,Am,D]; tune(mel("5':1 6':.5 5':.5 3':1 5':1 | 2':.5 3':.5 5':1 1':2",68),1.15); [br.append((t,m-12,d*.98,114)) for t,m,d in mel("5':1 6':.5 5':.5 3':1 5':1 | 2':.5 3':.5 5':1 1':2",68)]; band_on(68,W1,lv=1.1); groove(68,75.5,1.12); zheng(68,76,W1,.06)
for b in(68,76): M.add('fx',daluo(1.2,min(4,END-t_(b)),118),t_(b),.30); M.add('pc',cha(1.5,min(1.9,END-t_(b)),.55),t_(b),.13); M.add('fx',boom(min(2.6,END-t_(b)),122,33,.7),t_(b),.58)
for f in(12,24,36,48): M.add('fx',boom(.8,130,52,.18),F_(68,f),.22); M.add('mb',box(86+(0,4,7,12)[f//12-1],2.0),F_(68,f),.13)
for f,g in((1,1.),(25,.85),(49,1.),(85,.9)):
    for p in(-.6,.6): M.add('fx',pop(),F_(68,f)+.01,.17*g,pan=p); M.add('fx',crackle(1.5),F_(68,f)+.05,.075*g,pan=p); M.add('fx',whoosh(1.1,900,7000,.2,1.0),F_(68,f)-.05,.05*g,pan=p)
for i in range(4): M.add('pc',dagu(.7+.1*i,62,.5),t_(75.5)+i*B/8,.30)
E_=[(t_(76),m,1.2,106) for m in(38,50,57,62,66,69,74)]; st+=E_; br+=[(t_(76),m,.8,114) for m in(50,62,66,69)]; tune([(t_(76),74,.9)],1.15); M.add('pc',dagu(1.2,56,1.3),t_(76),.58); M.add('kick',kick(.42,150,48,.35,.17),t_(76),.42)
for k,m in enumerate((74,78,81,86,90,93,98)): M.add('gz',yang(m,1.4),t_(76)+k*.03,.08,pan=-.5+k*.16)
play(mel("5:.5 6:.25 1':.25 2':.5 1'':1",77.25,74),lambda m,d:box(m,2.4),'mb',.15)
# mix
M.add('orch',fluid(st,48,END),0,.58); M.add('br',fluid(br,61,END),0,.36); M.add('sn',fluid(sh,111,END),0,.20); M.add('dz',fluid(fd,73,END),0,.30)
for k,rt,w in(('mb',2.8,.42),('solo',3.4,.55),('pad',2.6,.4),('gz',1.8,.24),('dz',2.0,.28),('sn',1.6,.20),('fx',2.6,.24),('pc',1.4,.18),('orch',2.4,.32),('br',1.8,.24)): M.verb(k,rt,w)
M.duck('orch',kt,.28); M.duck('sub',kt,.5,.14); M.duck('br',kt,.2)
M.out(sys.argv[1],{'dz':1.12,'gz':1.2,'sn':.80,'mb':1.15},lufs=-14,eq=((45,-8),(70,-5),(120,-2.5),(220,0),(400,.5),(1500,1),(3000,1.5),(5000,3),(9000,4.5)),auto=((0,-6),(3.4,-7),(4.2,-6),(6.9,-5),(7.8,-1),(10,0),(12,2.2),(20,2.2),(22,1),(26,.6),(30.8,0),(31.1,-3),(31.9,-3),(31.96,1),(40,1)))
