import sys,argparse,time,json; sys.path.insert(0,'/home/user/productvideo/cg2027/ces')
from scenes import *
SUN={'belfast_sunset_puresky':140.4,'industrial_sunset_02_puresky':144.1,'qwantani_dusk_2_puresky':140.1,'qwantani_sunset_puresky':144.1}
S={}
def shot(n,frames):
    def d(f): S[n]=(f,frames); return f
    return d
def cam_anim(cam,N,pos,tgt,lens=None,focus=None,roll=None):
    def fn(f):
        u=(f-1)/(N-1); cam.location=pos(u); aim(cam,tgt(u),roll(u) if roll else 0)
    animate(1,N,fn,[cam])
    for f in range(0,N+2):
        u=(f-1)/(N-1)
        if lens: cam.data.lens=lens(u); cam.data.keyframe_insert('lens',frame=f)
        if focus and cam.data.dof.use_dof: 
            p=focus(u); cam.data.dof.focus_distance=p if isinstance(p,float) else (Vector(pos(u))-Vector(p)).length; cam.data.dof.keyframe_insert('focus_distance',frame=f)
V=Vector
def mix(a,b,e=smooth): return lambda u:V(a).lerp(V(b),e(u))
def move(o,N,fn):
    def g(f): fn((f-1)/(N-1),f)
    animate(1,N,g,[o])
