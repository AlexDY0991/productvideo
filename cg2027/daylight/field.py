"""A clock and a field of California poppies, both modelled in code."""
def raw(name,V,F,mats,mi=None,smooth=True):
    V=np.asarray(V,'f4'); F=np.asarray(F,'i4'); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.update(); return me
def leafy(name,col,thru,rough=.5,vary=.25,rim=None):
    """thin plant tissue: half of the light goes through it, so it glows against a low sun"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; out=N['Material Output']; t=N.new('ShaderNodeBsdfTranslucent'); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.5; at=N.new('ShaderNodeAttribute'); at.attribute_name='tone'; oi=N.new('ShaderNodeObjectInfo'); a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L.new(at.outputs['Fac'],a.inputs[0]); a.inputs[1].default_value=.75; q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.25; L.new(oi.outputs['Random'],q.inputs[0]); L.new(q.outputs[0],a.inputs[2])
    for c,s in((col,b.inputs['Base Color']),(thru,t.inputs[0])):
        r=N.new('ShaderNodeMix'); r.data_type='RGBA'; r.inputs[6].default_value=(*[v*(1-vary) for v in c],1); r.inputs[7].default_value=(*(rim if rim and c is col else [min(1,v*(1+vary)) for v in c]),1); L.new(a.outputs[0],r.inputs[0]); L.new(r.outputs[2],s)
    L.new(b.outputs[0],x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs[0]); return m
def plants():
    if 'petal' not in bpy.data.materials: leafy('petal',(.80,.12,.002),(1.0,.24,.004),.42,.22,(1.0,.40,.025)); leafy('stemg',(.16,.24,.09),(.22,.34,.06),.6); leafy('blade',(.13,.19,.055),(.25,.36,.06),.5,.45)
    return [bpy.data.materials[n] for n in('petal','stemg','blade')]
def patch(size,nf,ng,seed,fine=True):
    """one square of meadow: nf poppies, ng blades, as one mesh"""
    rs=np.random.RandomState(seed); V=[];F=[];M=[];T=[];k=0
    def add(v,f,m,t):
        nonlocal k
        V.append(v); F.append(np.asarray(f)+k); M.append(np.full(len(f),m)); T.append(np.full(len(v),t) if np.isscalar(t) else t); k+=len(v)
    nu,nv=(6,5) if fine else (2,2); U,Vv=np.meshgrid(np.linspace(-1,1,nu+1),np.linspace(0,1,nv+1)); q=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    for _ in range(nf):
        x,y=rs.uniform(-size/2,size/2,2); h=rs.uniform(.17,.34); R=rs.uniform(.026,.040); op=rs.uniform(.75,1.35) if rs.rand()>.12 else rs.uniform(.25,.4); lx,ly=rs.normal(0,.035,2); tx,ty=rs.normal(0,.28,2); a0=rs.uniform(0,6.28); tone=rs.rand()
        c=np.array([x+lx,y+ly,h])
        for p in range(4):
            aw=(.86 if p%2 else .98)*(1-.18*np.abs(Vv-.6)); ang=a0+p*math.pi/2+U*aw; th=Vv*op; rr=R*1.5*np.sin(th)*(1-.10*U*U*Vv); zz=R*1.5*(1-np.cos(th))*1.15+(.0012 if p%2 else 0)+.0026*np.sin(U*7+p+seed)*Vv**3-.006*U*U*Vv*Vv; P=np.stack([rr*np.cos(ang),rr*np.sin(ang),zz],-1).reshape(-1,3); P[:,2]+=P[:,0]*tx+P[:,1]*ty; add(P+c,q,0,(Vv*.7+.3*tone).reshape(-1))
        n=5 if fine else 2; s=np.linspace(0,1,n+1); w=.0016 if fine else .003; bx=x+lx*s**2; by=y+ly*s**2; bz=h*s
        for d in((w,0),(0,w)): add(np.concatenate([np.stack([bx-d[0],by-d[1],bz],1),np.stack([bx+d[0],by+d[1],bz],1)]),[(i,i+1,n+2+i,n+1+i) for i in range(n)],1,rs.rand())
    for _ in range(ng):
        x,y=rs.uniform(-size/2,size/2,2); h=rs.uniform(.06,.22); a=rs.uniform(0,6.28); w=rs.uniform(.0018,.0046)*(1 if fine else 2.4); b=rs.uniform(.02,.12); n=3 if fine else 2; s=np.linspace(0,1,n+1); dx,dy=math.cos(a),math.sin(a); bx=x+dx*b*s**2; by=y+dy*b*s**2; bz=h*s*(1-.15*s); ww=w*(1-s*.92); add(np.concatenate([np.stack([bx-dy*ww,by+dx*ww,bz],1),np.stack([bx+dy*ww,by-dx*ww,bz],1)]),[(i,i+1,n+2+i,n+1+i) for i in range(n)],2,rs.rand())
    me=raw(f'patch{seed}{fine}',np.concatenate(V),np.concatenate(F),plants(),np.concatenate(M)); at=me.attributes.new('tone','FLOAT','POINT'); at.data.foreach_set('value',np.concatenate(T).astype('f4')); return me
def hillh(X,Y): r=np.hypot(X,Y); return (fbm(X/46+3,Y/46+1,11,4)-.5)*7*np.clip((r-14)/60,0,1)+(fbm(X/9,Y/9,5,3)-.5)*.35*np.clip((r-3)/8,0,1)+16*np.clip((r-90)/260,0,1)**1.4*fbm(X/90,Y/90,8,4)*2
def ground():
    """soil and green under the flowers; further out the flowers become drifts of colour"""
    m=mat('soil',(.09,.10,.045),0,.95); nt=m.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry'); P=g.outputs['Position']; l=N.new('ShaderNodeVectorMath'); l.operation='LENGTH'; L.new(P,l.inputs[0]); far=N.new('ShaderNodeMapRange'); far.inputs['From Min'].default_value=70; far.inputs['From Max'].default_value=150; L.new(l.outputs['Value'],far.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.035; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; L.new(P,n.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.42; r.inputs['From Max'].default_value=.56; L.new(n.outputs[0],r.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(r.outputs[0],q.inputs[0]); L.new(far.outputs[0],q.inputs[1]); c=N.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=(.040,.058,.018,1); c.inputs[7].default_value=(.62,.15,.012,1); L.new(q.outputs[0],c.inputs[0]); L.new(c.outputs[2],b.inputs['Base Color']); return m
def vista(m):
    """front-lit distance: grass, straw and drifts of flowers at three scales, so the hills read as land and not as paint"""
    nt=m.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; P=N.new('ShaderNodeNewGeometry').outputs['Position']
    def noise(scale,det,lo,hi,rough=.6,st=(1,1,1),dist=0):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; L.new(P,mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; L.new(mp.outputs[0],n.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Min'].default_value=lo; r.inputs['From Max'].default_value=hi; L.new(n.outputs[0],r.inputs[0]); return r.outputs[0]
    def op(o,x,y): k=N.new('ShaderNodeMath'); k.operation=o; [L.new(v,k.inputs[i]) if not isinstance(v,(int,float)) else setattr(k.inputs[i],'default_value',v) for i,v in enumerate((x,y))]; return k.outputs[0]
    def mix(f,x,y): k=N.new('ShaderNodeMix'); k.data_type='RGBA'; L.new(f,k.inputs[0]); [L.new(v,k.inputs[6+i]) if not isinstance(v,tuple) else setattr(k.inputs[6+i],'default_value',(*v,1)) for i,v in enumerate((x,y))]; return k.outputs[2]
    drift=noise(.026,7,.44,.62,.66,dist=.6); clump=noise(.42,6,.34,.66,.72); speck=noise(5.,3,.40,.62,.7); shrub=noise(.16,8,.60,.68,.75)
    grass=mix(noise(.05,6,.35,.65,.7),(.085,.105,.030),(.235,.175,.075)); grass=mix(op('MULTIPLY',speck,.45),grass,(.050,.060,.022))
    GR=grass; f=op('MULTIPLY',drift,op('ADD',op('MULTIPLY',clump,.62),.16)); f=op('MULTIPLY',f,op('ADD',op('MULTIPLY',speck,.55),.55)); near=N.new('ShaderNodeVectorMath'); near.operation='LENGTH'; L.new(P,near.inputs[0]); r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=70; r.inputs['From Max'].default_value=150; r.inputs['To Min'].default_value=.85; r.inputs['To Max'].default_value=0; L.new(near.outputs['Value'],r.inputs[0]); r0=N.new('ShaderNodeMapRange'); r0.inputs['From Min'].default_value=34; r0.inputs['From Max'].default_value=62; L.new(near.outputs['Value'],r0.inputs[0]); band=op('MULTIPLY',r.outputs[0],r0.outputs[0]); f=op('MULTIPLY',f,r0.outputs[0])
    f=op('MAXIMUM',f,op('MULTIPLY',band,op('MULTIPLY',op('ADD',op('MULTIPLY',drift,.55),.32),op('ADD',op('MULTIPLY',speck,.6),.4))))
    c=mix(f,mix(r0.outputs[0],(.036,.060,.016),GR),(.66,.150,.012)); c=mix(op('MULTIPLY',shrub,op('SUBTRACT',1,op('MINIMUM',op('MULTIPLY',r.outputs[0],3),1))),c,(.030,.042,.018)); L.new(c,b.inputs['Base Color'])
def meadow(r0=20,r1=110,clear=True,cx=0,cy=0,sector=None,seed=2,dense=1.0,lush=False,far=False):
    """instances of a few patches; footprint of the aircraft stays short grass. returns near patches"""
    g=ground(); vista(g) if far else None; haze(g,*((.66,.56,.54),420,.8) if far else ((.80,.50,.30),700,.8)); q5=2.5 if far else 5.; grid('hill',-420,420,-420,420,420,420,hillh,g); rn=random.Random(seed); s=1.4; A=[patch(s,int(64*dense),900,k) for k in range(4)]; B=[patch(s,int(26*dense),950,20+k) for k in range(2)]; G=[patch(s,int(14*dense),1100,30)]; C=[patch(q5,int(620*dense*(q5/5)**2),int(900*(q5/5)**2),40+k,False) for k in range(3)]; C2=[patch(q5,int(270*dense*(q5/5)**2),int(1500*(q5/5)**2),50+k,False) for k in range(3)] if far else C; O=[]
    def ok(x,y): return sector is None or abs((math.degrees(math.atan2(y-sector[1],x-sector[0]))-sector[2]+180)%360-180)<sector[3] or math.hypot(x-sector[0],y-sector[1])<3
    n=int(r0/s)+1
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            x,y=cx+i*s,cy+j*s
            if math.hypot(x-cx,y-cy)>r0 or not ok(x,y): continue
            d=float(fbm(np.array([x/7.+40]),np.array([y/7.+9]),3,3)[0]); foot=clear and abs(x)<.75 and abs(y)<1.5; o=link(bpy.data.objects.new('mp',rn.choice(G if foot else A if lush or d>.44 else B))); o.location=(x+rn.uniform(-.1,.1),y+rn.uniform(-.1,.1),float(hillh(np.array([x]),np.array([y]))[0])); o.rotation_euler.z=rn.randrange(4)*math.pi/2+rn.uniform(-.1,.1); q=rn.uniform(.9,1.15)*(.32 if foot else 1); o.scale=(1.05,1.05,q); O.append(o)
    m=int(r1/q5)+1
    for i in range(-m,m+1):
        for j in range(-m,m+1):
            x,y=cx+i*q5,cy+j*q5; r=math.hypot(x-cx,y-cy)
            if r<r0+1.5 or r>r1 or not ok(x,y): continue
            e=1.; z=hillh(np.array([x,x+e,x]),np.array([y,y,y+e])); thin=far and float(fbm(np.array([x/19.+7]),np.array([y/19.+3]),13,4)[0])+rn.gauss(0,.035)<.50; o=link(bpy.data.objects.new('mf',rn.choice(C2 if thin else C))); o.location=(x,y,float(z[0])); o.rotation_euler=(math.atan(float(z[2]-z[0])),-math.atan(float(z[1]-z[0])),rn.randrange(4)*math.pi/2)
    return O
def breeze(O,N,amp=1.3,sp=.16):
    """a travelling wave of wind over the near patches"""
    for o in O:
        z=o.rotation_euler.z; ph=o.location.x*.55+o.location.y*.35
        for f in range(0,N+3,3): o.rotation_euler=(math.radians(amp*math.sin(f*sp-ph)),math.radians(amp*.8*math.sin(f*sp*1.3-ph*1.2+1)),z); o.keyframe_insert('rotation_euler',frame=f)
# ------------------------------------------------------------------ clock
def clock():
    """300 mm wall clock standing in the XY plane, 12 towards +Y. returns the two hands and the orange second hand"""
    root=link(bpy.data.objects.new('clock',None)); R=.15; dial=mat('dial',(.80,.78,.74),0,.55); ink=mat('ink',(.012,.012,.014),0,.35); steel=mat('steel',(.70,.70,.72),1,.22); orange=mat('orange2',(1,.102,0),0,.35)
    def turned(name,prof,m,n=192):
        a=np.linspace(0,2*math.pi,n,endpoint=False); V=[(r*math.cos(t),r*math.sin(t),z) for r,z in prof for t in a]; k=len(prof); me=raw(name,V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],[m]); o=link(bpy.data.objects.new(name,me)); o.parent=root; return o
    turned('dial',[(R,0),(0.0005,0)],dial); turned('case',[(R-.001,-.002),(R-.001,.011),(R+.001,.0135),(R+.004,.0145),(R+.007,.0135),(R+.009,.010),(R+.009,-.014),(R+.004,-.018)],steel)
    def bar(x,y,w,h,z,t,m,ang=0,par=root,bev=.0004):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(w,h,t); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.location=(x,y,z); o.rotation_euler.z=ang; o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; o.parent=par; return o
    for i in range(60):
        a=math.pi/2-i*math.pi/30; big=i%5==0; l=.0150 if big else .0058; r=R-.0085-l/2; bar(r*math.cos(a),r*math.sin(a),.0036 if big else .0011,l,.0004,.0008,ink,a-math.pi/2)
    for h in range(1,13): a=math.pi/2-h*math.pi/6; t=text(str(h),.030,'NotoSans',ink); t.data.extrude=.0003; t.parent=root; t.location=(.107*math.cos(a),.107*math.sin(a),.0006)
    H=[]
    for nm,w,l,tail,z,m in(('hour',.0080,.072,.020,.0045,ink),('minute',.0056,.112,.024,.0068,ink),('second',.0015,.122,.034,.0088,orange)):
        e=link(bpy.data.objects.new(nm,None)); e.parent=root; e.location.z=z; bar(0,(l-tail)/2,w,l+tail,0,.0012,m,0,e,.0003); H.append(e)
    for r,z,m in((.0095,.0062,ink),(.0062,.0082,ink),(.0052,.0100,orange)): turned('hub',[(r,0.0),(r,z-.0006),(r-.0006,z),(0.0004,z)],m,48)
    g=bpy.data.materials.new('dome'); g.use_nodes=True; nt=g.node_tree; Nn,L=nt.nodes,nt.links; Nn.clear(); o=Nn.new('ShaderNodeOutputMaterial'); x=Nn.new('ShaderNodeMixShader'); f=Nn.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; t=Nn.new('ShaderNodeBsdfTransparent'); gl=Nn.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.01; L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(gl.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); turned('dome',[(R-.0005,.0125)]+[(R*math.sin(q)/math.sin(.42),.0125+R/math.sin(.42)*(math.cos(q)-math.cos(.42))*.5) for q in np.linspace(.415,.002,14)],g); return root,H
def hands(H,hours,sec=0):
    """hours as a float on the dial"""
    H[0].rotation_euler.z=-hours*math.pi/6; H[1].rotation_euler.z=-hours*2*math.pi; H[2].rotation_euler.z=-sec*math.pi/30
