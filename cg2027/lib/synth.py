"""Small numpy studio: oscillators, plucks, drums, noise FX, modal metal, reverb, mixer."""
import numpy as np, scipy.signal as sg, soundfile as sf, subprocess, os
SR=48000; rng=np.random.default_rng(7)
m2f=lambda m:440*2**((np.asarray(m,'f8')-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def env(n,a=.005,d=.1,s=.7,r=.1,hold=None):
    t=np.arange(n)/SR; L=n/SR; e=np.minimum(t/max(a,1e-4),1); e*=np.where(t>a,s+(1-s)*np.exp(-(t-a)/max(d,1e-4)),1); return e*np.clip((L-t)/max(r,1e-4),0,1)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),x,axis=-1)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x,axis=-1)
def bp(x,a,b,o=2): return sg.sosfilt(sg.butter(o,[a,min(b,SR*.45)],'band',fs=SR,output='sos'),x,axis=-1)
def shape(x,gain,nf=1024):
    """time-varying spectral gain: gain(f[:,None],t[None,:]) -> linear"""
    f,t,Z=sg.stft(x,SR,nperseg=nf,noverlap=nf*3//4); Z=Z*gain(np.maximum(f,1)[:,None],t[None,:]); y=sg.istft(Z,SR,nperseg=nf,noverlap=nf*3//4)[1][...,:x.shape[-1]]; return np.pad(y,[(0,0)]*(y.ndim-1)+[(0,x.shape[-1]-y.shape[-1])])
def sweep_lp(x,fc,q=1.0,slope=4):
    """fc: function of t (s) -> cutoff Hz, resonant low-pass"""
    return shape(x,lambda f,t:1/np.sqrt(1+(f/fc(t))**(2*slope))*(1+(q-1)*np.exp(-(np.log2(f/fc(t))/.28)**2)))
def saw(f,d,ph=0):
    """band-limited-ish saw (polyBLEP); f scalar or array"""
    n=int(d*SR); inc=np.broadcast_to(np.asarray(f,'f8')/SR,(n,)); p=(ph+np.cumsum(inc))%1; y=2*p-1; a=p<inc; t=p[a]/inc[a]; y[a]-=t+t-t*t-1; b=p>1-inc; t=(p[b]-1)/inc[b]; y[b]-=t*t+t+t+1; return y
def supersaw(f,d,n=7,det=.012,st=1.0):
    L=np.zeros(int(d*SR));R=L.copy()
    for i in range(n): u=(i/(n-1)*2-1) if n>1 else 0; s=saw(f*(1+det*u),d,rng.random()); pan=.5+.5*u*st*(1 if i%2 else -1); L+=s*np.cos(pan*np.pi/2); R+=s*np.sin(pan*np.pi/2)
    return np.stack([L,R])/np.sqrt(n)
def ks(f,d,bright=.5,decay=.996,pick=.13):
    """Karplus-Strong plucked string"""
    N=SR/f; n=int(d*SR); L=int(N); ex=rng.uniform(-1,1,L+2); ex=sg.lfilter([1-(1-bright)*.9],[1,-(1-bright)*.9],ex); k=max(1,int(L*pick)); ex=ex-np.roll(ex,k)
    x=np.zeros(n); x[:min(n,L)]=ex[:min(n,L)]; fr=N-L; a=np.zeros(L+3); a[0]=1; g=decay; c=[.5*(1-fr),.5,.5*fr]; a[L]-=g*c[0]; a[L+1]-=g*c[1]; a[L+2]-=g*c[2]; y=sg.lfilter([1],a,x); return y/ (np.abs(y).max()+1e-9)
def modal(freqs,amps,decs,d,hit=.002):
    t=T(d); y=sum(a*np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t/q) for f,a,q in zip(freqs,amps,decs)); return y*np.minimum(t/hit,1)
