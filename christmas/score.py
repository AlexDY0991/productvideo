# 纯代码合成配乐：Shchedryk（Leontovych 1916，公版）动机 → "We Wish You a Merry Christmas"（英国传统民谣，公版）收尾
# 180 BPM 3/4，1 小节 = 1 s，与画面切点逐小节对齐
import numpy as np,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=28.0;N=int(SR*(D+2));rs=np.random.default_rng(7);B=1/3
bus={k:np.zeros((N,2)) for k in('dry','wet','fx')}
f=lambda m:440*2**((m-69)/12)
def put(x,t,g=1,pan=0,b='wet'):
    i=int(t*SR);x=x[:max(0,N-i)];
    if i<0 or not len(x):return
    a=(pan+1)*np.pi/4;y=x[:,None]*np.array([np.cos(a),np.sin(a)])*1.414 if x.ndim==1 else x
    bus[b][i:i+len(y)]+=y*g
def T(d):return np.arange(int(d*SR))/SR
def filt(x,kind,fc,o=2):return sosfilt(butter(o,np.array(fc)/(SR/2),kind,output='sos'),x,axis=0)
def env(t,a,d,r):  # d 为总时值，r 为释放
    return np.minimum(1,t/a)*np.where(t>d,np.exp(-(t-d)/r),1)
def cel(m,d=1.6,br=1.0):  # 音乐盒/钢片琴
    t=T(d);w=2*np.pi*f(m);x=np.sin(w*t+br*1.2*np.exp(-t*14)*np.sin(w*4*t))*np.exp(-t*3.2)+.28*np.sin(w*3.0*t)*np.exp(-t*7)+.10*np.sin(w*6.27*t)*np.exp(-t*16)
    return x*np.minimum(1,t/.002)*.30
def bell(m,d=3.5):
    t=T(d);w=2*np.pi*f(m);return sum(a*np.sin(w*r*t)*np.exp(-t*k) for r,a,k in[(.5,.25,.9),(1,.5,1.1),(1.2,.22,1.6),(1.5,.18,2),(2,.35,2.1),(2.74,.18,3.4),(4.1,.10,5)])*.30*np.minimum(1,t/.002)
def pizz(m,d=.6):
    t=T(d);w=2*np.pi*f(m);x=sum(np.sin(w*h*t)*np.exp(-t*(9+5*h))/h for h in range(1,7));return x*.42*np.minimum(1,t/.002)
def strg(m,d,a=.03,r=.12,bright=2600,n=5):
    t=T(d+r*4);w=f(m);o=np.zeros((len(t),2))
    for k in range(n):
        dt=(k-(n-1)/2)*.0032+rs.normal()*.0008;ph=np.cumsum(w*(1+dt)*(1+.0035*np.sin(2*np.pi*(5.2+k*.17)*t+k)*np.minimum(1,t/.35)))/SR+rs.random();s=2*(ph%1)-1;p=.5+.42*(k/(n-1)-.5)*2*.9;o+=s[:,None]*[1-p,p]
    return filt(o,'low',bright)*env(t,a,d,r)[:,None]*.16
def stac(m,g=1):return strg(m,.13,.006,.05,3600,4)*1.25*g
def brass(m,d,a=.05):
    t=T(d+.5);w=2*np.pi*f(m);e=env(t,a,d,.12);x=sum(np.sin(w*h*t*(1+.0008*h)+h)*np.exp(-(h-1)*(1.0-.62*e)*.55)/h**.55 for h in range(1,12));return x*e*.11
def choir(m,d,a=.35):
    t=T(d+1.2);o=np.zeros((len(t),2))
    for k in range(4):
        w=f(m)*(1+(k-1.5)*.003);ph=2*np.pi*np.cumsum(w*(1+.005*np.sin(2*np.pi*(4.8+.3*k)*t+k*2)))/SR
        for h in range(1,14):
            F=w*h
            if F>5000:break
            A=np.exp(-((F-700)/170)**2)+.6*np.exp(-((F-1120)/190)**2)+.22*np.exp(-((F-2700)/320)**2)+.25*np.exp(-((F-350)/160)**2);o[:,k%2]+=A*np.sin(h*ph+k*h)
    return o*env(t,a,d,.35)[:,None]*.085
def noise(d):return rs.standard_normal(int(d*SR))
def kick(m=36,d=1.1,g=1):t=T(d);return (np.sin(2*np.pi*(f(m)*t+34*(1-np.exp(-t*26))/26*3))*np.exp(-t*4.6)+.10*filt(noise(d),'low',1800)*np.exp(-t*70))*.8*g
def slb(g=1,d=.22):  # 雪橇铃
    t=T(d);x=sum(np.sin(2*np.pi*q*t+q) for q in(5230,6120,6890,7710,8630,9480))*.05+filt(noise(d),'high',7000)*.16;return x*np.exp(-t*22)*np.minimum(1,t/.004)*g*.5
