"""Score of the second Spring film: own arrangement of "Jin She Kuang Wu" (Golden Snake Dance; Nie Er, 1934, public domain). 144 BPM, one beat = 10 frames, 78 beats = 32.5 s. Gongs and drums from the first frame, no pause anywhere."""
import sys; sys.path[:0]=['/home/user/productvideo/cg2027/spring','/home/user/productvideo/cg2027/lib']
import band; from band import *
B=60/144; band.b2s=B; M=Mix(32.5); t_=lambda b:b*B; fb=lambda f:(f-1)/24      # beats -> s ; film frame (1-based) -> s
def ln(txt,b0,root=74): return [(t_(b0)+t*B,m,d*B) for t,m,d in parse(txt,root)]
def play(ev,fn,bus,g,pan=0,tr=0,b0=0):
    for t,m,d in ev: M.add(bus,fn(m+tr,d),t,g*(1.14 if abs((t/B)%1)<1e-3 or abs((t/B)%1-1)<1e-3 else .90),pan)
st=[];br=[];sh=[];fd=[];kt=[]; SEG=[(0,A,4,0)]
def bell(v=1): r=np.random.default_rng(int(rng.integers(1e6))); f=3100*(1+r.uniform(-.03,.03)); return modal([f,f*1.49,f*2.13,f*2.9],[1,.7,.4,.25],[.10,.07,.05,.03],.35,.0006)*v
def knock(v=1): return (modal([88,143,214,335,520],[1,.8,.55,.35,.2],[.16,.12,.08,.05,.03],.6,.001)+.5*lp(noise(.6),900)*np.exp(-T(.6)/.02))*v
def cracks(d,rate,seed=0):
    """a string of firecrackers: sharp reports of different size on top of each other"""
    r=np.random.default_rng(seed); x=np.zeros((2,int((d+.4)*SR))); t=0
    while t<d:
        n=int(.09*SR); q=np.arange(n)/SR; a=r.uniform(.35,1)**1.4; c=r.uniform(500,1500); s=(bp(r.standard_normal(n),c,min(c*7,15000))*np.exp(-q/r.uniform(.005,.013))+.6*np.sin(2*np.pi*(150+r.uniform(0,90))*q*np.exp(-q/.05))*np.exp(-q/.022))*a; i=int(t*SR); p=r.uniform(0,1); x[0,i:i+n]+=s*np.cos(p*np.pi/2); x[1,i:i+n]+=s*np.sin(p*np.pi/2); t+=r.exponential(1/rate)
    return x
