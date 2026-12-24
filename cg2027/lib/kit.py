"""Shared scene kit for the Cycles films: scene setup, camera, lights, aircraft loader, EXR output."""
import bpy,math,os,sys,time
from mathutils import Vector,Matrix,Quaternion,Euler
LIB=os.environ.get('CG_LIB','/tmp/claude-0/s/348198099212/scratchpad/lib')
def reset(w=1920,h=1080,spp=24,fps=24,bounces=5,scale=100,mb=True,thr=.03):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=sc.render
    r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.adaptive_min_samples=max(6,spp//3)
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    try: c.denoising_quality='BALANCED'
    except Exception: pass
    c.max_bounces=bounces; c.diffuse_bounces=2; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=12; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.6; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.light_sampling_threshold=.02
    r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=scale; r.fps=fps; r.use_persistent_data=True; r.use_motion_blur=mb; r.motion_blur_shutter=.5
    r.image_settings.media_type='IMAGE' if hasattr(r.image_settings,'media_type') else None
    r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'; r.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    return sc
def link(o,col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mat(name,col=(.8,.8,.8),m=0,r=.5,coat=0,cr=.03,emit=None,e=0,**k):
    mt=bpy.data.materials.new(name); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=m; b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=cr
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=e
    for kk,v in k.items(): b.inputs[kk.replace('_',' ')].default_value=v
    return mt
def emission(name,col,e):
    mt=bpy.data.materials.new(name); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); s=nt.nodes.new('ShaderNodeEmission'); s.inputs[0].default_value=(*col,1); s.inputs[1].default_value=e; nt.links.new(s.outputs[0],o.inputs[0]); return mt
def area(name,loc,target,size,power,col=(1,1,1),sy=None,spread=180,cam=False):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.size=size; l.spread=math.radians(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=link(bpy.data.objects.new(name,l)); o.location=loc; aim(o,target); o.visible_camera=cam; return o
def aim(o,t,roll=0):
    d=Vector(t)-Vector(o.location); q=d.to_track_quat('-Z','Y')
    if roll: q=q@Quaternion((0,0,1),roll)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=q
def camera(lens=50,f=None,focus=5):
    c=bpy.data.cameras.new('cam'); c.lens=lens; c.clip_start=.01; c.clip_end=20000
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=focus; c.dof.aperture_blades=0
    o=link(bpy.data.objects.new('cam',c)); bpy.context.scene.camera=o; return o
def load_st(lite=False,name='ST'):
    p=f'{LIB}/st_lite.blend' if lite else f'{LIB}/st.blend'
    with bpy.data.libraries.load(p) as (a,b): b.collections=['ST']
    c=b.collections[0]; link_col(c); d={}
    for o in c.objects: d[o.name.split('.')[0]]=o
    return d
def link_col(c): bpy.context.scene.collection.children.link(c)
# easing
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def lerp(a,b,t): return a+(b-a)*t
def prog(t,a,b): return clamp((t-a)/(b-a))
def smooth(x): x=clamp(x); return x*x*(3-2*x)
def smoother(x): x=clamp(x); return x*x*x*(x*(6*x-15)+10)
def expo(x): x=clamp(x); return 1-2**(-10*x) if x<1 else 1.
def inq(x,p=3): return clamp(x)**p
def outq(x,p=3): return 1-(1-clamp(x))**p
def inout(x,p=3): x=clamp(x); return .5*(2*x)**p if x<.5 else 1-.5*(2*(1-x))**p
def back(x,s=1.7): x=clamp(x)-1; return x*x*((s+1)*x+s)+1
def cat(pts,t):
    """Catmull-Rom through [(time,(x,y,z)|scalar)]"""
    ts=[p[0] for p in pts]; vs=[Vector(p[1]) if hasattr(p[1],'__len__') else Vector((p[1],0,0)) for p in pts]; sc=not hasattr(pts[0][1],'__len__')
    if t<=ts[0]: r=vs[0]
    elif t>=ts[-1]: r=vs[-1]
    else:
        i=next(k for k in range(len(ts)-1) if ts[k]<=t<ts[k+1]); h=ts[i+1]-ts[i]; u=(t-ts[i])/h
        def tan(k):
            if k==0: return (vs[1]-vs[0])/(ts[1]-ts[0])
            if k==len(ts)-1: return (vs[-1]-vs[-2])/(ts[-1]-ts[-2])
            return (vs[k+1]-vs[k-1])/(ts[k+1]-ts[k-1])
        a,b=tan(i)*h,tan(i+1)*h; r=vs[i]*(2*u**3-3*u*u+1)+a*(u**3-2*u*u+u)+vs[i+1]*(-2*u**3+3*u*u)+b*(u**3-u*u)
    return r.x if sc else r
def bake(sc,update,f0,f1,objs):
    """call update(frame_float) and key transforms of objs on every integer frame (linear) so Cycles gets true motion blur"""
    for f in range(f0-1,f1+2):
        update(f)
        for o in objs:
            o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f)
            o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
