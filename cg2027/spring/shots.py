import sys,argparse,time,json; sys.path.insert(0,'/home/user/productvideo/cg2027/spring')
from world import *
V=Vector; S={}
def power(l,pts): keyval(l.data,'energy',pts)
def shot(n,frames):
    def d(f): S[n]=(f,frames); return f
    return d
def mats(night=True):
    m={}
    m['red']=paper('red',(.62,.018,.012),trans=.18); m['dark']=paper('dark',(.27,.008,.010),trans=.12); m['leaf']=goldleaf(); m['gold']=gold('edge'); m['redc']=gold('rededge',.0)
    return m
def glow(name,loc,tgt,size,p,col,sy=None): return area(name,loc,tgt,size,p,col,sy=sy)
def range_(mm,layers,pal,seed=0):
    """layers: (y, base, [(x,H,w)..], x0,x1); pal: list of (top,bottom) colours. warm strip light hides behind every sheet"""
    out=[]
    for i,(y,base,pk,x0,x1) in enumerate(layers):
        top,bot=pal[i%len(pal)]; hi=max(p[1] for p in pk); g,f=mountain(x0,x1,base,pk,seed+i*7,rough=.6+.10*max(0,y)**.5,cw=.045+.012*max(0,y)**.6); o=sheet(g,paper(f'mt{i}',top,bot,(base,hi),trans=.25,fib=1/(1+.08*max(0,y))),mm['gold'],.02+.004*max(0,y),f'mt{i}',.004); o.location.y=y; out.append((o,f))
    return out
NIGHT=[((.030,.30,.27),(.010,.060,.10)),((.022,.22,.25),(.008,.045,.10)),((.016,.15,.23),(.006,.032,.085)),((.012,.10,.19),(.005,.024,.070)),((.010,.07,.15),(.004,.018,.055))]
def night_world(mm,moon=(3.2,26,7.2,4.6)):
    w=bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value=(.10,.20,.42,1); w.inputs[1].default_value=.10
    bg=sheet(box(-60,-20,60,40),paper('sky',(.012,.035,.095),(.020,.10,.17),(0,20),trans=0),mm['gold'],.02,'sky',.01); bg.location.y=34
    x,y,z,R=moon; mo=sheet(disc(R),emission('moon',(1,.80,.48),2.6),mm['gold'],.05,'moon',.002); mo.location=(x,y,z)
    halo=sheet(disc(R*1.32).difference(disc(R*1.05)),paper('halo',(.05,.13,.24),trans=.3),mm['gold'],.03,'halo',.004); halo.location=(x,y+1.2,z); glow('moonl',(x,y-2.5,z),(x*.4,0,1),6,900,(1,.80,.52)); glow('moonb',(x,y+4,z),(x,40,z),9,1400,(.55,.75,1)); return mo

# ------------------------------------------------------------------ scene parts
def cam_path(cam,N,fn,focus=None):
    """fn(f) -> (pos,target,roll deg,lens)"""
    def g(f): p,t,r,l=fn(f); cam.location=p; aim(cam,t,math.radians(r))
    animate(1,N,g,[cam])
    for f in range(0,N+2):
        p,t,r,l=fn(f); cam.data.lens=l; cam.data.keyframe_insert('lens',frame=f)
        if cam.data.dof.use_dof: q=focus(f) if focus else t; cam.data.dof.focus_distance=max(.5,(V(p)-V(q)).length); cam.data.dof.keyframe_insert('focus_distance',frame=f)
def rand_peaks(seed,x0,x1,step,H,slope=0,w=1.8,var=.45):
    r=random.Random(seed); L=[]; x=x0
    while x<x1: L.append((x,H+slope*x+r.uniform(-1,1)*var*w*.62,w*r.uniform(.8,1.35))); x+=step*r.uniform(.7,1.3)
    return L