def cym(d=3):t=T(d);return filt(noise(d),'high',4200)*np.exp(-t*1.7)*.24
def rise(d,a=300,b=6500):
    n=noise(d);o=np.zeros_like(n);K=24
    L=len(n)//K
    for k in range(K):
        c=a*(b/a)**(k/(K-1));y=filt(n,'band',[c*.75,min(c*1.3,20000)],1);lo=np.clip(1-abs(np.arange(len(n))-(k+.5)*L)/(L*1.2),0,1);o+=y*lo
    return o*np.linspace(0,1,len(n))**2*.55
def whoosh(d,c=900,pk=.5):
    t=T(d)/d;e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6);return filt(noise(d),'band',[c*.45,c*2.2],1)*e*.6
mot=[(0,70),(1,69),(1.5,70),(2,67)]           # Bb A Bb G
def ost(t0,fn,g,tr=0,b='wet',pan=0):
    for q,m in mot:put(fn(m+tr),t0+q*B,g*(1.15 if q==0 else .85),pan,b)
# —— 0–4 疲惫的音乐盒 ——
for b in range(0,4):ost(b,lambda m:cel(m),.62 if b<3 else .5,12,pan=-.15)
for b,m in((0,43),(1,41),(2,39),(3,38)):put(strg(m+12,1.0,.3,.3,900),b,.30)
# —— 4.08 盒子落地 ——
put(whoosh(.7,2400,.93)*1.0,3.42,.55,.4,'fx');tt=T(.62);put(np.sin(2*np.pi*np.cumsum(1500-1050*tt/.62)/SR)*(tt/.62)**1.3*.10,3.46,1,.3,'fx')
put(kick(29,1.4),4.08,1.25,.25,'fx');put(filt(noise(1.2),'low',900)*np.exp(-T(1.2)*5)*.5,4.08,.9,.25,'fx');put(filt(noise(1.6),'high',3500)*np.exp(-T(1.6)*3.6)*np.minimum(1,T(1.6)/.03)*.12,4.1,1,.3,'fx')
for i,m in enumerate((79,86)):put(cel(m,1.2),4.42+i*.11,.55,-.3)
# —— 5–6.5 好奇 pizz ——
for b in(5,):
    ost(b,pizz,.75,0)
    for q in range(3):put(pizz(43 if q==0 else 50),b+q*B,.55)
for q,m in((0,70),(1,69),(1.5,70)):put(pizz(m),6+q*B,.8);put(cel(m+12),6+q*B,.35)
def knock():t=T(.16);return (np.sin(2*np.pi*150*t)*np.exp(-t*30)+.5*filt(noise(.16),'band',[300,1500])*np.exp(-t*48))*.6
for h in(5.667,6.0,6.167,6.333):put(knock(),h,.9,.2,'fx')
put(rise(1.0,400,7000),5.5,.45,0,'fx')
# —— 6.5–9 开箱 ——
put(kick(31,1.2),6.5,.95,0,'fx');put(cym(3.0),6.5,.55,0)
for i,m in enumerate((67,70,74,79,82,86,91,94)):put(cel(m+7 if i>9 else m,1.8),6.5+i*.045,.38,-.5+i*.14)
for b in(7,8):
    ost(b,lambda m:cel(m),.55,12,pan=.2);ost(b,stac,.62)
for m in(43,50,58,62):put(strg(m,2.35,.35,.2,1900),6.6,.34)
for m in(62,67,70):put(choir(m,2.2,.6),6.6,.55)
def servo(d=.26):t=T(d);x=np.sin(2*np.pi*np.cumsum(420+900*np.sin(np.pi*t/d))/SR)+.4*np.sign(np.sin(2*np.pi*np.cumsum(210+450*np.sin(np.pi*t/d))/SR));return filt(x,'low',3200)*np.sin(np.pi*t/d)**.6*.07
def click(p=1):t=T(.09);return (np.sin(2*np.pi*1900*p*t)*np.exp(-t*90)+filt(noise(.09),'high',2500)*np.exp(-t*120)*.8)*.5+0
for i,h in enumerate((7.0,7.333,7.667,8.0)):put(servo(),h-.12,1,(-.5,.5)[i%2],'fx');put(click(1+.08*i),h+.08,.7,(-.5,.5)[i%2],'fx');put(slb(1.2),h,.8)
put(kick(38,.5),8.68,.35,0,'fx')
# —— 9–11 装备 / 旋翼 ——
for i,b in enumerate((9,10)):
    ost(b,stac,.80);ost(b,stac,.40,-12);ost(b,pizz,.5,0)
    for q in range(3):put(slb(1.1 if q==0 else .7),b+q*B,.9,.3);put(pizz((43,41)[i]),b+q*B,.6)
    for m in((43,55,62),(41,53,60))[i]:put(strg(m,.95,.08,.1,1800),b,.34)
