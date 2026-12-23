# 纯代码合成：倒计时脉冲（D 小调）→ 0 点静默 → D 大调《Auld Lang Syne》（苏格兰传统民谣，公版）。120 BPM 4/4，1 拍 = 0.5 s
import numpy as np,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=28.0;N=int(SR*(D+2));rs=np.random.default_rng(11);B=.5
bus={k:np.zeros((N,2)) for k in('mus','drm','fx')}
f=lambda m:440*2**((m-69)/12);T=lambda d:np.arange(int(d*SR))/SR
def put(x,t,g=1,pan=0,b='mus'):
    i=int(round(t*SR))
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]
    if not len(x):return
    a=(pan+1)*np.pi/4;y=x[:,None]*np.array([np.cos(a),np.sin(a)])*1.414 if x.ndim==1 else x
    bus[b][i:i+len(y)]+=y*g
def filt(x,k,fc,o=2):return sosfilt(butter(o,np.array(fc)/(SR/2),k,output='sos'),x,axis=0)
def env(t,a,d,r):return np.minimum(1,t/a)*np.where(t>d,np.exp(-(t-d)/r),1)
noise=lambda d:rs.standard_normal(int(d*SR))
def saw(m,d,a=.02,r=.12,cut=2600,n=6,det=.004):
    t=T(d+r*4);o=np.zeros((len(t),2));w=f(m)
    for k in range(n):
        s=2*((w*(1+(k-(n-1)/2)*det)*t+rs.random())%1)-1;p=.5+.8*(k/(n-1)-.5);o+=s[:,None]*[1-p,p]
    return filt(o,'low',cut)*env(t,a,d,r)[:,None]*.12
def pluck(m,d=.5,br=1.0):t=T(d);w=2*np.pi*f(m);return sum(np.sin(w*h*t)*np.exp(-t*(6+4.5*h))/h**1.1 for h in range(1,9))*.34*br*np.minimum(1,t/.002)
def bell(m,d=2.6):t=T(d);w=2*np.pi*f(m);return (np.sin(w*t+1.1*np.exp(-t*9)*np.sin(w*3.5*t))*np.exp(-t*2.2)+.22*np.sin(2*w*t)*np.exp(-t*4))*.26*np.minimum(1,t/.002)
def brass(m,d,a=.05):t=T(d+.5);w=2*np.pi*f(m);e=env(t,a,d,.12);return sum(np.sin(w*h*t*(1+.0008*h)+h)*np.exp(-(h-1)*(1-.62*e)*.55)/h**.55 for h in range(1,12))*e*.11
def choir(m,d,a=.25):
    t=T(d+1.2);o=np.zeros((len(t),2))
    for k in range(4):
        w=f(m)*(1+(k-1.5)*.003);ph=2*np.pi*np.cumsum(w*(1+.005*np.sin(2*np.pi*(4.8+.3*k)*t+k*2)))/SR
        for h in range(1,14):
            F=w*h
            if F>5000:break
            A=np.exp(-((F-700)/170)**2)+.6*np.exp(-((F-1120)/190)**2)+.22*np.exp(-((F-2700)/320)**2)+.25*np.exp(-((F-350)/160)**2);o[:,k%2]+=A*np.sin(h*ph+k*h)
    return o*env(t,a,d,.35)[:,None]*.085
def sub(m,d,g=1):t=T(d+.1);return np.tanh(np.sin(2*np.pi*f(m)*t)*1.6)*env(t,.006,d,.03)*.34*g
def kick(g=1,d=.6):t=T(d);return (np.sin(2*np.pi*(46*t+130*(1-np.exp(-t*34))/34))*np.exp(-t*7)+.12*filt(noise(d),'high',2500)*np.exp(-t*160))*.85*g
def clap(d=.35):
    t=T(d);e=sum(np.where(t>=q,np.exp(-(t-q)*(90 if q<.02 else 17)),0) for q in(0,.010,.021));return filt(noise(d),'band',[900,5200])*e*.26
