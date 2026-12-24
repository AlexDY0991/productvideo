"""Valentine's score: felt piano, a heartbeat, strings that open when the heart does. 96 BPM (15 frames a beat), 17.5 s. All synthesised or played from a GM sound font."""
import sys; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from synth import *
M=Mix(17.5); F=lambda f:f/24; B=lambda b:b*.625
# ---------------------------------------------------------------- piano: close, soft, a little uneven
rs=np.random.RandomState(4); P=[]
def pn(b,ms,d=2.5,v=52):
    for i,m in enumerate(ms): P.append((B(b)+.012*i+rs.uniform(0,.012),m,B(d),int(v+rs.uniform(-5,5))))
pn(1,(38,57),4,46); pn(1.5,(66,),2.5,50); pn(2,(69,),2,48); pn(2.5,(73,),2,52); pn(3,(76,),3,56); pn(4,(74,),1.5,46)          # "Table for one."
pn(5,(35,54),4,50); pn(5.5,(66,),2,50); pn(6,(69,),2,50); pn(6.5,(74,),2,54); pn(7,(78,),2.5,60); pn(8,(76,),1,48); pn(8.5,(74,),1,46)
pn(9,(31,50),3,50); pn(9.5,(62,),2,50); pn(10,(66,),2,52); pn(10.5,(69,),2,52); pn(11,(74,78),1.5,58)
pn(12,(33,52),2,54); pn(12.5,(64,),1,54); pn(13,(69,),1,56); pn(13.5,(71,),1,58); pn(14,(74,),1.2,52)
pn(16,(31,43,62,69,74),2.6,76); pn(17,(78,),1,66); pn(17.5,(81,),1,68); pn(18,(33,45,64,71,76),1.4,74)
pn(19,(26,38,57,66,74),4,82); pn(20,(78,),1,64); pn(20.5,(81,),1,66); pn(21,(83,),1,68); pn(21.5,(86,),1.5,72); pn(22,(81,),1,60); pn(23,(35,47,62,66,78),2,66); pn(24,(31,43,59,66,76),1,66); pn(24.5,(33,45,61,69,76),.5,66)
pn(25,(26,38,57,66,74,78),3.4,84); pn(26,(81,),1,54); pn(26.5,(86,),1.4,54); pn(27,(90,),1.2,48)
x=fluid(P,0,17.5); x=lp(x,2600,1)*.8+x*.25; M.add('pno',x,0,1.35)
# felt and wood of the keys
for t,m,d,v in P: M.add('pno',lp(noise(.05),900)*np.exp(-T(.05)/.008),t,.006*v/60)
# ---------------------------------------------------------------- strings: a held breath, then open
st=[]
for b,ms,d,v in((5,(54,62),4,34),(9,(50,59,66),3,38),(12,(52,57,64),2.2,42),(16,(43,50,59,66),2,74),(18,(45,52,61,69),1.05,80),(19,(38,50,57,66,74),4.05,92),(23,(47,54,62,71),1.05,82),(24,(43,50,59,67),.55,82),(24.5,(45,52,61,69),.55,84),(25,(38,50,57,66,74,81),3.2,90)): st+=[(B(b),m,B(d),v) for m in ms]
M.add('str',fluid(st,48,17.5),0,.50); M.add('str',fluid([(t,m-12,d,v-12) for t,m,d,v in st if m<56 and t>=B(16)],43,17.5),0,.34)
for i,m in enumerate((74,81,86,90,93,98,102)): M.add('bell',modal([m2f(m),2.0*m2f(m),3.01*m2f(m)],[1,.35,.12],[1.6,.9,.4],3,.002),B(19)+F(18)+i*.075,.030,pan=-.6+.2*i)
for i,m in enumerate((78,81,86,93)): M.add('bell',modal([m2f(m),2.0*m2f(m),3.01*m2f(m)],[1,.35,.12],[1.8,1.0,.4],3,.002),B(25)+i*.10,.030,pan=.5-.3*i)
# ---------------------------------------------------------------- heartbeat, from the empty seat to the heart
def beat(v=1,d=.5): t=T(d); ph=2*np.pi*np.cumsum(44+38*np.exp(-t/.02))/SR; return np.tanh(1.5*np.sin(ph)*np.exp(-t/.10))*v
for b,v in((9,.6),(10,.7),(11,.8),(12,.9),(13,1.0),(19,.95),(20,.9),(21,.9),(22,.85),(23,.85),(24,.85),(25,1),(26,.7),(27,.5)): M.add('hb',beat(v),B(b),.30); M.add('hb',beat(v*.62),B(b)+.17,.25)
# ---------------------------------------------------------------- sounds you can see
def match(d=.9): t=T(d); n=noise(d); return (bp(n,1800,7000)*np.exp(-t/.05)*.9+bp(n,300,2400)*np.minimum(t/.05,1)*np.exp(-np.maximum(t-.08,0)/.20)*.8)
M.add('fx',match(),F(1),.16,pan=-.15)
fl=noise(F(222)); M.add('fx',bp(fl,120,700)*lp(np.abs(noise(F(222))),6)*np.interp(T(F(222)),[0,.6,1.2,6,F(222)],[0,1,.7,.5,.9]),0,.05,pan=-.1)      # the flame breathes
air=noise(17.5,1); M.add('fx',bp(air,180,1400)*np.interp(T(17.5),[0,3,8,F(240),F(262),F(300),F(420)],[.5,.7,.6,1,3.2,1.6,.7]),0,.010)               # dusk air over water
def rotors(d,f0,f1,lv):                                                                                                            # eight soft blades: spool, lift, away
    t=T(d); r=np.random.RandomState(2); f=np.interp(t,*f0); L=np.zeros((2,len(t)))
    for i in range(8):
        g=f*(1+.03*(r.rand()-.5))*(1+.006*np.sin(2*np.pi*(1.1+r.rand())*t+i)); ph=2*np.pi*np.cumsum(g)/SR; s=sum(a*np.sin(k*ph+r.rand()*6) for k,a in((1,1),(2,.4),(3,.2),(4,.1))); p=r.rand(); L+=np.stack([s*np.cos(p*np.pi/2),s*np.sin(p*np.pi/2)])
    return lp((L*.15+bp(noise(d,1),300,3200)*.40),3400,1)*np.interp(t,*lv)