def pinnacle(top,w=.70,H=9,seed=0,cw=.05):
    """a stone column with a shelf wide enough for four hooves. origin = middle of the shelf"""
    z=-np.linspace(0,1,64)**1.6*H; r=np.random.default_rng(seed); pr=lambda k:w*(.90+.06*k)+.24*(-z)**1.10*(.75+.10*((seed+k)%4))+.95*(fbm(-z*1.15+seed*3,z*0+k*5+1,seed+k,5)-.5)*np.clip(-z/.6,0,1)
    L=np.stack([-pr(0),z],1); R=np.stack([pr(1),z],1); tx=np.linspace(-1,1,14)[1:-1]; shelf=np.stack([tx*w*.90,.035*(1-tx**2)+.012*np.sin(tx*9+seed)],1); out=np.concatenate([L[::-1],shelf,R]); H_=[]
    for k,u in enumerate((-.72,-.38,-.06,.30,.66)):
        a=.32+.30*((k*7+seed)%3); b=a+1.5+.7*((k*5+seed)%4); zz=np.linspace(a,b,18); ww=np.interp(zz,-z,(pr(0)+pr(1))/2); H_.append(stroke(np.stack([u*ww*.92+.05*np.sin(zz*3+k),-zz],1),taper(cw*(1+.4*(k%2)),.5)))
        zz=np.linspace(b+.5,b+3.0,18); ww=np.interp(zz,-z,(pr(0)+pr(1))/2); H_.append(stroke(np.stack([(u*.9+.05)*ww*.92+.06*np.sin(zz*2+k),-zz],1),taper(cw*1.3,.5)))
    y0=top[4] if len(top)>4 else .02; o=sheet(cutout(out,H_),top[2],top[3],.022,'pin',.003); o.location=(top[0],y0,top[1])
    xx=np.linspace(-w*2.2,w*2.2,60); yy=-.24-.20*np.abs(np.sin(xx*4.1/w+seed))-.10*fbm(xx*3+seed,xx*0+2,seed,3); lip=poly(np.concatenate([np.stack([xx,yy],1),[[w*2.2,1],[-w*2.2,1]]])); cap=poly(out).buffer(.030).intersection(lip); tt=np.linspace(-w*.82,w*.82,9); cap=cap.difference(U(*[drop((t,-.07),-90+t*12,.15+.05*math.sin(t*9+seed),.026) for t in tt]))
    if 'moss' not in bpy.data.materials: paper('moss',(.10,.60,.37),(.030,.33,.26),(-.7,.1),trans=.2)
    c=sheet(cap,bpy.data.materials['moss'],top[3],.018,'cap',.002); c.location=(top[0],y0-.035,top[1]); return o
GREEN=((.040,.36,.27),(.010,.075,.16)); GREEN2=((.026,.27,.27),(.008,.05,.13)); DAWN=[((.10,.42,.30),(.035,.12,.15)),((.13,.40,.31),(.05,.12,.15)),((.24,.36,.26),(.16,.10,.09)),((.52,.28,.15),(.34,.07,.04)),((.80,.36,.14),(.55,.10,.03))]
def back_range(mm,pal,x0,x1,H=0,slope=0,seed=0,ys=(3.5,7,12,18),hs=(1.6,3.4,5.4,7.6),e=1.0,col=(1,.50,.20),step=1.0):
    L=[(y,H+h-4.0-.12*y+min(0,slope*x0),rand_peaks(seed+i*11,x0-6-y*.8,x1+6+y*.8,(2.7+.28*y)*step,H+h,slope,1.5+.12*y),x0-10-y,x1+10+y) for i,(y,h) in enumerate(zip(ys,hs))]; ms=range_(mm,L,pal,seed); w=x1-x0
    for i,(y,b,pk,*_) in enumerate(L):
        cx=(x0+x1)/2; glow(f'b{i}',(cx,y+1.5,H+slope*w/2-.6),(cx,y+3.4,H+slope*w/2+3.2),w+14+y,e*(w+14+y)*(9+2.6*y),col,sy=.9)
    return ms
def clouds(mm,L,pal=((.62,.68,.64),(.12,.32,.40)),drift=.0,N=0,trans=.35):
    m=paper('cloud',*pal,(-.2,1),trans=trans); O=[]
    for i,c in enumerate(L):
        x,y,z,w=c[:4]; o=sheet(cloud(w,i+int(w*3)),m,mm['gold'],.02+.003*abs(y),'cl',.002); o.location=(x,y,z); O.append(o)
        if drift and N: s=drift*(1 if i%2 else -1)*(1+.4*(i%3)); keyval(o,'location',[(0,(x-s,y,z)),(N+1,(x+s,y,z))]); linear(o)
    return O