def hat(o=False):d=.28 if o else .07;t=T(d);return filt(noise(d),'high',7500)*np.exp(-t*(14 if o else 60))*.15
def cym(d=3.2):t=T(d);return filt(noise(d),'high',4000)*np.exp(-t*1.5)*.26
def boom(d=2.2):t=T(d);return (np.sin(2*np.pi*(34*t+70*(1-np.exp(-t*12))/12))*np.exp(-t*1.9)+.25*filt(noise(d),'low',420)*np.exp(-t*4))*1.0
def rise(d,a=300,b=7000):
    n=noise(d);o=np.zeros_like(n);K=24;L=len(n)//K
    for k in range(K):
        c=a*(b/a)**(k/(K-1));o+=filt(n,'band',[c*.75,min(c*1.3,20000)],1)*np.clip(1-abs(np.arange(len(n))-(k+.5)*L)/(L*1.2),0,1)
    return o*np.linspace(0,1,len(n))**2*.55
def whoosh(d,c=900,pk=.5):t=T(d)/d;e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6);return filt(noise(d),'band',[c*.45,c*2.2],1)*e*.6
def clack(s=1.0,d=.5):  # 翻牌：s 越大越沉
    t=T(d);x=filt(noise(d),'band',[700/s,3800/s])*np.exp(-t*62/s)*.9+np.sin(2*np.pi*210/s*t)*np.exp(-t*30/s)*.7+np.sin(2*np.pi*640/s*t+1)*np.exp(-t*55/s)*.35;k=int(.021*s*SR);y=x.copy();y[k:]+=.45*x[:-k];return y*.6
def flick(d=.05):t=T(d);return (filt(noise(d),'band',[1600,7000])*np.exp(-t*170)+np.sin(2*np.pi*1150*t)*np.exp(-t*210)*.35)*.5
def click(p=1):t=T(.09);return (np.sin(2*np.pi*1900*p*t)*np.exp(-t*90)+filt(noise(.09),'high',2500)*np.exp(-t*120)*.8)*.5
# —— 0–4 等待：低音、秒针、远处动机 ——
for m in(38,45,50):put(saw(m,3.9,1.2,.4,500),0,.55)
put(choir(62,3.4,1.4),.3,.5);put(choir(57,3.4,1.4),.3,.45)
for q in range(8):put(click(.8 if q%2 else 1.0),q*B,.22+.03*q,(-.35,.35)[q%2],'fx')
for m,s in((57,1.5),(62,2.0),(62,2.75),(62,3.0),(66-1,3.5)):put(bell(m+12),s,.42,.15)
put(rise(1.2,200,4000),2.8,.4,0,'fx')
# —— 4–6 起飞准备：每拍一个动作 ——
for i,h in enumerate((4.0,4.5,5.0,5.5)):put(kick(.9),h,.8,0,'drm');put(sub(38,.32),h,.8)
put(clack(.55),4.16,.8,0,'fx');put(click(1.2),4.6,.9,.2,'fx');tt=T(.35);put(np.sin(2*np.pi*np.cumsum(600+900*(tt/.35)**.5)/SR)*np.exp(-tt*7)*.10,4.6,1,.2,'fx')
for q in range(16):put(pluck([50,57,62,57][q%4]),4+q*.125,.30+.02*q,.3*(-1)**q)
put(rise(1.4,250,8000),4.6,.6,0,'fx');put(whoosh(.9,700,.2),5.5,1.0,0,'fx')
# —— 6–11 倒计时：10…1 ——
bass=[38,38,36,36,34,34,33,33,38,38]
for k in range(10):
    t=6+k*B;b=bass[k];put(kick(1),t,.95,0,'drm');put(clack(1.15-.02*k),t+(.42 if k not in(6,7) else .20)+.0,.80,(-.5,.5)[k%2],'fx')
    for q in range(4):put(sub(b,.10,1),t+q*.125,.72);put(hat(q==2),t+q*.125,.6+.05*k,.25,'drm')
    for q in range(4):put(pluck([b+24,b+31,b+36,b+31+(5 if k%2 else 3)][q],.4,1+.05*k),t+q*.125,.42+.03*k,.45*(-1)**q)
    if k%2:put(clap(),t,.55,0,'drm')
    for m in(b+24,b+31):put(saw(m,.42,.01,.05,900+260*k),t,.55)
    put(brass(62+[0,0,1,1,3,3,5,5,7,7][k]+(12 if k>7 else 0),.16),t,.75+.05*k);put(bell(74+[0,0,1,1,3,3,5,5,7,7][k],.9),t,.4)
    put(whoosh(.36,1500,.6),t+.22,.6,(.7,-.7)[k%2],'fx')