def power(l,pts): keyval(l.data,'energy',pts)
def softstrip(l,p=2.0):
    """area light that fades toward its edges, so its reflection rolls off instead of ending in a hard line"""
    d=l.data; d.use_nodes=True; nt=d.node_tree; e=nt.nodes['Emission']; g=nt.nodes.new('ShaderNodeNewGeometry'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Parametric'],x.inputs[0])
    def m(op,a,b=None):
        n=nt.nodes.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: nt.links.new(v,n.inputs[i])
        return n.outputs[0]
    f=[m('POWER',m('SINE',m('MULTIPLY',x.outputs[i],math.pi)),p) for i in (0,1)]; nt.links.new(m('MULTIPLY',m('MULTIPLY',f[0],f[1]),2.6),e.inputs['Strength'])
def macro_paint(cr=.06):
    """close-ups: no orange peel, slightly softer clearcoat"""
    for mt in bpy.data.materials:
        if not mt.use_nodes: continue
        b=mt.node_tree.nodes.get('Principled BSDF')
        if not b or not b.inputs['Coat Normal'].is_linked: continue
        for l in list(b.inputs['Coat Normal'].links): mt.node_tree.links.remove(l)
        for l in list(b.inputs['Coat Roughness'].links): l.from_node.inputs['To Max'].default_value=cr
# ============================================================ STUDIO
@shot('s01',48)
def s01(sc,N):
    c=Craft(); gloss_floor(); macro_paint()
    a=area('sweep',(0,0,1.9),(0,-1.1,.6),.42,150,(1,.98,.95),sy=2.6); softstrip(a)
    def fn(u,f): a.location=(.15,lerp(1.4,-2.5,smooth(u)),1.55); aim(a,(0,-1.25,.62))
    move(a,N,fn); power(a,[(1,0),(8,22),(26,62),(30,54),(48,62)])
    r=area('rim',(2.6,.6,.9),(0,-1.2,.62),.25,70,(1,.52,.24),sy=2.4); power(r,[(1,0),(14,0),(30,60)])
    k=area('cool',(-2.8,-1.0,1.3),(0,-1.2,.6),.2,26,(.66,.8,1),sy=2); power(k,[(1,4),(20,10),(48,26)])
    cam=camera(70,1.7); cam_anim(cam,N,mix((-.80,-2.15,.80),(-.42,-2.28,.93),lambda u:u),mix((-.12,-1.36,.63),(.0,-1.40,.655),lambda u:u),focus=lambda u:(-.02,-1.50,.655))
@shot('s02',24)
def s02(sc,N):
    c=Craft(); gloss_floor()
    a=area('sweep',(0,0,2),(0,0,1),.10,60,(1,.97,.93),sy=2.2)
    move(a,N,lambda u,f:(setattr(a,'location',(lerp(-1.5,1.2,u),-.4,2.0)),aim(a,(0,.2,1.1))))
    area('rim',(1.8,2.6,1.7),(0,.3,1.1),.3,80,(1,.55,.27),sy=2); area('cool',(-2.6,1.2,1.0),(0,.3,1),.3,34,(.6,.77,1),sy=2)
    cam=camera(70,1.8); cam_anim(cam,N,mix((-.98,-.95,1.42),(-.78,-1.05,1.44),lambda u:u),mix((-.06,.40,1.10),(-.01,.42,1.11),lambda u:u),focus=lambda u:V((-.30,.05,1.24)).lerp(V((-.12,.52,1.05)),smooth(prog(u,.25,.7))))
@shot('s03',24)
def s03(sc,N):
    c=Craft(); gloss_floor(); led=bpy.data.materials['st_led'].node_tree.nodes['Principled BSDF']; keyval(led,"inputs['Emission Strength']",[(1,0),(8,0),(9,16),(14,8)])
    a=area('sweep',(0,0,2),(0,0,1),.12,46,(1,.98,.95),sy=1.5); move(a,N,lambda u,f:(setattr(a,'location',(lerp(2.4,1.0,u),-1.9,1.75)),aim(a,(1.16,-1.14,.62))))
    area('rim',(.2,.3,1.25),(1.16,-1.14,.6),.25,34,(1,.55,.27),sy=1.6); area('cool',(2.9,-.2,.7),(1.16,-1.14,.55),.2,16,(.6,.77,1),sy=1.4)
    cam=camera(80,2.0); cam_anim(cam,N,mix((2.02,-2.02,.86),(1.90,-2.12,.80),lambda u:u),mix((1.13,-1.14,.60),(1.13,-1.14,.58),lambda u:u),focus=lambda u:(1.24,-1.22,.58))
@shot('s04',48)
def s04(sc,N):
    c=Craft(); gloss_floor()
    a=area('top',(0,.35,2.25),(0,.35,.5),.55,0,(1,.97,.93),sy=1.1); power(a,[(1,0),(3,0),(5,46),(7,10),(10,62),(48,62)])
    b=area('front',(0,-2.6,1.9),(0,.4,.7),.9,0,(1,1,1),sy=.35); power(b,[(1,0),(10,3),(30,13)])
    r=area('rl',(2.2,2.0,1.4),(0,.4,.9),.25,0,(1,.55,.27),sy=2); power(r,[(1,3),(24,48)]); q=area('rr',(-2.2,2.0,1.4),(0,.4,.9),.25,0,(1,.55,.27),sy=2); power(q,[(1,3),(24,48)])
    cam=camera(52,2.2); cam_anim(cam,N,mix((0,-1.72,1.10),(0,-1.36,1.05),lambda u:u),mix((0,.5,.74),(0,.5,.78),lambda u:u),focus=lambda u:(0,.58,.9))
PART={'st_cowlF':(0,-.95,.20),'st_cowlR':(0,.95,.26),'st_seat':(0,.10,.92),'st_seatpan':(0,0,.50),'st_panelL':(.78,0,0),'st_panelR':(-.78,0,0),'st_battery':(0,0,-.46),'st_arm_FL':(.62,-.20,0),'st_arm_FR':(-.62,-.20,0),'st_arm_RL':(.62,.20,0),'st_arm_RR':(-.62,.20,0)}
def anchors(cam,pts,N,name):
    """project moving 3-D anchors to 0..1 screen space for the 2-D callouts"""
    from bpy_extras.object_utils import world_to_camera_view as w; sc=bpy.context.scene; out={k:[] for k in pts}
    for f in range(1,N+1):
        sc.frame_set(f)
        for k,(o,p) in pts.items(): v=w(sc,cam,(o.matrix_world@V(p)) if o else V(p)); out[k].append([round(v.x,5),round(1-v.y,5)])
    json.dump(out,open(f'{SP}/work/anchors_{name}.json','w'))
@shot('s05',96)
def s05(sc,N):
    c=Craft(); d=c.d; obs=[]; Z=.80
    order=['st_cowlF','st_cowlR','st_panelL','st_panelR','st_seat','st_seatpan','st_arm_FL','st_arm_RR','st_arm_FR','st_arm_RL','st_battery']
    def ex(f,i):
        f=f-1; o=back(prog(f,2+i*1.1,24+i*1.1),1.15); drift=1+.05*prog(f,24,80); cl=inq(prog(f,72+i*.55,83+i*.35),3); return o*drift*(1-cl)
    def fn(f):
        c.root.location=(0,0,Z)
        for i,k in enumerate(order): o=d[k]; o.location=V(c.home[o.name])+V(PART[k])*ex(f,i)
        for p in c.props:
            q=p.name.split('.')[0]; corner=q[5:7]; i=order.index('st_arm_'+corner); e=ex(f,i); up=1 if q.endswith('u') else -1; p.location=V(c.home[p.name])+(V(PART['st_arm_'+corner])+V((0,0,.42*up)))*e; p.rotation_euler.z=math.radians(up*(20+f*1.4))
    animate(1,N,fn,[c.root]+[d[k] for k in order]+c.props)
    hall(padon=False,fins=.55,amb=.03,R=11); halo(5.4,2.4,.8,760); sides(330,240,1.0); nofloor(area('f',(-2.5,-6.5,2.6),(0,0,1.2),3.0,210,(1,1,1),sy=1.2)); area('back',(0,6,5.6),(0,0,1.4),6,420,(1,.62,.36),sy=.5)
    k=area('hit',(0,-3,3.5),(0,0,1),3,0,(1,.95,.9)); power(k,[(80,0),(84,0),(86,1300),(96,0)])
    ang=lambda u:math.radians(lerp(-46,-10,smooth(u))); Rr=lambda u:lerp(7.0,6.3,u)
    cam=camera(44,4.5); P=lambda u:V((math.sin(ang(u))*Rr(u),-math.cos(ang(u))*Rr(u),lerp(2.7,1.9,smooth(u)))); cam_anim(cam,N,P,mix((0,0,1.36),(0,0,1.30)),focus=lambda u:(0,-.5,1.3))
    return dict(anchors=(cam,{'props':(d['prop_FL_u'],(0,0,.05)),'arm':(d['st_arm_FR'],(-1.166,-1.138,.55)),'batt':(d['st_battery'],(0,-.9,.5)),'seat':(d['st_seat'],(0,.6,.95)),'fc':(d['st_frame'],(0,-1.1,.72)),'frame':(d['st_frame'],(-.38,.2,.05))}))
def hall(e=14,padon=True,fins=1.0,amb=.018,R=9.5):
    """launch hall: gloss floor, pad, an arc of vertical light fins and a halo softbox overhead"""
    fl=gloss_floor(r=.12); d=pad(e) if padon else {}
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=amb
    mf=bpy.data.materials.new('fin'); mf.use_nodes=True; nt=mf.node_tree; N=nt.nodes; L=nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=5.5; L.new(sp.outputs[2],mr.inputs[0]); cr=N.new('ShaderNodeValToRGB'); q=cr.color_ramp.elements; q[0].color=(1,.30,.07,1); q[1].color=(.10,.05,.04,1); q[1].position=1; x=q.new(.35); x.color=(1,.55,.30,1); L.new(mr.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],em.inputs[0]); em.inputs[1].default_value=3.2*fins; L.new(em.outputs[0],o.inputs[0]); d['fin']=em
    dark=mat('finbody',(.02,.02,.022),0,.35); n=29
    for i in range(n):
        a=math.radians(lerp(-82,82,i/(n-1))); x,y=R*math.sin(a),R*math.cos(a)*.92+.4
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,2.9)); b=bpy.context.object; b.scale=(.34,.10,5.8); b.rotation_euler.z=-a; b.data.materials.append(dark)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x-.06*math.sin(a),y-.06*math.cos(a),2.85)); b=bpy.context.object; b.scale=(.035,.03,5.6); b.rotation_euler.z=-a; b.data.materials.append(mf)
    return d
