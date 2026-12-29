"""Chinese New Year band in numpy: dizi, suona, plucked strings, dulcimer, big drum, row drums, gongs, cymbals, clappers; plus the jianpu reader."""
import sys,re; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from synth import *
F=lambda f:f/24; DEG={'1':0,'2':2,'3':4,'4':5,'5':7,'6':9,'7':11}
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
def pop(v=1): x=bp(noise(.5),200,2600)*np.exp(-T(.5)/.035)+.8*np.sin(2*np.pi*np.cumsum(60+90*np.exp(-T(.5)/.02))/SR)*np.exp(-T(.5)/.09); return x*v
def crackle(d=1.0): 
    x=np.zeros(int(d*SR)); r=np.random.default_rng(int(d*1000))
    for _ in range(70): i=int(r.random()**1.5*d*SR*.95); n=int(.004*SR); m=min(n,len(x)-i); x[i:i+m]+=(r.standard_normal(n)*np.exp(-np.arange(n)/(n*.25)))[:m]*r.random()
    return hp(x,2500)