def flakes(n,N,box_,m,seed=0,size=(.03,.07),fall=.5,wind=.3):
    r=random.Random(seed); me=bpy.data.meshes.new('fk'); me.from_pydata([(-.5,0,-.3),(.5,0,-.3),(.5,.12,.3),(-.5,.12,.3)],[],[(0,1,2,3)]); me.materials.append(m); x0,x1,y0,y1,z0,z1=box_
    for i in range(n):
        o=link(bpy.data.objects.new('fk',me)); s=r.uniform(*size); o.scale=(s,s,s*1.3); p=V((r.uniform(x0,x1),r.uniform(y0,y1),r.uniform(z0,z1))); v=V((wind*r.uniform(.4,1.6),r.uniform(-.1,.1),-fall*r.uniform(.5,1.5))); rv=[r.uniform(-7,7) for _ in range(3)]; ra=[r.uniform(0,6) for _ in range(3)]
        for f in(0,N+1): o.location=p+v*(f/24); o.rotation_euler=[ra[k]+rv[k]*f/24 for k in range(3)]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        linear(o)
def firework(x,y,z,R,t0,mats_,N,seed=0,life=40):
    """three stacked paper bursts that spring open on a beat, turn, and fold away"""
    for k,m in enumerate(mats_):
        o=sheet(burst(R*(1-.27*k),24-4*k,3-(k>1),seed+k),m,m,.02,'fw',.002); o.location=(x,y-.18*k,z)
        def fn(f,k=k): u=f-t0-k*1.4; s=back(prog(u,0,9),1.6)*(1-inq(prog(u,life-9,life),2)); s=max(s,.0005) if u>0 else .0005; o.scale=(s,1,s); o.rotation_euler=(0,math.radians((8 if k%2 else -8)*outq(prog(u,0,life))+k*7),0)
        animate(1,N,fn,[o])
def lantern(R=.42):
    if 'lant' in bpy.data.meshes: me=bpy.data.meshes['lant']
    else:
        m=bpy.data.materials.new('lant'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.55,.012,.008,1); b.inputs['Roughness'].default_value=.55; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(1,.36,.07,1); e[1].color=(.50,.012,.004,1); e[1].position=.75; L.new(lw.outputs['Facing'],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.7; g=goldleaf('lgold')
        nu,nv=48,20; V_=[];F=[];M=[]
        for j in range(nv+1):
            t=-1.12+2.24*j/nv; z=.80*math.sin(t); r=math.cos(t)
            for i in range(nu): a=2*math.pi*i/nu; q=r*(1+.028*math.cos(a*16)); V_.append((q*math.cos(a),q*math.sin(a),z))
        for j in range(nv):
            for i in range(nu): F.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i)); M.append(0)
        def cyl(r0,z0,z1,n=24):
            b_=len(V_)
            for z in(z0,z1): V_.extend([(r0*math.cos(2*math.pi*i/n),r0*math.sin(2*math.pi*i/n),z) for i in range(n)])
            for i in range(n): F.append((b_+i,b_+(i+1)%n,b_+n+(i+1)%n,b_+n+i)); M.append(1)
            F.append(tuple(b_+n+i for i in range(n))); M.append(1)
        cyl(.46,.70,.84); cyl(.46,-.84,-.70); cyl(.03,.84,1.15,8); cyl(.05,-1.15,-.84,8)
        for i in range(16): a=2*math.pi*i/16; x,y=.07*math.cos(a),.07*math.sin(a); b_=len(V_); V_.extend([(x,y,-1.15),(x*1.35,y*1.35,-1.15),(x*1.9,y*1.9,-1.95),(x*1.6,y*1.6,-1.95)]); F.append((b_,b_+1,b_+2,b_+3)); M.append(1)
        me=bpy.data.meshes.new('lant'); me.from_pydata(V_,[],F); me.materials.append(m); me.materials.append(g); me.polygons.foreach_set('material_index',M); me.polygons.foreach_set('use_smooth',[x==0 for x in M])
    o=link(bpy.data.objects.new('lant',me)); o.scale=(R,)*3; return o