def noise(d,st=False): return rng.standard_normal((2,int(d*SR))) if st else rng.standard_normal(int(d*SR))
def kick(d=.5,f0=150,f1=46,click=.4,dec=.16): t=T(d); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/.028))/SR; return np.tanh(1.6*np.sin(ph)*np.exp(-t/dec))+click*lp(noise(d),6000)*np.exp(-t/.0035)
def boom(d=2.6,f0=90,f1=31,dec=.8): t=T(d); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/.09))/SR; return np.tanh(2*np.sin(ph)*np.exp(-t/dec))+.5*lp(noise(d),300)*np.exp(-t/.12)+.16*bp(noise(d),800,5000)*np.exp(-t/.05)
def clap(d=.5): t=T(d); e=sum(np.exp(-np.maximum(t-k,0)/.010)*(t>=k) for k in(0,.011,.023))*.5+np.exp(-np.maximum(t-.03,0)/.09)*(t>=.03); return bp(noise(d,1),900,6500)*e
def hat(d=.12,dec=.022,f=7500): t=T(d); return hp(noise(d,1),f)*np.exp(-t/dec)
def whoosh(d=1.0,f0=300,f1=3800,peak=.6,w=.9,st=.5,p=2.0):
    """band-passed noise, centre frequency follows f0 -> f1 -> f0*1.6 around the peak"""
    n=noise(d,1); g=lambda f,t:np.exp(-((np.log2(f)-np.log2(np.where(t<peak*d,f0*(f1/f0)**np.clip(t/(peak*d),0,1)**1.4,f1*((f0*1.6)/f1)**np.clip((t-peak*d)/((1-peak)*d),0,1))))/w)**2); y=shape(n,g); t=T(d)[:y.shape[-1]]; u=t/d; e=np.where(u<peak,(u/peak)**p,np.clip((1-u)/(1-peak),0,1)**1.6); return y*e
def riser(d,f0=200,f1=9000,tone=None):
    n=noise(d,1); y=shape(n,lambda f,t:np.exp(-((np.log2(f)-np.log2(f0*(f1/f0)**(t/d)))/1.1)**2)); t=T(d)[:y.shape[-1]]; y=y*(t/d)**2.2
    if tone: k=saw(tone*2**(2*(t/d)**1.5),d)[:len(t)]; y=y+.35*lp(k,3000)*(t/d)**2
    return y
def ir(rt=2.2,pre=.018,bright=5200,d=None,seed=3):
    r=np.random.default_rng(seed); d=d or rt*1.3; n=int(d*SR); t=np.arange(n)/SR; x=r.standard_normal((2,n)); lo=lp(x,900)*np.exp(-6.9*t/rt)*1.5; hi=(lp(x,bright)-lp(x,900))*np.exp(-6.9*t/(rt*.62)); y=hp(lo+hi,140); y[:, :int(.004*SR)]*=np.linspace(0,1,int(.004*SR)); y=np.concatenate([np.zeros((2,int(pre*SR))),y],1); return y/np.sqrt((y**2).sum(1,keepdims=True))