put(kick(43,.4),9.12,.4,0,'fx');put(click(.6),9.333,1.0,-.1,'fx');put(knock(),9.333,.7,0,'fx');put(click(1.1),9.667,1.1,.1,'fx')
tt=T(.5);put(np.sin(2*np.pi*np.cumsum(500+1500*(tt/.5)**.4)/SR)*np.exp(-tt*6)*.10,9.74,1,0,'fx')
put(rise(1.33,250,8000),10.0,.8,0,'fx')
for k in range(12):put(kick(40,.35),10.33+k*1.0/12,.10+.035*k)
# 旋翼声（10–28 连续：转速、距离包络）
t=T(D);rp=np.interp(t,[0,10,11.2,11.6,13,15.4,15.5,17.5,22.5,23.2,28],[0,3,58,72,84,88,70,76,86,66,66]);ph=np.cumsum(rp)/SR
amp=np.interp(t,[0,9.98,10.3,11.0,11.4,12.3,12.75,13.0,13.1,14.3,14.4,15.45,15.55,16.5,17.45,17.6,19,22,23,24,28],[0,0,.25,.75,.9,.75,1.15,.5,.42,.42,.6,.45,.10,.16,.10,.50,.22,.10,.05,.025,.0])
x=sum(np.sin(2*np.pi*ph*h*2+h)/h**.8 for h in range(1,9))*.16;ns=filt(noise(D),'band',[350,2600],1)*(.55+.45*np.sin(2*np.pi*ph*2));x=(filt(x,'high',90)+ns*.42)*amp*.34
pn=np.interp(t,[0,13,13.7,14.3,15.5,17.5,18,19,20,23,28],[0,0,-.25,.25,-.3,-.4,.4,-.3,.2,-.35,-.35]);a=(pn+1)*np.pi/4;bus['fx'][:len(t)]+=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.3
# —— 11–13 起飞 ——
ost(11,stac,.7);put(kick(31,1.4),11.333,1.25);put(cym(3),11.333,.55);put(whoosh(1.6,600,.16),11.3,1.3,0,'fx')
for m in(43,55,62,67,70):put(strg(m,1.95,.05,.1,2600),11.0,.30)
ost(12,stac,.9)
for m,t0,d in((55,11.333,.6),(62,12.0,.33),(67,12.333,.33),(70,12.667,.33)):put(brass(m,d),t0,.9);put(brass(m-12,d),t0,.6)
put(whoosh(1.1,1500,.72),12.1,1.2,.35,'fx')
tt=T(.35);put(np.sin(2*np.pi*np.cumsum(330+260*np.sin(np.pi*tt/.35))/SR)*np.sin(np.pi*tt/.35)*.10,11.46,1,-.5,'fx') # 老人惊醒
# —— 13–15.5 全奏 ——
bass=[43,43,41,41,39,39,38,38];mel=[[(0,79),(1,77),(2,74)],[(0,79),(1,82),(2,81)]]
def drv(b,i,g=1,hi=True):
    r=[43,41,39,38][i%4];ost(b,stac,.95*g);ost(b,stac,.45*g,12);ost(b,lambda m:cel(m),.5*g,12,pan=.25)
    put(kick(31,.8),b,.95*g);put(kick(40,.35),b+2*B,.42*g)
    for q in range(3):put(slb(1.2 if q==0 else .75),b+q*B,.95*g,.3);put(strg(r,.22,.01,.05,1500),b+q*B,.75*g)
    for m in(r+12,r+19):put(strg(m,.95,.05,.1,2000),b,.30*g)
