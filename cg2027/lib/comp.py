"""Assemble a film: linear EXR plates -> 1080p (Lanczos in log space) -> grade -> transitions -> type -> H.264 + score.
comp.py <ces|spring|valentine|daylight> <out.mp4> [--lang zh|en] [--range a-b] [--crf 14] [--check]     missing plates are held from the nearest rendered frame (reported)"""
import sys,os,argparse,subprocess,numpy as np,cv2
from multiprocessing import Pool
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=os.environ.get('CG_WORK','/tmp/claude-0/s/348198099212/scratchpad'); sys.path.insert(0,ROOT+'/lib')
from grade import load,grade
a=argparse.ArgumentParser(); a.add_argument('film'); a.add_argument('out'); a.add_argument('--lang',default='zh'); a.add_argument('--range',default=''); a.add_argument('--crf',default='14'); a.add_argument('--check',action='store_true'); a.add_argument('--procs',type=int,default=3); a.add_argument('--noaudio',action='store_true'); a.add_argument('--stills',default=''); a.add_argument('--src',default='',help='folder with one sub-folder of plates per shot (default: the final frames)')
o=a.parse_args(); sys.path.insert(0,f'{ROOT}/{o.film}'); from looks import LOOK
CES=[('s01',0,48),('s02',48,72),('s03',72,96),('s04',96,144),('s05',144,240),('s06',240,288),('s07a',288,312),('s07b',312,336),('s08',336,384),('s09',384,432),('s10',432,480),('s11',480,528),('s12',528,588),('s13',588,660)]
SPR=[('p01',0,160),('p03',160,200),('p04',200,240),('p05',240,290),('p06',290,340),('p07',340,380),('p08',380,460),('p09',460,540),('p10',540,600),('p11'+o.lang,600,780)]
VAL=[('v01',0,75),('v02',75,135),('v03',135,180),('v04',180,210),('v05',210,240),('v06',240,285),('v07',285,420)]
DAY=[('d01',0,84),('d02',84,132),('d03',132,204),('d04',204,234),('d05',234,276),('d06',276,322),('card',322,384)]
DAWN=[('a01',0,96),('a02',96,168),('a03',168,240),('a04',240,288),('a05',288,384),('a06',384,480),('a07b',480,528),('a07',528,624),('a08',624,744),('a09',744,816),('a10'+('en' if o.lang=='en' else ''),816,960)]
TL=dict(ces=CES,spring=SPR,valentine=VAL,daylight=DAY,dawn=DAWN)[o.film]; END=dict(ces=768,spring=780,valentine=420,daylight=384,dawn=960)[o.film]; o.range=o.range or f'0-{END-1}'; OV=f'{S}/ov_{o.film}'+('_'+o.lang if o.film in('spring','dawn') else ''); WAV=f'{S}/work/{o.film}.wav'; W,H=1920,1080
def plate(shot,l,n):
    d=f'{o.src or S+"/frames/"+o.film}/{shot}'
    for k in sorted(range(1,n+1),key=lambda k:abs(k-l)):
        p=f'{d}/{k:04d}.exr'
        if os.path.exists(p): return p,k!=l
    return None,True
def up(x):
    if x.shape[1]==W: return x
    y=cv2.resize(np.log1p(np.maximum(x,0)*8),(W,H),interpolation=cv2.INTER_LANCZOS4); return np.maximum(np.expm1(y)/8,0).astype('f4')
def sharpen(x,a=.45,s=1.1): # luma unsharp in linear, limited so highlights do not ring
    l=x.mean(-1,keepdims=True)+1e-4; b=cv2.GaussianBlur(l,(0,0),s)[...,None]; return x*np.clip(1+a*(l-b)/(b+.02),.8,1.25)
def snap(f): # the hall goes dark: three banks of light, then nothing
    if o.film!='ces': return 1
    return {329:.55,330:.16}.get(f,0 if 331<=f<336 else 1)
def frame(f):
    img=np.zeros((H,W,3),'uint8'); miss=None
    for s,a_,b_ in TL:
        if a_<=f<b_:
            p,m=plate(s,f-a_+1,b_-a_); 
            if m and s!='card': miss=(s,f-a_+1)
            if p: k=snap(f); img=grade(sharpen(up(load(p)))*k,seed=f,**LOOK.get(s,{})) if k else img
    q=f'{OV}/{f:04d}.png'
    if os.path.exists(q):
        v=cv2.imread(q,-1); v=v if v.shape[2]==4 else np.dstack([v,np.full(v.shape[:2],255,'uint8')])  # a fully opaque page is saved without alpha
        al=v[...,3:].astype('f4')/255
        if al.max()>0: img=(img*(1-al)+v[...,2::-1]*al+.5).astype('uint8')
    return f,img,miss
if __name__=='__main__':
    cv2.setNumThreads(1)
    if o.stills:
        os.makedirs(o.out,exist_ok=True)
        with Pool(o.procs) as P:
            for f,im,m in P.imap(frame,[int(q) for q in o.stills.split(',')]): cv2.imwrite(f'{o.out}/{f:04d}.jpg',im[...,::-1],[1,93]); print(f,m or '')
        sys.exit()
    A,B=map(int,o.range.split('-')); miss=[]
    aud=[] if o.noaudio else ['-ss',f'{A/24:.5f}','-t',f'{(B-A+1)/24:.5f}','-i',WAV]
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-',*aud,'-map','0:v',*([] if o.noaudio else ['-map','1:a','-c:a','aac','-b:a','320k']),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf',o.crf,'-tune','film','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',o.out],stdin=subprocess.PIPE)
    with Pool(o.procs) as P:
        for f,im,m in P.imap(frame,range(A,B+1),chunksize=2): ff.stdin.write(im.tobytes()); miss+= [m] if m else []
    ff.stdin.close(); ff.wait(); print('done',o.out,'missing',len(miss),miss[:6])