def lanterns(L,N,rise=.9):
    for i,(x,y,z,R) in enumerate(L):
        o=lantern(R); 
        def fn(f,i=i): t=f/24; o.location=(x+.12*math.sin(t*1.3+i),y,z+rise*(1+.25*math.sin(i*2.1))*t); o.rotation_euler=(math.radians(4*math.sin(t*2+i)),math.radians(5*math.sin(t*1.7+i*2)),i)
        animate(1,N,fn,[o])
def GOAT(mm,scale=1.0,kind='red'):
    if kind=='red': return Goat((mm['red'],mm['dark'],mm['leaf'],mm['gold']),scale)
    if kind=='gold': return Goat((mm['goldp'],mm['goldd'],mm['red'],mm['gold']),scale)
    g=Goat((mm['ivory'],mm['ivoryd'],mm['red'],mm['gold']),scale); return g
def more_mats(mm):
    mm['goldp']=paper('goldp',(.80,.38,.045),trans=.10); mm['goldd']=paper('goldd',(.42,.17,.02),trans=.1); mm['ivory']=paper('ivory',(.93,.87,.75),trans=.15); mm['ivoryd']=paper('ivoryd',(.48,.38,.27),trans=.15); mm['fw1']=shine('fw1',.95); mm['fw2']=shine('fw2',.9,(1,.80,.52)); mm['fw3']=shine('fw3',1.1,(1,.22,.02)); return mm
def shine(name,e=1.0,col=(1,.50,.13)):
    m=goldleaf(name); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=e; return m
def sun_disc(mm,x,y,z,R,e=1.0,col=(1,.128,.0),rays=True):
    """CoolFly-orange paper sun with a cut ray collar"""
    o=sheet(disc(R),emission('sund',col,e),mm['gold'],.04,'sun',.002); o.location=(x,y,z)
    if rays:
        n=48; g=disc(R*1.30).difference(U(*[drop((R*1.10*math.cos(2*math.pi*k/n),R*1.10*math.sin(2*math.pi*k/n)),360*k/n,R*.15,R*.045) for k in range(n)])); cm=paper('collar',(.03,.014,.004),(.03,.010,.002),(-R*1.2,R*.9),trans=0,fib=.6); cb=cm.node_tree.nodes['Principled BSDF']; cb.inputs['Emission Color'].default_value=(1,.44,.075,1); cb.inputs['Emission Strength'].default_value=1.32; q=sheet(g,cm,mm['gold'],.03,'collar',.003); q.location=(x,y-.4,z)
        for f in(0,97): q.rotation_euler=(0,math.radians(f*.35),0); q.keyframe_insert('rotation_euler',frame=f)
        linear(q); glow('sunback',(x,y+2.5,z),(x,y,z),R*2.4,R*R*36,(1,.62,.25))
    return o
def dawn_world(mm,sun=(0,26,6,5.5),e=1.15):
    w=bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value=(1,.62,.48,1); w.inputs[1].default_value=.13
    bg=sheet(box(-70,-20,70,45),paper('skyd',(.42,.006,.008),(.95,.22,.045),(-2,17),trans=0,fib=.4),mm['gold'],.02,'sky',.01); bg.location.y=36; x,y,z,R=sun; glow('skyl',(x,y+4,z-2),(x,36,z+4),18,3600,(1,.70,.45)); return sun_disc(mm,x,y,z,R,e)
def craft_st(lite=False): c=Craft(lite=lite,smear=True); return c
class Fleet(Craft):
    """Pro / Urban with the same interface as Craft"""
    def __init__(s,kind):
        with bpy.data.libraries.load(f'{LIB}/{kind}.blend') as (a,b): b.collections=[kind.upper()]
        link_col(b.collections[0]); s.root=[o for o in b.collections[0].objects if o.type=='EMPTY'][0]; s.root.rotation_mode='XYZ'; s.smear=[]
        if kind=='pro':
            for nm,x,y,z in [('FL_u',1.24,-1.12,.945),('FL_l',1.24,-1.12,.52),('FR_u',-1.24,-1.12,.945),('FR_l',-1.24,-1.12,.52),('RL_u',1.24,1.14,.945),('RL_l',1.24,1.14,.52),('RR_u',-1.24,1.14,.945),('RR_l',-1.24,1.14,.52)]:
                e=link(bpy.data.objects.new('prop_'+nm,None)); e.location=(x,y,z); s.smear.append(s._smear(e))
