"""March 14 film. Clocks jump ahead; the evening gets one more hour of light.
Nobody is on screen: the aircraft is parked with still rotors until the camera takes the seat, and the flight is seen from that seat or as a shadow."""
exec(open('/home/user/productvideo/cg2027/ces/shots.py').read().split('# ============================================================ driver')[0]); S={}
exec(open('/home/user/productvideo/cg2027/daylight/field.py').read())
SKY='qwantani_sunset_puresky'
def golden(az,el=9,sun=7.5,k=.62,col=(1,.52,.24)): return sky(SKY,az,k,sun,col,el=el,amb=1.0,cap=5,tint=(1.05,.95,.86),angle=.9)
def parked(turn=lambda i:i*37+12):
    c=Craft()
    for i,o in enumerate(c.props): o.rotation_mode='XYZ'; o.rotation_euler.z=math.radians(turn(i))
    return c
def blade_axis(o):
    """angle of the blade line in the prop's own plane (from the tips), so it can be parked at an exact angle"""
    v=np.array([tuple(q.co) for q in o.data.vertices])[:,:2]; r=np.hypot(*v.T); k=v[r>r.max()*.9]; k=k*np.sign(k[:,1:2]+1e-9); return math.atan2(k[:,1].mean(),k[:,0].mean())
# ---------------------------------------------------------------- 1. two becomes three, then runs on to six
@shot('d01',84)
def d01(sc,N):
    root,H=clock(); wall=mat('wall',(.30,.29,.31),0,.9); nt=wall.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; n.inputs['Detail'].default_value=5; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.18; b.inputs['Distance'].default_value=.002; nt.links.new(n.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.018)); bpy.context.object.data.materials.append(wall)
    fr=mat('frame',(.02,.02,.02),0,.8)                                      # a window out of frame throws its bars on the wall
    piv=link(bpy.data.objects.new('win',None))
    for x in(-.52,-.17,.18,.53): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,.1,1.2)); o=bpy.context.object; o.scale=(.030,1.3,.02); o.data.materials.append(fr)
    for y in(-.52,-.10,.32,.74): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,y,1.2)); o=bpy.context.object; o.scale=(1.1,.030,.02); o.data.materials.append(fr)
    for x,y,w,h in((0,1.95,6,2.4),(0,-1.9,6,2.75),(-1.75,.1,2.4,6),(1.75,.1,2.4,6)): bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,1.2)); o=bpy.context.object; o.scale=(w,h,1); o.data.materials.append(fr)
    l=bpy.data.lights.new('sun','SUN'); l.angle=math.radians(1.2); so=link(bpy.data.objects.new('sun',l)); f1=area('fill',(-.8,.7,1.0),(0,0,0),1.0,1.2,(.45,.58,1)); f1.visible_glossy=False; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.05,.07,.12,1); bg.inputs[1].default_value=.35
    T0,T1,T2,T3=22,36,42,78
    def clk(f): return 2+smooth(prog(f,T0,T1)) if f<T2 else 3+3*io_(prog(f,T2,T3))
    def io_(u): return u*u*(3-2*u)
    night,dawn,noon,gold=[np.array(c) for c in((.34,.50,1.0),(1.0,.55,.42),(1.0,.93,.82),(1.0,.50,.18))]
    def fn(f):
        h=clk(f); jerk=lambda s:math.floor(s)+back(cl_((s%1)*7),1.6) ; hands(H,h,jerk((f+4)/24)-1 if f<T0 else (f-T0)*2.4+0)
        u=prog(f,T2,T3); k=prog(f,T1-6,T2); x=lerp(-.36,.33,u); y=lerp(.30,.44,u)-.35*math.sin(math.pi*u); so.rotation_euler=V((x,y,1)).to_track_quat('Z','Y').to_euler(); c=night*(1-k)+k*(dawn*(1-prog(u,.0,.35))+noon*prog(u,.0,.35)*(1-prog(u,.55,.95))+gold*prog(u,.55,.95)); l.color=tuple(c); l.energy=lerp(.55,lerp(2.6,4.2,math.sin(math.pi*u)),k); f1.data.energy=lerp(1.3,2.2,k); f1.data.color=tuple(lerp(a,b_,k) for a,b_ in zip((.45,.58,1),(.85,.80,.85)))
        for d,p in((l,'color'),(l,'energy'),(f1.data,'energy'),(f1.data,'color')): d.keyframe_insert(p,frame=f)
    animate(1,N,fn,[*H,so]); cam=camera(50,4)
    def cf(f):
        u=smooth(prog(f,T2-4,T3)); cam.location=V((lerp(.15,0,u),lerp(-.16,0,u),lerp(.46,.56,u))); aim(cam,(lerp(.098,0,u),lerp(-.004,0,u),0))
        if u>.98: cam.rotation_euler=(0,0,0)
    animate(1,N,cf,[cam]); cam.data.dof.focus_distance=.5; cam.data.dof.aperture_fstop=8