def halo(z=4.6,R=1.9,w=.5,p=520,col=(1,.975,.94),n=14):
    """ring softbox built from area lights so it reads as one clean loop in the clearcoat"""
    L=[]
    for i in range(n):
        a=2*math.pi*i/n; o=area(f'halo{i}',(R*math.cos(a),R*math.sin(a),z),(R*math.cos(a)*.6,R*math.sin(a)*.6,0),2*math.pi*R/n*.98,p/n,col,sy=w); 
        o.rotation_mode='XYZ'; o.rotation_euler=(0,0,a+math.pi/2); L.append(o)
    nofloor(*L); return L
def sides(l=170,r=110,y=1.6):
    A=area('l',(4.4,y+1.6,4.6),(0,0,.7),.35,l*1.7,(1,.55,.27),sy=3.0); B=area('r',(-4.4,y+1.6,4.6),(0,0,.7),.35,r*1.7,(.62,.78,1),sy=3.0); nofloor(A,B)
    return A,B
@shot('s06',48)
def s06(sc,N):
    c=Craft(smear=False); p=hall(16); r=p['ring']; cu=r.data; keyval(cu,'bevel_factor_end',[(1,0),(20,1.0)])
    for i,fc in enumerate(fcs(cu)):
        for k in fc.keyframe_points: k.interpolation='SINE'
    keyval(p['m3'].node_tree.nodes['Emission'],"inputs['Strength']",[(1,0),(22,0),(24,9),(27,2),(30,7)]); keyval(p['m2'].node_tree.nodes['Emission'],"inputs['Strength']",[(1,0),(16,0),(26,5)])
    keyval(p['fin'],"inputs['Strength']",[(1,0),(20,0),(23,3.6),(26,1.4),(30,3.0),(48,3.2)])
    for o in halo(): power(o,[(1,1.5),(20,3),(24,44),(48,40)])
    A,B=sides(); power(A,[(1,10),(20,20),(24,200)]); power(B,[(1,8),(20,14),(24,130)])
    for i,o in enumerate(c.props): o.rotation_euler.z=math.radians(i*37)   # parked: rotors stay still while the seat is empty
    q=area('front',(-1.8,-6.5,2.6),(0,0,.7),2.2,0,(1,.97,.94),sy=.8); nofloor(q); power(q,[(1,0),(20,0),(25,85),(48,85)]); cam=camera(42,4); cam_anim(cam,N,mix((-3.4,-9.0,5.6),(-1.5,-8.9,2.35),smoother),mix((0,-1.5,.2),(0,-1.25,.62),smoother),focus=lambda u:(0,-1.0,.6))