drv(13,0);drv(14,1);put(cym(2.5),13,.7)
for m,s,d in((67,13,.62),(69,13.667,.3),(70,14,.62),(72,14.667,.3),(74,15,.5)):put(brass(m,d),s,1.0);put(brass(m-12,d),s,.6);put(strg(m+12,d,.03,.08,3600),s,.55)
ost(15,stac,.8);put(kick(31,.8),15,.9)
for h,c in((13.55,.7),(14.05,-.7),(14.75,.7),(15.1,-.6)):put(whoosh(.42,1300,.5),h-.2,.75,c,'fx')
put(whoosh(.9,700,.55),15.1,.8,0,'fx')
# —— 15.5–17.5 月亮：抽空 ——
for m in(63,67,70,74):put(choir(m,1.75,.25),15.5,1.0)
put(strg(39,1.8,.2,.2,700),15.5,.6);put(strg(91,1.7,.5,.2,5000),15.5,.12)
for i,m in enumerate((82,81,82,79,82,81)):put(cel(m,2),15.667+[0,1,1.5,2,3,4][i]*B,.62,-.2+.08*i)
put(rise(.9,300,7000),16.6,.7,0,'fx')
# —— 17.5–23 光树：逐小节加码 ——
put(kick(31,1.2),17.5,.8);put(cym(2.5),17.5,.45)
for q,m in((1.5,74),(2,79),(2.5,82)):put(cel(m),17+q*B,.4)
for i,b in enumerate(range(18,23)):drv(b,i%4,.68+.09*i)
ml=[(74,18,.62),(72,18.667,.3),(70,19,.62),(69,19.667,.3),(70,20,.3),(72,20.333,.3),(74,20.667,.3),(75,21,.62),(77,21.667,.3),(78,22,.62)]
for m,s,d in ml:put(strg(m+(12 if s>=20 else 0),d,.03,.08,3800),s,.62);put(brass(m-12,d),s,.5+.1*(s-18));put(choir(m,d,.06),s,.5)
for i in range(16):put(cel([79,82,86,91][i%4]+(12 if i>=12 else 0),.9),17.6+i*5.0/16,.22,np.sin(i)*.6)
put(rise(1.4,300,9000),21.5,.75,0,'fx')
for k in range(12):put(kick(40,.3),22+k*.08,.10+.03*k)
# —— 23–28 G 大调收束："…and a happy New Year" ——
for m in(62,):put(bell(m+12),22.667,.55)
put(kick(31,1.6),23,1.2);put(cym(3.5),23,.8)
tune=[(83,23,1),(83,23.333,.5),(84,23.5,.5),(83,23.667,.5),(81,23.833,.5),(79,24,1),(76,24.333,1),(74,24.667,.5),(74,24.833,.5),(76,25,1),(81,25.333,1),(78,25.667,1),(79,26,4)]
for m,s,l in tune:put(cel(m+12,2.2),s,.62,.15);put(bell(m-0,2.6 if l<4 else 4),s,.36,-.15);put(strg(m,l*B*.92,.02,.12,3600),s,.62);put(choir(m-12,l*B*.92,.04),s,.38)
for b,ch in((23,(43,59,62,67)),(24,(40,55,59,64)),(25,(45,57,60,64)),(25.667,(38,57,60,66)),(26,(43,55,59,62,67))):
    d=2.0 if b==26 else .33 if b>25.5 else .66 if b==25 else 1
    for m in ch:put(strg(m,d*.95,.03,.3,2100),b,.36);put(brass(m,d*.9),b,.26)
    put(kick(31,1.2),b,.55 if b!=26 else 1.15)
for b in range(23,26):
    for q in range(3):put(slb(1.1 if q==0 else .7),b+q*B,.9,.3)
put(cym(3),26,.6)
for i in range(9):put(slb(1.0-.08*i),26+i*B/2,.55,.3)
for i,m in enumerate((79,83,86,91,95,98)):put(cel(m,2.6),26.06+i*.055,.34,-.5+.2*i)
# 雪地脚步（老人拉雪橇）
for k in range(11):
    h=24.35+k*np.pi/9.6;put(filt(noise(.14),'band',[900,4200])*np.exp(-T(.14)*28)*.16*(1 if k%2 else .8),h,.55,-.4+.05*k,'fx')
# 夜风
wd=filt(noise(D),'band',[180,700],1)*(.6+.4*np.sin(2*np.pi*.19*t))*np.interp(t,[0,.6,4,6.5,9,13,15.5,16,17.5,23,28],[0,1,1,.5,.35,.9,1.0,1.1,.5,.35,.2])*.10;bus['fx'][:len(t)]+=np.stack([wd,np.roll(wd,900)],1)
# 混响 / 总线
L=int(2.4*SR);ir=rs.standard_normal((L,2))*np.exp(-np.arange(L)/SR*2.7)[:,None];ir=filt(filt(ir,'low',6500),'high',220);ir[:int(.018*SR)]*=.1;ir/=np.sqrt((ir**2).sum(0))
send=bus['wet']+.28*bus['fx'];rev=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1)
mix=bus['dry']+bus['wet']*.9+bus['fx']*.95+rev*.42
mix=filt(mix,'high',28)[:int(D*SR)];n=len(mix);fd=np.ones(n);k=int(.5*SR);fd[-k:]=np.linspace(1,0,k)**1.5;mix*=fd[:,None]
mix/=np.abs(mix).max();mix=np.tanh(mix*1.7)/np.tanh(1.7)*.84
wavfile.write(sys.argv[1],SR,(mix*32767).astype(np.int16))
for i in range(0,28,2):print(i,round(20*np.log10(np.sqrt((mix[i*SR:(i+2)*SR]**2).mean())),1),end=' | ')
