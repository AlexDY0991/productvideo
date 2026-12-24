"""Linear EXR -> display: exposure, glare (bloom + anamorphic streak), hue-preserving film curve, halation, vignette, grain."""
import cv2,OpenEXR,numpy as np
def load(p):
    c=OpenEXR.File(p).channels(); a=(c.get('RGB') or c.get('RGBA')).pixels.astype('f4'); return np.nan_to_num(a[...,:3]) if a.shape[-1]==3 else np.nan_to_num(a)
def tone(x,contrast=1.0,toe=.0):
    """filmic shoulder on max-channel with gentle desaturation to white: keeps brand orange orange"""
    x=np.maximum(x,0); m=x.max(-1,keepdims=True)+1e-6
    a,b,c,d,e=2.51,.03,2.43,.59,.14
    f=lambda v:np.clip((v*(a*v+b))/(v*(c*v+d)+e),0,1)
    mm=f(m*.62); per=f(x*.62); hue=x/m*mm
    k=np.clip((m-.8)/6,0,1)*.75+.18
    return hue*(1-k)+per*k
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def blur(x,s): 
    h,w=x.shape[:2]; k=max(1,int(s/3)); y=cv2.resize(x,(w//k,h//k),interpolation=cv2.INTER_AREA) if k>1 else x
    y=cv2.GaussianBlur(y,(0,0),s/k); return cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR) if k>1 else y
def grade(x,exp=0,bloom=.06,streak=.0,thr=1.2,lift=(0,0,0),gain=(1,1,1),gamma=(1,1,1),sat=1.0,vig=.28,grain=.010,hal=.03,seed=0,con=1.0,streakcol=(1,.55,.25)):
    h,w=x.shape[:2]; k=w/1920; x=x*2.0**exp
    hi=np.clip(x-thr,0,40)
    if bloom: x=x+bloom*(blur(hi,9*k)*.5+blur(hi,32*k)*.35+blur(hi,110*k)*.4)
    if hal: r=blur(np.clip(x-.9,0,8).mean(-1,keepdims=True)*np.array([[[1,.22,.05]]],'f4'),7*k); x=x+hal*r
    if streak:
        s=cv2.resize(np.clip(x-thr*2,0,60).mean(-1),(w//4,h//2),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),70*k,sigmaY=.8*k+.3); x=x+streak*cv2.resize(s,(w,h))[...,None]*np.array(streakcol,'f4')
    if vig: yy,xx=np.mgrid[0:h,0:w].astype('f4'); r=((xx/w-.5)*1.15)**2+((yy/h-.5)*1.0)**2; x=x*(1-vig*np.clip(r*2.2,0,1))[...,None]
    y=srgb(tone(x))
    if con!=1: y=np.clip(.42+(y-.42)*con,0,1)*(1) if False else np.clip(y+(con-1)*(y-y*y)*(2*y-1)*1.6,0,1)
    y=np.clip(y*np.array(gain,'f4')+np.array(lift,'f4')*(1-y),0,1)**(1/np.array(gamma,'f4'))
    if sat!=1: l=(y*np.array([.2126,.7152,.0722],'f4')).sum(-1,keepdims=True); y=np.clip(l+(y-l)*sat,0,1)
    if grain:
        rs=np.random.default_rng(seed); g=rs.standard_normal((h,w,1)).astype('f4'); g=cv2.GaussianBlur(g,(0,0),.7*k+.2)[...,None]*1.6
        l=y.mean(-1,keepdims=True); y=y+g*grain*(.35+1.3*np.sqrt(np.clip(l*(1-l),0,1)))
    return (np.clip(y,0,1)*255+np.random.default_rng(seed+7).random((h,w,1))-.5).clip(0,255).astype('uint8')
def save(p,rgb): cv2.imwrite(p,rgb[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
if __name__=='__main__':
    import sys,os,re
    for f in sys.argv[1:]:
        k={}; film=re.search(r'/(ces|spring|valentine|daylight)/([a-z0-9]+)(_\w+)?/',f)
        if film:
            sys.path.insert(0,'/home/user/productvideo/cg2027/'+film[1]); 
            try: from looks import LOOK; k=LOOK.get(film[2],{})
            except ImportError: pass
        save(f[:-4]+'.jpg',grade(load(f),**k))