EYE=V((0,.40,1.13))   # pilot's eye point, craft space
def seat_hall():   # hall lighting for the two shots from the seat
    p=hall(16); halo(3.8,1.8,.4,420); area('l',(2.4,.6,2.4),(0,.6,.9),.3,150,(1,.55,.27),sy=2.0); area('r',(-2.4,.6,2.4),(0,.6,.9),.3,110,(.62,.78,1),sy=2.0); return p
@shot('s07a',24)
def s07a(sc,N):
    """take the seat: the lens travels over the headrest and stops where the pilot's eyes would be. nobody is ever in frame"""
    c=Craft(); c.root.rotation_euler.z=math.pi; p=seat_hall(); keyval(p['fin'],"inputs['Strength']",[(1,1.3),(12,1.5),(16,3.4),(18,2.4),(24,3.6)])
    def fn(f):
        for i,o in enumerate(c.props): o.rotation_euler.z=math.radians((1 if i%2 else -1)*(i*37+.42*max(0,f-11)**2))
    animate(1,N,fn,c.props)
    cam=camera(21,4); cam.parent=c.root; u_=lambda f:smooth(prog(f,-7,14))
    def cf(f): u=u_(f); cam.location=V((0,2.35,1.20)).lerp(EYE,u); aim(cam,(0,-3,lerp(1.02,.72,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=lerp(1.7,3.2,u_(f)); cam.data.dof.keyframe_insert('focus_distance',frame=f)
@shot('s07b',24)
def s07b(sc,N):
    """lift-off, from the seat"""
    c=Craft(smear=True); c.spin(1,N,83); p=seat_hall(); keyval(p['fin'],"inputs['Strength']",[(1,3.6),(24,6.0)])
    def fn(f): u=prog(f,1,30); c.root.location=(0,0,2.1*u**2.2); c.root.rotation_euler=(math.radians(lerp(0,-4,smooth(prog(f,3,20)))+.35*math.sin(f*2.1)*u),math.radians(.5*math.sin(f*1.7)*u),math.pi)
    animate(1,N,fn,[c.root]); cam=camera(21,4); cam.parent=c.root
    def cf(f): k=prog(f,1,12); cam.location=EYE+V((.003*math.sin(f*2.9),0,.004*math.sin(f*3.7)))*k; aim(cam,(0,-3,.72))
    animate(1,N,cf,[cam]); cam.data.dof.focus_distance=3.2
# ============================================================ DESERT
exec(open('/home/user/productvideo/cg2027/ces/desert.py').read())
# ============================================================ driver
NAMES=('st_cowlF','st_cowlR','st_seat','st_seatpan','st_panelL','st_panelR','st_battery','st_frame','st_arm_FL','st_arm_FR','st_arm_RL','st_arm_RR')+tuple(f'prop_{a}{b}_{c}' for a in 'FR' for b in 'LR' for c in 'ul')   # whole aircraft
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--f',default=''); ap.add_argument('--w',type=int,default=1600); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--out',default=f'{SP}/frames/ces'); ap.add_argument('--tag',default=''); ap.add_argument('--border',default=''); ap.add_argument('--patch',action='store_true'); ap.add_argument('--whole',action='store_true'); a=ap.parse_args()
    fn,N=S[a.shot]; sc=reset(a.w,round(a.w*9/16),spp=a.spp,bounces=4); sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=3; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=96; sc.cycles.min_transparent_bounces=96
    info=fn(sc,N) or {}
    if a.border: r=sc.render; r.use_border=True; r.use_crop_to_border=False; x0,x1,y0,y1=map(float,a.border.split(',')); r.border_min_x=x0; r.border_max_x=x1; r.border_min_y=1-y1; r.border_max_y=1-y0   # patch renders: image-space box, y down
    if 'anchors' in info: anchors(info['anchors'][0],info['anchors'][1],N,a.shot)
    if a.f=='none': sys.exit()
    fr=range(1,N+1)
    if a.f: fr=[int(x) for x in a.f.split(',')] if ',' in a.f or '-' not in a.f else range(*[int(x)+i for i,x in enumerate(a.f.split('-'))])
    os.makedirs(f'{a.out}/{a.shot}{a.tag}',exist_ok=True)
    for f in fr:
        p=f'{a.out}/{a.shot}{a.tag}/{f:04d}.exr'
        if os.path.exists(p) and not a.tag: continue
        if a.patch: import patch; t=time.time(); k=patch.frame(sc,f,f'{SP}/frames/ces/{a.shot}/{f:04d}.exr',p,a.shot<'s08',NAMES if a.whole else patch.COWLS); print('P',a.shot,f,round(k,3),round(time.time()-t,1),flush=True); continue   # only the cowls, blended into the finished frame
        sc.frame_set(f); sc.render.filepath=p+'.part.exr'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.part.exr',p); print('F',a.shot,f,round(time.time()-t,1),flush=True)