def groove(b0,b1,lv=1.0,cym=True,gong=True,kickon=True):
    """gongs and drums of a street parade: dong - ge dong - qiang"""
    n=int(round((b1-b0)*2))
    for i in range(n):
        b=b0+i*.5; t=t_(b); on=i%2==0; bar=(i//2)%4
        if on:
            M.add('pc',dagu(1,60 if bar%2==0 else 66),t,.34*lv); 
            if kickon: M.add('kick',kick(.36,160,50,.35,.14),t,.30*lv); kt.append(t)
            if bar%2: M.add('pc',clap(),t,.075*lv); M.add('pc',xiaoluo(),t,.085*lv if gong else 0,pan=.25)
            M.add('pc',bell(),t,.035*lv,pan=-.4)
        else:
            if cym: M.add('pc',cha(1,.32,.07),t,.090*lv,pan=.3)
            M.add('pc',ban(1,1050),t,.065*lv,pan=-.3); M.add('pc',dagu(.8,72,.6),t,.13*lv)
        for k,g in((.25,.085),(.375,.055) if i%4==3 else (.25,0)): M.add('pc',paigu(235 if on else 190,.8),t+k*B,g*lv,pan=-.4)
def band_on(b0,chords,lead='all',tr=0,lv=1.0):
    for i,(ch,bs) in enumerate(chords):
        t=t_(b0+2*i); d=2*B*1.01
        for n in ch: st.append((t,n+tr,d,int(88*lv)))
        for n in ch[-2:]: st.append((t,n+12+tr,d,int(74*lv)))
        for k in range(4): M.add('bs',pluck(bs+tr+(0,12,7,12)[k],.45,1,.42),t+k*B/2,.18*lv); br.append((t+k*B/2,bs+tr+(12,12,19,12)[k],.18,int((100,78,94,80)[k]*lv)))
        M.add('sub',np.sin(2*np.pi*float(m2f(bs+tr))*T(2*B*.95))*env(int(2*B*.95*SR),.01,.5,.5,.06),t,.13*lv)
D=((50,57,62,66),38); G=((55,59,62,67),43); Am=((57,61,64,69),45); Bm=((59,62,66,71),47); Em=((52,55,59,64),40)
def tune(ev,full=1.0,oct_=True,tr=0):
    play(ev,suona,'sn',.100*full,.12,tr); play(ev,dizi,'dz',.115,-.18,tr+(12 if oct_ else 0)); play(ev,lambda m,d:pluck(m,.45,1,.82),'gz',.155,-.3,tr); play(ev,lambda m,d:yang(m,.6),'gz',.090,.35,tr)
    for t,m,d in ev: sh.append((t,m+tr,d*.95,88)); fd.append((t,m+tr-(12 if m>78 else 0),d*.98,84))
# ---------------------------------------------------------------- beats 0-4: three knocks and a half on the red door, then it flies open
M.add('fx',daluo(.7,3.0,104),0,.20)
for i,b in enumerate((0,1,2,2.5)):
    M.add('fx',knock(),t_(b),.55+.10*i); M.add('pc',dagu(1.1,56+2*i,1.2),t_(b),.55); M.add('fx',modal([1240,1870,2630,3500],[1,.6,.4,.3],[.12,.09,.06,.04],.4),t_(b)+.035,.040); M.add('pc',cha(1,.5,.12),t_(b),.12); M.add('kick',kick(.42,150,48,.35,.17),t_(b),.35)
for i,b in enumerate(np.arange(.25,3,.25)): M.add('pc',paigu(165+8*i,.35+.05*i),t_(b),.15,pan=-.35+.06*i) if b%.5 else M.add('pc',ban(1),t_(b),.07,pan=.3)
M.add('fx',riser(1.2,260,9000),t_(3)-1.2,.16); Mm=[(t_(b),62+k,.20,100) for b in(0,1,2,2.5) for k in(0,12,-12)]; br+=Mm; st+=[(0,50,t_(3),60),(0,57,t_(3),60),(t_(2),62,B,72)]
M.add('fx',boom(2.6,120,33,.8),t_(3),.62); M.add('fx',daluo(1.15,4.0,126),t_(3),.30); M.add('pc',cha(1.5,1.8,.55),t_(3),.13); M.add('fx',whoosh(1.5,320,5200,.35,1.1),t_(3)-.10,.20); M.add('fx',modal([96,151,233,360],[1,.7,.5,.3],[.3,.2,.14,.08],.8),t_(3)+.02,.16)
for p,dt in((-.6,.02),(.6,.05),(-.2,.10)): M.add('fx',pop(),t_(3)+dt,.22,pan=p); M.add('fx',crackle(1.0),t_(3)+dt+.08,.06,pan=p)
for k,m in enumerate((62,66,69,74,78,81,86,90,93)): M.add('gz',yang(m,.9),t_(3)+k*B/9,.075,pan=-.6+k*.14)
play(ln("56",3,74),suona,'sn',.10,.12)
# ---------------------------------------------------------------- beats 4-20: the theme, three goats on their drums; from 16 the firecrackers join in
tune(ln(A,4)); band_on(4,[D,D,G,D,G,Am,Bm,Am]); groove(3,20)
for b in(4,12): M.add('fx',daluo(.9,3.2,124),t_(b),.20)
FWK=[(fb(s),p) for s,p in((68,-.6),(78,.6),(92,-.7),(106,.7),(122,-.4),(136,.4))]
M.add('ck',cracks(t_(4.6),17,4),t_(15.9),.30); M.add('ck',cracks(t_(4.2),11,9),t_(16.1),.24,)
# ---------------------------------------------------------------- beats 20-24: drum break, both sticks, every half beat
M.add('fx',daluo(1.0,3.0,120),t_(20),.24)
for i in range(16):
    b=20+i*.25; ac=1 if i%2==0 else .42; M.add('pc',dagu(1.1 if i%4==0 else .9,58 if i%4==0 else 68 if i%2==0 else 92,.9),t_(b),.52*ac,pan=.12*(-1)**(i//2)); M.add('pc',paigu((250,210,180,150)[(i//2)%4],.9),t_(b),.17*ac,pan=.4*(-1)**(i//2)); M.add('pc',ban(1,900),t_(b),.06)
    if i%4==0: M.add('kick',kick(.42,155,50,.35,.16),t_(b),.42); kt.append(t_(b)); M.add('pc',cha(1,.4,.09),t_(b),.10)
    if i%4==2: M.add('pc',xiaoluo(),t_(b),.09,pan=.25)
for i in range(8): M.add('pc',dagu(.5+.06*i,66,.4),t_(23)+i*B/8,.26); M.add('pc',cha(.35+.06*i,.2,.05),t_(23)+i*B/8,.055)
for b,ch in((20,D),(22,G),(23,Am)): st+=[(t_(b),n,B*(2 if b<23 else 1),86) for n in ch[0]]; br+=[(t_(b),n,.22,108) for n in(ch[1]+12,ch[1]+24)]+[(t_(b+.5),n,.16,96) for n in(ch[1]+12,ch[1]+24)]; [M.add('bs',pluck(ch[1]+(0,12)[k%2],.4,1,.42),t_(b)+k*B/2,.17) for k in range(4 if b<23 else 2)]
play(ln("0 11/55|0 11/1'5",20,74),suona,'sn',.085,.12); play(ln("0 11/55|0 11/1'5",20,74),dizi,'dz',.09,-.15,12)
# ---------------------------------------------------------------- beats 24-38: run, jump in, rotors up. call and answer
call=ln(B1,24)+ln(B2,32); ans=ln(B1r,28)+ln(B2r,34); tune(call); play(ans,dizi,'dz',.13,.2,12); play(ans,lambda m,d:pluck(m,.5,1,.82),'gz',.17,-.25); play(ans,suona,'sn',.075,.15); play(ans,lambda m,d:yang(m,.7),'gz',.10,.35); fd+=[(t,m,d,86) for t,m,d in ans]
band_on(24,[D,G,D,Am,G,D,Am]); groove(24,37)
for b in(24,29,34): M.add('fx',daluo(.8,2.6,130),t_(b),.17)
for s in(0,5,9):       # three goats, two leaps each
    for f0 in(4+s,26+s): M.add('fx',whoosh(.42,600,3400,.45,.9),fb(240+f0+4),.06,pan=(0,-.5,.5)[(0,5,9).index(s)]); [M.add('fx',ban(1,520),fb(240+f0+dt),.10) for dt in(0,2)]
for f,g in((298,1.0),(348,1.0)): M.add('fx',boom(1.0,120,46,.22),fb(f),.40*g); M.add('fx',modal([210,340,515,830],[1,.7,.5,.3],[.22,.16,.11,.07],.7),fb(f),.085); M.add('fx',bell(),fb(f)+.03,.09); M.add('fx',bell(),fb(f)+.12,.06)
for k,m in enumerate((86,93)): M.add('fx',yang(m,.9),fb(312+2*k),.05,pan=.3); M.add('fx',yang(m,.9),fb(357+2*k),.05,pan=-.3)
M.add('prop',props(8.0,lambda t:14+96*np.clip(t/1.3,0,1)**.9,lambda t:np.clip(t/.8,0,1)**1.2*(.62+.38*np.clip((t-2.3)/.5,0,1))),fb(314),.17)
M.add('fx',riser(2*B,260,9500),t_(36),.17)
for i in range(16): M.add('pc',dagu(.45+.04*i,64,.4),t_(37)+i*B/16,.24)
# ---------------------------------------------------------------- beats 38-54: up, everybody; at 46 the dragon
tune(ln(C,38),1.05); band_on(38,[D,D,G,Em,G,Am,Bm]); groove(38,52,1.05)
for b in(38,46): M.add('fx',daluo(1.1,3.8,122),t_(b),.27); M.add('pc',cha(1.5,1.7,.5),t_(b),.11); M.add('fx',boom(2.4,120,33,.7),t_(b),.50)
M.add('fx',whoosh(1.4,280,4600,.4,1.1),t_(38)-.2,.16)
for b,g in((46.3,.16),(49.2,.20),(52.4,.15)): M.add('fx',whoosh(1.2,160,1900,.5,1.2),t_(b)-.5,g)     # the dragon's body goes by
for i in range(16): M.add('pc',dagu(.9,52,.8),t_(46)+i*B/2,.16 if i%2 else .24)
tune(ln("5 55/6 11",52),1.0); band_on(52,[Am]); groove(52,54,1.05)
# ---------------------------------------------------------------- beats 54-60: straight at us
tune(ln("4 22/2 44|5 55/5 66|1' 1'1'/6 1'1'",54),1.08); band_on(54,[G,Am,Bm]); groove(54,59.5,1.08); M.add('fx',daluo(.9,2.6,126),t_(54),.20)
M.add('prop',props(1.5,lambda t:104+16*np.exp(-((t-.95)/.3)**2),lambda t:np.exp(-((t-.95)/.42)**2)*1.1,3),t_(60)-1.35,.20); M.add('fx',riser(3*B,240,9500),t_(57),.18); M.add('fx',yang(98,1.0),fb(580),.07); M.add('fx',yang(105,1.0),fb(582),.05)
for i in range(16): M.add('pc',dagu(.45+.04*i,64,.4),t_(59)+i*B/16,.26); M.add('pc',cha(.3+.03*i,.2,.05),t_(59)+i*B/16,.05)
# ---------------------------------------------------------------- beats 60-78: three goats bow, the title lands; the theme a tone higher, last hit on 76
tune(ln(A,60),1.12,tr=2); band_on(60,[D,D,G,D,G,Am,Bm,Am],tr=2,lv=1.05); groove(60,76,1.08)
for b in(60,68,76): M.add('fx',daluo(1.15,min(4,32.5-t_(b)),122),t_(b),.29); M.add('pc',cha(1.5,min(1.9,32.4-t_(b)),.55),t_(b),.12); M.add('fx',boom(min(2.6,32.5-t_(b)),122,33,.7),t_(b),.55)
for f,g in((611,.30),(621,.26),(631,.16),(641,.24)): M.add('fx',boom(.9,130,50,.2),fb(f)+.12,g); M.add('fx',yang(86,1.2),fb(f)+.12,.07); M.add('fx',yang(93,1.2),fb(f)+.14,.05)      # lines of the title snap into place
E_=[(t_(76),m,.75,104) for m in(52,59,64,68,71,76)]; st+=E_; br+=[(t_(76),m,.5,112) for m in(52,64,68,71)]; tune([(t_(76),76,.70)],1.1)
M.add('pc',dagu(1.2,56,1.3),t_(76),.55); M.add('kick',kick(.42,150,48,.35,.17),t_(76),.42)
for k,m in enumerate((76,80,83,88,92,95,100)): M.add('gz',yang(m,.8),t_(76)+k*.03,.075,pan=-.5+k*.16)
FWK+=[(fb(380+s),p) for s,p in((2,.6),(14,-.4),(26,.4),(38,-.7),(48,.7),(58,0))]+[(fb(460+s),p) for s,p in((2,.6),(16,-.4),(30,.5),(44,-.7),(56,.7))]+[(fb(540+s),p) for s,p in((4,.6),(18,.3),(32,-.4))]+[(fb(600+s),p) for s,p in((8,.6),(22,-.5),(38,.5),(60,-.7),(78,.7),(100,-.6),(120,.6),(140,-.7),(156,.7))]
for i,(t,p) in enumerate(FWK): M.add('fx',pop(),t+.03,.135,pan=p); M.add('fx',crackle(.9+.01*i),t+.14,.055,pan=p); M.add('fx',whoosh(.4,900,3800,.8,.5),t-.36,.030,pan=p)
for f in(92,132,383,414,602,722): 
    for p in(-.7,.7): M.add('fx',pop(),fb(f)+.01,.15,pan=p)
M.add('ck',cracks(1.6,12,21),t_(72.4),.13)
M.add('orch',fluid(st,48,32.5),0,.60); M.add('br',fluid(br,61,32.5),0,.36); M.add('sn',fluid(sh,111,32.5),0,.26); M.add('dz',fluid(fd,110,32.5),0,.30)
for k,rt,w in(('gz',1.6,.20),('dz',1.8,.24),('sn',1.4,.17),('fx',2.2,.20),('pc',1.1,.14),('orch',2.0,.30),('br',1.5,.20),('ck',.9,.14)): M.verb(k,rt,w)
M.duck('orch',kt,.32); M.duck('sub',kt,.5,.14); M.duck('br',kt,.22)
M.out(sys.argv[1],{'dz':1.15,'gz':1.25,'pc':1.0,'sn':1.08,'ck':1.0},lufs=-14,eq=((45,-9),(70,-6),(120,-3),(220,0),(400,.5),(1500,1.5),(3000,1.5),(5000,3),(9000,4.5)))