s=F(195); d=17.5-s; M.add('rot',rotors(d,([0,F(30),F(50),F(90),d],[14,70,104,112,104]),None,([0,F(8),F(30),F(48),F(92),F(150),d],[0,.25,.75,1.0,.55,.16,.03])),s,.115)
M.add('fx',whoosh(.7,300,2600,.35,.9),F(217),.20,pan=.2); t_=T(.5); M.add('fx',bp(noise(.5),500,3200)*np.exp(-np.maximum(t_-.03,0)/.09)*np.minimum(t_/.03,1),F(222),.12,pan=-.1)   # the flame goes out
M.add('fx',boom(2.6,72,33,.8),F(240),.34); M.add('fx',riser(F(30),200,5200),F(210),.045); M.add('fx',riser(F(42),180,6500),F(243),.040); M.add('fx',boom(2.8,64,31,1.0),B(19),.26); M.add('fx',boom(2.0,60,33,.7),B(25),.16)
for i in range(16): M.add('fx',bp(noise(.05),2600,9000)*np.exp(-T(.05)/.006),F(214)+i*.055+.02*np.sin(i*7),.018,pan=np.sin(i*2.3)*.8)                    # petals
M.verb('pno',2.4,.22); M.verb('str',2.8,.30); M.verb('bell',3.2,.5); M.verb('fx',1.8,.15)
M.duck('str',[B(b) for b in range(19,28)],.18)
M.out(sys.argv[1],lufs=-15,fade=.9,eq=((45,-2),(70,0),(120,0),(400,0),(1500,1),(4000,2),(9000,3)),auto=((0,12),(B(4.6),13),(B(5),9),(B(8.5),8),(B(9),4),(B(12),2.5),(F(222),-1.5),(F(236),-3),(F(240),1),(B(19),1),(17.5,0)))