class Mix:
    def __init__(s,dur): s.n=int(dur*SR); s.b={}
    def bus(s,k): return s.b.setdefault(k,np.zeros((2,s.n)))
    def add(s,k,x,t,g=1.0,pan=0.0):
        x=np.asarray(x); 
        if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)])*1.19
        elif pan: x=x*np.array([[min(1,1-pan)],[min(1,1+pan)]])
        i=int(round(t*SR)); a=max(0,-i); m=min(x.shape[1]-a,s.n-max(i,0)); 
        if m>0: s.bus(k)[:,max(i,0):max(i,0)+m]+=g*x[:,a:a+m]
    def verb(s,k,rt=2.2,wet=.3,**kw): b=s.bus(k); s.b[k]=b+wet*sg.fftconvolve(b,ir(rt,**kw),axes=1)[:,:s.n]
    def duck(s,k,times,depth=.6,rel=.22):
        t=np.arange(s.n)/SR; g=np.ones(s.n)
        for q in times: m=t>=q-.004; g=np.minimum(g,np.where(m,1-depth*np.exp(-np.maximum(t-q,0)/rel*2.2),1))
        s.b[k]=s.b[k]*g
    def out(s,path,g=None,lufs=-14,fade=.02,eq=((45,-4),(70,-2),(120,0),(400,0),(1500,2),(4000,4),(9000,5)),auto=None):
        x=sum(b*(g or {}).get(k,1) for k,b in s.b.items()); x=hp(x,28)
        X=np.fft.rfft(x,axis=1); f=np.maximum(np.fft.rfftfreq(x.shape[1],1/SR),1); X*=10**(np.interp(np.log2(f),[np.log2(a) for a,_ in eq],[b for _,b in eq])/20); x=np.fft.irfft(X,x.shape[1],axis=1)
        if auto: t=np.arange(s.n)/SR; x=x*10**(np.interp(t,[a for a,_ in auto],[b for _,b in auto])/20)
        # glue: slow RMS compressor, then soft clip
        e=np.sqrt(sg.lfilter([1-np.exp(-1/(.03*SR))],[1,-np.exp(-1/(.03*SR))],(x**2).mean(0))+1e-12); thr=np.percentile(e,82); gr=np.minimum(1,(thr/np.maximum(e,1e-9))**.35); gr=lp(gr,8,1); x=x*gr; x=x/np.percentile(np.abs(x),99.9)*.78; x=np.tanh(x*1.12); x[:,-int(fade*SR):]*=np.linspace(1,0,int(fade*SR))
        tmp=path+'.raw.wav'; sf.write(tmp,x.T*.7,SR,subtype='PCM_24'); import re
        for k in range(2): # static gain to target, true-peak-ish limiter; no dynamic normalisation, contrast stays as mixed
            r=subprocess.run(['ffmpeg','-hide_banner','-i',tmp if k==0 else path,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); G=lufs-I if k==0 else G+(lufs-I)
            subprocess.run(['ffmpeg','-y','-v','error','-i',tmp,'-af',f'volume={G}dB,aresample=192000,alimiter=limit=0.84:level=0:attack=2:release=60,aresample={SR}','-c:a','pcm_s24le',path],check=True)
        os.remove(tmp)
def fluid(notes,prog,dur,bank=0,sf2='/usr/share/sounds/sf2/FluidR3_GM.sf2',drum=False,gain=.6,bend=None,tmp='/tmp/claude-0/s/348198099212/scratchpad/work'):
    """render [(t,midi,dur,vel)] with FluidSynth; returns stereo array"""
    import struct
    ev=[]; ch=9 if drum else 0
    for t,m,d,v in notes: ev.append((t,1,bytes([0x90|ch,int(m),int(v)]))); ev.append((t+d,0,bytes([0x80|ch,int(m),0])))
    for t,b in (bend or []): v=int(8192+b*4096); v=max(0,min(16383,v)); ev.append((t,2,bytes([0xE0|ch,v&127,v>>7])))
    ev.sort(key=lambda e:(e[0],e[1])); tpq=960; q=1920
    def vl(n):
        o=[n&127]; n>>=7
        while n: o.insert(0,(n&127)|128); n>>=7
        return bytes(o)
    tr=b'\x00\xff\x51\x03'+(500000).to_bytes(3,'big')+b'\x00'+bytes([0xB0|ch,0,bank])+b'\x00'+bytes([0xC0|ch,prog]); last=0
    for t,_,b in ev: k=int(round(max(t,0)*q)); tr+=vl(k-last)+b; last=k
    tr+=b'\x00\xff\x2f\x00'; id=f'{os.getpid()}_{rng.integers(1e9)}'; mf=f'{tmp}/{id}.mid'; wf=f'{tmp}/{id}.wav'
    open(mf,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,tpq)+b'MTrk'+struct.pack('>I',len(tr))+tr); subprocess.run(['fluidsynth','-ni','-q','-r',str(SR),'-g',str(gain),'-R','0','-C','0','-F',wf,'-T','wav',sf2,mf],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); x,_=sf.read(wf,always_2d=True); os.remove(mf); os.remove(wf); n=int(dur*SR); y=np.zeros((2,n)); m=min(n,len(x)); y[:,:m]=x[:m].T; return y