def cl_(x): return max(0,min(1,x))
# ---------------------------------------------------------------- 2. the hands are a propeller; the field opens
@shot('d02',48)
def d02(sc,N):
    golden(25,el=27,sun=11,k=.95); c=parked(lambda i:0); bpy.context.view_layer.update()
    for o in c.props: o.rotation_mode='XYZ'; o.rotation_euler.z=math.pi/2-blade_axis(o)
    meadow(12,24,dense=2.4,lush=True); bpy.context.view_layer.update(); p=max(c.props,key=lambda o:(round(-o.matrix_world.translation.y,1),round(o.matrix_world.translation.x,1),o.matrix_world.translation.z)); q=p.matrix_world.translation.copy(); print('PROP',p.name,tuple(q)); cam=camera(50,5.6)
    def cf(f): u=smooth(prog(f,6,N+8)); cam.location=(lerp(q.x,0,u),lerp(q.y,-.1,u),q.z+lerp(2.05,8.2,u)); cam.rotation_mode='XYZ'; cam.rotation_euler=(0,0,math.radians(lerp(0,-16,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): u=smooth(prog(f,6,N+8)); cam.data.dof.focus_distance=lerp(2.05,8.0,u); cam.data.dof.keyframe_insert('focus_distance',frame=f)
# ---------------------------------------------------------------- 3. the sun changes its mind
@shot('d03',72)
def d03(sc,N):
    nt=sc.world.node_tree; bg=nt.nodes['Background']; s=nt.nodes.new('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING'; s.sun_disc=True; s.sun_size=math.radians(.75); s.sun_intensity=1.0; s.altitude=600; s.air_density=1.25; s.aerosol_density=2.4; s.ozone_density=1.6; az=math.radians(-121); s.sun_rotation=math.pi/2-az; nt.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.20
    c=parked(); O=meadow(17,130,sector=(4.4,3.0,215,48)); breeze(O,N); b=area('bounce',(3.6,5.2,2.6),(0,0,.7),3.0,150,(1,.80,.62)); b.visible_glossy=False; cam=camera(40,5.6)
    for f in range(0,N+2): e=cat([(0,4.4),(14,2.9),(22,2.5),(30,3.0),(N,9.0)],f); s.sun_elevation=math.radians(e); s.keyframe_insert('sun_elevation',frame=f); bg.inputs[1].default_value=cat([(0,.17),(22,.21),(40,.17),(N,.115)],f); bg.inputs[1].keyframe_insert('default_value',frame=f)
    cam_anim(cam,N,mix((3.6,3.9,.62),(3.3,4.3,.72),lambda u:u),mix((-.55,0,1.05),(-.55,0,1.10),lambda u:u),focus=lambda u:(.3,.3,.7))
# ---------------------------------------------------------------- 4. take the seat
@shot('d04',30)
def d04(sc,N):
    golden(-96,el=8); c=Craft(); O=meadow(15,110,sector=(0,2.6,-90,62)); breeze(O,N,2.0)
    def bd(o): v=np.array([tuple(q.co) for q in o.data.vertices])[:,:2]; r=np.hypot(*v.T); k=v[r>r.max()*.85]; q=np.arctan2(k[:,1],k[:,0]); return .5*math.atan2(np.sin(2*q).mean(),np.cos(2*q).mean())
    A0=[math.radians(q)-bd(o) for q,o in zip((-16,9,14,-21,22,-8,11,-13),c.props)]      # parked spread left and right, not end-on to the lens
    def fn(f):
        for i,o in enumerate(c.props): o.rotation_mode='XYZ'; o.rotation_euler.z=A0[i]+math.radians((1 if i%2 else -1)*.42*max(0,f-15)**2)
    animate(1,N,fn,c.props); area('l',(1.9,1.4,2.2),(0,.4,.9),.8,40,(1,.72,.52)); cam=camera(21,4); u_=lambda f:smooth(prog(f,-5,17))
    def cf(f): u=u_(f); cam.location=V((0,2.35,1.22)).lerp(EYE,u); aim(cam,(0,-3,lerp(1.02,.84,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=lerp(1.8,6,u_(f)); cam.data.dof.keyframe_insert('focus_distance',frame=f)
# ---------------------------------------------------------------- 5. up, from the seat
@shot('d05',42)
def d05(sc,N):
    golden(-96,el=8); c=Craft(smear=True); c.spin(1,N,83); O=meadow(26,150,clear=False,cy=-14,sector=(0,4,-90,66)); area('l',(1.9,1.4,2.2),(0,.4,.9),.8,40,(1,.72,.52)).parent=c.root
    def fn(f): u=prog(f,-8,48); c.root.location=(.5*math.sin(u*2.2),-9*u**2.2,.05+7.5*u**1.9); c.root.rotation_euler=(math.radians(cat([(0,0),(12,-1),(26,6),(43,10)],f)+.35*math.sin(f*2.1)),math.radians(2.2*math.sin(f*.13)),math.radians(-5*u*u))
    animate(1,N,fn,[c.root]); cam=camera(21,8); cam.parent=c.root
    def cf(f): cam.location=EYE+V((.003*math.sin(f*2.9),0,.004*math.sin(f*3.7))); aim(cam,(0,-3,.78))
    animate(1,N,cf,[cam]); cam.data.dof.focus_distance=8
# ---------------------------------------------------------------- 6. from the seat, sideways: your own shadow keeps up with you
@shot('d06',46)
def d06(sc,N):
    golden(168,el=23,sun=12,k=.62); sc.render.motion_blur_shutter=.27; c=Craft(smear=True); c.spin(1,N,83); b_=[n for n in bpy.data.materials['smear'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; b_.inputs['Specular IOR Level'].default_value=.08; b_.inputs['Roughness'].default_value=.8; meadow(27,130,clear=False,cx=15,cy=-13,sector=(-3,2,-28,56),dense=1.45,lush=True,far=True)
    def fn(f): u=(f-1)/24; c.root.location=(.25*math.sin(f*.09),4-8.5*u,2.15+.45*u+.05*math.sin(f*.23)); c.root.rotation_euler=(math.radians(6+.4*math.sin(f*1.9)),math.radians(-3.5+1.8*math.sin(f*.11)),0)
    animate(1,N,fn,[c.root]); cam=camera(26,8); cam.parent=c.root
    def cf(f): cam.location=EYE+V((.02+.003*math.sin(f*2.9),-.05,.02+.004*math.sin(f*3.7))); aim(cam,EYE+V((1.0,lerp(-.40,-.52,prog(f,1,N)),-.25)))
    animate(1,N,cf,[cam]); cam.data.dof.focus_distance=9
# ============================================================ driver
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--f',default=''); ap.add_argument('--w',type=int,default=1600); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--out',default=f'{SP}/frames/daylight'); ap.add_argument('--tag',default=''); a=ap.parse_args()
    fn,N=S[a.shot]; sc=reset(a.w,round(a.w*9/16),spp=a.spp,bounces=5); sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=3; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=16; sc.render.motion_blur_shutter=.45
    fn(sc,N); fr=[int(x) for x in a.f.split(',')] if a.f else range(1,N+1); os.makedirs(f'{a.out}/{a.shot}{a.tag}',exist_ok=True)
    for f in fr:
        p=f'{a.out}/{a.shot}{a.tag}/{f:04d}.exr'
        if os.path.exists(p) and not a.tag: continue
        sc.frame_set(f); sc.render.filepath=p+'.part.exr'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.part.exr',p); print('F',a.shot,f,round(time.time()-t,1),flush=True)
