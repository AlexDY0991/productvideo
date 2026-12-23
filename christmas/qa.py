# 逐帧差分：找跳变（非切点尖峰）和冻结帧   python3 qa.py <frames_dir>
import sys,glob,os,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
def ld(f):return np.asarray(Image.open(f).convert('RGB').resize((240,135)),np.float32)
if __name__=='__main__':
    fs=sorted(glob.glob(sys.argv[1]+'/f_*.jpg'));cuts={round(c*24) for c in(3,4,5,6.5,9,10,11,13,14.3333,15.5,17.5)}
    with P(4) as p:a=list(p.map(ld,fs,chunksize=20))
    ix=[int(os.path.basename(f)[2:6]) for f in fs];d=[(ix[i],float(np.abs(a[i]-a[i-1]).mean())) for i in range(1,len(a)) if ix[i]==ix[i-1]+1]
    v=dict(d);print('frames',len(fs),'missing',sorted(set(range(ix[0],ix[-1]+1))-set(ix))[:10])
    print('freeze',[i for i,x in d if x<.12]);print('spikes',[(i,round(i/24,2),round(x,1)) for i,x in d if i not in cuts and x>3 and x>2.6*np.median([v.get(i+k,x) for k in(-4,-3,-2,2,3,4)])])
    print('black',[ix[i] for i in range(len(a)) if a[i].mean()<6])