put(rise(2.0,200,6000),9.0,.45,0,'fx')
# —— 11–13 冲向 2026 ——
put(boom(1.6),11,.6);put(cym(2),11,.4,0,'drm')
for q in range(16):
    t=11+q*.125;put(sub(38+(q//4)*1,.09),t,.7);put(pluck([62,65,69,74][q%4]+(q//8)*2,.35,1.2),t,.45+.02*q,.4*(-1)**q)
    if q%2==0 or q>=8:put(kick(.8,.3),t,.35+.03*q,0,'drm')
for m in(50,57,62,65,69):put(saw(m,1.94,.6,.03,3200),11,.7)
put(rise(2.0,250,9500),11.0,1.0,0,'fx');put(whoosh(1.0,1100,.75),12.0,1.0,.4,'fx')
# —— 13–14 零点：抽空，只剩两声秒针 + 翻页下坠 ——
put(click(.9),13.0,1.1,0,'fx');put(click(.75),13.5,1.1,0,'fx');put(boom(.7),13.0,.18);put(whoosh(.34,420,.92),13.67,1.6,0,'fx')
# —— 14 翻页触底：大调 ——
put(clack(3.2,1.4),14.0,1.5,0,'fx');put(clack(2.2,.8),14.11,.45,0,'fx');put(boom(2.6),14,1.25);put(cym(4),14,.9,0,'drm')
ch={14:(38,(62,66,69)),15:(38,(62,66,69)),16:(45,(61,64,69)),17:(45,(61,64,67)),18:(38,(62,66,69)),19:(42,(62,66,69)),20:(43,(62,67,71)),21:(43,(62,67,71)),22:(38,(62,66,69)),23:(42,(62,66,69)),24:(45,(61,64,69)),25:(45,(61,64,67)),26:(38,(62,66,69,74))}
for t0,(b,c) in ch.items():
    last=t0==26;d=1.7 if last else .98
    for m in c:put(saw(m,d,.02,.10 if not last else .4,3000 if t0<23 else 3600),t0,.62);put(saw(m-12,d,.02,.1,1500),t0,.42);put(choir(m,d,.08),t0,.45)
    if not last:
        for q in range(8):
            if q%4:put(sub(b if q!=6 else b+7 if b<43 else b-5,.10),t0+q*.125,.72)
            put(hat(q%4==2),t0+q*.125,.8,.25,'drm');put(pluck([c[0],c[1],c[2],c[1]+12][q%4]+12,.4),t0+q*.125,.30,.5*(-1)**q)
        for q in range(2):put(kick(1),t0+q*B,1.0,0,'drm')
        put(clap(),t0+B,.8,0,'drm')
    else:put(sub(38,1.6),t0,.8);put(boom(2.6),t0,.9);put(cym(3),t0,.6,0,'drm')
def lead(m,s,l):
    d=l*B;put(saw(m+12,d*.94,.012,.09,5200,5,.0035),s,.75);put(brass(m,d*.92),s,.85);put(bell(m+12,2.2),s,.55,.12);put(choir(m+12,d*.9,.04),s,.38)
lead(57,13.5,.0001) if False else None
mel=[(62,14,1.5),(62,14.75,.5),(62,15,1),(66,15.5,1),(64,16,1.5),(62,16.75,.5),(64,17,1),(66,17.5,1),(62,18,1.5),(62,18.75,.5),(66,19,1),(69,19.5,1),(71,20,3),(71,21.5,1),
     (69,22,1.5),(66,22.75,.5),(66,23,1),(62,23.5,1),(64,24,1.5),(59,24.75,.5),(59,25,1),(57,25.5,1),(62,26,3.2)]
for m,s,l in mel:lead(m+(0),s,l)
for h,c in((15.1,-.6),(16.3,.6),(17.9,-.4),(18.35,-.7),(19.1,.7),(20.4,0)):put(whoosh(.8,900,.5),h,.8,c,'fx')
# 片尾翻牌
for i in range(11):put(flick(),23.05+i*.095,.5+.02*i,-.2,'fx')
for i in range(7):put(flick(),23.9+i*.1,.55,.2,'fx')
put(clack(.9),23.85,.7,0,'fx');put(clack(1.0),24.62,.6,0,'fx');put(clack(1.6,.8),26.0,1.1,0,'fx')
for i,m in enumerate((74,78,81,86,90,93)):put(bell(m,2.4),26.05+i*.06,.34,-.5+.2*i)
# 涵道风扇声
t=T(D);rp=np.interp(t,[0,4.95,5.7,6,11,12.6,13,14,16.4,18,28],[0,0,150,190,215,240,170,175,205,200,190]);ph=np.cumsum(rp)/SR
amp=np.interp(t,[0,4.95,5.3,5.9,6.1,8.9,9.1,10.9,11.1,12.4,12.95,13.1,13.6,14.2,15.9,16.4,16.7,18,19,20.4,21.5,23.5],[0,0,.5,.9,.55,.40,.62,.55,.5,.75,.6,.16,.14,.05,.18,.45,.3,.24,.34,.4,.12,0])
x=sum(np.sin(2*np.pi*ph*h+h)/h**1.1 for h in range(1,7))*.10+filt(noise(D),'band',[500,3800],1)*.36;x=x*amp*.42;bus['fx'][:len(t)]+=np.stack([x,np.roll(x,260)],1)
wd=filt(noise(D),'band',[160,650],1)*(.6+.4*np.sin(2*np.pi*.17*t))*np.interp(t,[0,.6,4,6,11,13,13.7,14,28],[0,1,.8,.4,.5,1.0,.9,.3,.15])*.13;bus['fx'][:len(t)]+=np.stack([wd,np.roll(wd,900)],1)
# 侧链 + 混响
sc=np.ones(N)
for h in np.concatenate([np.arange(6,11,.5),np.arange(14,26,.5)]):
    i=int(h*SR);L=int(.30*SR);sc[i:i+L]=np.minimum(sc[i:i+L],.42+.58*(np.arange(L)/L)**.8)
L=int(2.6*SR);ir=rs.standard_normal((L,2))*np.exp(-np.arange(L)/SR*2.6)[:,None];ir=filt(filt(ir,'low',7000),'high',240);ir[:int(.02*SR)]*=.1;ir/=np.sqrt((ir**2).sum(0))
send=bus['mus']*.8+bus['fx']*.35+bus['drm']*.12;rev=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1)
gate=np.ones(N);a,b=int(12.96*SR),int(13.08*SR);gate[a:b]=np.linspace(1,.12,b-a);gate[b:int(13.98*SR)]=.12
mix=(bus['mus']*sc[:,None]*.80+rev*.36*sc[:,None])*gate[:,None]+bus['drm']*.9+bus['fx']*.95
mix=filt(mix,'high',28)[:int(D*SR)];n=len(mix);fd=np.ones(n);k=int(.6*SR);fd[-k:]=np.linspace(1,0,k)**1.5;mix*=fd[:,None];mix/=np.percentile(np.abs(mix),99.97);mix=np.tanh(mix*1.35)/np.tanh(1.35)*.86;mix=np.clip(mix,-.92,.92)
wavfile.write(sys.argv[1],SR,(mix*32767).astype(np.int16))
for i in range(0,28,2):print(i,round(20*np.log10(np.sqrt((mix[i*SR:(i+2)*SR]**2).mean())),1),end=' | ')