def ride(g,root,off,rotz,scale=1.0):
    """goat stands in the craft's own frame: off = shelf position (craft space), rotz turns the paper plane"""
    e=link(bpy.data.objects.new('ride',None)); e.parent=root; e.location=off; e.rotation_euler=(0,0,math.radians(rotz)); g.root.parent=e; g.root.location=(0,0,HOOF*scale); return e
FACE_R=90   # craft yaw that points the nose to +X
# the goat is the pilot: hips on the seat, front hooves on the controls. (hip in craft space, scale, body pitch)
SIT=dict(hu=30,hl=-62,Hu=22,Hl=-54,fu=16,fl=6,Fu=6,Fl=12,head=-44,tail=20)
STANDUP=dict(hu=-64,hl=6,Hu=-56,Hl=-4,fu=24,fl=8,Fu=14,Fl=14,head=-58,tail=-20)     # Urban is ridden standing, hooves on the handlebar
SEAT={'st':((0,.36,.66),.53,46),'pro':((0,.36,.70),.53,46),'urban':((0,.86,.95),.80,66)}
def sit(g,root,kind='st',turn=0,fill=0):
    """turn: swings the paper towards the lens; fill: a lamp that only the goat receives"""
    p,sc_,pit=SEAT[kind]; e=link(bpy.data.objects.new('sit',None)); e.parent=root; e.location=p; e.rotation_euler=(0,0,math.radians(-90+turn)); g.root.parent=e; g.root.scale=(sc_,)*3; g.pit=pit; g.base=STANDUP if kind=='urban' else SIT; seated(g)
    if fill:
        l=glow('fill_'+g.root.name,(0,0,0),(0,1,0),.7,fill,(1,.90,.78)); l.parent=e; l.location=(.5,-1.9,.9); l.rotation_mode='QUATERNION'; l.rotation_quaternion=(V((.15,0,.30))-V(l.location)).to_track_quat('-Z','Y'); l.visible_camera=False
        c=bpy.data.collections.new('only_'+g.root.name); l.light_linking.receiver_collection=c
        for o in g.root.children_recursive:
            if o.type=='MESH': c.objects.link(o)
    return e
def seated(g,P=None,pitch=0):
    """P adds to the resting pose; the hip joint stays on the cushion whatever the body does"""
    k=g.root.scale[0]; a=math.radians(g.pit+pitch); hx,hz=GJ['hu']; g.pose({**g.base,**{k_:g.base.get(k_,0)+v for k_,v in (P or {}).items()}},-k*(hx*math.cos(a)-hz*math.sin(a)),-k*(hx*math.sin(a)+hz*math.cos(a)),0,g.pit+pitch)

exec(open('/home/user/productvideo/cg2027/spring/scenes_b.py').read())
# ============================================================ driver
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--f',default=''); ap.add_argument('--w',type=int,default=1600); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--out',default=f'{SP}/frames/spring'); ap.add_argument('--tag',default=''); a=ap.parse_args()
    fn,N=S[a.shot]; sc=reset(a.w,round(a.w*9/16),spp=a.spp,bounces=4); sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=2; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=48; sc.cycles.min_transparent_bounces=48
    sc.render.motion_blur_shutter=.36; fn(sc,N); fr=range(1,N+1)
    if a.f: fr=[int(x) for x in a.f.split(',')]
    os.makedirs(f'{a.out}/{a.shot}{a.tag}',exist_ok=True)
    for f in fr:
        p=f'{a.out}/{a.shot}{a.tag}/{f:04d}.exr'
        if os.path.exists(p) and not a.tag: continue
        sc.frame_set(f); sc.render.filepath=p+'.part.exr'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.part.exr',p); print('F',a.shot,f,round(time.time()-t,1),flush=True)
