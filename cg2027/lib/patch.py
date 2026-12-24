"""Patch renders: re-render only the part of a frame that shows given objects (plus their mirror image in the floor) and blend it into the finished frame.
Used when paint or a small part of the aircraft changes after a shot is done: same scene, same seed, same samples, so everything outside the box stays as delivered."""
import numpy as np
def _verts(o,step=9):
    me=o.data; step=step if len(me.vertices)>99 else 1; a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); return np.c_[a.reshape(-1,3)[::step],np.ones((len(me.vertices)+step-1)//step)]
_C={}
COWLS=('st_cowlF','st_cowlR')
def box(sc,f,names=('st_cowlF','st_cowlR'),mirror=True,pad=.018):
    """image-space box x0,x1,y0,y1 (0..1, y down) around the named objects over the shutter; None when out of frame"""
    import bpy,math
    cam=sc.camera; c=cam.data; asp=sc.render.resolution_y/sc.render.resolution_x; R=[]
    for sub in(-.3,0,.3):
        g=f+sub; sc.frame_set(math.floor(g),subframe=g-math.floor(g)); W=np.array(cam.matrix_world.inverted()); k=c.lens/c.sensor_width
        for o in bpy.data.objects:
            if o.type!='MESH' or o.name.split('.')[0] not in names or (o.hide_render and o.name!='pbox'): continue
            v=_C.setdefault(o.name,_verts(o)); w=v@np.array(o.matrix_world).T
            for w_ in([w,w*np.array([1,1,-1,1])] if mirror else [w]):
                p=w_@W.T; z=-p[:,2]; m=z>.03; p=p[m]; z=z[m]
                if not len(z): continue
                u=.5+k*p[:,0]/z; t=.5-k*p[:,1]/z/asp; r=np.zeros_like(z)
                if c.dof.use_dof:
                    s=c.dof.focus_distance; F=c.lens/1000; r=.5*(F/c.dof.aperture_fstop)*F*abs(z-s)/(z*max(1e-3,s-F))/(c.sensor_width/1000)
                q=r+pad; ok=(u+q>0)&(u-q<1)&(t+q/asp>0)&(t-q/asp<1)
                if ok.any(): R.append(((u-q)[ok].min(),(u+q)[ok].max(),(t-q/asp)[ok].min(),(t+q/asp)[ok].max()))
    sc.frame_set(f)
    if not R: return None
    R=np.array(R); return max(0,R[:,0].min()),min(1,R[:,1].max()),max(0,R[:,2].min()),min(1,R[:,3].max())
def set_border(sc,b):
    r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b[0],b[1],1-b[3],1-b[2]
def load(p):
    import OpenEXR
    c=OpenEXR.File(p).channels(); return (c.get('RGB') or c.get('RGBA')).pixels[...,:3].astype('f4')
def save(p,a):
    import OpenEXR
    OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':a.astype('f2').copy()}).write(p)
def merge(old,new,b,feather=.012):
    """blend `new` into `old` inside box b; edges that touch the frame border are not feathered"""
    H,W=old.shape[:2]; e=max(4,feather*W); x=np.arange(W)+.5; y=np.arange(H)+.5
    def edge(v,a,c,n): lo=np.ones_like(v) if a<=0 else np.clip((v-a*n-1)/e,0,1); hi=np.ones_like(v) if c>=1 else np.clip((c*n-1-v)/e,0,1); return np.minimum(lo,hi)
    m=np.outer(edge(y,b[2],b[3],H),edge(x,b[0],b[1],W)); m=(m*m*(3-2*m))[...,None]; return old*(1-m)+np.nan_to_num(new)*m
def frame(sc,f,src,dst,mirror=True,names=('st_cowlF','st_cowlR'),pad=.018):
    """render the patch of frame f, write the merged frame; returns the share of the frame that was rendered"""
    import bpy,os,shutil
    b=box(sc,f,names,mirror,pad)
    if b is None or b[1]-b[0]<.002 or b[3]-b[2]<.002: shutil.copy(src,dst); return 0
    set_border(sc,b); t=dst+'.part.exr'; sc.render.filepath=t; bpy.ops.render.render(write_still=True); save(dst+'.m.exr',merge(load(src),load(t),b)); os.replace(dst+'.m.exr',dst); os.remove(t); return (b[1]-b[0])*(b[3]-b[2])
